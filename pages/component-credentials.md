---
title: Application Credentials
lang: en
locale: en-US
language_name: English
component_id: "bmforge.credentials"
spec_version: "0.2.0"
spec_status: "draft"
translation_key: bmforge-component-credentials
---

**Every new project declares its credential requirements.** An empty declaration
needs no network service. An authorized operator provisions credentials using
Kerberos and FreeIPA Vault. The application reads only the delivered files.
Neither startup nor ordinary uninstall needs a Vault connection.

## Manifest and ownership

Bootstrap creates `credentials.json` and the project-owned scripts from
`components/templates/credentials/`. Keep the manifest with the source
checkout so credentials can be retired even after the installed copy is gone.
Use the same project, realm and resource owner on repeat runs.
Use a separate manifest and unique vault names for each environment and role.
Never give a client the server's manifest or a provisioner keytab.

```json
{
  "project": "example",
  "credentials": {
    "database": {
      "type": "mariadb", "vault": "example-prod-db",
      "name": "example", "host": "db.example.org", "account_host": "192.0.2.4"
    },
    "signing": {"type": "secret", "vault": "example-prod-signing"},
    "token": {"type": "external", "vault": "example-prod-token"}
  }
}
```

Use unique lowercase keys. Never put values, inline passwords, arbitrary
commands or administrator credentials in the manifest. The installer rejects
duplicate keys, repeated vaults, conflicting database logins and unknown fields.

| Type | Provisioning | Confirmed revocation |
| --- | --- | --- |
| `secret` | Generate a random 256-bit application secret once and reuse its vault | Remove any private native copy and the dedicated vault |
| `mariadb` | Generate or reuse a password and create or validate the exact dedicated account | Drop the verified login after schema cleanup, then remove any private native copy and the vault |
| `external` | Retrieve a pre-staged issuer-owned secret such as an API token, certificate, SSH key, registry credential or service keytab | Remove only a private native copy. The issuer retains the source and handles revocation |

An application-owned principal, certificate or token requires an explicit
issuer operation and verification in the consuming project. Do not classify
it as external merely to skip that work. Destroying a copy cannot invalidate
an issued credential. Never remove shared accounts, CA keys, registry
publisher credentials, the DBA's login or the Kerberos identity used to provision.

## Provisioning and delivery

Use an enrolled Linux provisioner with an existing ticket in the intended
realm and an operational Key Recovery Authority. Use one standard vault per
secret in FreeIPA's shared container. Restrict vault access to the responsible
provisioner. Standard vault members can archive as well as retrieve.
Use a vault-specific ownership description bound to the project, key and
declaration. Refuse an unrelated vault, unexpected type or empty secret.
Review [FreeIPA vault types and permissions](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/working_with_vaults_in_identity_management/vaults-in-idm)
before authorizing access.

- Native provisioning as root writes `/etc/<project>/credentials/<key>/value`.
  An unprivileged owner uses `~/.config/bmcredentials/<project>/<key>/value`.
  Use private directories (0700) and atomic files (0600). Provide the
  service with only its own file through the service manager or run as
  the intended credential owner. Keep all copies outside managed data trees.
- For container workloads, declare required files in `deliveries`. The
  provisioner checks Vault sources without staging any private copies.
  Infrastructure owns every deployed copy throughout its lifetime.
- Use `--dba-file /absolute/path/to/client.cnf` for login management.
  The operator owns this mode 0600 file with TLS CA and DBA access. The
  dedicated login uses MariaDB's `mysql_native_password` format. The
  provisioner checks the exact account and verifier before reuse, rotation
  or deletion. Refuse unverified accounts. Database creation, grants and
  schema removal belong to the application's resource provisioning code.
- Keep all values out of arguments, logs, images, build contexts, diagnostics,
  CMDB and version control. CMDB may inventory non-secret ownership and
  expiry metadata. Never import BMForge at runtime.

## Declaring files for infrastructure

Omit `deliveries` for native private files or an empty credential manifest.
For a container with credentials, supply a nonempty map of logical groups.
Each field maps a required filename to one key in `credentials`. The pinned
`examples/relay.json` includes a Gmail configuration and separate primary
and backup TLS pairs. A single listener can use this smaller declaration.

```json
{
  "project": "relay",
  "credentials": {
    "gmail": {"type": "external", "vault": "relay-gmail-config"},
    "cert": {"type": "external", "vault": "relay-chain"},
    "key": {"type": "external", "vault": "relay-key"}
  },
  "deliveries": {
    "mail": {"type": "files", "fields": {"msmtprc": "gmail"}},
    "listener": {"type": "tls", "fields": {"tls.crt": "cert", "tls.key": "key"}}
  }
}
```

Use lowercase group names starting with a letter. Use plain filenames
without paths. Every source must be referenced. A `files` group accepts
one or more named fields. A `tls` group requires exactly `tls.crt` and
`tls.key` from distinct issuer-managed sources. The declaration identifies
the files a consumer needs. It grants no authority over their placement.

Infrastructure maps these groups to the intended workloads. On K3s it
owns the namespace, Secret names, `Opaque` or `kubernetes.io/tls` type,
access policy and read-only mounts. It checks certificate and key pairing,
installs each pair together, verifies the effective delivery after changes
and retires deployed copies. A source rotation or deletion leaves existing
copies untouched until infrastructure reconciles them. Coordinate both
steps with the operator. Never give application scripts or the running
workload a cluster client, API permissions or the provisioner's ticket.

## Operator commands

Run from the source checkout. Supply the DBA option for affected accounts.

```sh
scripts/credentials.sh status
scripts/credentials.sh provision --check --dba-file /private/client.cnf
scripts/credentials.sh provision --dba-file /private/client.cnf
scripts/credentials.sh verify
scripts/credentials.sh rotate --key signing --check
scripts/credentials.sh revoke --key signing --check
scripts/uninstall.sh --decommission --check --dba-file /private/client.cnf
```

`status` reports source presence. `verify` fails on missing or unreadable
sources. Native checks also compare the private file with its source.
For infrastructure delivery, these commands validate the declaration and
Vault sources only. A successful check makes no claim about mounts, TLS
validity or application readiness. The application exposes a functional
health check. Infrastructure tests it against the deployed workload.

Provision creates missing owned sources, verifies issuer inputs and
reconciles native files. Upgrade verifies without rotation. Rotate and
revoke require a single key and explicit project-name confirmation.
Use `--check` to preview
without confirmation or writes. Revoke only after stopping consumers and
removing dependent grants. Reissue external credentials with their issuer.

[Uninstall]({{ site.baseurl }}{% link pages/component-installation.md %})
destroys the owned application data and preserves all credentials. Explicit
decommission preflights ownership, requests confirmation, removes owned
resources and revokes credentials last. Missing owned resources are already
removed. Keep the original manifest until this succeeds. These systems have
no shared transaction. On failure stop, inspect the vault, login and delivery
independently and reconcile the failed step before retrying. Never rotate
automatically to cover an access failure.

For a MariaDB rotation, Vault temporarily holds both candidates until the
login change succeeds. If interrupted, run `provision --key database --check`
with the DBA option, then provision that key. Only the candidate matching
the current server verifier can be retained. A mismatch requires operator
inspection. Never run competing operations on the same credentials.

## Approved runtime modules

Python 3.10+ on Linux with `argparse`, `hashlib`, `json`, `os`,
`pathlib`, `re`, `secrets`, `subprocess`, `sys` and `tempfile`. Use POSIX sh
and dirname. Require `ipa` and `mariadb` only for operations using
the corresponding system. Keep the literal `bmforge.credentials` 0.2.0
marker in the project helper. No daemon, runtime vault client or Python
package installation is required.

## Acceptance checks

1. Bootstrap the five core skills offline. Verify the pin, manifest and
   executable wrapper. Check an empty manifest without any lab tools.
2. Provision twice. Verify identical vault contents and account, private
   delivery, targeted rotation and redacted failures. Refuse ownership
   mismatches and unsafe paths before mutation.
3. Preview both removal modes and reject missing or wrong confirmation.
   Uninstall while Vault is unavailable. Reinstall using the same login.
   Decommission after uninstall and repeat safely. Preserve external sources.
4. Exercise the relay example with the five core skills. Reject unknown
   sources, incomplete TLS pairs and cluster settings before provider access.
   Provision twice, verify on upgrade and fail with a missing source.
   Uninstall offline, reinstall with the original credentials, uninstall again
   and repeat delayed decommission. Assert no local resource tree, staged
   credentials or cluster calls, including during revocation.
5. In a separately authorized disposable environment, check authentication
   and issuer revocation. Infrastructure verifies the mounted files, TLS
   identity, application health and eventual removal of deployed copies.
   Record those results separately from local CLI tests.
