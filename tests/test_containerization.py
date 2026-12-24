"""Exercise project entry points against local Git, private homes and fake lab CLIs."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "components/templates/containerization"
TAG = "v1.2.3"
DIGEST = "sha256:" + "a" * 64

LAB_CLI = r'''#!/usr/bin/env python3
import json
from pathlib import Path
import sys

home = Path.home()
tool = Path(sys.argv[0]).name
args = sys.argv[1:]
def option(name):
    return args[args.index(name) + 1]

tag = home / "tag"
with (home / "calls").open("a") as output:
    print(tool, *args, file=output)
if tool == "ipa":
    assert "--shared" in args
    if (home / "ipa-offline").exists():
        sys.exit("secret-diagnostic")
    name = option("--name") if args[0] == "vault-find" else args[1]
    vault = home / name
    desc = home / (name + ".desc")
    if args[0] == "vault-find":
        if not desc.exists():
            print("0 vaults matched")
            sys.exit(1)
        print("  cn:", name)
        print("  ipavaulttype: standard")
        print("  description:", desc.read_text())
    elif args[0] == "vault-add":
        assert not desc.exists() and option("--type") == "standard"
        desc.write_text(option("--desc"))
    elif args[0] == "vault-archive":
        vault.write_bytes(Path(option("--in")).read_bytes())
    elif args[0] == "vault-retrieve":
        Path(option("--out")).write_bytes(vault.read_bytes())
    elif args[0] == "vault-del":
        desc.unlink()
        vault.unlink()
    else:
        raise AssertionError(args)
elif tool == "kubectl":
    assert option("--namespace") == "tools"
    secret = home / "secret"
    if "get" in args:
        if secret.exists():
            print(secret.read_text())
    elif "create" in args or "replace" in args:
        assert ("replace" in args) == secret.exists()
        obj = json.load(sys.stdin)
        assert obj["metadata"]["name"] == "example-token"
        secret.write_text(json.dumps(obj))
    elif "delete" in args:
        secret.unlink()
    else:
        raise AssertionError(args)
elif tool == "curl":
    assert "--cert" in args and "--key" in args and "--cacert" in args
    assert args[-1].endswith("/v2/example/manifests/v1.2.3")
    print(tag.read_text() if tag.exists() else "404")
elif tool == "podman":
    if args[0] == "build":
        assert not Path("test-output").exists()
        if Path("sample").exists():
            paths = ["..", ".", "sample", "sample/__init__.py", "sample/static.txt", "sample/run"]
            modes = {name: Path(name).stat().st_mode & 0o777 for name in paths}
            (home / "modes").write_text(json.dumps(modes))
        Path(option("--iidfile")).write_text("b"*64)
    if args[0] == "run":
        assert args[1:] == ["--rm", "--read-only", "--network", "none", "b"*64, "--help"]
        if (home / "bad-smoke").exists():
            sys.exit(1)
    if args[0] == "push":
        assert not tag.exists()
        assert args[-2:] == ["b"*64, "docker://registry.lab.osoyalce.com/example:v1.2.3"]
        Path(option("--digestfile")).write_text("sha256:" + "a"*64)
        tag.write_text("200")
elif tool == "record-publication":
    assert (Path(option("--checkout")) / option("--runbook")).is_file()
    assert option("--github-project") == "NadimGhaznavi/example"
    assert option("--tag") == "v1.2.3" and option("--repository") == "example"
    assert option("--digest") == "sha256:" + "a"*64
    if (home / "offline").exists():
        sys.exit(1)
'''


class ContainerizationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.app = self.home / "app"
        shutil.copytree(ASSETS, self.app)
        shutil.copytree(ROOT / "components/templates/credentials", self.app, dirs_exist_ok=True)
        for name in ("scripts/credentials.py", "credentials.json"):
            path = self.app / name
            path.write_text(path.read_text().replace("__PROJECT_SLUG__", "example"))
        # Keep test delivery inside the fixture even when run by root.
        helper = self.app / "scripts/credentials.py"
        helper.write_text(helper.read_text().replace('if os.geteuid() == 0', 'if False'))
        self.credentials = self.app / "credentials.json"
        self.config = self.app / "container.json"
        self.cfg = json.loads(self.config.read_text())
        tools = self.home / "tools"
        tools.mkdir()
        for name in ("podman", "record-publication", "curl", "ipa", "kubectl"):
            command = tools / name
            command.write_text(LAB_CLI)
            command.chmod(0o755)
        self.env = dict(HOME=str(self.home), PATH=f"{tools}:{os.environ['PATH']}",
                        BMCONHUB_RECORDER=str(tools / "record-publication"),
                        GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_NOSYSTEM="1")

    def invoke(self, name, *args, success=True, answer=""):
        result = subprocess.run([self.app / f"scripts/{name}.sh", *args], env=self.env,
                                cwd=self.home, capture_output=True, text=True, input=answer, timeout=20)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        self.assertNotIn("private-sentinel", result.stderr + result.stdout + self.log())
        self.assertNotIn("secret-diagnostic", result.stderr + result.stdout)
        return result

    def declare(self, entries):
        self.credentials.write_text(json.dumps({"project": "example", "credentials": entries}))

    def log(self):
        path = self.home / "calls"
        return path.read_text() if path.exists() else ""

    def release(self):
        self.cfg["test"] = ["touch", "test-output"]
        self.config.write_text(json.dumps(self.cfg))
        (self.app / "Containerfile").write_text("FROM scratch\n")

        def git(*args):
            subprocess.run(["git", *args], env=self.env, cwd=self.app, check=True, capture_output=True)

        git("init", "-q")
        git("config", "user.name", "Fixture")
        git("config", "user.email", "test@example.invalid")
        git("config", "--global", f"url.{self.app.as_uri()}.insteadOf",
            "https://github.com/NadimGhaznavi/example.git")
        git("add", ".")
        git("commit", "-qm", "Release")
        git("tag", "-a", TAG, "-m", "Release")
        # Only the tagged recipe may supply the actual build inputs.
        self.cfg["test"] = ["false"]
        self.config.write_text(json.dumps(self.cfg))

    def test_private_workspace_and_readable_build_context(self):
        package = self.app / "sample"
        package.mkdir()
        (package / "__init__.py").write_text("value = 42\n")
        (package / "static.txt").write_text("asset")
        executable = package / "run"
        executable.write_text("#!/bin/sh\necho ready\n")
        executable.chmod(0o755)
        self.env["TMPDIR"] = str(self.home)
        self.assertNotIn("system.posix_acl_default", os.listxattr(self.home))
        self.release()
        self.invoke("publish-container", TAG)
        self.assertEqual(json.loads((self.home / "modes").read_text()), {
            "..": 0o700, ".": 0o755, "sample": 0o755, "sample/__init__.py": 0o644,
            "sample/static.txt": 0o644, "sample/run": 0o755,
        })
        receipt = self.home / ".local/state/bmconhub/publications/example" / TAG
        self.assertEqual(receipt.stat().st_mode & 0o777, 0o700)
        for name in ("publish.lock", "build-inputs", "podman-version.txt", "digest"):
            self.assertEqual((receipt / name).stat().st_mode & 0o777, 0o600, name)

    def test_publish_resumes_recording_from_receipt(self):
        self.release()
        offline = self.home / "offline"
        offline.touch()
        self.invoke("publish-container", TAG, success=False)
        offline.unlink()
        result = self.invoke("publish-container", TAG)
        self.assertIn(f"registry.lab.osoyalce.com/example@{DIGEST}", result.stdout)
        log = self.log()
        for command in ("build", "run", "push"):
            self.assertEqual(log.count(f"podman {command} "), 1)
        self.assertEqual(log.count("record-publication "), 2)
        self.assertIn("podman pull --cert-dir", log)
        self.assertIn("--runbook docs/container.md", log)
        self.assertNotIn("mariadb", log)
        digest = self.home / ".local/state/bmconhub/publications/example" / TAG / "digest"
        digest.write_text("invalid")
        self.invoke("publish-container", TAG, success=False)
        self.assertEqual(self.log(), log + log.splitlines()[0] + "\n")

    def test_refuses_unverified_tag_or_registry(self):
        self.release()
        self.invoke("publish-container", "../bad", success=False)
        self.invoke("publish-container", "missing", success=False)
        for status in ("200", "503"):
            (self.home / "tag").write_text(status)
            self.invoke("publish-container", TAG, success=False)
        self.assertNotIn("podman", self.log())

    def test_failed_smoke_never_pushes(self):
        self.release()
        (self.home / "bad-smoke").touch()
        self.invoke("publish-container", TAG, success=False)
        self.assertIn("podman run", self.log())
        self.assertNotIn("podman push", self.log())
        self.assertNotIn("record-publication", self.log())

    def test_rejects_infrastructure_operations_before_external_access(self):
        self.declare({"db": {"type": "mariadb", "vault": "demo", "name": "example",
                             "host": "db.lab.osoyalce.com", "account_hosts": ["192.0.2.4"]}})
        for action in ("provision", "revoke"):
            self.invoke("credentials", action, "--key", "db", success=False, answer="example\n")
        self.declare({})
        self.invoke("credentials", "provision", "--dba-file", "private.cnf", success=False)
        for key in ("database", "config"):
            self.config.write_text(json.dumps({**self.cfg, key: {}}))
            result = self.invoke("publish-container", TAG, success=False)
            self.assertIn("container.json keys", result.stderr)
        self.assertEqual(self.log(), "")

    def test_failed_provider_stops_delivery(self):
        self.declare({"token": {"type": "external", "vault": "issued-token", "namespace": "tools"}})
        (self.home / "ipa-offline").touch()
        failure = self.invoke("credentials", "provision", success=False)
        self.assertIn("ipa operation failed", failure.stderr)
        self.assertFalse((self.home / "secret").exists())

    def test_native_non_database_delivery_refuses_drift_and_foreign_ownership(self):
        self.declare({"api": {"type": "secret", "vault": "example-api"}})
        self.invoke("credentials", "provision")
        delivery = self.home / ".config/bmcredentials/example/api/value"
        vault = self.home / "example-api"
        original = vault.read_bytes()
        self.assertEqual(delivery.read_bytes(), original)
        self.assertEqual(delivery.stat().st_mode & 0o777, 0o600)
        delivery.write_bytes(b"changed")
        self.invoke("credentials", "verify", success=False)
        self.assertEqual(delivery.read_bytes(), b"changed")
        self.invoke("credentials", "provision")
        self.assertEqual(delivery.read_bytes(), original)
        (self.home / "example-api.desc").write_text("foreign")
        self.invoke("credentials", "revoke", "--key", "api", answer="example\n", success=False)
        self.assertEqual(delivery.read_bytes(), original)
        self.assertEqual(vault.read_bytes(), original)

    def test_explicit_rotation_and_single_key_revocation(self):
        self.declare({"api": {"type": "secret", "vault": "example-api"}})
        self.invoke("credentials", "provision")
        vault = self.home / "example-api"
        value = vault.read_text()
        self.invoke("credentials", "verify")
        self.invoke("credentials", "rotate", success=False)
        self.invoke("credentials", "rotate", "--key", "api", "--check")
        self.invoke("credentials", "rotate", "--key", "api", answer="no\n", success=False)
        self.assertEqual(vault.read_text(), value)
        self.invoke("credentials", "rotate", "--key", "api", answer="example\n")
        self.assertNotEqual(vault.read_text(), value)
        output = self.invoke("credentials", "status")
        self.assertIn("ready", output.stdout)
        self.assertNotIn(value, output.stdout + self.log())
        self.assertNotIn(vault.read_text(), output.stdout + self.log())
        self.invoke("credentials", "revoke", "--key", "api", answer="example\n")
        self.assertFalse(vault.exists())
        self.invoke("credentials", "verify", success=False)

    def test_external_vault_k3s_delivery_keeps_provider_and_rejects_foreign_secret(self):
        self.declare({"token": {"type": "external", "vault": "issued-token", "namespace": "tools"}})
        vault = self.home / "issued-token"
        vault.write_text("private-sentinel")
        (self.home / "issued-token.desc").write_text("issuer")
        secret = self.home / "secret"
        self.invoke("credentials", "provision", "--check")
        self.assertFalse(secret.exists())
        self.invoke("credentials", "provision")
        self.invoke("credentials", "provision")
        self.assertEqual(self.log().count("tools create"), 1)
        self.invoke("credentials", "verify")
        self.invoke("credentials", "rotate", "--key", "token", success=False)
        original = secret.read_text()
        obj = json.loads(original)
        obj["metadata"]["annotations"].clear()
        secret.write_text(json.dumps(obj))
        self.invoke("credentials", "revoke", "--key", "token", answer="example\n", success=False)
        self.assertEqual(json.loads(secret.read_text()), obj)
        secret.write_text(original)
        self.invoke("credentials", "revoke", "--key", "token", "--check")
        self.assertTrue(secret.exists())
        self.invoke("credentials", "revoke", "--key", "token", answer="example\n")
        self.assertFalse(secret.exists())
        self.assertTrue(vault.exists())
        self.assertNotIn("vault-del", self.log())

    def test_rejects_literal_values_and_duplicate_keys(self):
        self.declare({"api": {"type": "secret", "vault": "api", "value": "private-sentinel"}})
        self.invoke("credentials", "provision", success=False)
        self.credentials.write_text('{"credentials":{}, "project":"example", "credentials":{}}')
        self.invoke("credentials", "verify", success=False)
        self.assertEqual(self.log(), "")
