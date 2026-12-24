---
title: BMOps dev IT services
lang: en
locale: en-US
language_name: English
component_id: "bmforge.bmops"
spec_version: "0.2.0"
spec_status: "draft"
translation_key: bmforge-component-bmops
---

# Request dev IT services

Start with the outcome a client needs. For a native or K3s dev deployment,
consult BMOps even when the application needs no database. Select the
skill independently.

| Requested service | BMOps v0.1.2 supplies under approved policy | What still needs an owner and a check |
| --- | --- | --- |
| Reach a service over HTTPS | FreeIPA certificate issuance for a reserved hostname and live verification | DNS, routing, any VIP, usable certificate and key at the TLS endpoint, renewal, deployment and a client request |
| Use a MariaDB database | Dedicated catalog, restricted accounts and verification | Credential and CA delivery, application migrations and actual runtime access |
| Retain files | Private storage on a supported persistent service with storage policy | Operator approval for the target, workload access and retention. The shared writer example uses separate NFS provisioning. |

For each service, record the application and environment, intended
placements, existing services to preserve, responsible operator and client
check in the project scenario. For example, an owner can ask for HTTPS at
one stable name with the workload on either of two hosts. Agree on the
backend port, expected response and separate health probe with the
operator. Keep these delivery details in the handoff. The manifest below
requests only the resources the released provider understands.

The [native and K3s runbook](https://github.com/NadimGhaznavi/bmops/blob/v0.1.2/docs/up/Workload.md)
covers one-shot native dev on Neuromancer and K3s dev on Neuromancer
and Wintermute. Its database demonstration establishes no HTTPS endpoint,
QA or production readiness, unattended failover or storage-server resilience.

## Request and verify

Keep one secret-free `bmops.json` per approved application and environment.
Use the persistent service. For a **new** enrollment choose one or more
approved resources. For example, to request both MariaDB and TLS from
the start, add `"tls": true` to the database request before enrollment.
Omit unused fields. Empty requests, nulls and false
flags are invalid. Keep principals, hostnames, grants, addresses, vaults,
keys and delivery paths out of the request.

- **HTTPS certificate only.** Adapt the pinned `assets/bmops-https.json`
  from [the release](https://github.com/NadimGhaznavi/bmops/blob/v0.1.2/examples/bmops-https.json).
  Replace `mycount` with the approved application ID. Keep `environment`
  set to `dev` and `"tls": true`. Omit `database`. No application
  database account, Vault grant, migration or DB Server skill is required.
- **MariaDB.** Adapt `assets/bmops.json`. Both sandbox IDs are allocated.
  Replace `application` and `database.name`, keep `dev` and engine
  `mariadb`. Follow the runbook's first-credential prerequisites. The
  realm operator grants creation on one vault temporarily and removes
  that grant even on failure. The service owns the credential and accounts.
- **Private storage.** Use `"storage": true` only with a confirmed
  [storage provider and policy](https://github.com/NadimGhaznavi/bmops/blob/v0.1.2/docs/up/UC-012.md).
  Confirm the workload mount separately.

For example, this is a TLS-only request for offline validation.

```json
{
  "application": "mycount",
  "environment": "dev",
  "tls": true
}
```

**Adding a service later.** Check for an existing enrollment first.
[Enrollment](https://github.com/NadimGhaznavi/bmops/blob/v0.1.2/docs/up/UC-001.md)
accepts an exact replay by the original owner. Adding a database after
TLS enrollment is a conflict even if both manifests validate offline.
Stop and preserve the existing identity, hostname, certificate and key.
Report the missing operation to the architect. Never reset the enrollment,
invent another identity or provision a speculative database. Separate
native and K3s IDs require independently approved scopes.

### Roles and commands

Use the v0.1.2 checkout and prepared Python 3.11+ environment. Validation
is public and offline. Live work requires explicit authorization, an
approved Kerberos ticket and an exact grant for the case-sensitive
principal, application and environment. One caller can hold both roles.
The endpoint flag selects the lab service. The manifest selects the
environment.

| Operation | Caller | Command |
| --- | --- | --- |
| Validate locally | Anyone | `python3 -m bmops validate bmops.json` |
| Enroll | Owner | `python3 -m bmops enroll --lab bmops.json` |
| Provision the unchanged enrollment | Operator | `python3 -m bmops provision --lab bmops.json` |
| Read recorded status | Original owner or scoped operator | `python3 -m bmops status --lab bmops.json` |
| Inspect live resources after prior success | Operator | `python3 -m bmops inspect --lab bmops.json` |

Save the enrollment ID. A hidden record can mean missing access. On
timeout or `provision.busy` reconcile identity and status before any
retry. An operator can inspect after a previous success. Check the ID,
`recorded_state` of `ready`, overall `verified` and each requested check.
A previous receipt can outlive a failed recheck. Stop on drift or unknown
outcomes. Never replay uncertain SQL or regenerate credentials.

## Deployment

### HTTPS

Before enrollment, confirm the infrastructure policy assigns the exact
hostname to this scope. Operators establish DNS and the FreeIPA host and
HTTP service principal first. BMOps reserves the name and retains its
private key. Status reports the public certificate summary. Verify the
name, serial, expiry and fingerprint and require `checks.tls.verified`
from live inspection. For interrupted issuance, preserve the enrollment
and key and reconcile with the CA using the
[issuer recovery procedure](https://github.com/NadimGhaznavi/bmops/blob/v0.1.2/docs/up/UC-016.md#recovery).

No application or ingress receives that key from BMOps v0.1.2. Before
claiming HTTPS readiness, identify an approved certificate delivery and
renewal procedure for the terminating service. Stop on an unresolved
handoff. The network operator owns DNS and any VIP. The gateway operator
owns TLS termination and routing. Use the appropriate gateway and address
contracts in their owning projects. An application requests BMCyber
registration separately when applicable. Keep probes private.

From outside the workload, verify the stable hostname and trusted
certificate, then a response identifiable as the intended application.
A default gateway page fails this check. Verify readiness through the
approved probe path and repeat for each intended host or placement.

### MariaDB and retained storage

For existing sandbox scopes follow the reuse path in the
[operator examples](https://github.com/NadimGhaznavi/bmops/tree/v0.1.2/examples/consumer).
Skip creation, initial writes and migrations and read the existing v2 row.

- Infrastructure creates the catalog and TLS-required accounts for approved
  sources. The dev catalog is `bmdev` followed by `database.name` and
  the login is `app` followed by the resource ID. Resolve these in the
  application interface. Use db.lab.osoyalce.com:3306, the delivered IPA CA,
  hostname verification and TLS 1.3 through the unchanged DbMgr.
- The operator verifies inspection and uses the released privileged delivery
  procedure on the deployment host. It requires access to the BMOps pod.
  Only the intended identity reads value and ca.pem. Native BMSandbox uses
  /etc/bmsandboxnative/database/. K3s uses the immutable `database-<ID>`
  Secret in bmsandbox-dev and a memory-backed read-only /run/private/db
  mount with 0400 files for UID 58321. No API token, DBA login, Vault
  access or keytab belongs in the workload. Restore absent delivery from
  the same vault. Stop on mismatch. Coordinate rotation separately.
- The application supplies reviewed, ordered migrations. A DBA runs them
  with a temporary scoped identity (socket authentication on the writer,
  CREATE and ALTER on one catalog). Serialize migrations and check removal
  of the temporary account even after interruptions. Runtime
  gets SELECT, INSERT, UPDATE and DELETE only. Inspect actual DDL after
  failure, verify prior data and approve a forward repair before rollout.
- The filesystem operator supplies a dedicated retained NFS export, PV
  and claim for /data in the K3s sandbox. That request is database-only. Do not request
  filesystem allocation from the shared writer. The issuer owns other
  secrets.
- Workload removal retains enrollment, identities, database, vault,
  delivery, volume and data. Revocation needs credential-owner approval.
  Destruction requires a separate data-owner and infrastructure decision
  after checking consumers, retention and backups.

## Approved runtime modules

None. Use the released CLI externally and select the DB Server component
for Python database access. Pinning never executes deployment commands.

## Acceptance checks

1. Verify offline delivery of the contract and both secret-free examples.
   Generation must leave infrastructure and existing application files alone.
2. Start with dev HTTPS and no database. Find the TLS-only request from
   project guidance. Check the roles, key custody and operator handoff.
   Distinguish a fresh combined request from a later addition. Preserve
   the original on conflict. Record endpoint checks separately from issuance.
3. On each authorized fresh database target, prove scope denial, verified inspection,
   startup failure without delivery and TLS write and read after delivery.
   Deny ALTER and GRANT. Verify runtime access separately from status.
4. Restart and repeat database provisioning. Fail a migration, verify v1 remains
   readable, then correct it and read v2. Remove and reinstall the workload.
   Verify the same enrollment, credential and row. On K3s also read the
   file after planned handover in both directions with the server online.
5. Record target, client, deployed digest, consumer revision, cleanup and
   remaining risks. Separate fixture evidence from live deployment results.
