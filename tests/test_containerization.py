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
    args = [sys.stdin.read().strip()]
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
elif tool in ("kubectl", "k3s", "helm"):
    sys.exit("Unexpected infrastructure operation")
elif tool == "curl":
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
    elif statement.startswith("SELECT plugin"):
        if (home / "verifier").exists():
            print("mysql_native_password\t" + (home / "verifier").read_text())
        elif not (home / "no-login").exists():
            print("foreign")
    elif statement.startswith(("CREATE USER", "ALTER USER")):
        if (home / "fail-alter").exists():
            sys.exit("secret-diagnostic")
        verifier = statement.split("'")[-2]
        assert re.fullmatch(r"\*[A-F0-9]{40}", verifier)
        if statement.startswith("CREATE"):
            (home / "no-login").unlink()
        (home / "verifier").write_text(verifier)
    elif statement.startswith("DROP USER"):
        assert not schema.exists() and not grant.exists()
        (home / "no-login").touch()
        (home / "verifier").unlink()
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
        if (home / "fail-drop").exists():
            sys.exit(1)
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
        shutil.copytree(ROOT / "components/templates/credentials", self.app, dirs_exist_ok=True)
        for name in ("install.py", "install.sh", "upgrade.sh", "uninstall.sh"):
            shutil.copy2(ROOT / "templates/project/scripts" / name, self.app / "scripts")
        for name in ("scripts/install.py", "scripts/credentials.py", "credentials.json"):
            path = self.app / name
            path.write_text(path.read_text().replace("__PROJECT_NAME__", "Example")
                            .replace("__PROJECT_SLUG__", "example")
                            .replace("DEPLOYMENT_READY = False", "DEPLOYMENT_READY = True")
                            .replace('INSTALLATION_PROFILE = "native"', 'INSTALLATION_PROFILE = "container"'))
        # Keep test delivery inside the fixture even when run by root.
        helper = self.app / "scripts/credentials.py"
        helper.write_text(helper.read_text().replace('if os.geteuid() == 0', 'if False'))
        self.credentials = self.app / "credentials.json"
        self.config = self.app / "container.json"
        self.cfg = json.loads(self.config.read_text())
        self.cfg.update(config={}, data=True)
        self.config.write_text(json.dumps(self.cfg))
        self.state = self.home / ".local/share/bmcontainers/example"
        self.dba = self.home / "client.cnf"
        self.dba.write_text("[client]\npassword=private-sentinel\n")
        self.dba.chmod(0o600)
        tools = self.home / "tools"
        tools.mkdir()
        for name in ("podman", "record-publication", "mariadb", "curl", "ipa", "kubectl", "k3s", "helm"):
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
        self.assertNotRegex(self.log(), r"(?m)^(kubectl|k3s|helm)\b")
        return result

    def declare(self, entries, deliveries=None):
        manifest = {"project": "example", "credentials": entries}
        if deliveries is not None:
            manifest["deliveries"] = deliveries
        self.credentials.write_text(json.dumps(manifest))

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
        self.declare({"db": {"type": "mariadb", "vault": "example-db", **self.cfg["database"]}},
                     {"database": {"type": "files", "fields": {"password": "db"}}})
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
        self.assertNotIn("ipa ", log)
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
        self.invoke("uninstall", "--check", *args)
        self.assertTrue((self.state / "data/row").exists())
        self.assertNotIn("DROP", self.log())
        self.invoke("uninstall", *args)
        self.invoke("uninstall", *args)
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
        self.invoke("uninstall", *args, success=False)
        self.assertTrue(self.state.exists())
        self.assertNotIn("REVOKE", self.log())

    def test_refuses_unowned_tree_or_redirected_files(self):
        self.state.mkdir(parents=True)
        self.invoke("uninstall", success=False)
        self.invoke("provision", success=False)
        self.state.rmdir()
        self.state.symlink_to(self.home)
        self.invoke("uninstall", success=False)
        self.state.unlink()
        self.invoke("provision")
        settings = self.state / "conf/example.json"
        settings.unlink()
        settings.symlink_to(self.dba)
        self.invoke("provision", success=False)
        self.invoke("uninstall")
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
        self.invoke("uninstall", "--dba-file", self.dba, success=False)
        self.assertEqual(self.log(), "")

    def test_decommission_after_uninstall_checks_both_owners_and_confirmation(self):
        args = self.database()
        (self.home / "no-login").touch()
        vault = self.home / "example-db"
        target = self.home / ".config/bmcredentials/example/db/value"
        self.invoke("install", "--check", *args)
        self.assertFalse(self.state.exists())
        self.assertFalse(vault.exists())
        self.assertFalse(target.exists())
        self.assertNotIn("CREATE", self.log())
        self.invoke("install", *args)
        original = vault.read_text()
        self.assertFalse(target.exists())
        self.invoke("install", *args)
        self.assertEqual(self.log().count("CREATE USER"), 1)
        self.assertEqual(self.log().count("ipa vault-archive"), 1)
        self.invoke("upgrade")
        self.invoke("upgrade", "--decommission", success=False)
        self.invoke("install", "--decommission", success=False)
        self.assertFalse((self.app / "scripts/remove.sh").exists())
        revoke = ("--decommission", *args)
        preview = self.invoke("uninstall", "--check", *revoke)
        for word in ("REVOKE", "DROP DATABASE", "example-db", "192.0.2.4", str(self.state)):
            self.assertIn(word, preview.stdout)
        self.invoke("uninstall", *revoke, answer="other\n", success=False)
        self.invoke("uninstall", *revoke, success=False)
        self.assertTrue(self.state.exists())
        self.assertNotIn("DROP", self.log())
        self.assertNotIn("vault-del", self.log())
        outage = self.home / "ipa-offline"
        outage.touch()
        self.invoke("uninstall", *revoke, answer="example\n", success=False)
        self.assertTrue(self.state.exists())
        self.invoke("uninstall", *args)
        self.assertFalse(self.state.exists())
        self.assertFalse((self.home / "schema").exists())
        self.assertTrue((self.home / "verifier").exists())
        self.assertEqual(vault.read_text(), original)
        outage.unlink()
        self.invoke("install", *args)
        self.assertEqual(vault.read_text(), original)
        self.invoke("uninstall", *args)
        self.invoke("uninstall", *revoke, answer="example\n")
        self.invoke("uninstall", *revoke, answer="example\n")
        self.assertEqual(self.log().count("DROP USER"), 1)
        self.assertEqual(self.log().count("vault-del"), 1)
        self.assertFalse(target.exists())
        self.assertFalse(vault.exists())
        self.assertTrue(self.dba.exists())
        self.assertNotIn(original, self.log() + preview.stdout + preview.stderr)

    def test_failed_schema_cleanup_never_revokes_credentials(self):
        args = self.database()
        (self.home / "no-login").touch()
        self.invoke("install", *args)
        failure = self.home / "fail-drop"
        failure.touch()
        self.invoke("uninstall", "--decommission", *args, answer="example\n", success=False)
        self.assertTrue(self.state.exists())
        self.assertTrue((self.home / "example-db").exists())
        self.assertTrue((self.home / "verifier").exists())
        self.assertNotIn("DROP USER", self.log())
        self.assertNotIn("vault-del", self.log())
        failure.unlink()
        self.invoke("uninstall", "--decommission", *args, answer="example\n")
        self.assertFalse(self.state.exists())
        self.assertFalse((self.home / "example-db").exists())

    def test_interrupted_rotation_keeps_a_recoverable_login(self):
        args = self.database()
        (self.home / "no-login").touch()
        self.invoke("install", *args)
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
        self.invoke("uninstall", "--decommission", *args, answer="example\n")
        self.assertFalse(secret.exists())

    def test_refuses_unowned_or_mismatched_credentials_before_data_loss(self):
        args = self.database()
        self.invoke("install", *args, success=False)
        self.assertFalse((self.home / "example-db").exists())
        (self.home / "no-login").touch()
        self.invoke("install", *args)
        (self.home / "example-db.desc").write_text("another owner")
        self.invoke("uninstall", "--decommission", *args, answer="example\n", success=False)
        self.assertTrue((self.home / "schema").exists())
        self.assertNotIn("DROP", self.log())
        self.assertNotIn("vault-del", self.log())
        self.declare({})
        self.invoke("uninstall", *args, success=False)
        self.assertTrue(self.state.exists())

    def test_explicit_rotation_and_single_key_revocation(self):
        self.declare({"api": {"type": "secret", "vault": "example-api"}})
        self.invoke("credentials", "provision")
        vault = self.home / "example-api"
        value = vault.read_text()
        local = self.home / ".config/bmcredentials/example/api/value"
        self.assertEqual(local.stat().st_mode & 0o777, 0o600)
        self.assertEqual(local.read_text(), value)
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

    def test_stateless_relay_requires_only_baseline_and_does_not_operate_delivery(self):
        # Operate from the core scaffold without an image recipe, workload or container helper.
        installer = self.app / "scripts/install.py"
        installer.write_text(installer.read_text().replace('INSTALLATION_PROFILE = "container"',
                                                          'INSTALLATION_PROFILE = "credentials-only"'))
        (self.app / "scripts/container_tool.py").unlink()
        self.config.unlink()
        fixture = json.loads((ROOT / "skills/bmforge-credentials/examples/relay.json").read_text())
        entries, groups = fixture["credentials"], fixture["deliveries"]
        for key, source in entries.items():
            vault = self.home / source["vault"]
            vault.write_text("private-sentinel-" + key)
            vault.with_suffix(".desc").write_text("issuer")
        # A separately owned generated credential exercises delayed decommission.
        entries["signing"] = {"type": "secret", "vault": "example-signing"}
        groups["application"] = {"type": "files", "fields": {"key": "signing"}}
        self.declare(entries, groups)
        secret = self.home / "example-signing"
        preview = self.invoke("install", "--check")
        self.assertIn("gmail/msmtprc from gmail", preview.stdout)
        for name in ("primary", "backup"):
            self.assertIn(f"{name}/tls.crt from {name}-cert", preview.stdout)
            self.assertIn(f"{name}/tls.key from {name}-key", preview.stdout)
        self.assertFalse(secret.exists())
        self.invoke("install", "--dba-file", self.dba, success=False)
        self.invoke("install")
        original = secret.read_text()
        self.invoke("install")
        self.assertEqual(self.log().count("ipa vault-archive"), 1)
        self.assertEqual(self.log().count("ipa vault-add"), 1)
        result = self.invoke("upgrade")
        self.assertIn("Infrastructure owns delivery", result.stdout)
        self.assertNotIn("ready", self.invoke("credentials", "status").stdout)
        missing = self.home / "relay-primary-key.desc"
        missing.unlink()
        self.invoke("upgrade", success=False)
        missing.write_text("issuer")
        (self.home / "ipa-offline").touch()
        self.invoke("uninstall")
        self.assertEqual(secret.read_text(), original)
        (self.home / "ipa-offline").unlink()
        self.invoke("install")
        self.assertEqual(original, secret.read_text())
        self.invoke("uninstall")
        self.invoke("uninstall", "--decommission", "--check")
        self.invoke("uninstall", "--decommission", answer="cancel\n", success=False)
        self.assertTrue(secret.exists())
        self.invoke("uninstall", "--decommission", answer="example\n")
        self.invoke("uninstall", "--decommission", answer="example\n")
        self.assertFalse(secret.exists())
        self.assertEqual(self.log().count("ipa vault-del"), 1)
        for key, source in entries.items():
            if source["type"] == "external":
                self.assertEqual((self.home / source["vault"]).read_text(), "private-sentinel-" + key)
        self.assertFalse(self.state.exists())
        self.assertFalse((self.home / ".config").exists())
        self.assertNotIn(original, self.log())
        self.assertNotIn("mariadb", self.log())
        self.assertNotIn("podman", self.log())

    def test_delivery_contract_is_validated_before_provider_access(self):
        entries = {"cert": {"type": "external", "vault": "chain"},
                   "key": {"type": "external", "vault": "key"}}
        for group in ({"type": "tls", "fields": {"tls.crt": "cert"}},
                      {"type": "tls", "fields": {"tls.crt": "cert", "tls.key": "cert"}},
                      {"type": "tls", "fields": {"tls.crt": "cert", "tls.key": "missing"}},
                      {"type": "files", "fields": {"../token": "cert", "key": "key"}},
                      {"type": "files", "fields": {"cert": "cert", "key": "key"}, "namespace": "test"},
                      {"type": "files", "fields": {"cert": "cert"}},
                      {"type": "files", "fields": {}}, {"type": "unknown", "fields": {}}):
            with self.subTest(group=group):
                self.declare(entries, {"server": group})
                self.invoke("install", success=False)
        self.declare({"token": {"type": "external", "vault": "issued-token", "namespace": "tools"}})
        self.invoke("credentials", "provision", success=False)
        self.declare(entries)
        self.invoke("install", success=False)
        self.assertEqual(self.log(), "")
        self.assertFalse(self.state.exists())

    def test_container_rejects_unselected_login_before_provisioning_or_cleanup(self):
        self.database()
        self.cfg["database"] = None
        self.config.write_text(json.dumps(self.cfg))
        self.invoke("install", success=False)
        self.invoke("uninstall", "--decommission", answer="example\n", success=False)
        self.assertEqual(self.log(), "")
        self.assertFalse(self.state.exists())

    def test_native_external_revocation_removes_only_private_copy(self):
        self.declare({"token": {"type": "external", "vault": "issued-token"}})
        vault = self.home / "issued-token"
        vault.write_text("private-sentinel")
        (self.home / "issued-token.desc").write_text("issuer")
        self.invoke("credentials", "provision")
        local = self.home / ".config/bmcredentials/example/token/value"
        self.assertEqual(local.read_bytes(), vault.read_bytes())
        self.invoke("credentials", "rotate", "--key", "token", success=False)
        self.invoke("credentials", "revoke", "--key", "token", answer="example\n")
        self.assertFalse(local.exists())
        self.assertTrue(vault.exists())
        self.assertNotIn("vault-del", self.log())

    def test_resource_selection_requires_explicit_types_and_matching_ownership(self):
        for config, data in ((False, False), (None, "false"), (None, 1)):
            self.config.write_text(json.dumps(dict(self.cfg, config=config, data=data)))
            self.invoke("install", success=False)
            self.assertFalse(self.state.exists())
        self.config.write_text(json.dumps(self.cfg))
        self.invoke("install")
        self.config.write_text(json.dumps(dict(self.cfg, data=False)))
        self.invoke("uninstall", success=False)
        self.assertTrue((self.state / "data").is_dir())

    def test_recipe_provisions_only_declared_resources(self):
        for config, data in ((None, False), ({}, False), (None, True)):
            with self.subTest(config=config, data=data):
                self.cfg.update(config=config, data=data)
                self.config.write_text(json.dumps(self.cfg))
                self.invoke("provision", "--check")
                self.assertFalse(self.state.exists())
                self.invoke("install")
                self.invoke("upgrade")
                self.assertEqual(self.state.exists(), config is not None or data)
                self.assertEqual((self.state / "conf/example.json").exists(), config is not None)
                self.assertEqual((self.state / "data").exists(), data)
                self.invoke("uninstall")
                self.assertFalse(self.state.exists())
        self.cfg.update(data=False, config=None)
        args = self.database()
        (self.home / "no-login").touch()
        self.invoke("install", *args)
        self.assertTrue((self.home / "schema").exists())
        self.assertFalse(self.state.exists())
        self.invoke("upgrade")
        self.invoke("uninstall", "--decommission", *args, answer="example\n")
        self.assertFalse((self.home / "schema").exists())
        self.assertFalse((self.home / "verifier").exists())

    def test_rejects_literal_values_and_duplicate_keys(self):
        self.declare({"api": {"type": "secret", "vault": "api", "value": "private-sentinel"}})
        self.invoke("credentials", "provision", success=False)
        self.credentials.write_text('{"credentials":{}, "project":"example", "credentials":{}}')
        self.invoke("credentials", "verify", success=False)
        self.assertEqual(self.log(), "")
