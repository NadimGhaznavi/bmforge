"""Bootstrap tests use only local Git repositories, never remote GitHub or an app."""

import json
import os
import posixpath
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from skill_source import MANAGER, ROOT, copy_skill_source, manager as module


def command(*args, cwd=None, env=None):
    return subprocess.run([str(value) for value in args], cwd=cwd, env=env,
                          capture_output=True, text=True)


def git(repo, *args):
    result = command("git", "-C", repo, *args)
    if result.returncode:
        raise RuntimeError(result.stderr)
    return result.stdout.strip()


class SkillCatalogueTests(unittest.TestCase):
    def test_usdp_links_resolve_inside_each_skill(self):
        entry = ROOT / "skills/bmforge"
        root = "references/usdp.md"
        guide = {path: data for path, data in module.installed_bundle(entry).items()
                 if path == root or path.startswith("references/usdp/")}
        self.assertIn("stop before a local workaround", " ".join(guide[root].decode().split()))
        boundary = "usdp/requirements.md#which-interactions-belong"
        self.assertIn(f"({boundary})", guide[root].decode())
        requirements = guide["references/usdp/requirements.md"].decode()
        self.assertLess(requirements.index("Does our system participate?"),
                        requirements.index("Is the result useful on its own?"))
        contract = (ROOT / "pages/engineering-contract.md").read_bytes()
        self.assertIn(b"## Check upstream ownership", contract)
        rule = " ".join(contract.decode().split())
        self.assertIn("stop the affected task before any local workaround", rule)
        self.assertIn("Report the affected goal", rule)
        self.assertIn("Wait for explicit authorization to open a GitHub issue", rule)
        self.assertIn("rerun the original scenario", rule)
        anchors = {}
        for path, data in guide.items():
            if path.endswith(".md"):
                text = data.decode()
                self.assertNotRegex(text, r"https?://|\{%|docs/references/")
                headings = re.findall(r"^#{1,4} (.+)$", text, re.M)
                anchors[path] = {heading.lower().replace(" ", "-") for heading in headings}
                self.assertEqual(len(anchors[path]), len(headings), path)

        def resolve(source, link):
            path, _, fragment = link.partition("#")
            target = posixpath.normpath(posixpath.join(posixpath.dirname(source), path)) if path else source
            self.assertIn(target, guide, (source, link))
            if fragment:
                self.assertIn(fragment, anchors[target], (source, link))
            return target

        # A reader can reach the whole guide from orientation, without the checkout.
        pending, seen = [root], set()
        while pending:
            path = pending.pop()
            if path in seen:
                continue
            seen.add(path)
            if path.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+)\)", guide[path].decode()):
                    pending.append(resolve(path, link))
        self.assertEqual(seen, set(guide))
        for topic in ("requirements", "analysis", "design", "implementation",
                      "deployment", "testing", "evolution"):
            self.assertIn(f"references/usdp/{topic}.md", seen)
        self.assertIn("references/usdp/workflows.svg", seen)
        self.assertIn("references/usdp/traces.svg", seen)

        for name in ("bmforge", *module.SKILLS):
            with self.subTest(skill=name):
                files = module.installed_bundle(entry) if name == "bmforge" else module.bundle(ROOT, name)
                if name != "bmforge":
                    self.assertEqual(files["references/engineering-contract.md"], contract)
                for path, data in guide.items():
                    self.assertEqual(files[path], data, path)
                for path, data in files.items():
                    if path.startswith("references/") and path.endswith(".md"):
                        self.assertNotIn(b"link pages/component-up-docs.md", data, path)
                links = re.findall(r"\]\((references/usdp[^)]*)\)", files["SKILL.md"].decode())
                self.assertIn(root, links)
                for link in links:
                    resolve("SKILL.md", link)
                if name == "bmforge-up-docs":
                    self.assertNotRegex(files["references/specification.md"].decode(), r"https?://|\{%")
                    for link in re.findall(r"\]\((usdp[^)]*)\)", files["references/example.md"].decode()):
                        resolve("references/example.md", link)

    def test_selection_guide_and_packaged_skills_agree(self):
        guide = (ROOT / "skills/bmforge/SKILL.md").read_text()
        baseline, optional = guide.split("### Optional skills")
        row = r"^\| `(bmforge-[\w-]+)` \|"
        self.assertCountEqual(re.findall(row, baseline, re.M), module.BASE_SKILLS)
        self.assertCountEqual(re.findall(row, optional, re.M),
                              set(module.SKILLS) - set(module.BASE_SKILLS))
        for line in optional.splitlines():
            match = re.match(row, line)
            if match:
                requires = re.findall(r"`(bmforge-[\w-]+)`", line.split("|")[-2])
                self.assertCountEqual(requires, module.REQUIRES.get(match[1], ()), match[1])

        for name in module.SKILLS:
            with self.subTest(skill=name):
                bundle = module.bundle(ROOT, name)
                self.assertTrue(bundle["SKILL.md"].startswith(f"---\nname: {name}\n".encode()))
                self.assertIn("assets/up.md", bundle)
                for path in (ROOT / "skills" / name).rglob("*"):
                    if path.is_file() and "__pycache__" not in path.parts:
                        dest = path.relative_to(ROOT / "skills" / name).as_posix()
                        self.assertEqual(bundle[dest], path.read_bytes(), dest)


class DatabaseBundleTests(unittest.TestCase):
    def test_transaction_contract_and_template_reach_the_same_pin(self):
        package = module.bundle(ROOT, "bmforge-db-server")
        contract = package["references/specification.md"]
        self.assertEqual(contract, (ROOT / "pages/component-db-server.md").read_bytes())
        self.assertIn(b"preserving the original exception even when rollback also fails", contract)
        self.assertEqual(package["assets/DbMgr.py"],
                         (ROOT / "components/templates/db-server/interface/DbMgr.py").read_bytes())

    def test_current_database_specs_and_packaged_implementations_agree(self):
        for component, version, asset in (
            ("db-server", "0.7.0", "DbMgr.py"),
            ("credentials", "0.3.0", "scripts/credentials.py"),
            ("containerization", "0.9.0", "scripts/container_tool.py"),
        ):
            name = "bmforge-" + component
            with self.subTest(skill=name):
                bundle = module.bundle(ROOT, name)
                self.assertEqual(module.spec_version(ROOT, name), version)
                self.assertIn(version, bundle["SKILL.md"].decode())
                self.assertEqual(b"db.lab.osoyalce.com" in bundle["references/specification.md"],
                                 component == "db-server")
                marker = {"id": "bmforge." + component, "spec_version": version}
                self.assertIn("BMFORGE_COMPONENT = " + json.dumps(marker),
                              bundle["assets/" + asset].decode())


class GatewayBundleTests(unittest.TestCase):
    def test_bmcyber_registration_matches_the_inactive_v1_contract(self):
        name = "bmforge-bmcyber"
        bundle = module.bundle(ROOT, name)
        page = "pages/component-bmcyber.md"
        spec = bundle["references/specification.md"].decode()
        self.assertEqual(spec, (ROOT / page).read_text())
        self.assertEqual(bundle["references/health-checks.md"], (ROOT / module.HEALTH).read_bytes())
        self.assertEqual(module.spec_version(ROOT, name), "0.1.0")
        self.assertNotIn(name, module.REQUIRES)
        self.assertNotIn(name, module.BASE_SKILLS)
        self.assertIn('component_id: "bmforge.bmcyber"', spec)
        for body in (spec, bundle["SKILL.md"].decode()):
            for text in ("v0.4.8", "assets/orders.json", "endpoints", "/ready"):
                self.assertIn(text, body)
        for guide in ("component-blueprints", "technical-reference", "codex-skills"):
            self.assertIn(page, (ROOT / f"pages/{guide}.md").read_text())
        for skill in ("bmforge", "bmforge-http", "bmforge-security-events", "bmforge-haproxy", "bmforge-fail2ban"):
            self.assertIn(name, (ROOT / f"skills/{skill}/SKILL.md").read_text())

        example = json.loads(bundle["assets/orders.json"])
        self.assertEqual(set(example), {"version", "application", "load_balancing", "protection"})
        self.assertIs(type(example["version"]), int)
        self.assertEqual(example["version"], 1)
        self.assertEqual(example["application"], "orders")
        route = example["load_balancing"]
        self.assertIs(route["enabled"], False)
        self.assertEqual(route["client_ip_header"], "X-Client-IP")
        self.assertEqual(route["health_check"], "/health")
        self.assertEqual(route["endpoints"], [
            {"method": "GET", "path": "/orders"},
            {"method": "POST", "path": "/orders"},
        ])
        policy = example["protection"]
        self.assertIs(policy["verified"], False)
        self.assertEqual(policy["journal_unit"], "orders-api.service")
        self.assertEqual(policy["rules"], [
            {"name": "auth", "event": "auth_failure", "find_time": 300, "max_retry": 5}
        ])

    def test_real_gateway_contracts_are_packaged_and_discoverable(self):
        for slug, native_check in (("haproxy", "haproxy -c -f"),
                                   ("keepalived", "keepalived --config-test -f")):
            with self.subTest(component=slug):
                name = "bmforge-" + slug
                page = f"pages/component-{slug}.md"
                bundle = module.bundle(ROOT, name)
                spec = bundle["references/specification.md"].decode()
                self.assertEqual(spec, (ROOT / page).read_text())
                self.assertEqual(module.spec_version(ROOT, name), "0.1.0")
                self.assertIn(f'component_id: "bmforge.{slug}"', spec)
                self.assertIn('spec_status: "draft"', spec)
                self.assertIn("## Approved runtime modules", spec)
                self.assertIn("## Acceptance checks", spec)
                marker = {"id": "bmforge." + slug, "spec_version": "0.1.0"}
                for body in (spec, bundle["SKILL.md"].decode()):
                    self.assertIn("BMFORGE_COMPONENT = " + json.dumps(marker), body)
                    self.assertIn(native_check, body)
                for path in re.findall(r"{%\s*link\s+([^\s%]+)\s*%}", spec):
                    self.assertTrue((ROOT / path).is_file(), path)
                for guide in ("component-blueprints", "technical-reference", "codex-skills"):
                    self.assertIn(page, (ROOT / f"pages/{guide}.md").read_text())
                self.assertIn(name, (ROOT / "skills/bmforge/SKILL.md").read_text())


class SkillBootstrapTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="bmforge-skills-")
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.source = root / "bmforge"
        self.project = root / "new-app"
        self.source.mkdir()
        self.project.mkdir()
        git(self.source, "init", "-q", "-b", "main")
        git(self.source, "config", "user.name", "BMForge Test")
        git(self.source, "config", "user.email", "test@example.invalid")
        git(self.project, "init", "-q")
        self.entry = copy_skill_source(self.source)
        self.commit_source()

    def commit_source(self):
        git(self.source, "add", ".")
        git(self.source, "commit", "-qm", "Update source")

    def run_manager(self, action, *more):
        identity = ("--name", "AcmeApp", "--subtype", "Inventory") if action == "init" else ()
        source = ("--source", self.source) if action in ("init", "attach", "add", "check") else ()
        return command("python3", MANAGER, action, "--project", self.project,
                       *source, *identity, *more)

    def initial_commit(self):
        git(self.project, "add", ".")
        git(self.project, "-c", "user.name=BMForge Test",
            "-c", "user.email=test@example.invalid", "commit", "-qm", "Initial scaffold")
        git(self.project, "branch", "-M", "main")

    def bootstrap(self, skills="bmforge-http,bmforge-db-server"):
        result = self.run_manager("init", "--components", skills)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_single_user_entry_point_is_bmforge(self):
        skill = (ROOT / "skills/bmforge/SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\nname: bmforge\n"))
        self.assertIn("bmforge-http", skill)
        self.assertIn("bmforge-rca", skill)
        self.assertFalse((ROOT / "skills/bmforge-new-project").exists())
        self.assertIn("tree/main/skills/bmforge", (ROOT / "pages/codex-skills.md").read_text())

    def check_entry(self, installed, revision="HEAD"):
        return command("python3", "-B", MANAGER, "check-entry", "--installed", installed,
                       "--source", self.source, "--revision", revision)

    def test_entry_comparison_reads_the_named_commit_and_never_runs_or_repairs_files(self):
        marker = self.source.parent / "executed"
        (self.entry / "scripts/manage.py").write_text(f"open({str(marker)!r}, 'w').close()\n")
        (self.entry / "binary data").write_bytes(b"\xff\x00\n")
        self.commit_source()
        target = git(self.source, "rev-parse", "HEAD")
        installed = shutil.copytree(self.entry, self.source.parent / "user skill")
        (self.entry / "SKILL.md").write_text("A later release")
        self.commit_source()
        (self.entry / "SKILL.md").write_text("Work in progress")
        result = self.check_entry(installed, target)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "commit": target, "installed": str(installed), "missing": [], "changed": [], "extra": []})
        self.assertEqual(json.loads(self.check_entry(installed).stdout)["changed"], ["SKILL.md"])

        (installed / "binary data").write_bytes(b"\xff\x00")
        (installed / "references/setup.md").unlink()
        (installed / "personal note").write_text("Retain")
        before = module.installed_bundle(installed)
        result = self.check_entry(installed, target)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "commit": target, "installed": str(installed), "missing": ["references/setup.md"],
            "changed": ["binary data"], "extra": ["personal note"]})
        self.assertEqual(module.installed_bundle(installed), before)
        self.assertEqual((self.entry / "SKILL.md").read_text(), "Work in progress")
        self.assertFalse(marker.exists())

    def test_entry_comparison_distinguishes_unavailable_evidence_from_differences(self):
        installed = self.source.parent / "absent"

        def unavailable(reason, revision="HEAD"):
            result = self.check_entry(installed, revision)
            self.assertEqual(result.returncode, 2)
            self.assertIn(reason, result.stderr)
            self.assertEqual(result.stdout, "")

        unavailable("Missing or invalid installed skill")
        self.assertFalse(installed.exists())
        shutil.copytree(self.entry, installed)
        unavailable("Git rev-parse failed", "unknown-tag")
        (installed / "link").symlink_to(self.entry)
        unavailable("Symlinks")
        (installed / "link").unlink()
        (self.entry / "scripts/manage.py").unlink()
        self.commit_source()
        unavailable("Incomplete BMForge entry point")

    def test_implementation_gate_is_in_entry_point_and_bootstrapped_guidance(self):
        self.bootstrap("")
        entry_point = (ROOT / "skills/bmforge/SKILL.md").read_text()
        project_skill = (self.project / ".agents/skills/bmforge-project/SKILL.md").read_text()
        agents = (self.project / "AGENTS.md").read_text()
        contract = (ROOT / "pages/engineering-contract.md").read_text()
        self.assertIn("## Implementation authorization gate", entry_point)
        self.assertIn("explicit go-ahead", entry_point)
        self.assertIn("**Implementation authorization gate:**", project_skill)
        self.assertIn("Implementation authorization gate:", agents)
        self.assertIn("A direct request to implement or fix counts", agents)
        self.assertIn("Permission to implement does not authorize", agents)
        for text in (agents, (ROOT / "AGENTS.md").read_text()):
            self.assertIn("stop before a local workaround", text)
            self.assertIn("wait for authorization before opening a GitHub issue", " ".join(text.split()))
        link = ".agents/skills/bmforge-project/references/engineering-contract.md"
        self.assertIn(f"({link}#check-upstream-ownership)", agents)
        self.assertEqual((self.project / link).read_text(), contract)
        self.assertIn("## Implementation authorization gate", contract)
        self.assertIn("Discussion is not authorization to implement.", contract)

    def test_default_workspace_guidance_reaches_new_projects(self):
        before = git(self.project, "worktree", "list", "--porcelain")
        self.bootstrap("")
        for path in (ROOT / "skills/bmforge/SKILL.md",
                     self.project / ".agents/skills/bmforge-project/SKILL.md",
                     self.project / "AGENTS.md"):
            with self.subTest(path=path):
                text = path.read_text()
                self.assertIn("/opt/dev/<repo>", text)
                self.assertIn("Git worktree only when the user explicitly requests it", text)
                self.assertIn("Do not create an isolated checkout by default", text)
                self.assertIn("Preserve unrelated work", text)
        self.assertEqual(git(self.project, "worktree", "list", "--porcelain"), before)

    def test_creates_pinned_local_skills_and_no_application(self):
        result = self.bootstrap()
        self.assertIn("Installed 9 pinned", result.stdout)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {"bmforge-project", "bmforge-constants",
                                               "bmforge-localization", "bmforge-installation",
                                               "bmforge-credentials", "bmforge-up-docs",
                                               "bmforge-checkpoint", "bmforge-http", "bmforge-db-server"})
        self.assertEqual(len(lock["source_commit"]), 40)
        self.assertEqual(lock["skills"]["bmforge-http"]["source_commit"], lock["source_commit"])
        self.assertTrue((self.project / "AGENTS.md").is_file())
        self.assertTrue((self.project / ".agents/skills/bmforge-db-server/assets/DbMgr.py").is_file())
        self.assertTrue((self.project / ".agents/skills/bmforge-http/references/specification.md").is_file())
        self.assertFalse((self.project / ".agents/skills/bmforge-zmq").exists())
        self.assertFalse((self.project / "app").exists())
        self.assertIn("Do not apply", (self.project / "AGENTS.md").read_text())
        for relative in ("AGENTS.md", ".agents/skills/bmforge-project/SKILL.md"):
            guidance = (self.project / relative).read_text()
            self.assertIn("`scripts/services` supporting `start` and `stop`", guidance)
            self.assertIn("no dependency awareness is required", guidance)

    def test_dl_agent_tracks_all_work_and_manager_preserves_project_files(self):
        (self.project / "scripts").mkdir()
        (self.project / "scripts/new-release.sh").write_text("owner release process\n")
        (self.project / "AGENTS.md").write_text("owner instructions\n")
        self.initial_commit()
        before = git(self.project, "show-ref")
        tools = self.source.parent
        for name in ("dl", "nextrel"):
            probe = tools / name
            probe.write_text('#!/bin/sh\necho "$@" >> "$0.calls"\nexit 1\n')
            probe.chmod(0o755)
        with mock.patch.dict(os.environ, PATH=f"{tools}{os.pathsep}{os.environ['PATH']}"):
            for action, args in (("attach", ("--components", "bmforge-dl")), ("verify", ()), ("check", ())):
                result = self.run_manager(action, *args)
                self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(tools.glob("*.calls")), [])
        self.assertEqual(git(self.project, "show-ref"), before)
        self.assertEqual(git(self.project, "diff", "HEAD"), "")
        self.assertFalse((self.project / "docs").exists())
        pins = json.loads((self.project / module.LOCK).read_text())["skills"]
        self.assertEqual(set(pins), {"bmforge-dl"})
        self.assertEqual(pins["bmforge-dl"]["spec_version"], "0.5.0")
        pin = self.project / ".agents/skills/bmforge-dl"
        self.assertEqual((pin / "references/specification.md").read_bytes(),
                         (ROOT / "pages/component-dl.md").read_bytes())
        guide = (pin / "SKILL.md").read_text()
        self.assertIn("`dl start` at the repository root before every new or resumed task", guide)
        self.assertIn("Wait for success before proceeding", guide)
        self.assertIn("All work counts, including discussion, read-only review, skill installation",
                      " ".join(guide.split()))
        setup = (ROOT / "skills/bmforge/references/setup.md").read_text()
        self.assertIn("`dl start` at the project root before installing it", " ".join(setup.split()))
        instructions = " ".join(guide.split())
        self.assertIn("one timer running through the conversation, analysis, planning, "
                      "implementation and testing", instructions)
        self.assertIn("Omit routine tracking comments", instructions)
        self.assertIn("One conversation can cover several issues", instructions)
        self.assertIn("finish the current task and run `dl start` for the next", instructions)
        self.assertIn("Never send fixture activity to live DevLog", instructions)
        self.assertIn("recording substitute or an isolated test service", instructions)
        self.assertIn("Never run live DevLog commands from a disposable fixture", " ".join(setup.split()))
        example = guide.split("## Example", 1)[1].split("## ", 1)[0]
        self.assertIn('(cd "$fixture" && scripts/test)', guide)
        self.assertIn("return there before the next live DevLog operation", instructions)
        commands = re.findall(r"`(dl [^`]+)`", example)
        self.assertEqual([cmd.split()[1] for cmd in commands], ["start", "commit", "start", "close"])
        self.assertRegex(commands[1], r'^dl commit ".+non-root.+#44.+"$')
        self.assertRegex(commands[-1], r'^dl close "Verified UID 65532 .+offline .+"$')
        self.assertNotIn("`dl close`", guide)
        self.assertIn("Every completed task requires a description in DevLog", instructions)
        self.assertIn("Leave completion pending", instructions)
        self.assertIn('without a commit or merge, run `dl close "$description"` once', instructions)
        self.assertIn("explicit `dl publish` request authorizes the required candidate commits "
                      "and pushes within the agreed release scope", instructions)
        self.assertIn("Stop for unrelated changes", instructions)
        self.assertIn("Skip the commit on a clean tree", instructions)
        self.assertIn("After each successful commit, run `dl start` before verification", instructions)
        self.assertIn('Verify published refs and DevLog tag recording, then run `dl close "$description"`', instructions)
        for operation, wrapper in (
            ("git commit", 'dl commit "$message"'),
            ("git merge", 'dl merge "$branch" "$message"'),
            ("scripts/new-release.sh", 'dl publish "$version" "$codename"'),
        ):
            row, = (line for line in guide.splitlines() if f"`{operation}`" in line)
            self.assertIn(f"`{wrapper}`", row)

    def test_dl_names_one_release_with_nextrel(self):
        (self.project / "README.md").write_text("Release fixture\n")
        self.initial_commit()
        result = self.run_manager("attach", "--components", "bmforge-dl")
        self.assertEqual(result.returncode, 0, result.stderr)
        guide = (self.project / ".agents/skills/bmforge-dl/SKILL.md").read_text()
        publish = guide.split("## Publish a release", 1)[1].split("## Recovery", 1)[0]
        binary = "/opt/prod/ai/bin/nextrel"
        self.assertLess(publish.index("Record a pass"), publish.index(binary))
        example, = re.findall(r"```bash\n(.*?)\n```", publish, re.S)
        # Replace the installed path before execution. Only the two doubles are on PATH.
        example = example.replace(binary, "nextrel")
        self.assertNotIn("/opt/", example)
        tools = self.source.parent
        for name, script in {
            "nextrel": 'echo nextrel >> calls\necho "$reply"\necho warning >&2\nexit "$status"',
            "dl": 'printf "<%s>\\n" "$@" >> calls\nexit "$cancel"',
        }.items():
            path = tools / name
            path.write_text("#!/bin/sh\n" + script + "\n")
            path.chmod(0o755)

        def run(codename="", reply="Zinnia", status="0", branch="", cancel="0"):
            env = dict(PATH=str(tools), HOME=str(self.project), LC_ALL="C.UTF-8",
                       version="1.2.3", codename=codename, next_branch=branch,
                       reply=reply, status=status, cancel=cancel)
            return command("/bin/bash", "-c", example, cwd=self.project, env=env)

        calls = self.project / "calls"
        result = run(branch="feat/next", cancel="7")
        self.assertEqual(result.returncode, 7)
        self.assertIn("warning", result.stderr)
        self.assertIn("Zinnia", result.stderr)
        self.assertEqual(run(codename="Zinnia").returncode, 0)
        self.assertEqual(run(codename="Blue Sky").returncode, 0)
        self.assertEqual(run(reply="Érable").returncode, 0)
        self.assertEqual(calls.read_text().splitlines(), [
            "nextrel", "<publish>", "<1.2.3>", "<Zinnia>", "<feat/next>",
            "<publish>", "<1.2.3>", "<Zinnia>",
            "<publish>", "<1.2.3>", "<Blue Sky>",
            "nextrel", "<publish>", "<1.2.3>", "<Érable>",
        ])
        for reply, status in [("Cedar", "1"), ("", "0"), ("A\nB", "0"), ("abcdefghij", "0")]:
            with self.subTest(reply=reply):
                calls.write_text("")
                self.assertNotEqual(run(reply=reply, status=status).returncode, 0)
                self.assertEqual(calls.read_text(), "nextrel\n")
        (tools / "nextrel").unlink()
        calls.write_text("")
        self.assertNotEqual(run().returncode, 0)
        self.assertEqual(calls.read_text(), "")

    def test_dl_add_activates_existing_instructions_without_replacing_the_release_script(self):
        self.bootstrap("")
        lock = self.project / module.LOCK
        baseline = json.loads(lock.read_text())["skills"]
        page = self.project / "docs/up/components/dl.md"
        self.assertNotIn("bmforge-dl", baseline)
        self.assertFalse(page.exists())
        instructions = self.project / "AGENTS.md"
        release = self.project / "scripts/new-release.sh"
        before = instructions.read_text(), release.read_bytes()
        self.assertIn("If this project pins `bmforge-dl`", before[0])
        self.assertIn(".agents/skills/bmforge-dl/SKILL.md", before[0])
        result = command("python3", self.project / module.MANAGER, "add", "--source", self.source,
                         "--project", self.project, "--components", "bmforge-dl")
        self.assertEqual(result.returncode, 0, result.stderr)
        pins = json.loads(lock.read_text())["skills"]
        self.assertEqual(pins.pop("bmforge-dl")["source_commit"], git(self.source, "rev-parse", "HEAD"))
        self.assertEqual(pins, baseline)
        self.assertEqual((instructions.read_text(), release.read_bytes()), before)
        self.assertIn("0.5.0", page.read_text())
        self.assertIn("Next Rel", page.read_text())
        self.assertIn("task ID", page.read_text())
        self.assertIn("no fixture appears in the daily report", page.read_text())
        self.assertIn("Every completed task requires a description in the daily report", page.read_text())
        self.assertIn('`dl close "$description"`', page.read_text())
        self.assertIn("After each `dl commit`, run `dl start`", " ".join(page.read_text().split()))
        for text in (before[0], page.read_text()):
            self.assertIn("discussion, read-only review", " ".join(text.split()))
            self.assertIn("skill installation", text)
        self.assertEqual(self.run_manager("verify").returncode, 0)

    def test_checkpoint_attach_is_independent_and_preserves_existing_release_tooling(self):
        (self.project / "scripts").mkdir()
        release = self.project / "scripts/new-release.sh"
        release.write_text("owner release process\n")
        (self.project / "AGENTS.md").write_text("owner instructions\n")
        self.initial_commit()
        before = git(self.project, "show-ref")
        result = self.run_manager("attach", "--components", "bmforge-checkpoint")
        self.assertEqual(result.returncode, 0, result.stderr)
        pins = json.loads((self.project / module.LOCK).read_text())["skills"]
        self.assertEqual(set(pins), {"bmforge-checkpoint"})
        self.assertEqual(self.run_manager("verify").returncode, 0)
        self.assertEqual(git(self.project, "diff", "HEAD"), "")
        self.assertEqual(git(self.project, "show-ref"), before)
        self.assertFalse((self.project / "docs").exists())
        self.assertFalse((self.project / ".git/bmforge-release-checkpoint").exists())

        result = self.run_manager("add", "--components", "bmforge-up-docs")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.project / "docs").exists())
        self.assertEqual(self.run_manager("docs").returncode, 0)
        page = self.project / "docs/up/components/checkpoint.md"
        self.assertIn("bmforge-checkpoint", page.read_text())
        page.write_text("Local review evidence")
        self.assertEqual(self.run_manager("docs").returncode, 0)
        self.assertEqual(page.read_text(), "Local review evidence")
        self.assertEqual(release.read_text(), "owner release process\n")

    def test_usdp_works_with_one_optional_pin_offline(self):
        (self.project / "README.md").write_text("Established application\n")
        self.initial_commit()
        result = self.run_manager("attach", "--components", "bmforge-db-server")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.source.rename(self.source.with_name("offline"))
        pins = self.project / ".agents/skills"
        self.assertEqual([p.name for p in pins.iterdir()], ["bmforge-db-server"])
        self.assertFalse((self.project / "docs").exists())
        skill = pins / "bmforge-db-server"
        guide = skill / "references/usdp.md"
        self.assertIn("references/usdp/analysis.md#use-case-realization", (skill / "SKILL.md").read_text())
        self.assertIn("(usdp/analysis.md#use-case-realization)", guide.read_text())
        topic = guide.parent / "usdp/analysis.md"
        self.assertIn("## Use-case realization", topic.read_text())
        self.assertIn("(../usdp.md)", topic.read_text())
        for path in (guide, topic, guide.parent / "usdp/workflows.svg"):
            self.assertTrue(path.is_file())
            self.assertFalse(path.is_symlink())
        manager = self.project / module.MANAGER
        check = ("python3", "-B", manager, "verify", "--project", self.project)
        self.assertEqual(command(*check, cwd=self.project).returncode, 0)
        topic.write_text("Edited copy")
        changed = command(*check, cwd=self.project)
        self.assertEqual(changed.returncode, 1)
        self.assertIn("LOCALLY MODIFIED bmforge-db-server", changed.stdout)

    def test_model_browser_assets_in_standalone_up_pin(self):
        result = self.run_manager("attach", "--components", "bmforge-up-docs")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.source.rename(self.source.with_name("offline"))
        skill = self.project / ".agents/skills/bmforge-up-docs"
        self.assertEqual((skill / "assets/project-model.md").read_bytes(),
                         (ROOT / "pages/project-model.md").read_bytes())
        self.assertEqual((skill / "assets/requirements-model.txt").read_text().strip(),
                         "bmuml==1.6.0")
        self.assertFalse(list(skill.rglob("*.js")))
        for name in ("pages", ".github", "docs", "requirements.txt", "_config.yml"):
            self.assertFalse((self.project / name).exists(), name)
        self.assertEqual([skill], list(skill.parent.iterdir()))
        build = (skill / "references/specification.md").read_text()
        self.assertIn("bmuml==1.6.0", build)
        self.assertIn("python -m bmuml.pages --project", build)
        self.assertIn("python -m bmuml.pages --site", build)
        for entry in ("SKILL.md", "assets/up.md", "assets/README.md"):
            self.assertIn("specification.md#browse-the-project-model", (skill / entry).read_text())

    def test_iteration_links_in_standalone_up_pin(self):
        result = self.run_manager("attach", "--components", "bmforge-up-docs")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.source.rename(self.source.with_name("offline"))
        pins = self.project / ".agents/skills"
        self.assertEqual([p.name for p in pins.iterdir()], ["bmforge-up-docs"])
        self.assertFalse((self.project / "docs").exists())
        skill = pins / "bmforge-up-docs"

        def follow(source, link):
            self.assertIn(f"]({link})", source)
            path, anchor = link.split("#")
            page = (skill / (path or "references/example.md")).read_text()
            heading = r"^#{2,3} " + anchor.replace("-", " ") + "$"
            match = re.search(heading, page, re.M | re.I)
            self.assertIsNotNone(match, link)
            return re.split(r"^#{2,3} ", page[match.end():], maxsplit=1, flags=re.M)[0]

        entry = (skill / "SKILL.md").read_text()
        follow(entry, "references/specification.md#how-to-run-an-iteration")
        follow(entry, "references/specification.md#assess-the-iteration")
        follow(entry, "references/specification.md#release-review")
        follow(entry, "references/example.md#a-validation-fix")
        scenario = follow(entry, "references/example.md#a-notation-feature")
        evidence = follow(scenario, "#renderer-evidence")
        self.assertEqual(follow(evidence, "#a-notation-feature"), scenario)
        assessment = follow(evidence, "#iteration-assessment")
        self.assertEqual(follow(assessment, "#renderer-evidence"), evidence)

        handoff = follow(entry, "references/example.md#a-later-observation")
        acceptance = follow(handoff, "#acceptance-and-gap")
        update = follow(handoff, "#issue-update")
        observation = follow(acceptance, "#writer-check")
        self.assertEqual(follow(update, "#writer-check"), observation)
        # All four excerpts must be readable inside this one example offline.
        for excerpt in (handoff, acceptance, update, observation):
            for link in re.findall(r"\]\(([^)]+)\)", excerpt):
                self.assertTrue(link.startswith("#"), link)
                follow(excerpt, link)

    def test_testing_attaches_independently_and_runs_offline(self):
        for path in ("AGENTS.md", "scripts/new-release.sh", "scripts/test", "tests/test_existing.py"):
            file = self.project / path
            file.parent.mkdir(exist_ok=True)
            file.write_text("# Owner policy\n")
        self.initial_commit()
        before = git(self.project, "show-ref")
        result = self.run_manager("attach", "--components", "bmforge-testing")
        self.assertEqual(result.returncode, 0, result.stderr)
        pins = json.loads((self.project / module.LOCK).read_text())["skills"]
        self.assertEqual(set(pins), {"bmforge-testing"})
        self.assertEqual(git(self.project, "diff", "HEAD"), "")
        self.assertEqual(git(self.project, "show-ref"), before)
        self.assertFalse((self.project / "docs").exists())
        self.assertFalse((self.project / "tests/model.toml").exists())
        self.assertFalse((self.project / "tests/obligations.toml").exists())
        self.assertEqual(pins["bmforge-testing"]["spec_version"], "0.3.0")
        self.source.rename(self.source.with_name("offline"))
        assets = self.project / ".agents/skills/bmforge-testing/assets"
        runner = shutil.copyfile(assets / "test", self.project / "scripts/evaluate")
        model = shutil.copyfile(assets / "model.toml", self.project / "tests/model.toml")
        shutil.copyfile(assets / "obligations.toml", self.project / "tests/obligations.toml")
        preview = command("python3", "-B", runner, "--coverage", "--list", cwd=self.project)
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn("NO CASE  driver-view [real]", preview.stdout)
        review = command("python3", "-B", runner, "--coverage", "SCHEDULE-REFUSE", cwd=self.project)
        self.assertEqual(review.returncode, 2, review.stderr)
        self.assertIn("NO CASE  driver-view [real]", review.stdout)
        self.assertIn("BLOCKED  schedule [substitute]", review.stdout)
        result = command("python3", "-B", runner, "--list", cwd=self.project)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("TC-07-02", result.stdout)
        (self.project / "tests/test_schedule.py").write_text(
            "import unittest\nclass ScheduleTests(unittest.TestCase):\n"
            "    def test_departure_before_save(self): self.skipTest('No schedule')\n")
        result = command("python3", "-B", runner, "--regression", cwd=self.project)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("BLOCKED  TC-07-02", result.stdout)
        self.assertIn("No schedule", result.stdout)
        # Remove the last link in the owner's model while the source is offline.
        before_loss = command("python3", "-B", runner, "--coverage", "SCHEDULE-MOVE", cwd=self.project)
        self.assertEqual(before_loss.returncode, 2, before_loss.stderr)
        self.assertIn("NOT RUN  driver-view [real]", before_loss.stdout)
        model.write_text(model.read_text().replace(
            'target = "driver-view"\nobligations = ["SCHEDULE-MOVE"]', ''))
        after_loss = command("python3", "-B", runner, "--coverage", "SCHEDULE-MOVE", cwd=self.project)
        self.assertEqual(after_loss.returncode, 2, after_loss.stderr)
        self.assertIn("NO CASE  driver-view [real]", after_loss.stdout)
        self.assertIn("Required observations: 1, 1 without a case, 0 passed", after_loss.stdout)
        self.assertEqual(self.run_manager("verify").returncode, 0)
        (assets / "test").write_text("modified pin")
        self.assertEqual(self.run_manager("verify").returncode, 1)

    def test_changelog_policy_is_in_generated_guidance_and_pinned_reference(self):
        self.bootstrap("")
        agents = (self.project / "AGENTS.md").read_text()
        self.assertIn("For EVERY completed logical change", agents)
        self.assertIn("CHANGELOG.md", agents)
        self.assertIn("### Summary", agents)
        skill = (self.project / ".agents/skills/bmforge-project/SKILL.md").read_text()
        self.assertIn("references/changelog-maintenance.md", skill)
        reference = self.project / ".agents/skills/bmforge-project/references/changelog-maintenance.md"
        self.assertTrue(reference.is_file())
        self.assertEqual(reference.read_text(),
                         (self.source / "pages/changelog-maintenance.md").read_text())

    def test_changelog_guidance_update_is_reported_without_overwriting_pin(self):
        self.bootstrap("")
        reference = self.project / ".agents/skills/bmforge-project/references/changelog-maintenance.md"
        old_content = reference.read_bytes()
        upstream = self.source / "pages/changelog-maintenance.md"
        upstream.write_text(upstream.read_text() + "\nNew changelog guidance.\n")
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-project", result.stdout)
        self.assertIn("No updates were applied", result.stdout)
        self.assertEqual(reference.read_bytes(), old_content)

    def test_implementation_gate_contract_updates_only_notify(self):
        self.bootstrap("")
        installed = (self.project / ".agents/skills/bmforge-project/"
                     "references/engineering-contract.md")
        previous = installed.read_bytes()
        contract = self.source / "pages/engineering-contract.md"
        contract.write_text(contract.read_text() + "\nRevised authorization guidance.\n")
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-project", result.stdout)
        self.assertEqual([line for line in result.stdout.splitlines() if line.startswith("CHANGED INPUT")],
                         ["CHANGED INPUT pages/engineering-contract.md: " +
                          ", ".join(sorted(module.BASE_SKILLS))])
        self.assertIn("No updates were applied", result.stdout)
        self.assertEqual(installed.read_bytes(), previous)

    def test_check_explains_shared_inputs_without_attributing_local_edits_to_upstream(self):
        self.bootstrap("bmforge-http")
        scenario = self.project / "docs/up/UC-01.md"
        scenario.write_text("Approved application scope")
        local = self.project / ".agents/skills/bmforge-http/SKILL.md"
        local.write_text("Local edits")
        (self.source / "pages/component-blueprints.md").write_text("New catalogue")
        (self.source / "skills/bmforge-up-docs/assets/up.md").write_text("New starter")
        (self.source / "skills/bmforge/references/usdp.md").write_text("Updated process guide")
        self.commit_source()
        before = module.installed_bundle(self.project / ".agents")
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("LOCALLY MODIFIED bmforge-http", result.stdout)
        self.assertIn("UPDATE AVAILABLE bmforge-http", result.stdout)
        self.assertIn("File comparison unavailable for modified pin bmforge-http", result.stdout)
        self.assertEqual(scenario.read_text(), "Approved application scope")
        self.assertEqual([line for line in result.stdout.splitlines() if line.startswith("CHANGED INPUT")],
                         ["CHANGED INPUT pages/component-blueprints.md: " +
                          ", ".join(sorted(module.BASE_SKILLS)),
                          "CHANGED INPUT skills/bmforge-up-docs/assets/up.md: bmforge-up-docs",
                          "CHANGED INPUT skills/bmforge/references/usdp.md: " +
                          ", ".join(sorted(module.BASE_SKILLS))])
        self.assertEqual(module.installed_bundle(self.project / ".agents"), before)

    def test_http_design_references_are_pinned_with_selected_skill(self):
        self.bootstrap("bmforge-http")
        base = "bmdynip/bmdynip/server/static"
        installed_root = self.project / ".agents/skills/bmforge-http"
        for filename in ("index.html", "style.css"):
            installed = installed_root / "references/source" / base / filename
            upstream = self.source / "components/reference" / base / filename
            self.assertTrue(installed.is_file())
            self.assertEqual(installed.read_bytes(), upstream.read_bytes())
        self.assertFalse((self.project / ".agents/skills/bmforge-visualization").exists())
        self.assertIn("no pastels", (installed_root / "SKILL.md").read_text())

    def test_http_design_reference_updates_only_notify(self):
        self.bootstrap("bmforge-http")
        name = "bmdynip/bmdynip/server/static/style.css"
        installed = self.project / ".agents/skills/bmforge-http/references/source" / name
        old = installed.read_bytes()
        source = self.source / "components/reference" / name
        source.write_text(source.read_text() + "\nNew design snapshot.\n")
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-http", result.stdout)
        self.assertEqual(installed.read_bytes(), old)

    def test_verify_uses_no_git_upstream_or_network_and_checks_installed_pins(self):
        self.bootstrap("bmforge-security-events")
        shutil.rmtree(self.source)
        with mock.patch.object(module, "git", side_effect=AssertionError("Git forbidden")), \
             mock.patch.object(module, "source_checkout",
                               side_effect=AssertionError("Network/source forbidden")):
            self.assertEqual(module.start_verify(SimpleNamespace(project=self.project)), 0)
        output = self.run_manager("verify")
        self.assertEqual(output.returncode, 0, output.stderr)
        self.assertIn("Integrity only:", output.stdout)
        self.assertIn("no Git commands", output.stdout)

    def test_verify_reports_modified_pins_and_manager_without_git(self):
        self.bootstrap("bmforge-security-events")
        skill = self.project / ".agents/skills/bmforge-security-events/SKILL.md"
        skill.write_text(skill.read_text() + "\nchanged without approval\n")
        manager = self.project / module.MANAGER
        manager.write_text(manager.read_text() + "\n# tampered\n")
        with mock.patch.object(module, "git", side_effect=AssertionError("Git forbidden")):
            result = module.start_verify(SimpleNamespace(project=self.project))
            self.assertEqual(result, 1)
        output = self.run_manager("verify")
        self.assertEqual(output.returncode, 1, output.stderr)
        self.assertIn("LOCALLY MODIFIED bmforge-security-events", output.stdout)
        self.assertIn("LOCALLY MODIFIED manager", output.stdout)

    def test_empty_component_selection_installs_all_baseline_skills(self):
        self.bootstrap("")
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), set(module.BASE_SKILLS))

    def test_credential_baseline_scaffolds_no_secrets_and_tracks_drift(self):
        self.bootstrap("")
        root = self.project
        self.assertEqual(json.loads((root / "credentials.json").read_text()),
                         {"project": "acmeapp", "credentials": {}})
        wrapper = root / "scripts/credentials.sh"
        self.assertTrue(os.access(wrapper, os.X_OK))
        for action in ("provision", "status", "verify"):
            result = command(wrapper, action, "--check")
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("bmforge-credentials", (root / "AGENTS.md").read_text())
        self.assertFalse((root / "scripts/remove.sh").exists())
        skill = root / ".agents/skills/bmforge-credentials"
        for dest, original in module.CREDENTIAL_FILES.items():
            self.assertEqual((skill / dest).read_bytes(), (ROOT / original).read_bytes())
        (skill / "assets/scripts/credentials.py").write_text("changed")
        self.assertEqual(self.run_manager("verify").returncode, 1)

    def test_explicit_lifecycle_attachment_does_not_rewrite_existing_scripts(self):
        script = self.project / "scripts/uninstall.sh"
        script.parent.mkdir()
        script.write_text("operator-owned")
        result = self.run_manager("attach", "--components", "bmforge-installation,bmforge-credentials")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(script.read_text(), "operator-owned")
        self.assertFalse((self.project / "credentials.json").exists())
        self.assertEqual(set(json.loads((self.project / module.LOCK).read_text())["skills"]),
                         {"bmforge-installation", "bmforge-credentials"})

    def test_read_only_check_is_idempotent(self):
        self.bootstrap()
        paths = [self.project / module.LOCK,
                 self.project / module.MANAGER,
                 self.project / ".agents/skills/bmforge-http/SKILL.md"]
        before = [(p.read_bytes(), p.stat().st_mtime_ns) for p in paths]
        check = self.run_manager("check")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("All pinned BMForge skills are current", check.stdout)
        self.assertEqual(before, [(p.read_bytes(), p.stat().st_mtime_ns) for p in paths])

    def test_check_uses_shared_cache_without_remote_access(self):
        self.bootstrap("")
        lock_file = self.project / module.LOCK
        lock = json.loads(lock_file.read_text())
        lock["repository"] = module.SOURCE_URL
        lock_file.write_text(json.dumps(lock))
        cache_home = self.project.parent / "cache-home"
        cache = cache_home / ".cache/bmforge-upstream"
        cache.parent.mkdir(parents=True)
        shutil.copytree(self.source, cache)
        env = os.environ.copy()
        env["HOME"] = str(cache_home)
        env.pop("BMFORGE_SOURCE", None)
        result = command("python3", MANAGER, "check", "--project", self.project,
                         env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("LOCAL SOURCE", result.stdout)
        self.assertIn("against the local source snapshot", result.stdout)

    def test_check_with_remote_lock_and_no_cache_is_unavailable_offline(self):
        self.bootstrap("")
        lock_file = self.project / module.LOCK
        lock = json.loads(lock_file.read_text())
        lock["repository"] = module.SOURCE_URL
        lock_file.write_text(json.dumps(lock))
        env = os.environ.copy()
        env["HOME"] = str(self.project.parent / "missing-home")
        env.pop("BMFORGE_SOURCE", None)
        result = command("python3", MANAGER, "check", "--project", self.project,
                         env=env)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Local BMForge source unavailable", result.stderr)
        self.assertNotIn("Git clone", result.stderr)

    def test_check_can_use_explicit_local_source_environment(self):
        self.bootstrap("")
        lock_file = self.project / module.LOCK
        lock = json.loads(lock_file.read_text())
        lock["repository"] = module.SOURCE_URL
        lock_file.write_text(json.dumps(lock))
        env = os.environ.copy()
        env["HOME"] = str(self.project.parent / "missing-home")
        env["BMFORGE_SOURCE"] = str(self.source)
        result = command("python3", MANAGER, "check", "--project", self.project,
                         env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("LOCAL SOURCE", result.stdout)

    def test_unavailable_upstream_does_not_hide_local_modifications(self):
        self.bootstrap("")
        architecture = self.project / ".agents/skills/bmforge-project/SKILL.md"
        architecture.write_text(architecture.read_text() + "\nLocally edited architecture\n")
        lock_file = self.project / module.LOCK
        lock = json.loads(lock_file.read_text())
        lock["repository"] = module.SOURCE_URL
        lock_file.write_text(json.dumps(lock))
        env = os.environ.copy()
        env["HOME"] = str(self.project.parent / "missing-home")
        env.pop("BMFORGE_SOURCE", None)
        result = command("python3", MANAGER, "check", "--project", self.project,
                         env=env)
        self.assertEqual(result.returncode, 2)
        self.assertIn("LOCALLY MODIFIED bmforge-project", result.stdout)
        self.assertIn("UPDATE CHECK UNAVAILABLE", result.stderr)
        self.assertIn("Locally edited architecture", architecture.read_text())

    def test_check_continues_after_renamed_or_missing_input(self):
        # Pin a manager with a renamed publication path in a disposable project.
        script = self.entry / "scripts/manage.py"
        current = script.read_text()
        path = self.source / "components/templates/containerization/scripts/publish-container.sh"
        old = path.with_name("publish.sh")
        path.rename(old)
        script.write_text(current.replace("scripts/publish-container.sh", "scripts/publish.sh"))
        self.commit_source()
        result = command("python3", script, "attach", "--project", self.project,
                         "--source", self.source, "--components", "bmforge-containerization,bmforge-http")
        self.assertEqual(result.returncode, 0, result.stderr)
        old.rename(path)
        script.write_text(current)
        http = self.source / "skills/bmforge-http/SKILL.md"
        http.write_text(http.read_text() + "New guidance")
        self.commit_source()
        self.initial_commit()

        def check_incomplete(manager, missing):
            result = command("python3", manager, "check", "--project", self.project,
                             "--source", self.source)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn("UPDATE CHECK UNAVAILABLE bmforge-containerization", result.stderr)
            self.assertIn(str(missing.relative_to(self.source)), result.stderr)
            self.assertIn("UPDATE AVAILABLE bmforge-http", result.stdout)
            self.assertIn("UPDATE AVAILABLE manager", result.stdout)
            self.assertNotIn("CURRENT bmforge-containerization", result.stdout)
            self.assertNotIn("all pinned", result.stdout.lower())
            return result.stdout

        check_incomplete(self.project / module.MANAGER, old)
        recovery = self.run_manager("check")
        self.assertEqual(recovery.returncode, 0, recovery.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-containerization", recovery.stdout)
        self.assertIn("REMOVED FROM BUNDLE bmforge-containerization: assets/scripts/publish.sh",
                      recovery.stdout)
        self.assertEqual(self.run_manager("verify").returncode, 0)
        self.assertEqual(git(self.project, "status", "--porcelain"), "")

        path.unlink()
        self.commit_source()
        (self.project / module.MANAGER).write_text("local edit")
        report = check_incomplete(MANAGER, path)
        self.assertIn("LOCALLY MODIFIED manager", report)
        self.assertEqual((self.project / module.MANAGER).read_text(), "local edit")
        fresh = self.project.parent / "fresh"
        git(self.project, "init", "-q", str(fresh))
        refused = command("python3", MANAGER, "attach", "--project", fresh,
                          "--source", self.source, "--components", "bmforge-containerization")
        self.assertEqual(refused.returncode, 2)
        self.assertIn(path.name, refused.stderr)
        self.assertFalse((fresh / ".agents").exists())

    def test_check_rejects_dirty_or_non_main_source(self):
        self.bootstrap("")
        skill = self.source / "skills/bmforge-http/SKILL.md"
        skill.write_text(skill.read_text() + "\nUncommitted source edit\n")
        dirty = self.run_manager("check")
        self.assertEqual(dirty.returncode, 2)
        self.assertIn("source has local changes", dirty.stderr)
        self.assertNotIn("UPDATE AVAILABLE", dirty.stdout)
        git(self.source, "restore", "skills/bmforge-http/SKILL.md")
        git(self.source, "switch", "-q", "-c", "feature")
        branch = self.run_manager("check")
        self.assertEqual(branch.returncode, 2)
        self.assertIn("source must be on main", branch.stderr)

    def test_changed_upstream_is_reported_never_applied(self):
        self.bootstrap()
        local = self.project / ".agents/skills/bmforge-db-server/references/specification.md"
        first = local.read_bytes()
        (self.source / "pages/component-db-server.md").write_text('---\nspec_version: "0.8.0"\n---\nChanged!\n')
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-db-server: installed 0.7.0, available 0.8.0", result.stdout)
        self.assertIn("No updates were applied", result.stdout)
        self.assertEqual(local.read_bytes(), first)

    def test_changed_skill_without_spec_version_bump_is_reported(self):
        self.bootstrap()
        skill = self.source / "skills/bmforge-http/SKILL.md"
        skill.write_text(skill.read_text() + "\nNew instruction.\n")
        self.commit_source()
        output = self.run_manager("check")
        self.assertIn("UPDATE AVAILABLE bmforge-http", output.stdout)
        self.assertNotIn("UPDATE AVAILABLE bmforge-db-server", output.stdout)

    def test_unrelated_upstream_commit_does_not_issue_skill_update(self):
        self.bootstrap()
        (self.source / "UNRELATED.md").write_text("Changelog-only edit\n")
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("UPDATE AVAILABLE", result.stdout)
        self.assertIn("All pinned BMForge skills are current", result.stdout)

    def test_bootstrap_manager_update_is_reported_not_applied(self):
        self.bootstrap()
        local = self.project / module.MANAGER
        old = local.read_bytes()
        upstream = self.source / "skills/bmforge/scripts/manage.py"
        upstream.write_bytes(old + b"\n# Nonfunctional update\n")
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UPDATE AVAILABLE manager", result.stdout)
        self.assertEqual(local.read_bytes(), old)

    def test_dirty_installed_copy_reports_and_refuses_implicit_replacement(self):
        self.bootstrap()
        skill = self.project / ".agents/skills/bmforge-http/SKILL.md"
        skill.write_text(skill.read_text() + "\nLocal edit\n")
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("LOCALLY MODIFIED bmforge-http", result.stdout)
        self.assertIn("Local edit", skill.read_text())

    def test_init_refuses_existing_agent_instructions_without_changes(self):
        (self.project / "AGENTS.md").write_text("User authored\n")
        result = self.run_manager("init", "--components", "bmforge-http")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Refusing to overwrite", result.stderr)
        self.assertEqual((self.project / "AGENTS.md").read_text(), "User authored\n")
        self.assertFalse((self.project / ".agents").exists())

    def test_init_preserves_dangling_agent_instructions(self):
        target = self.project.parent / "unavailable-instructions"
        (self.project / "AGENTS.md").symlink_to(target)
        result = self.run_manager("init")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(target.exists())
        self.assertFalse((self.project / ".agents").exists())

    def test_changed_source_cannot_be_pinned_as_its_last_commit(self):
        source = self.source / "skills/bmforge-http/SKILL.md"
        original = source.read_bytes()
        source.write_bytes(original + b"Uncommitted change\n")
        for action in ("init", "attach"):
            with self.subTest(action=action):
                result = self.run_manager(action, "--components", "bmforge-http")
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn("uncommitted", result.stderr)
                self.assertFalse((self.project / ".agents").exists())
        self.bootstrap("")  # The unrelated HTTP edit does not affect the baseline.
        before = (self.project / module.LOCK).read_bytes()
        result = self.run_manager("add", "--components", "bmforge-http")
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("uncommitted", result.stderr)
        self.assertEqual((self.project / module.LOCK).read_bytes(), before)

    def test_add_refuses_redirected_skills_directory_before_writing(self):
        self.bootstrap("")
        skills = self.project / ".agents/skills"
        moved = self.project.parent / "moved"
        skills.rename(moved)
        skills.symlink_to(moved, target_is_directory=True)
        before = (self.project / module.LOCK).read_bytes()
        result = self.run_manager("add", "--components", "bmforge-http")
        self.assertEqual(result.returncode, 2)
        self.assertFalse((moved / "bmforge-http").exists())
        self.assertEqual((self.project / module.LOCK).read_bytes(), before)

    def test_add_selective_skill_does_not_replace_older_skill(self):
        self.bootstrap("bmforge-db-server")
        existing = self.project / ".agents/skills/bmforge-db-server/SKILL.md"
        content = existing.read_bytes()
        result = self.run_manager("add", "--components", "bmforge-zmq")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.project / ".agents/skills/bmforge-zmq/SKILL.md").is_file())
        self.assertEqual(existing.read_bytes(), content)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertIn("bmforge-zmq", lock["skills"])
        self.assertEqual(len(lock["skills"]["bmforge-zmq"]["source_commit"]), 40)
        repeat = self.run_manager("add", "--components", "bmforge-zmq")
        self.assertEqual(repeat.returncode, 2)
        self.assertEqual(existing.read_bytes(), content)

    def test_required_components_are_checked_before_init_or_attach_writes(self):
        for name, dependency in (("bmforge-timeline", "bmforge-http"),
                                 ("bmforge-fail2ban", "bmforge-zmq")):
            for action in ("init", "attach"):
                with self.subTest(component=name, action=action):
                    result = self.run_manager(action, "--components", name)
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertIn(f"{name} requires {dependency}", result.stderr)
                    self.assertEqual(list(self.project.iterdir()), [self.project / ".git"])

    def test_gateway_components_attach_independently(self):
        for slug in ("haproxy", "keepalived", "bmcyber"):
            with self.subTest(component=slug):
                name = "bmforge-" + slug
                project = self.project.parent / slug
                project.mkdir()
                git(project, "init", "-q")
                result = command("python3", MANAGER, "attach", "--project", project,
                                 "--source", self.source, "--components", name)
                self.assertEqual(result.returncode, 0, result.stderr)
                lock = json.loads((project / module.LOCK).read_text())
                self.assertEqual(set(lock["skills"]), {name})
                self.assertEqual(set(project.iterdir()), {project / ".git", project / ".agents"})
                verified = command("python3", project / module.MANAGER, "verify", "--project", project)
                self.assertEqual(verified.returncode, 0, verified.stderr)

    def test_bmcyber_add_pins_example_without_registering_or_installing_infrastructure(self):
        self.bootstrap("")
        result = self.run_manager("add", "--components", "bmforge-bmcyber")
        self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {*module.BASE_SKILLS, "bmforge-bmcyber"})
        self.assertFalse((self.project / "applications").exists())
        scenario = self.project / "docs/up/components/bmcyber.md"
        self.assertIn("UC-BMCYBER", scenario.read_text())
        self.assertNotIn("__SPEC_VERSION__", scenario.read_text())
        asset = self.project / ".agents/skills/bmforge-bmcyber/assets/orders.json"
        self.assertEqual(asset.read_bytes(), (ROOT / "skills/bmforge-bmcyber/assets/orders.json").read_bytes())
        scenario.write_text("Application review in progress\n")
        self.assertEqual(self.run_manager("verify").returncode, 0)
        self.assertEqual(self.run_manager("check").returncode, 0)
        asset.write_text("{}\n")
        self.assertNotEqual(self.run_manager("verify").returncode, 0)
        self.assertEqual(scenario.read_text(), "Application review in progress\n")

    def test_gateway_add_preserves_first_pin_and_project_scenario(self):
        self.bootstrap("bmforge-haproxy")
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {*module.BASE_SKILLS, "bmforge-haproxy"})
        docs = self.project / "docs/up/components"
        first = docs / "haproxy.md"
        first.write_text("Reviewed gateway policy\n")
        result = self.run_manager("add", "--components", "bmforge-keepalived")
        self.assertEqual(result.returncode, 0, result.stderr)
        updated = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(updated["skills"]), {*lock["skills"], "bmforge-keepalived"})
        for name, pin in lock["skills"].items():
            self.assertEqual(updated["skills"][name], pin)
        self.assertEqual(first.read_text(), "Reviewed gateway policy\n")
        self.assertIn("UC-KEEPALIVED", (docs / "keepalived.md").read_text())
        self.assertEqual(self.run_manager("verify").returncode, 0)
        self.assertEqual(self.run_manager("check").returncode, 0)

    def test_nftables_can_attach_independently_with_an_offline_contract(self):
        (self.project / "AGENTS.md").write_text("Existing host project\n")
        result = self.run_manager("attach", "--components", "bmforge-nftables")
        self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {"bmforge-nftables"})
        self.assertEqual((self.project / "AGENTS.md").read_text(), "Existing host project\n")
        installed = self.project / ".agents/skills/bmforge-nftables"
        self.assertEqual((installed / "references/specification.md").read_bytes(),
                         (self.source / "pages/component-nftables.md").read_bytes())
        self.assertEqual(lock["skills"]["bmforge-nftables"]["spec_version"], "0.2.0")
        self.assertEqual(self.run_manager("check").returncode, 0)

    def test_security_event_producer_bootstraps_without_enforcement_skills(self):
        self.bootstrap("bmforge-security-events")
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {*module.BASE_SKILLS, "bmforge-security-events"})
        self.assertEqual(lock["skills"]["bmforge-security-events"]["spec_version"], "0.1.1")
        installed = self.project / ".agents/skills/bmforge-security-events"
        self.assertEqual((installed / "assets/SecurityEvents.py").read_bytes(),
                         (self.source / module.SECURITY_EVENTS_TEMPLATE).read_bytes())
        self.assertEqual((installed / "references/specification.md").read_bytes(),
                         (self.source / "pages/component-security-events.md").read_bytes())
        for component in ("bmforge-zmq", "bmforge-fail2ban", "bmforge-nftables"):
            self.assertFalse((self.project / ".agents/skills" / component).exists())
        self.assertEqual(self.run_manager("check").returncode, 0)

    def test_security_event_producer_attaches_alone_and_preserves_existing_project(self):
        (self.project / "AGENTS.md").write_text("Consumer-owned instructions\n")
        (self.project / "source.py").write_text("original app code\n")
        result = self.run_manager("attach", "--components", "bmforge-security-events")
        self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {"bmforge-security-events"})
        self.assertEqual((self.project / "AGENTS.md").read_text(), "Consumer-owned instructions\n")
        self.assertEqual((self.project / "source.py").read_text(), "original app code\n")
        self.assertFalse((self.project / ".agents/skills/bmforge-zmq").exists())
        self.assertEqual(self.run_manager("check").returncode, 0)

    def test_security_event_template_changes_only_notify_existing_pins(self):
        self.bootstrap("")
        result = self.run_manager("add", "--components", "bmforge-security-events")
        self.assertEqual(result.returncode, 0, result.stderr)
        asset = self.project / ".agents/skills/bmforge-security-events/assets/SecurityEvents.py"
        pinned = asset.read_bytes()
        source = self.source / module.SECURITY_EVENTS_TEMPLATE
        source.write_bytes(source.read_bytes() + b"\n# newer upstream template\n")
        self.commit_source()
        check = self.run_manager("check")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-security-events", check.stdout)
        self.assertEqual(asset.read_bytes(), pinned)

    def test_host_ban_skills_attach_only_explicit_components(self):
        selected = {"bmforge-fail2ban", "bmforge-nftables", "bmforge-zmq"}
        result = self.run_manager("attach", "--components", ",".join(sorted(selected)))
        self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), selected)
        self.assertFalse((self.project / "AGENTS.md").exists())
        for name in selected:
            self.assertEqual((self.project / ".agents/skills" / name / "references/specification.md").read_bytes(),
                             (self.source / module.SKILLS[name][0]).read_bytes())
        self.assertEqual(self.run_manager("check").returncode, 0)

    def test_fail2ban_bootstrap_does_not_implicitly_select_enforcement(self):
        self.bootstrap("bmforge-fail2ban,bmforge-zmq")
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {*module.BASE_SKILLS, "bmforge-fail2ban", "bmforge-zmq"})
        self.assertFalse((self.project / ".agents/skills/bmforge-nftables").exists())

    def test_add_fail2ban_preserves_the_pinned_zmq_dependency(self):
        self.bootstrap("bmforge-zmq")
        directory = self.project / ".agents/skills/bmforge-zmq"
        before = {p.relative_to(directory): p.read_bytes() for p in directory.rglob("*") if p.is_file()}
        zmq_lock = json.loads((self.project / module.LOCK).read_text())["skills"]["bmforge-zmq"]
        (self.source / "skills/bmforge-zmq/SKILL.md").write_text("New upstream ZMQ instructions\n")
        self.commit_source()
        result = self.run_manager("add", "--components", "bmforge-fail2ban")
        self.assertEqual(result.returncode, 0, result.stderr)
        after = {p.relative_to(directory): p.read_bytes() for p in directory.rglob("*") if p.is_file()}
        self.assertEqual(after, before)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(lock["skills"]["bmforge-zmq"], zmq_lock)
        self.assertNotEqual(lock["skills"]["bmforge-fail2ban"]["source_commit"], zmq_lock["source_commit"])

    def test_timeline_pair_can_bootstrap_or_attach_without_implicit_skills(self):
        self.bootstrap("bmforge-timeline,bmforge-http")
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {*module.BASE_SKILLS, "bmforge-http", "bmforge-timeline"})
        # The installed manager carries the same dependency contract.
        installed = self.project / module.MANAGER
        self.assertEqual(installed.read_bytes(), MANAGER.read_bytes())
        shutil.rmtree(self.project / ".agents")
        (self.project / "AGENTS.md").write_text("Existing project instructions\n")
        result = self.run_manager("attach", "--components", "bmforge-http,bmforge-timeline")
        self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {"bmforge-http", "bmforge-timeline"})
        self.assertEqual((self.project / "AGENTS.md").read_text(), "Existing project instructions\n")
        for name in lock["skills"]:
            self.assertEqual((self.project / ".agents/skills" / name / "references/specification.md").read_bytes(),
                             (self.source / module.SKILLS[name][0]).read_bytes())
        self.assertEqual(self.run_manager("check").returncode, 0)

    def test_add_missing_prerequisite_preserves_existing_project(self):
        self.bootstrap("")
        before = {p.relative_to(self.project): p.read_bytes()
                  for p in self.project.rglob("*") if p.is_file() and ".git" not in p.parts}
        for name, dependency in (("bmforge-timeline", "bmforge-http"),
                                 ("bmforge-fail2ban", "bmforge-zmq")):
            with self.subTest(component=name):
                result = self.run_manager("add", "--components", name)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(f"requires {dependency}", result.stderr)
                after = {p.relative_to(self.project): p.read_bytes()
                         for p in self.project.rglob("*") if p.is_file() and ".git" not in p.parts}
                self.assertEqual(after, before)

    def test_add_timeline_preserves_pinned_http_when_upstream_changes(self):
        self.bootstrap("bmforge-http")
        directory = self.project / ".agents/skills/bmforge-http"
        before = {p.relative_to(directory): p.read_bytes() for p in directory.rglob("*") if p.is_file()}
        http_lock = json.loads((self.project / module.LOCK).read_text())["skills"]["bmforge-http"]
        (self.source / "skills/bmforge-http/SKILL.md").write_text("New upstream HTTP instructions\n")
        self.commit_source()
        result = self.run_manager("add", "--components", "bmforge-timeline")
        self.assertEqual(result.returncode, 0, result.stderr)
        after = {p.relative_to(directory): p.read_bytes() for p in directory.rglob("*") if p.is_file()}
        self.assertEqual(after, before)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(lock["skills"]["bmforge-http"], http_lock)
        self.assertNotEqual(lock["skills"]["bmforge-timeline"]["source_commit"], http_lock["source_commit"])

    def test_add_timeline_and_http_together(self):
        self.bootstrap("")
        result = self.run_manager("add", "--components", "bmforge-timeline,bmforge-http")
        self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {*module.BASE_SKILLS, "bmforge-http", "bmforge-timeline"})
        self.assertEqual(self.run_manager("check").returncode, 0)

    def test_attach_preserves_established_project_and_supports_add_check(self):
        owner_files = {
            "app.py": "print('existing application')\n",
            "AGENTS.md": "Owner instructions\n",
            "requirements.txt": "original==2.0\n",
            "CHANGELOG.md": "Established history\n",
            "scripts/release.sh": "original release\n",
            ".agents/skills/other-agent/SKILL.md": "Third-party skill\n",
        }
        for path, content in owner_files.items():
            target = self.project / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)
        self.initial_commit()
        refs = git(self.project, "show-ref")
        draft = self.project / "app.py"
        draft.write_text("print('work in progress')\n")
        edits = git(self.project, "diff", "HEAD")

        def assert_owner_work_intact():
            self.assertEqual(git(self.project, "diff", "HEAD"), edits)
            self.assertEqual(git(self.project, "show-ref"), refs)
            self.assertFalse((self.project / "scripts/new-release.sh").exists())
            self.assertFalse((self.project / ".agents/skills/bmforge-project").exists())

        result = self.run_manager("attach", "--components", "bmforge-rca")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Attached 1 pinned", result.stdout)
        self.assertIn("bmuml==1.2.0", result.stdout)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(lock["mode"], "attached")
        self.assertEqual(set(lock["skills"]), {"bmforge-rca"})
        self.assertEqual(len(lock["source_commit"]), 40)
        self.assertTrue((self.project / module.MANAGER).is_file())
        self.assertTrue((self.project / ".agents/skills/bmforge-rca/SKILL.md").is_file())
        assert_owner_work_intact()
        self.assertEqual(self.run_manager("check").returncode, 0)

        added = self.run_manager("add", "--components", "bmforge-zmq")
        self.assertEqual(added.returncode, 0, added.stderr)
        self.assertEqual(set(json.loads((self.project / module.LOCK).read_text())["skills"]),
                         {"bmforge-rca", "bmforge-zmq"})
        self.assertEqual(self.run_manager("check").returncode, 0)
        assert_owner_work_intact()
        branches = self.run_manager("setup-branches", "--dry-run")
        self.assertEqual(branches.returncode, 2)
        self.assertIn("not attached repositories", branches.stderr)
        self.assertEqual(git(self.project, "branch", "--list", "dev"), "")

    def test_explicit_core_skills_on_attach_and_add(self):
        core = ("bmforge-project,bmforge-constants,bmforge-localization,"
                "bmforge-installation,bmforge-credentials,bmforge-up-docs,bmforge-checkpoint")
        extras = "bmforge-graphics,bmforge-dl,bmforge-http"
        selection = f"{core},{extras}"
        for action in ("attach", "add"):
            with self.subTest(action=action):
                project = self.project / action
                git(self.project, "init", "-q", action)
                owner = project / "AGENTS.md"
                owner.write_text("Owner instructions")
                manager = MANAGER
                if action == "add":
                    result = command("python3", MANAGER, "attach", "--project", project,
                                     "--source", self.source, "--components", extras)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    manager = project / module.MANAGER
                result = command("python3", manager, action, "--project", project,
                                 "--source", self.source, "--components",
                                 core if action == "add" else selection)
                self.assertEqual(result.returncode, 0, result.stderr)
                lock = json.loads((project / module.LOCK).read_text())
                self.assertEqual(lock["mode"], "attached")
                self.assertEqual(set(lock["skills"]), set(selection.split(",")))
                self.assertEqual(owner.read_text(), "Owner instructions")
                self.assertEqual(set(project.iterdir()), {owner, project / ".git", project / ".agents"})
                self.assertEqual({p.name for p in (project / ".agents/skills").iterdir()},
                                 set(lock["skills"]))
                for check in (("verify",), ("check", "--source", self.source)):
                    result = command("python3", project / module.MANAGER, *check, "--project", project)
                    self.assertEqual(result.returncode, 0, result.stderr)

    def test_attach_requires_explicit_skills(self):
        (self.project / "AGENTS.md").write_text("Leave this intact\n")
        for selection in ("", "bmforge-rca,bmforge-rca", "django"):
            result = self.run_manager("attach", "--components", selection)
            self.assertEqual(result.returncode, 2)
            self.assertFalse((self.project / ".agents").exists())
        self.assertEqual((self.project / "AGENTS.md").read_text(), "Leave this intact\n")

    def test_attach_refuses_existing_managed_or_colliding_paths(self):
        other_skill = self.project / ".agents/skills/bmforge-rca"
        other_skill.mkdir(parents=True)
        (other_skill / "SKILL.md").write_text("User-owned RCA\n")
        conflict = self.run_manager("attach", "--components", "bmforge-rca")
        self.assertEqual(conflict.returncode, 2)
        self.assertIn("refusing overwrite", conflict.stderr)
        self.assertEqual((other_skill / "SKILL.md").read_text(), "User-owned RCA\n")
        self.assertFalse((self.project / module.LOCK).exists())
        self.assertFalse((self.project / module.MANAGER).exists())

        other_skill.rename(self.project / ".agents/skills/renamed-skill")
        (self.project / ".agents/bmforge").mkdir()
        managed = self.run_manager("attach", "--components", "bmforge-rca")
        self.assertEqual(managed.returncode, 2)
        self.assertIn("management directory already exists", managed.stderr)
        self.assertFalse((self.project / module.LOCK).exists())

    def test_attach_refuses_symlinked_skill_directory(self):
        destination = self.project.parent / "outside-skills"
        destination.mkdir()
        (self.project / ".agents").mkdir()
        (self.project / ".agents/skills").symlink_to(destination, target_is_directory=True)
        result = self.run_manager("attach", "--components", "bmforge-rca")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unsafe existing agent directory", result.stderr)
        self.assertEqual(list(destination.iterdir()), [])
        self.assertFalse((self.project / module.LOCK).exists())

    def test_attach_rolls_back_partial_copy_without_touching_existing_files(self):
        agents = self.project / ".agents"
        agents.mkdir()
        (agents / "other-file.txt").write_text("owned by project\n")
        def interrupted_copy(path, files):
            path.mkdir()
            (path / "partial.txt").write_text("incomplete")
            raise OSError("simulated copy failure")
        args = SimpleNamespace(project=self.project, source=self.source, components="bmforge-rca")
        with mock.patch.object(module, "copy_bundle", side_effect=interrupted_copy):
            with self.assertRaisesRegex(OSError, "simulated copy failure"):
                module.start_attach(args)
        self.assertEqual((agents / "other-file.txt").read_text(), "owned by project\n")
        self.assertFalse((agents / "skills").exists())
        self.assertFalse((agents / "bmforge").exists())


    def test_invalid_component_and_missing_remote_fail_without_mutation(self):
        fail = self.run_manager("init", "--components", "bmforge-http,django")
        self.assertEqual(fail.returncode, 2)
        self.assertIn("Unknown component", fail.stderr)
        self.assertFalse((self.project / ".agents").exists())
        self.bootstrap()
        unavailable = command("python3", MANAGER, "check", "--project", self.project,
                              "--source", str(self.project.parent / "nonexistent"))
        self.assertEqual(unavailable.returncode, 2)
        self.assertIn("UPDATE CHECK UNAVAILABLE", unavailable.stderr)
        self.assertTrue((self.project / module.LOCK).is_file())

    def test_baseline_constants_and_localization_are_pinned(self):
        self.bootstrap("")
        root = self.project / ".agents/skills"
        self.assertTrue((root / "bmforge-installation/SKILL.md").is_file())
        self.assertTrue((root / "bmforge-installation/references/specification.md").is_file())
        self.assertTrue((root / "bmforge-installation/references/installation-scripts.md").is_file())
        self.assertTrue((root / "bmforge-installation/references/source/devlog/scripts/install-server.sh").is_file())
        self.assertTrue((root / "bmforge-constants/assets/DProject.py").is_file())
        self.assertTrue((root / "bmforge-localization/assets/Localizer.py").is_file())
        self.assertTrue((root / "bmforge-localization/assets/DText.py").is_file())
        self.assertTrue((root / "bmforge-localization/assets/en.json").is_file())
        self.assertEqual(self.run_manager("check").returncode, 0)

    def test_new_baseline_skill_changes_only_notify(self):
        self.bootstrap("")
        local = self.project / ".agents/skills/bmforge-localization/assets/en.json"
        frozen = local.read_bytes()
        source = self.source / module.EN_CATALOG
        source.write_text(source.read_text() + "New string")
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-localization", result.stdout)
        self.assertNotIn("UPDATE AVAILABLE bmforge-constants", result.stdout)
        self.assertEqual(local.read_bytes(), frozen)

    def test_default_skills_are_not_selectable_twice(self):
        for name in set(module.BASE_SKILLS) - {"bmforge-installation"}:
            result = self.run_manager("init", "--components", name)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Unknown component", result.stderr)
            self.assertFalse((self.project / ".agents").exists())

    def test_bootstrap_installs_configured_release_tooling(self):
        result = self.bootstrap("bmforge-installation")
        self.assertIn("scripts/new-release.sh", result.stdout)
        self.assertIn("python -m pip install -r requirements.txt", result.stdout)
        self.assertEqual((self.project / "requirements.txt").read_text(), "bmuml==1.2.0\n")
        self.assertFalse((self.project / ".venv").exists())
        installer = (self.project / "scripts/install.py").read_text()
        self.assertIn('REQUIREMENTS_FILE = "requirements.txt"', installer)
        self.assertIn('RUNTIME_IMPORTS = ("acmeapp", "bmuml")', installer)
        self.assertIn("DEPLOYMENT_READY = False", installer)
        self.assertIn("../../../requirements.txt", (self.project / "docs/up/components/installation.md").read_text())
        release = self.project / "scripts/new-release.sh"
        script = release.read_text()
        self.assertTrue(release.stat().st_mode & 0o111)
        self.assertIn('readonly distribution="native"', script)
        self.assertFalse((self.project / 'scripts/provision-container.sh').exists())
        self.assertIn('readonly project_name="AcmeApp"', script)
        self.assertIn('readonly version_file="acmeapp/constants/DAcmeApp.py"', script)
        self.assertNotIn("__PROJECT_", script)
        for name in ("install.sh", "upgrade.sh", "uninstall.sh"):
            file = self.project / "scripts" / name
            self.assertTrue(file.stat().st_mode & 0o111, name)
            self.assertEqual(command("bash", "-n", file).returncode, 0, name)
        for name in ("install.py", "check-cmdb.py"):
            self.assertTrue((self.project / "scripts" / name).is_file())
        changelog = self.project / "CHANGELOG.md"
        self.assertEqual(changelog.read_text(), (ROOT / "templates/project/CHANGELOG.md").read_text())
        constants = self.project / "acmeapp/constants/DAcmeApp.py"
        self.assertTrue(constants.is_file())
        self.assertIn("class DAcmeApp:", constants.read_text())
        self.assertIn('CMDB_SUBTYPE: Final[str] = "Inventory"', constants.read_text())
        self.assertNotIn("__PROJECT_", constants.read_text())
        self.assertEqual(command("bash", "-n", release).returncode, 0)
        help_result = command("bash", release, "--help")
        self.assertEqual(help_result.returncode, 0, help_result.stderr)
        self.assertIn("Likely next version: 0.0.1", help_result.stdout)
        validate = command("python3", "-B", self.project / "scripts/check-cmdb.py",
                           "--name", "AcmeApp", "acmeapp/constants/DAcmeApp.py",
                           cwd=self.project)
        self.assertEqual(validate.returncode, 0, validate.stderr)
        self.assertTrue(git(self.project, "status", "--porcelain").startswith("??"))

    def test_release_scripts_preserve_upstream_logic(self):
        self.bootstrap("")
        expected = (ROOT / "templates/project/scripts/new-release.sh").read_text()
        actual = (self.project / "scripts/new-release.sh").read_text()
        self.assertEqual(actual, expected.replace("__PROJECT_NAME__", "AcmeApp")
                         .replace("__PROJECT_SLUG__", "acmeapp"))
        self.assertIn("git push --atomic", actual)
        self.assertIn("Create annotated tag", actual)

    def test_refuses_existing_release_file_without_writing_skills(self):
        for filename in ("requirements.txt", "CHANGELOG.md"):
            with self.subTest(filename=filename):
                existing = self.project / filename
                existing.write_text("Owner's work\n")
                result = self.run_manager("init")
                self.assertEqual(result.returncode, 2)
                self.assertIn(f"refusing overwrite: {filename}", result.stderr)
                self.assertEqual(existing.read_text(), "Owner's work\n")
                self.assertFalse((self.project / ".agents").exists())
                self.assertFalse((self.project / "scripts").exists())
                existing.unlink()

    def test_refuses_symlinked_release_script_parent(self):
        sibling = self.project.parent / "foreign-scripts"
        sibling.mkdir()
        (self.project / "scripts").symlink_to(sibling, target_is_directory=True)
        result = self.run_manager("init")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unsafe existing parent", result.stderr)
        self.assertFalse((self.project / ".agents").exists())
        self.assertEqual(list(sibling.iterdir()), [])

    def test_invalid_project_name_and_placeholder_subtype(self):
        for options, message in (
            (("--name", "Bad-Name"), "canonical Python class name"),
            (("--subtype", "__PROJECT_SUBTYPE__"), "--subtype"),
        ):
            result = self.run_manager("init", *options)
            self.assertEqual(result.returncode, 2)
            self.assertIn(message, result.stderr)
            self.assertFalse((self.project / ".agents").exists())

    def test_new_release_template_update_is_notice_only(self):
        self.bootstrap("")
        release = self.project / "scripts/new-release.sh"
        before = release.read_bytes()
        new = self.source / "templates/project/scripts/new-release.sh"
        new.write_bytes(new.read_bytes() + b"\n# Updated upstream release template\n")
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-project", result.stdout)
        self.assertIn("No updates were applied", result.stdout)
        self.assertEqual(before, release.read_bytes())

    def test_installation_policy_updates_are_notice_only(self):
        self.bootstrap("")
        spec = self.project / ".agents/skills/bmforge-installation/references/specification.md"
        original = spec.read_bytes()
        change = self.source / "pages/component-installation.md"
        change.write_text(change.read_text() + "\nNew version of installation guidance\n")
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-installation", result.stdout)
        self.assertIn("No updates were applied", result.stdout)
        self.assertEqual(spec.read_bytes(), original)

    def test_branch_setup_requires_a_committed_scaffold(self):
        self.bootstrap("")
        result = self.run_manager("setup-branches")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Commit the bootstrap scaffold", result.stderr)
        self.assertEqual(git(self.project, "branch", "--list", "dev"), "")

    def test_branch_setup_dry_run_and_creation_do_not_commit_or_push(self):
        self.bootstrap("")
        self.initial_commit()
        initial_sha = git(self.project, "rev-parse", "main")
        check = self.run_manager("setup-branches", "--dry-run")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("READY to create local dev", check.stdout)
        self.assertEqual(git(self.project, "branch", "--list", "dev"), "")
        result = self.run_manager("setup-branches")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No commit, remote branch, tag or push", result.stdout)
        self.assertEqual(git(self.project, "rev-parse", "main"), initial_sha)
        self.assertEqual(git(self.project, "rev-parse", "dev"), initial_sha)
        self.assertEqual(git(self.project, "rev-parse", "feat/maint-0.1.0"), initial_sha)
        self.assertEqual(git(self.project, "branch", "--show-current"), "feat/maint-0.1.0")
        self.assertEqual(git(self.project, "status", "--porcelain"), "")
        self.assertEqual(git(self.project, "remote"), "")

    def test_branch_setup_refuses_dirty_tree_and_existing_branches(self):
        self.bootstrap("")
        self.initial_commit()
        (self.project / "pending.txt").write_text("unfinished")
        dirty = self.run_manager("setup-branches")
        self.assertEqual(dirty.returncode, 2)
        self.assertIn("Commit or stash", dirty.stderr)
        self.assertEqual(git(self.project, "branch", "--list", "dev"), "")
        (self.project / "pending.txt").unlink()
        git(self.project, "branch", "dev", "main")
        existing = self.run_manager("setup-branches")
        self.assertEqual(existing.returncode, 2)
        self.assertIn("already exists", existing.stderr)
        self.assertEqual(git(self.project, "branch", "--show-current"), "main")

    def test_branch_setup_refuses_existing_remote_refs_and_wrong_branch(self):
        self.bootstrap("")
        self.initial_commit()
        git(self.project, "update-ref", "refs/remotes/origin/dev", "HEAD")
        remote = self.run_manager("setup-branches")
        self.assertEqual(remote.returncode, 2)
        self.assertIn("origin/dev already exists", remote.stderr)
        git(self.project, "update-ref", "-d", "refs/remotes/origin/dev")
        git(self.project, "switch", "-c", "other")
        wrong = self.run_manager("setup-branches")
        self.assertEqual(wrong.returncode, 2)
        self.assertIn("Switch to local main", wrong.stderr)

    def test_branch_setup_validates_feature_name_before_creating_refs(self):
        self.bootstrap("")
        self.initial_commit()
        for name in ("dev", "topic", "feat/../bad", "feat/invalid..name"):
            result = self.run_manager("setup-branches", "--feature", name)
            self.assertEqual(result.returncode, 2)
        self.assertEqual(git(self.project, "branch", "--list", "dev"), "")
        self.assertEqual(git(self.project, "branch", "--show-current"), "main")

    def test_optional_gif_skill_is_pinned_and_template_updates_only_notify(self):
        self.bootstrap("bmforge-gif-animation")
        skill = self.project / ".agents/skills/bmforge-gif-animation"
        self.assertTrue((skill / "references/specification.md").is_file())
        self.assertTrue((skill / "assets/GIFAnimation.py").is_file())
        self.assertTrue((skill / "references/source/snake-web-code/snakewebcode/activity/SimulationAnimation.py").is_file())
        self.assertEqual(self.run_manager("check").returncode, 0)
        original = (skill / "assets/GIFAnimation.py").read_bytes()
        path = self.source / module.GIF_TEMPLATE
        path.write_text(path.read_text() + "\nUpdated GIF template.\n")
        self.commit_source()
        check = self.run_manager("check")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-gif-animation", check.stdout)
        self.assertEqual((skill / "assets/GIFAnimation.py").read_bytes(), original)


    def test_optional_rca_skill_is_pinned_and_update_is_notification_only(self):
        self.bootstrap("bmforge-rca")
        directory = self.project / ".agents/skills/bmforge-rca"
        skill = directory / "SKILL.md"
        original = skill.read_bytes()
        self.assertIn(b"Never modify a remote host", original)
        self.assertIn(b"references/engineering-contract.md#check-upstream-ownership", original)
        self.assertIn(b"stop before a local workaround", original)
        self.assertIn("without patching the consumer", (directory / "assets/up.md").read_text())
        self.assertFalse((directory / "references/specification.md").exists())
        self.assertEqual(self.run_manager("check").returncode, 0)
        upstream = self.source / "skills/bmforge-rca/SKILL.md"
        upstream.write_text(upstream.read_text() + "\nUpdated RCA guidance.\n")
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-rca", result.stdout)
        self.assertEqual(skill.read_bytes(), original)

    def test_github_pages_attaches_independently_without_replacing_the_site(self):
        existing = {
            "AGENTS.md": b"Keep the application's own instructions.\n",
            "_config.yml": b'title: Existing site\n',
            "index.md": b"Existing documentation.\n",
            "uk/index.md": "Українська документація.\n".encode(),
        }
        for relative, data in existing.items():
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        result = self.run_manager("attach", "--components", "bmforge-github-pages")
        self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {"bmforge-github-pages"})
        self.assertEqual(lock["skills"]["bmforge-github-pages"]["spec_version"], "0.3.0")
        installed = self.project / ".agents/skills/bmforge-github-pages"
        for asset, original in module.GITHUB_PAGES_ASSETS.items():
            self.assertEqual((installed / "assets" / asset).read_bytes(),
                             (self.source / original).read_bytes())
        for guide in module.GITHUB_PAGES_GUIDES:
            self.assertEqual((installed / "references" / Path(guide).name).read_bytes(),
                             (self.source / guide).read_bytes())
        self.assertEqual((installed / "references/specification.md").read_bytes(),
                         (self.source / "pages/jekyll-setup.md").read_bytes())
        self.assertTrue((installed / "agents/openai.yaml").is_file())
        for relative, data in existing.items():
            self.assertEqual((self.project / relative).read_bytes(), data)
        self.assertFalse((self.project / ".github").exists())
        self.assertFalse((self.project / "scripts").exists())
        self.assertEqual(self.run_manager("check").returncode, 0)

    def test_github_pages_pin_supplies_bmtheme_and_project_identity(self):
        self.bootstrap("bmforge-github-pages")
        pin = self.project / ".agents/skills/bmforge-github-pages"
        config = (pin / "assets/_config.yml").read_text()
        home = (pin / "assets/index.md").read_text()
        guide = (pin / "assets/page.md").read_text()
        self.assertIn("# BMFORGE_COMPONENT: bmforge.github-pages; spec_version: 0.3.0", config)
        settings = {line.strip() for line in config.splitlines()}
        for setting in ('remote_theme: "NadimGhaznavi/bmtheme"', 'layout: single',
                        'subtitle: "__PROJECT_SUBTITLE__"', 'logo: "__PROJECT_LOGO__"',
                        'site: "__PROJECT_SLUG__"', 'baseurl: "__SITE_BASEURL__"',
                        'endpoint: "https://count.osoyalce.com/count"'):
            self.assertIn(setting, settings)
        self.assertNotRegex(config + home, r"minimal[-_]mistakes|author_profile|classes: wide|site\.logo")
        self.assertIn("{{ '/' | relative_url }}", guide)
        self.assertIn("bmtheme", (pin / "SKILL.md").read_text())
        self.assertTrue({"- docs/up", "- docs/references"} <= settings)
        self.assertNotIn("bmuml", (pin / "assets/jekyll-gh-pages.yml").read_text())
        translations = (pin / "references/multilingual-documentation.md").read_text()
        self.assertIn("author.translations", translations)
        self.assertNotIn("mm_lang", translations)
        self.assertFalse((self.project / "_config.yml").exists())

    def test_github_pages_resources_notify_without_changing_pins(self):
        self.bootstrap("")
        baseline = json.loads((self.project / module.LOCK).read_text())["skills"]
        result = self.run_manager("add", "--components", "bmforge-github-pages")
        self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((self.project / module.LOCK).read_text())
        for name, entry in baseline.items():
            self.assertEqual(lock["skills"][name], entry)
        installed = self.project / ".agents/skills/bmforge-github-pages"
        pinned = {str(p.relative_to(installed)): p.read_bytes()
                  for p in installed.rglob("*") if p.is_file()}
        for relative in (*module.GITHUB_PAGES_ASSETS.values(), *module.GITHUB_PAGES_GUIDES):
            with self.subTest(resource=relative):
                upstream = self.source / relative
                previous = upstream.read_bytes()
                upstream.write_bytes(previous + b"\n# Revised resource.\n")
                self.commit_source()
                result = self.run_manager("check")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("UPDATE AVAILABLE bmforge-github-pages", result.stdout)
                self.assertEqual({str(p.relative_to(installed)): p.read_bytes()
                                  for p in installed.rglob("*") if p.is_file()}, pinned)
                self.assertEqual(json.loads((self.project / module.LOCK).read_text()), lock)
                upstream.write_bytes(previous)
                self.commit_source()

    def test_github_pages_missing_asset_fails_before_attachment(self):
        (self.source / "templates/jekyll-gh-pages.yml").unlink()
        self.commit_source()
        result = self.run_manager("attach", "--components", "bmforge-github-pages")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing regular BMForge source file", result.stderr)
        self.assertFalse((self.project / ".agents").exists())
        self.assertFalse((self.project / "_config.yml").exists())

    def assert_it_referral(self, skills):
        source = "https://github.com/NadimGhaznavi/bmops"
        self.assertIn(source, (self.entry / "SKILL.md").read_text())
        self.assertNotIn("bmforge-bmops", module.SKILLS)
        self.source.rename(self.source.with_name("offline"))
        pins = self.project / ".agents/skills"
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertNotIn("bmforge-bmops", lock["skills"])
        self.assertFalse((pins / "bmforge-bmops").exists())
        self.assertFalse((self.project / "docs/up/components/bmops.md").exists())
        self.assertFalse((self.project / "bmops.json").exists())
        self.assertFalse((pins / "bmforge-db-server").exists())
        for action in ("provision", "deprovision", "verify"):
            self.assertFalse((self.project / f"scripts/{action}-container.sh").exists())
        for path in (self.project / "scripts").glob("*.py"):
            self.assertNotIn("--dba-file", path.read_text())
        pages = [self.project / "AGENTS.md"] + [pins / name / "SKILL.md" for name in skills]
        for page in pages:
            with self.subTest(page=page):
                link = re.search(r"\[BMOps\]\(([^)]+)#enterprise-it-services\)", page.read_text())
                self.assertIsNotNone(link, page)
                guide = (page.parent / link[1]).read_text()
                section = guide.partition("## Enterprise IT services\n")[2].partition("\n## ")[0]
                self.assertIn(source, section)
                self.assertIn("HTTPS without a database", " ".join(section.split()))
                self.assertIn("stop", section.lower())
                self.assertNotIn("bmforge-bmops", guide)
        self.assertEqual(self.run_manager("verify").returncode, 0)

    def test_native_project_refers_it_services_to_bmops(self):
        self.bootstrap("")
        self.assert_it_referral(["bmforge-project", "bmforge-installation", "bmforge-credentials"])

    def test_bmops_https_without_application_database(self):
        self.bootstrap("bmforge-containerization,bmforge-http")
        self.assert_it_referral(["bmforge-project", "bmforge-containerization", "bmforge-http"])

    def test_attachment_preserves_independent_it_skill_and_manifest(self):
        request = self.project / "bmops.json"
        request.write_text("existing application request")
        skills = self.project / ".agents/skills"
        skill = skills / "bmops/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("independent IT guidance")
        result = self.run_manager("attach", "--components", "bmforge-db-server")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(request.read_text(), "existing application request")
        self.assertEqual(skill.read_text(), "independent IT guidance")
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {"bmforge-db-server"})
        self.assertIn("#enterprise-it-services", (skills / "bmforge-db-server/SKILL.md").read_text())
        self.assertFalse((self.project / "docs/up").exists())
        self.assertFalse((self.project / "scripts").exists())
        self.assertEqual(self.run_manager("verify").returncode, 0)

    def test_check_reports_retired_pin_without_changing_project(self):
        self.bootstrap("")
        retired = "bmforge-bmops"
        pin = self.project / ".agents/skills" / retired
        files = {"SKILL.md": b"Previously pinned guidance"}
        module.copy_bundle(pin, files)
        path = self.project / module.LOCK
        lock = json.loads(path.read_text())
        lock["skills"][retired] = dict(spec_version="0.1.0", source_commit=lock["source_commit"],
                                      sha256=module.fingerprint(files))
        path.write_text(json.dumps(lock))
        before = path.read_bytes()
        self.assertEqual(self.run_manager("verify").returncode, 0)
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("UPDATE CHECK UNAVAILABLE " + retired, result.stderr)
        self.assertIn("CURRENT bmforge-project", result.stdout)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(module.installed_bundle(pin), files)
        self.assertEqual(self.run_manager("verify").returncode, 0)
        (pin / "SKILL.md").write_text("changed")
        self.assertEqual(self.run_manager("verify").returncode, 1)

    def test_managed_publication_guidance_offline(self):
        self.bootstrap("bmforge-containerization")
        self.source.rename(self.source.with_name("offline"))
        pin = self.project / ".agents/skills/bmforge-containerization"
        for path in (self.project / "AGENTS.md", pin / "SKILL.md",
                     pin / "references/specification.md", self.project / "docs/container.md",
                     self.project / "docs/up/components/containerization.md"):
            with self.subTest(page=path):
                text = " ".join(path.read_text().split())
                self.assertIn("publication through BMOps", text)
                self.assertNotRegex(text, r"(?i)(?:use|run|with) `?(?:\./)?scripts/publish-container\.sh")
                if path.name != "AGENTS.md":
                    for term in ("operator", "verified", "digest", "rollout"):
                        self.assertIn(term, text.lower())
        contract = (pin / "references/specification.md").read_text()
        request = contract.partition("## Request publication")[2].partition("\n## ")[0].lower()
        for term in ("stop", "unavailable", "pending", "failed", "repository", "commit",
                     "digest", "replication", "separate authorization"):
            self.assertIn(term, request)
        self.assertEqual((self.project / "docs/container.md").read_bytes(),
                         (pin / "assets/docs/container.md").read_bytes())
        self.assertFalse((self.project / "bmops.json").exists())
        self.assertEqual(self.run_manager("verify").returncode, 0)

    def test_container_only_project_needs_no_native_installer(self):
        self.bootstrap("bmforge-containerization")
        pins = json.loads((self.project / module.LOCK).read_text())["skills"]
        self.assertNotIn("bmforge-installation", pins)
        self.assertIn("bmforge-credentials", pins)
        self.assertIn("bmforge-containerization", pins)
        for name in ("install.py", "install.sh", "upgrade.sh", "uninstall.sh", "provision.sh"):
            self.assertFalse((self.project / "scripts" / name).exists())
        release = (self.project / "scripts/new-release.sh").read_text()
        self.assertIn('readonly distribution="container"', release)
        recipe = json.loads((self.project / "container.json").read_text())
        self.assertEqual(recipe["repository"], "acmeapp")
        self.assertEqual(recipe["project"], "__OWNER__/acmeapp")
        scenario = (self.project / "docs/up/components/containerization.md").read_text()
        self.assertFalse((self.project / "docs/up/components/installation.md").exists())
        script = self.project / "scripts/publish-container.sh"
        self.assertTrue(os.access(script, os.X_OK))
        original = ROOT / "components/templates/containerization/scripts/publish-container.sh"
        self.assertEqual(script.read_bytes(), original.read_bytes())
        self.assertIn("../../../scripts/publish-container.sh", scenario)
        self.assertNotIn("deprovision-container.sh", (self.project / "AGENTS.md").read_text())
        self.assertEqual(self.run_manager("verify").returncode, 0)

    def test_combined_project_generates_both_lifecycles(self):
        self.bootstrap("bmforge-installation,bmforge-containerization")
        scripts = self.project / "scripts"
        self.assertIn('readonly distribution="both"', (scripts / "new-release.sh").read_text())
        for name in ("install.sh", "upgrade.sh", "uninstall.sh", "publish-container.sh",
                     "credentials.sh"):
            self.assertTrue(os.access(scripts / name, os.X_OK), name)
        self.assertNotIn("container_tool", (scripts / "install.py").read_text())
        self.assertNotIn("CONTAINER_RESOURCES", (scripts / "install.py").read_text())

    def test_containerization_attaches_alone_with_every_script_pinned(self):
        agents = self.project / "AGENTS.md"
        agents.write_text("Keep my workspace rules")
        result = self.run_manager("attach", "--components", "bmforge-containerization")
        self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {"bmforge-containerization"})
        self.assertEqual(lock["skills"]["bmforge-containerization"]["spec_version"], "0.9.0")
        self.assertEqual(agents.read_text(), "Keep my workspace rules")
        self.assertFalse((self.project / "scripts").exists())
        folder = self.project / ".agents/skills/bmforge-containerization"
        for destination, original in module.CONTAINER_FILES.items():
            self.assertEqual((folder / destination).read_bytes(), (ROOT / original).read_bytes())
        self.assertEqual(self.run_manager("verify").returncode, 0)
        self.assertFalse((folder / "assets/scripts/remove.sh").exists())
        (folder / "assets/scripts/publish-container.sh").write_text("drift")
        self.assertEqual(self.run_manager("verify").returncode, 1)

    def test_containerization_add_and_check_leave_recipe_unchanged(self):
        self.bootstrap("")
        recipe = self.project / "container.json"
        recipe.write_text("existing configuration")
        result = self.run_manager("add", "--components", "bmforge-containerization")
        self.assertEqual(result.returncode, 0, result.stderr)
        script = "assets/scripts/container_tool.py"
        (self.source / module.CONTAINER_FILES[script]).write_text("new release")
        self.commit_source()
        self.assertIn("UPDATE AVAILABLE bmforge-containerization", self.run_manager("check").stdout)
        self.assertEqual(recipe.read_text(), "existing configuration")
        self.assertEqual(self.run_manager("verify").returncode, 0)

    def test_graphics_attaches_alone_and_composes_offline(self):
        existing = self.project / "AGENTS.md"
        existing.write_text("Project rules")
        result = self.run_manager("attach", "--components", "bmforge-graphics")
        self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((self.project / module.LOCK).read_text())
        self.assertEqual(set(lock["skills"]), {"bmforge-graphics"})
        self.assertEqual(lock["skills"]["bmforge-graphics"]["spec_version"], "0.1.0")
        self.assertEqual(existing.read_text(), "Project rules")
        self.assertFalse((self.project / "pages").exists())
        folder = self.project / ".agents/skills/bmforge-graphics"
        for destination, original in module.GRAPHICS_FILES.items():
            self.assertEqual((folder / destination).read_bytes(), (ROOT / original).read_bytes())
        shutil.rmtree(self.source)
        result = command("python3", folder / "scripts/compose.py",
                         folder / "assets/bear-and-moose/templates/sequence.svg",
                         "--project", "Local", "--logo", ROOT / "pages/images/bmforge.png",
                         "--output", self.project / "sequence.svg", cwd=self.project)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.project / "sequence.svg").is_file())
        self.assertEqual(self.run_manager("verify").returncode, 0)

    def test_graphics_artwork_is_pinned_and_checked(self):
        self.bootstrap("bmforge-graphics")
        lock = (self.project / module.LOCK).read_bytes()
        asset = Path("assets/bear-and-moose/background.png")
        installed = self.project / ".agents/skills/bmforge-graphics" / asset
        before = installed.read_bytes()
        (self.source / "skills/bmforge-graphics" / asset).write_bytes(b"upstream change")
        self.commit_source()
        check = self.run_manager("check")
        self.assertEqual(check.returncode, 0, check.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-graphics", check.stdout)
        self.assertEqual(installed.read_bytes(), before)
        self.assertEqual((self.project / module.LOCK).read_bytes(), lock)
        installed.write_bytes(b"local edit")
        verify = self.run_manager("verify")
        self.assertEqual(verify.returncode, 1)
        self.assertIn("LOCALLY MODIFIED bmforge-graphics", verify.stdout)

    def test_graphics_requires_complete_bundle_before_writing(self):
        (self.source / "skills/bmforge-graphics/assets/bear-and-moose/header.svg").unlink()
        self.commit_source()
        result = self.run_manager("attach", "--components", "bmforge-graphics")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("header.svg", result.stderr)
        self.assertFalse((self.project / ".agents").exists())

    def test_up_core_scaffolds_editable_project_traces_and_preserves_pins(self):
        self.bootstrap("")
        docs = self.project / "docs/up"
        skill = self.project / ".agents/skills/bmforge-up-docs"
        instructions = (self.project / "AGENTS.md").read_text()
        self.assertIn("docs/up/README.md", instructions)
        self.assertLess(instructions.index("## Use the process"), instructions.index("manage.py check"))
        project = self.project / ".agents/skills/bmforge-project"
        guidance = (project / "SKILL.md").read_text()
        opening = guidance[:guidance.index("references/usdp/evolution.md#architecture")]
        self.assertIn("(references/usdp.md)", opening)
        self.assertIn("bmforge-up-docs", opening)
        self.assertIn("docs/up/README.md", opening)
        self.assertEqual((project / "references/usdp.md").read_bytes(),
                         (skill / "references/usdp.md").read_bytes())
        for path in ("assets/scenario.md", "references/example.md"):
            diagrams = re.findall(r"^```json bmuml\n(.*?)\n```$", (skill / path).read_text(), re.M | re.S)
            view, = map(json.loads, diagrams)
            self.assertEqual(view["type"], "sequence")
            fragment, = view["fragments"]
            self.assertEqual(fragment["operator"], "alt")
            accepted, refused = fragment["operands"]
            self.assertNotEqual(accepted["guard"], refused["guard"])
            self.assertNotEqual(accepted["messageIds"], refused["messageIds"])
        for path in ("SKILL.md", "references/specification.md", "references/usdp/design.md"):
            self.assertIn("bmuml==1.2.0", (skill / path).read_text())
        self.assertIn("inferred", (skill / "SKILL.md").read_text())
        self.assertIn("UC-07", (skill / "references/example.md").read_text())
        for path in (docs / "README.md", skill / "assets/scenario.md"):
            link, = re.findall(r"\]\(([^)]+)#which-interactions-belong\)", path.read_text())
            self.assertEqual((docs / link).resolve(strict=True), skill / "references/usdp/requirements.md")
        guide = skill / "references/usdp.md"
        for path in (self.project / "AGENTS.md", docs / "README.md", docs / "components/up-docs.md"):
            link, = re.findall(r"\]\(([^)]*?/usdp\.md)\)", path.read_text())
            self.assertEqual((path.parent / link).resolve(strict=True), guide)
        self.assertEqual({p.stem for p in (docs / "components").glob("*.md")},
                         {n.removeprefix("bmforge-") for n in module.BASE_SKILLS})
        self.assertIn("../../../acmeapp/constants/DAcmeApp.py",
                      (docs / "components/constants.md").read_text())
        self.assertIn("../../../scripts/install.sh", (docs / "components/installation.md").read_text())
        page = docs / "components/credentials.md"
        self.assertIn("../../../credentials.json", page.read_text())
        page.write_text("Project decision retained\n")
        index = docs / "README.md"
        index.write_text("Local index\n")
        result = self.run_manager("add", "--components", "bmforge-http")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((docs / "components/http.md").is_file())
        self.assertEqual(page.read_text(), "Project decision retained\n")
        self.assertEqual(index.read_text(), "Local index\n")
        self.assertEqual(self.run_manager("verify").returncode, 0)
        self.assertEqual(self.run_manager("check").returncode, 0)

    def test_up_attach_requires_explicit_offline_adoption_and_preserves_edits(self):
        (self.project / "AGENTS.md").write_text("Existing guidance\n")
        result = self.run_manager("attach", "--components", "bmforge-up-docs,bmforge-http")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.run_manager("add", "--components", "bmforge-timeline").returncode, 0)
        self.assertFalse((self.project / "docs").exists())
        shutil.rmtree(self.source)
        docs = self.project / "docs/up"
        docs.mkdir(parents=True)
        (docs / "README.md").write_text("Existing review\n")
        result = self.run_manager("docs")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual({p.stem for p in (docs / "components").glob("*.md")},
                         {"up-docs", "http", "timeline"})
        page = docs / "components/http.md"
        page.write_text("Approved local requirement")
        self.assertIn("Created 0 files", self.run_manager("docs").stdout)
        self.assertEqual(page.read_text(), "Approved local requirement")
        self.assertEqual((docs / "README.md").read_text(), "Existing review\n")
        self.assertEqual((self.project / "AGENTS.md").read_text(), "Existing guidance\n")
        self.assertEqual(self.run_manager("verify").returncode, 0)

    def test_up_docs_require_selection_and_intact_templates(self):
        self.assertEqual(self.run_manager("attach", "--components", "bmforge-http").returncode, 0)
        self.assertEqual(self.run_manager("docs").returncode, 2)
        self.assertEqual(self.run_manager("add", "--components", "bmforge-up-docs").returncode, 0)
        template = self.project / ".agents/skills/bmforge-http/assets/up.md"
        template.write_text("Modified pin")
        self.assertEqual(self.run_manager("verify").returncode, 1)
        self.assertEqual(self.run_manager("docs").returncode, 2)
        self.assertFalse((self.project / "docs").exists())

    def test_up_templates_notify_without_rewriting_local_decisions(self):
        self.bootstrap("bmforge-http")
        page = self.project / "docs/up/components/http.md"
        page.write_text("The application's approved HTTP behaviour")
        template = self.source / "skills/bmforge-http/assets/up.md"
        template.write_text(template.read_text() + "New upstream guidance\n")
        self.commit_source()
        result = self.run_manager("check")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UPDATE AVAILABLE bmforge-http", result.stdout)
        self.assertNotIn("UPDATE AVAILABLE bmforge-up-docs", result.stdout)
        self.assertEqual(page.read_text(), "The application's approved HTTP behaviour")
        self.assertEqual(self.run_manager("verify").returncode, 0)

    def test_up_missing_template_or_collision_prevents_partial_setup(self):
        template = self.source / "skills/bmforge-http/assets/up.md"
        template.unlink()
        self.assertEqual(self.run_manager("init", "--components", "bmforge-http").returncode, 2)
        self.assertEqual(list(self.project.iterdir()), [self.project / ".git"])
        page = self.project / "docs/up/README.md"
        page.parent.mkdir(parents=True)
        page.write_text("Owner's notes")
        self.assertEqual(self.run_manager("init").returncode, 2)
        self.assertFalse((self.project / ".agents").exists())
        self.assertEqual(page.read_text(), "Owner's notes")

    def test_up_add_collision_and_failed_lock_write_preserve_project(self):
        self.bootstrap("")
        old = (self.project / module.LOCK).read_bytes()
        page = self.project / "docs/up/components/http.md"
        page.write_text("Local design")
        self.assertEqual(self.run_manager("add", "--components", "bmforge-http").returncode, 2)
        self.assertEqual(page.read_text(), "Local design")
        page.unlink()
        args = SimpleNamespace(project=self.project, components="bmforge-http", source=self.source)
        with mock.patch.object(module, "write_json_atomic", side_effect=OSError("full disk")):
            with self.assertRaisesRegex(OSError, "full disk"):
                module.start_add(args)
        self.assertFalse(page.exists())
        self.assertFalse((self.project / ".agents/skills/bmforge-http").exists())
        self.assertEqual((self.project / module.LOCK).read_bytes(), old)

    def test_up_docs_refuse_symlinked_parent(self):
        self.assertEqual(self.run_manager("attach", "--components", "bmforge-up-docs").returncode, 0)
        foreign = self.project.parent / "outside"
        foreign.mkdir()
        (self.project / "docs").symlink_to(foreign, target_is_directory=True)
        self.assertEqual(self.run_manager("docs").returncode, 2)
        self.assertEqual(list(foreign.iterdir()), [])

    def test_full_catalog_installable(self):
        selection = ",".join(k for k in module.SKILLS if k not in module.BASE_SKILLS)
        self.bootstrap("bmforge-installation," + selection)
        self.assertEqual(set(json.loads((self.project / module.LOCK).read_text())["skills"]),
                         set(module.SKILLS))
        self.assertEqual(self.run_manager("check").returncode, 0)
        docs = self.project / "docs/up"
        for name in module.SKILLS:
            page = docs / "components" / (name.removeprefix("bmforge-") + ".md")
            body = page.read_text()
            self.assertIn(name, body)
            self.assertIn("UC-" + page.stem.upper(), body)
            self.assertIn("unverified", body)
            self.assertNotIn("__SPEC_VERSION__", body)
            for section in ("Use case", "Analysis", "Design", "Artifacts", "Acceptance"):
                self.assertIn("## " + section, body)
        for page in docs.rglob("*.md"):
            body = page.read_text()
            for target in re.findall(r"\]\(([^)]+)\)", body):
                path, _, fragment = target.partition("#")
                destination = page.parent / path if path else page
                self.assertTrue(destination.exists(), (page, target))
                if fragment:
                    headings = re.findall(r"^## (.+)$", destination.read_text(), re.M)
                    self.assertIn(fragment, [h.lower().replace(" ", "-") for h in headings],
                                  (page, target))


if __name__ == "__main__":
    unittest.main()
