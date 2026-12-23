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
import re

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
    assert {"--protocol=tcp", "--host=db.lab.osoyalce.com", "--port=3306", "--ssl",
            "--ssl-verify-server-cert", "--tls-version=TLSv1.3", f"--ssl-ca={home / 'ca.pem'}"} <= set(args)
    args = [sys.stdin.read().strip()]
    suffix = "-second" if "198.51.100.0/255.255.255.0" in args[0] else ""
    grant = home / ("grant" + suffix)
    login = home / ("verifier" + suffix)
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
elif tool == "mariadb":
    statement = args[0]
    if "FROM information_schema.SCHEMATA" in statement:
        if schema.exists():
            print("utf8mb4\tutf8mb4_unicode_ci")
    elif "SELECT HEX" in statement:
        print(owner.read_text().upper())
    elif statement.startswith("SELECT Host,plugin"):
        for source, tail in (("192.0.2.4", ""), ("198.51.100.0/255.255.255.0", "-second")):
            path = home / ("verifier" + tail)
            if path.exists():
                tls = "" if (home / ("insecure" + tail)).exists() else "ANY"
                print(source, "mysql_native_password", path.read_text(), tls, sep="\t")
        if not (home / "no-login").exists():
            print("%\tmysql_native_password\tforeign\tANY")
    elif statement.startswith(("CREATE USER", "ALTER USER")):
        assert statement.endswith(" REQUIRE SSL;")
        if (home / ("fail-alter" + suffix)).exists():
            sys.exit("secret-diagnostic")
        verifier = statement.split("'")[-2]
        assert re.fullmatch(r"\*[A-F0-9]{40}", verifier)
        assert login.exists() == statement.startswith("ALTER")
        login.write_text(verifier)
    elif statement.startswith("DROP USER"):
        assert not schema.exists() and not grant.exists()
        if (home / ("fail-revoke" + suffix)).exists():
            sys.exit("secret-diagnostic")
        login.unlink()
    elif "FROM mysql.user" in statement:
        assert "ssl_type='ANY'" in statement and "plugin='mysql_native_password'" in statement
        if (login.exists() or not (home / "no-login").exists()) and not (home / ("insecure" + suffix)).exists():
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
        if (home / "fail-drop").exists():
            sys.exit(1)
        assert not grant.exists() and not (home / "grant-second").exists()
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
        self.state = self.home / ".local/share/bmcontainers/example"
        self.dba = self.home / "client.cnf"
        (self.home / "ca.pem").touch()
        self.dba.write_text(f"[client]\npassword=private-sentinel\nssl-ca={self.home / 'ca.pem'}\n")
        self.dba.chmod(0o600)
        tools = self.home / "tools"
        tools.mkdir()
        for name in ("podman", "record-publication", "mariadb", "curl", "ipa", "kubectl"):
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

    def database(self):
        self.cfg["database"] = {"name": "example", "host": "db.lab.osoyalce.com",
                                "account_hosts": ["192.0.2.4", "198.51.100.0/255.255.255.0"]}
        self.config.write_text(json.dumps(self.cfg))
        self.declare({"db": {"type": "mariadb", "vault": "example-db", **self.cfg["database"]}})
        return "--dba-file", self.dba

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
        self.assertEqual(self.dba.stat().st_mode & 0o777, 0o600)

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

    def test_stateless_container_manages_only_credential_delivery(self):
        self.cfg["config"] = None
        self.config.write_text(json.dumps(self.cfg))
        self.declare({"token": {"type": "external", "vault": "issued-token", "namespace": "tools"}})
        vault = self.home / "issued-token"
        vault.write_text("private-sentinel")
        (self.home / "issued-token.desc").write_text("issuer")
        secret = self.home / "secret"

        preview = self.invoke("provision-container", "--check")
        self.assertIn("No persistent container resources", preview.stdout)
        self.assertFalse(secret.exists())
        self.invoke("provision-container")
        delivered = secret.read_bytes()
        self.assertFalse(self.state.exists())
        self.invoke("credentials", "verify")
        self.verify_resources()
        vault.write_text("changed")
        self.verify_resources("Missing or inconsistent delivery")
        failure = self.invoke("credentials", "verify", success=False)
        self.assertIn("Missing or inconsistent delivery", failure.stderr)
        self.assertEqual(secret.read_bytes(), delivered)

        self.invoke("deprovision-container")
        self.invoke("deprovision-container", "--decommission", "--check")
        self.invoke("deprovision-container", "--decommission", answer="no\n", success=False)
        self.assertEqual(secret.read_bytes(), delivered)
        self.invoke("deprovision-container", "--decommission", answer="example\n")
        self.assertFalse(secret.exists())
        self.assertEqual(vault.read_text(), "changed")
        self.assertFalse(self.state.parent.exists())
        self.assertNotIn("mariadb", self.log())

    def test_failed_provider_stops_container_provisioning(self):
        self.declare({"token": {"type": "external", "vault": "issued-token", "namespace": "tools"}})
        (self.home / "ipa-offline").touch()
        failure = self.invoke("provision-container", success=False)
        self.assertIn("ipa operation failed", failure.stderr)
        self.assertFalse((self.home / "secret").exists())
        self.assertFalse(self.state.exists())

    def test_stateless_container_leaves_existing_files_alone_and_refuses_database(self):
        self.cfg["config"] = None
        self.config.write_text(json.dumps(self.cfg))
        self.state.mkdir(parents=True)
        unrelated = self.state / "unrelated"
        unrelated.write_text("keep")
        self.verify_resources()
        self.invoke("deprovision-container")
        self.assertEqual(unrelated.read_text(), "keep")
        self.assertIn("--dba-file", self.invoke("provision-container", "--dba-file", self.dba, success=False).stderr)
        args = self.database()
        failure = self.invoke("provision-container", *args, success=False)
        self.assertIn("database", failure.stderr)
        self.assertEqual(self.log(), "")

    def verify_resources(self, error=None):
        def snapshot():
            return {path: (path.lstat().st_mode, path.lstat().st_ctime_ns)
                    for path in self.home.rglob("*") if path != self.home / "calls"}

        before, log = snapshot(), self.log()
        result = self.invoke("verify-container", success=error is None)
        if error:
            self.assertIn(error, result.stderr)
        self.assertEqual(snapshot(), before)
        calls = self.log()[len(log):].splitlines()
        for call in calls:
            self.assertTrue(call.startswith(("ipa vault-find ", "ipa vault-retrieve ",
                                             "kubectl --namespace tools get ")), call)
        return calls

    def test_verify_database_tree_without_dba_or_mutation(self):
        (self.home / "no-login").touch()
        self.invoke("provision-container", *self.database())
        self.dba.unlink()
        (self.state / "conf/example.json").write_text('{"edited":true}')
        (self.state / "data/row").write_text("keep")
        self.assertTrue(self.verify_resources())
        self.declare({})
        self.verify_resources("exact container database")
        self.database()
        (self.home / "example-db").write_text("changed")
        self.verify_resources("Missing or inconsistent delivery")
        (self.home / "ipa-offline").touch()
        self.verify_resources("ipa operation failed")

    def test_verify_requires_existing_owned_paths(self):
        self.verify_resources("Missing or invalid resource directory")
        self.invoke("provision-container")
        self.verify_resources()
        saved = self.home / "saved"
        for path, missing, redirected in (
            (self.state / "conf/example.json", "configuration", "symlink"),
            (self.state / "conf", "configuration", "symlink"),
            (self.state / "data", "configuration", "symlink"),
            (self.state / ".bmforge-owner", "Unowned", "Unowned"),
            (self.state, "Missing or invalid resource directory", "redirected"),
        ):
            with self.subTest(path=path):
                path.rename(saved)
                self.verify_resources(missing)
                path.symlink_to(saved)
                self.verify_resources(redirected)
                path.unlink()
                saved.rename(path)
        self.cfg["project"] = "Other/example"
        self.config.write_text(json.dumps(self.cfg))
        self.verify_resources("Unowned")

    def test_database_and_files_round_trip(self):
        args = self.database()
        (self.home / "no-login").touch()
        self.invoke("provision-container", "--check", *args)
        self.assertFalse(self.state.exists())
        self.assertNotIn("CREATE", self.log())
        self.invoke("provision-container", *args)
        (self.state / "data/row").touch()
        settings = self.state / "conf/example.json"
        settings.write_text('{"local":true}')
        self.invoke("provision-container", *args)
        self.assertTrue(json.loads(settings.read_text())["local"])
        self.assertEqual(settings.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.log().count("CREATE DATABASE"), 1)
        self.assertIn("CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci", self.log())
        self.assertIn("TO 'example'@'192.0.2.4'", self.log())
        self.assertIn("TO 'example'@'198.51.100.0/255.255.255.0'", self.log())
        self.assertTrue((self.home / "grant-second").exists())
        self.invoke("deprovision-container", "--check", *args)
        self.assertTrue((self.state / "data/row").exists())
        self.assertNotIn("DROP", self.log())
        self.invoke("deprovision-container", *args)
        self.invoke("deprovision-container", *args)
        self.assertFalse(self.state.exists())
        self.assertFalse((self.home / "schema").exists())
        self.assertFalse((self.home / "grant").exists())
        self.assertEqual(self.log().count("DROP DATABASE"), 1)
        self.assertNotIn("DROP USER", self.log())
        self.assertIn("private-sentinel", self.dba.read_text())
        self.invoke("provision-container", *args)
        self.assertTrue((self.home / "grant").exists())
        self.assertFalse((self.state / "data/row").exists())

    def test_source_validation_and_manifest_agreement_before_changes(self):
        args = self.database()
        for hosts in ([], "%", ["%"], ["192.0.2.%"], ["0.0.0.0/0.0.0.0"],
                      ["192.0.2.0/24"], ["192.0.2.1/255.255.255.0"], ["bad"],
                      ["192.0.2.4"] * 2, ["192.0.2.4", "192.0.2.0/255.255.255.0"]):
            db = dict(self.cfg["database"], account_hosts=hosts)
            self.config.write_text(json.dumps(dict(self.cfg, database=db)))
            self.declare({"db": {"type": "mariadb", "vault": "example-db", **db}})
            self.invoke("provision-container", *args, success=False)
            self.invoke("credentials", "provision", *args, success=False)
        self.database()
        self.declare({"db": {"type": "mariadb", "vault": "example-db",
                             **self.cfg["database"], "account_hosts": ["192.0.2.4"]}})
        failure = self.invoke("provision-container", *args, success=False)
        self.assertIn("Declare the exact container database login", failure.stderr)
        self.assertNotIn("ipa ", self.log())
        self.assertNotIn("CREATE", self.log())
        self.assertFalse(self.state.exists())

    def test_missing_ca_and_insecure_second_account_stop_grants(self):
        args = self.database()
        (self.home / "ca.pem").unlink()
        self.invoke("provision-container", "--check", *args, success=False)
        self.invoke("provision-container", *args, success=False)
        self.assertEqual(self.log(), "")
        (self.home / "ca.pem").touch()
        (self.home / "no-login").touch()
        self.invoke("provision-container", *args)
        self.invoke("deprovision-container", *args)
        (self.home / "insecure-second").touch()
        before = self.log()
        failure = self.invoke("provision-container", *args, success=False)
        self.assertIn("TLS policy", failure.stderr)
        self.assertNotIn("CREATE", self.log()[len(before):])
        self.assertNotIn("GRANT", self.log()[len(before):])

    def test_split_rotation_recovery_and_partial_revocation(self):
        args = self.database()
        (self.home / "no-login").touch()
        self.invoke("provision-container", *args)
        vault = self.home / "example-db"
        target = self.home / ".config/bmcredentials/example/db/value"
        first, second = self.home / "verifier", self.home / "verifier-second"
        original = vault.read_bytes()
        self.assertEqual(first.read_bytes(), second.read_bytes())
        self.cfg["database"]["account_hosts"].reverse()
        self.config.write_text(json.dumps(self.cfg))
        self.invoke("provision-container", *args)
        rotate = ("credentials", "rotate", "--key", "db", *args)
        failure = self.home / "fail-alter-second"
        failure.touch()
        self.invoke(*rotate, answer="example\n", success=False)
        self.assertNotEqual(first.read_bytes(), second.read_bytes())
        self.assertEqual(target.read_bytes(), original)
        old, new = vault.read_bytes().splitlines()
        self.assertEqual(old, original)
        failure.unlink()
        self.invoke("credentials", "provision", "--check", *args)
        self.assertNotEqual(first.read_bytes(), second.read_bytes())
        self.invoke("credentials", "provision", *args)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        self.assertEqual(vault.read_bytes(), new)
        self.assertEqual(target.read_bytes(), new)
        revoke = ("deprovision-container", "--decommission", *args)
        failure = self.home / "fail-revoke-second"
        failure.touch()
        self.invoke(*revoke, answer="example\n", success=False)
        self.assertFalse(first.exists())
        self.assertTrue(second.exists())
        self.assertTrue(vault.exists())
        self.assertTrue(target.exists())
        failure.unlink()
        self.invoke(*revoke, answer="example\n")
        self.assertFalse(second.exists())
        self.assertFalse(vault.exists())

    def test_rejects_second_account_drift_before_mutation(self):
        args = self.database()
        (self.home / "no-login").touch()
        self.invoke("provision-container", *args)
        insecure = self.home / "insecure-second"
        insecure.touch()
        failure = self.invoke("credentials", "rotate", "--key", "db", *args, answer="example\n", success=False)
        self.assertIn("TLS policy", failure.stderr)
        insecure.unlink()
        (self.home / "verifier-second").write_text("foreign")
        self.invoke("deprovision-container", "--decommission", *args, answer="example\n", success=False)
        self.assertNotIn("ALTER USER", self.log())
        self.assertNotIn("REVOKE", self.log())
        self.assertEqual(self.log().count("ipa vault-archive"), 1)

    def test_refuses_unknown_login_or_database_owner(self):
        args = self.database()
        failure = self.invoke("provision-container", *args, success=False)
        self.assertIn("Unexpected source", failure.stderr)
        self.assertFalse(self.state.exists())
        self.assertNotIn("CREATE", self.log())
        (self.home / "no-login").touch()
        self.invoke("provision-container", *args)
        (self.home / "owner").write_text("00")
        self.invoke("deprovision-container", *args, success=False)
        self.assertTrue(self.state.exists())
        self.assertNotIn("REVOKE", self.log())

    def test_refuses_unowned_tree_or_redirected_files(self):
        self.state.mkdir(parents=True)
        self.invoke("deprovision-container", success=False)
        self.invoke("provision-container", success=False)
        self.state.rmdir()
        self.state.symlink_to(self.home)
        self.invoke("deprovision-container", success=False)
        self.state.unlink()
        self.invoke("provision-container")
        settings = self.state / "conf/example.json"
        settings.unlink()
        settings.symlink_to(self.dba)
        self.invoke("provision-container", success=False)
        self.invoke("deprovision-container")
        self.assertTrue(self.dba.is_file())
        self.assertEqual(self.log(), "")

    def test_rejects_unsafe_database_and_in_tree_credentials(self):
        self.database()
        self.invoke("provision-container", "--dba-file", self.state / "dba.cnf", success=False)
        self.dba.chmod(0o644)
        self.invoke("provision-container", "--dba-file", self.dba, success=False)
        self.dba.chmod(0o600)
        self.cfg["database"]["name"] = "other_db"
        self.config.write_text(json.dumps(self.cfg))
        self.invoke("deprovision-container", "--dba-file", self.dba, success=False)
        self.assertEqual(self.log(), "")

    def test_decommission_after_deprovision_checks_both_owners_and_confirmation(self):
        args = self.database()
        (self.home / "no-login").touch()
        vault = self.home / "example-db"
        target = self.home / ".config/bmcredentials/example/db/value"
        self.invoke("provision-container", "--check", *args)
        self.assertFalse(self.state.exists())
        self.assertFalse(vault.exists())
        self.assertFalse(target.exists())
        self.assertNotIn("CREATE", self.log())
        self.invoke("provision-container", *args)
        original = vault.read_text()
        self.assertEqual(target.read_text(), original)
        self.assertEqual(target.stat().st_mode & 0o777, 0o600)
        self.invoke("provision-container", *args)
        self.assertEqual(self.log().count("CREATE USER"), 2)
        self.assertEqual(self.log().count("ipa vault-archive"), 1)
        self.invoke("credentials", "verify")
        self.invoke("publish-container", TAG, "--decommission", success=False)
        self.invoke("provision-container", "--decommission", success=False)
        self.assertFalse((self.app / "scripts/install.py").exists())
        revoke = ("--decommission", *args)
        preview = self.invoke("deprovision-container", "--check", *revoke)
        for word in ("REVOKE", "DROP DATABASE", "example-db", "192.0.2.4", str(self.state)):
            self.assertIn(word, preview.stdout)
        self.invoke("deprovision-container", *revoke, answer="other\n", success=False)
        self.invoke("deprovision-container", *revoke, success=False)
        self.assertTrue(self.state.exists())
        self.assertNotIn("DROP", self.log())
        self.assertNotIn("vault-del", self.log())
        outage = self.home / "ipa-offline"
        outage.touch()
        self.invoke("deprovision-container", *revoke, answer="example\n", success=False)
        self.assertTrue(self.state.exists())
        self.invoke("deprovision-container", *args)
        self.assertFalse(self.state.exists())
        self.assertFalse((self.home / "schema").exists())
        self.assertTrue((self.home / "verifier").exists())
        self.assertEqual(target.read_text(), original)
        outage.unlink()
        self.invoke("provision-container", *args)
        self.assertEqual(vault.read_text(), original)
        self.invoke("deprovision-container", *args)
        self.invoke("deprovision-container", *revoke, answer="example\n")
        self.invoke("deprovision-container", *revoke, answer="example\n")
        self.assertEqual(self.log().count("DROP USER"), 2)
        self.assertEqual(self.log().count("vault-del"), 1)
        self.assertFalse(target.exists())
        self.assertFalse(vault.exists())
        self.assertTrue(self.dba.exists())
        self.assertNotIn(original, self.log() + preview.stdout + preview.stderr)

    def test_failed_schema_cleanup_never_revokes_credentials(self):
        args = self.database()
        (self.home / "no-login").touch()
        self.invoke("provision-container", *args)
        failure = self.home / "fail-drop"
        failure.touch()
        self.invoke("deprovision-container", "--decommission", *args, answer="example\n", success=False)
        self.assertTrue(self.state.exists())
        self.assertTrue((self.home / "example-db").exists())
        self.assertTrue((self.home / "verifier").exists())
        self.assertNotIn("DROP USER", self.log())
        self.assertNotIn("vault-del", self.log())
        failure.unlink()
        self.invoke("deprovision-container", "--decommission", *args, answer="example\n")
        self.assertFalse(self.state.exists())
        self.assertFalse((self.home / "example-db").exists())

    def test_interrupted_rotation_keeps_a_recoverable_login(self):
        args = self.database()
        (self.home / "no-login").touch()
        self.invoke("provision-container", *args)
        secret = self.home / "example-db"
        original = secret.read_bytes()
        failure = self.home / "fail-alter"
        failure.touch()
        self.invoke("credentials", "rotate", "--key", "db", *args, answer="example\n", success=False)
        failure.unlink()
        self.invoke("credentials", "verify", success=False)
        self.invoke("credentials", "provision", *args)
        self.assertEqual(secret.read_bytes(), original)
        self.invoke("credentials", "rotate", "--key", "db", *args, answer="example\n")
        self.assertNotEqual(secret.read_bytes(), original)
        self.invoke("credentials", "verify")
        self.invoke("deprovision-container", "--decommission", *args, answer="example\n")
        self.assertFalse(secret.exists())

    def test_refuses_unowned_or_mismatched_credentials_before_data_loss(self):
        args = self.database()
        self.invoke("provision-container", *args, success=False)
        self.assertFalse((self.home / "example-db").exists())
        (self.home / "no-login").touch()
        self.invoke("provision-container", *args)
        (self.home / "example-db.desc").write_text("another owner")
        self.invoke("deprovision-container", "--decommission", *args, answer="example\n", success=False)
        self.assertTrue((self.home / "schema").exists())
        self.assertNotIn("DROP", self.log())
        self.assertNotIn("vault-del", self.log())
        self.declare({})
        self.invoke("deprovision-container", *args, success=False)
        self.assertTrue(self.state.exists())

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
        self.invoke("provision-container", "--check")
        self.assertFalse(secret.exists())
        self.invoke("provision-container")
        self.invoke("provision-container")
        self.assertEqual(self.log().count("tools create"), 1)
        self.invoke("credentials", "verify")
        self.invoke("credentials", "rotate", "--key", "token", success=False)
        original = secret.read_text()
        obj = json.loads(original)
        obj["metadata"]["annotations"].clear()
        secret.write_text(json.dumps(obj))
        self.invoke("deprovision-container", "--decommission", answer="example\n", success=False)
        self.assertTrue(self.state.exists())
        secret.write_text(original)
        self.invoke("deprovision-container")
        self.assertTrue(secret.exists())
        self.invoke("deprovision-container", "--decommission", answer="example\n")
        self.assertFalse(secret.exists())
        self.assertTrue(vault.exists())
        self.assertNotIn("vault-del", self.log())

    def test_rejects_literal_values_and_duplicate_keys(self):
        self.declare({"api": {"type": "secret", "vault": "api", "value": "private-sentinel"}})
        self.invoke("credentials", "provision", success=False)
        self.credentials.write_text('{"credentials":{}, "project":"example", "credentials":{}}')
        self.invoke("credentials", "verify", success=False)
        self.assertEqual(self.log(), "")
