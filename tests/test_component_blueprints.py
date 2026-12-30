"""Check the contract, navigation and local component reference inventory."""
import ast
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from skill_source import ROOT, manager

COMPONENTS = {
    "http": "bmforge.http-server",
    "zmq-contract": "bmforge.zmq-server",
    "db-server": "bmforge.db-server",
}
VERSIONS = {"http": "0.6.0", "zmq-contract": "0.4.0", "db-server": "0.7.0"}


class ComponentBlueprintTests(unittest.TestCase):
    def test_specs_have_unique_versioned_identities(self):
        home = (ROOT / "pages/technical-reference.md").read_text()
        guide = (ROOT / "pages/component-blueprints.md").read_text()
        owners = {}
        for skill, (source, _) in manager.SKILLS.items():
            if source is None:
                continue
            with self.subTest(skill=skill):
                body = (ROOT / source).read_text()
                self.assertIn(source, home)
                self.assertIn(source, guide)
                identities = re.findall(r'(?m)^component_id: "(bmforge[.][a-z0-9-]+)"$', body)
                self.assertEqual(len(identities), 1)
                identity = identities[0]
                self.assertNotIn(identity, owners, owners.get(identity))
                owners[identity] = source
                self.assertRegex(manager.spec_version(ROOT, skill), r"^\d+\.\d+\.\d+$")
                self.assertRegex(body, r'(?m)^spec_status: "(draft|published)"$')
                self.assertIn("## Approved runtime modules", body)
                self.assertIn("## Acceptance checks", body)
        for name, component_id in COMPONENTS.items():
            self.assertEqual(owners[component_id], f"pages/component-{name}.md")
            body = (ROOT / owners[component_id]).read_text()
            self.assertIn("components/reference/bmgeoip/", body)
            self.assertIn(f'spec_version: "{VERSIONS[name]}"', body)
            self.assertIn("pages/health-checks.md", body)

    def test_approved_module_inventory_is_explicit(self):
        expected = {
            "http": ("argparse", "datetime", "http.server", "ipaddress", "json", "logging",
                     "pathlib", "signal", "urllib.parse", "zoneinfo", "jinja2"),
            "zmq-contract": ("collections.abc", "dataclasses", "json", "threading",
                    "typing", "zmq"),
            "db-server": ("contextlib", "ssl", "pymysql", "pymysql.cursors"),
        }
        for name, approved in expected.items():
            body = (ROOT / f"pages/component-{name}.md").read_text()
            section = body.split("## Approved runtime modules\n", 1)[1].split("\n## ", 1)[0]
            listed = re.findall(r"(?m)^\| (?:Python stdlib|Third-party|Third-party submodule) \| `([^`]+)` \|", section)
            self.assertEqual(listed, list(approved), name)
            self.assertIn("must pause and ask the user", section, name)
            self.assertIn("Application business logic", section, name)
            self.assertIn("## Reference snapshot", body)

    def test_http_gui_dark_style_contract_and_bmdynip_references(self):
        spec = (ROOT / "pages/component-http.md").read_text()
        skill = (ROOT / "skills/bmforge-http/SKILL.md").read_text()
        self.assertIn("## GUI design contract (human-facing HTML only)", spec)
        for word in ("dark", "saturated", "pastels", "4.5:1", "3:1",
                     "keyboard focus", "mobile", "API-only", "BMDynIP"):
            self.assertIn(word, spec)
        self.assertIn("spec version `0.6.0`", skill)
        self.assertIn("no pastels", skill)
        source = ROOT / "components/reference/bmdynip/bmdynip/server/static"
        css, html = source / "style.css", source / "index.html"
        self.assertTrue(css.is_file())
        self.assertTrue(html.is_file())
        self.assertIn("color-scheme: dark", css.read_text())
        self.assertIn("--background:", css.read_text())
        self.assertIn(".control-panel", css.read_text())
        self.assertIn('class="masthead"', html.read_text())
        self.assertIn('aria-live="polite"', html.read_text())

    def test_homepage_jekyll_links_resolve_locally(self):
        config = (ROOT / "_config.yml").read_text()
        self.assertIn('remote_theme: "NadimGhaznavi/bmtheme"', config)
        self.assertNotIn("minimal_mistakes_skin", config)
        for prefix, lang in (("", "en"), ("uk/", "uk")):
            with self.subTest(lang=lang):
                home = (ROOT / prefix / "index.md").read_text()
                links = re.findall(r"{%\s*link\s+([^\s%]+)\s*%}", home)
                self.assertIn(prefix + "pages/technical-reference.md", links)
                self.assertIn(prefix + "pages/codex-skills.md", links)
                self.assertIn("{{ '/pages/bmforge-browser/' | relative_url }}", home)
                self.assertIn("{{ '/pages/project-model/' | relative_url }}", home)
                links.extend(["pages/bmforge-browser.md", "pages/project-model.md"])
                assets = re.findall(r"'/(pages/images/[^']+)' *\| *relative_url", home)
                self.assertNotIn("site.logo", home)
                diagram = f"pages/images/project-skills.{lang}.svg"
                self.assertIn(diagram, assets)
                drawing = ET.parse(ROOT / diagram)
                self.assertIsNotNone(drawing.find(".//*[@id='relationships']"))
                self.assertIsNone(drawing.find(".//*[@id='header']"))
                self.assertIsNone(drawing.find(".//{http://www.w3.org/2000/svg}image"))
                self.assertNotIn("pages/images/bmforge-uc-001.png", assets)
                for path in links + assets:
                    self.assertTrue((ROOT / path).is_file(), f"broken Jekyll link: {path}")

    def test_homepage_diagrams_match_sources_and_share_delivery_paths(self):
        apps = ("BMDynIP", "MyCount", "DevLog")
        with tempfile.TemporaryDirectory() as output:
            subprocess.run([sys.executable, ROOT / "diagrams/render.py", output], check=True)
            paths = {}
            for lang in ("en", "uk"):
                name = f"project-skills.{lang}.svg"
                published = ROOT / "pages/images" / name
                self.assertEqual(published.read_bytes(), (Path(output) / name).read_bytes(), name)
                drawing = ET.parse(published)
                labels = " ".join(drawing.getroot().find(".//*[@id='content']").itertext())
                for label in ("BMForge", "Kerberos", "BMOps", "FreeIPA", "K3s"):
                    self.assertIn(label, labels, name)
                for app in apps:
                    project = drawing.find(f".//*[@id='{app.lower()}']")
                    self.assertIsNotNone(project, (name, app))
                    self.assertEqual(project.findtext("{*}text"), app)
                    parts = {"agent": "Codex", "repo": "GitHub",
                             "skills": "Pinned skills" if lang == "en" else "Версії навичок"}
                    for part, label in parts.items():
                        group = project.find(f"./*[@id='{app.lower()}-{part}']")
                        self.assertIsNotNone(group, (name, app, part))
                        self.assertIn(label, " ".join(group.itertext()), (name, app))
                paths[lang] = {line.get("id"): line.get("d") for line in
                               drawing.findall(".//*[@id='relationships']/{*}path")}
            self.assertEqual(paths["en"], paths["uk"])
            per_project = {f"{action}-{app.lower()}" for app in apps
                           for action in ("direct", "pin", "request")}
            self.assertEqual(set(paths["en"]), per_project | {"authorize", "provision", "deploy"})

    def test_contract_docs_and_agent_instructions_exist(self):
        home = (ROOT / "pages/technical-reference.md").read_text()
        agent = (ROOT / "AGENTS.md").read_text()
        for path in ("pages/engineering-contract.md",
                     "pages/specification-lifecycle.md"):
            self.assertTrue((ROOT / path).is_file())
            self.assertIn(path, home)
            self.assertIn(path, agent)
        self.assertTrue((ROOT / "DECISIONS.md").is_file())
        self.assertIn("Never add BMForge", agent)
        self.assertIn("public APIs", agent)
        self.assertIn("fail visibly", agent)

    def test_health_contract_is_app_mediated(self):
        health = (ROOT / "pages/health-checks.md").read_text()
        self.assertIn("GET `/health`", health)
        self.assertIn("HTTP 200", health)
        self.assertIn("HTTP 503", health)
        self.assertIn("does **not** connect directly to MariaDB", health)
        self.assertIn("pages/health-checks.md", (ROOT / "pages/technical-reference.md").read_text())
        for filename in ("component-http.md", "component-zmq-contract.md", "component-db-server.md"):
            self.assertIn("health", (ROOT / "pages" / filename).read_text().lower())

    def test_git_template_has_only_approved_imports(self):
        template = (ROOT / "components/templates/git/Git.py").read_text()
        syntax = ast.parse(template)
        modules = set()
        for node in ast.walk(syntax):
            if isinstance(node, ast.Import):
                modules.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                modules.add(node.module)
        expected = {"contextlib", "fcntl", "os", "pathlib", "subprocess", "tempfile"}
        self.assertEqual(modules, expected)
        contract = (ROOT / "pages/component-git.md").read_text()
        for module in expected:
            self.assertIn(f"| `{module}` |", contract)
        self.assertIn('BMFORGE_COMPONENT = {"id": "bmforge.git", "spec_version": "0.1.0"}', template)

    def test_canonical_db_manager_and_classifications(self):
        canonical = ROOT / "components/templates/db-server/interface/DbMgr.py"
        self.assertTrue(canonical.is_file())
        code = canonical.read_text()
        syntax = ast.parse(code)
        imports = set()
        for node in ast.walk(syntax):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.add(node.module)
        self.assertEqual(imports, {"contextlib", "ssl", "pymysql", "pymysql.cursors"})
        self.assertIn('BMFORGE_COMPONENT = {"id": "bmforge.db-server", "spec_version": "0.7.0"}', code)
        self.assertNotIn("from bmgeoip", code)
        self.assertNotIn("from mycount", code)
        spec = (ROOT / "pages/component-db-server.md").read_text()
        self.assertIn("components/templates/db-server/interface/DbMgr.py", spec)
        self.assertIn("## Canonical implementation and layered DAL", spec)
        roles = (ROOT / "pages/classification.md").read_text()
        for role in ("Activity", "Interface", "Entity"):
            self.assertIn(role, roles)
        self.assertIn("pages/classification.md", (ROOT / "AGENTS.md").read_text())
        self.assertIn("pages/classification.md", (ROOT / "pages/technical-reference.md").read_text())
        for path in ("mycount/activity/CollectVisit.py", "mycount/interface/VisitDb.py",
                     "mycount/entity/Visit.py"):
            self.assertTrue((ROOT / "components/reference/mycount" / path).is_file(), path)

    def test_zmq_contract_requires_recovery_after_invalid_unicode(self):
        spec = (ROOT / "pages/component-zmq-contract.md").read_text()
        self.assertIn("lone UTF-16 surrogates", spec)
        self.assertIn("same server", spec)
        skill = (ROOT / "skills/bmforge-zmq/SKILL.md").read_text()
        self.assertIn("escaped lone Unicode surrogates", skill)
        self.assertIn(VERSIONS["zmq-contract"], skill)

    def test_reference_snapshots_are_local(self):
        base = ROOT / "components/reference/bmgeoip/bmgeoip"
        paths = ("server/BMGeoIPServer.py", "server/BMGeoIPHandler.py",
                 "server/LookupHandler.py", "zmq/ZMQServer.py",
                 "zmq/ZMQMsg.py", "interface/DbMgr.py",
                 "interface/DatabaseEnvironment.py", "interface/GeoIpDb.py",
                 "constants/DZMQ.py", "constants/DGeoIp.py")
        for path in paths:
            self.assertTrue((base / path).is_file(), path)


if __name__ == "__main__":
    unittest.main()
