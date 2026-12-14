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
schema = home / "schema"
owner = home / "owner"
grant = home / "grant"
if tool == "mariadb":
    args = [sys.stdin.read().strip()]
with (home / "calls").open("a") as output:
    print(tool, *args, file=output)
if tool == "curl":
    assert "--cert" in args and "--key" in args and "--cacert" in args
    assert args[-1].endswith("/v2/example/manifests/v1.2.3")
    print(tag.read_text() if tag.exists() else "404")
elif tool == "podman":
    if args[0] == "build":
        assert not Path("test-output").exists()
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
elif tool == "mariadb":
    statement = args[0]
    if "FROM information_schema.SCHEMATA" in statement:
        if schema.exists():
            print("utf8mb4\tutf8mb4_unicode_ci")
    elif "SELECT HEX" in statement:
        print(owner.read_text().upper())
    elif "FROM mysql.user" in statement:
        if not (home / "no-login").exists():
            print(1)
    elif "FROM mysql.db" in statement:
        if grant.exists():
            print(1)
    elif statement.startswith("CREATE DATABASE"):
        schema.touch(exist_ok=False)
    elif statement.startswith("CREATE TABLE"):
        assert schema.exists()
    elif statement.startswith("INSERT INTO"):
        owner.write_text(statement.split("'")[1])
    elif statement.startswith("GRANT"):
        grant.touch()
    elif statement.startswith("REVOKE"):
        grant.unlink()
    elif statement.startswith("DROP DATABASE"):
        assert not grant.exists()
        schema.unlink()
        owner.unlink()
    else:
        raise AssertionError(statement)
'''


class ContainerizationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.app = self.home / "app"
        shutil.copytree(ASSETS, self.app)
        self.config = self.app / "container.json"
        self.cfg = json.loads(self.config.read_text())
        self.state = self.home / ".local/share/bmcontainers/example"
        self.dba = self.home / "client.cnf"
        self.dba.write_text("[client]\npassword=private-sentinel\n")
        self.dba.chmod(0o600)
        tools = self.home / "tools"
        tools.mkdir()
        for name in ("podman", "record-publication", "mariadb", "curl"):
            command = tools / name
            command.write_text(LAB_CLI)
            command.chmod(0o755)
        self.env = dict(HOME=str(self.home), PATH=f"{tools}:{os.environ['PATH']}",
                        BMCONHUB_RECORDER=str(tools / "record-publication"),
                        GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_NOSYSTEM="1")

    def invoke(self, name, *args, success=True):
        result = subprocess.run([self.app / f"scripts/{name}.sh", *args], env=self.env,
                                cwd=self.home, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        self.assertNotIn("private-sentinel", result.stderr + result.stdout + self.log())
        return result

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

    def database(self):
        self.cfg["database"] = {"name": "example", "host": "db.example.org",
                                "account_host": "192.0.2.4"}
        self.config.write_text(json.dumps(self.cfg))
        return "--dba-file", self.dba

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
        self.assertFalse(self.state.exists())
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

    def test_database_and_files_round_trip(self):
        args = self.database()
        self.invoke("provision", "--check", *args)
        self.assertFalse(self.state.exists())
        self.assertNotIn("CREATE", self.log())
        self.invoke("provision", *args)
        (self.state / "data/row").touch()
        settings = self.state / "conf/example.json"
        settings.write_text('{"local":true}')
        self.invoke("provision", *args)
        self.assertTrue(json.loads(settings.read_text())["local"])
        self.assertEqual(settings.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.log().count("CREATE DATABASE"), 1)
        self.assertIn("CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci", self.log())
        self.assertIn("TO 'example'@'192.0.2.4'", self.log())
        self.invoke("remove", "--check", *args)
        self.assertTrue((self.state / "data/row").exists())
        self.assertNotIn("DROP", self.log())
        self.invoke("remove", *args)
        self.invoke("remove", *args)
        self.assertFalse(self.state.exists())
        self.assertFalse((self.home / "schema").exists())
        self.assertFalse((self.home / "grant").exists())
        self.assertEqual(self.log().count("DROP DATABASE"), 1)
        self.assertNotIn("DROP USER", self.log())
        self.assertIn("private-sentinel", self.dba.read_text())
        self.invoke("provision", *args)
        self.assertTrue((self.home / "grant").exists())
        self.assertFalse((self.state / "data/row").exists())

    def test_refuses_unknown_login_or_database_owner(self):
        args = self.database()
        absent = self.home / "no-login"
        absent.touch()
        self.invoke("provision", *args, success=False)
        self.assertFalse(self.state.exists())
        self.assertNotIn("CREATE", self.log())
        absent.unlink()
        self.invoke("provision", *args)
        (self.home / "owner").write_text("00")
        self.invoke("remove", *args, success=False)
        self.assertTrue(self.state.exists())
        self.assertNotIn("REVOKE", self.log())

    def test_refuses_unowned_tree_or_redirected_files(self):
        self.state.mkdir(parents=True)
        self.invoke("remove", success=False)
        self.invoke("provision", success=False)
        self.state.rmdir()
        self.state.symlink_to(self.home)
        self.invoke("remove", success=False)
        self.state.unlink()
        self.invoke("provision")
        settings = self.state / "conf/example.json"
        settings.unlink()
        settings.symlink_to(self.dba)
        self.invoke("provision", success=False)
        self.invoke("remove")
        self.assertTrue(self.dba.is_file())
        self.assertEqual(self.log(), "")

    def test_rejects_unsafe_database_and_in_tree_credentials(self):
        self.database()
        self.invoke("provision", "--dba-file", self.state / "dba.cnf", success=False)
        self.dba.chmod(0o644)
        self.invoke("provision", "--dba-file", self.dba, success=False)
        self.dba.chmod(0o600)
        self.cfg["database"]["name"] = "other_db"
        self.config.write_text(json.dumps(self.cfg))
        self.invoke("remove", "--dba-file", self.dba, success=False)
        self.assertEqual(self.log(), "")
