---
title: BMOps application provisioning
lang: en
locale: en-US
language_name: English
component_id: "bmforge.bmops"
spec_version: "0.1.0"
spec_status: "draft"
translation_key: bmforge-component-bmops
---

# Application and infrastructure responsibilities

Use the [BMOps v0.1.2 runbook](https://github.com/NadimGhaznavi/bmops/blob/v0.1.2/docs/up/Workload.md)
and [operator examples](https://github.com/NadimGhaznavi/bmops/tree/v0.1.2/examples/consumer).
This contract covers the one-shot native dev workload on Neuromancer
and K3s dev on Neuromancer and Wintermute. It makes no claim for other
sources, QA, production, unattended failover or storage-server loss.

## Request and verify

The application owns a separate secret-free bmops.json for each approved
scope. The pinned example is the released native request. Both sandbox
IDs are allocated. For a new scope replace application and database.name,
keep environment dev and engine mariadb and obtain operator approval.
Do not include principals, grants, addresses, vaults or delivery paths.
Use distinct application IDs when native and K3s require separate resources.

On the deployment host use the v0.1.2 checkout and its prepared Python
3.11+ environment. For validation no live service is required. For live
work use the approved ticket cache and exact application/environment
grants. The owner validates, enrolls and reads own status. The operator
provisions an unchanged enrollment, reads status and inspects it. Follow
the runbook's first-credential prerequisites before a new enrollment.
The realm operator grants creation on one vault temporarily and removes
that grant even on failure. The service owns the credential and accounts.

```sh
python3 -m bmops validate bmops.json
python3 -m bmops enroll --lab bmops.json
python3 -m bmops provision --lab bmops.json
python3 -m bmops status --lab bmops.json
python3 -m bmops inspect --lab bmops.json
```

The endpoint flag does not select the environment. Save the enrollment ID.
On timeout or provision.busy reconcile status, identity and live inspection
before retrying. A hidden record can mean missing access. Stop on conflict.
Inspection requires previous readiness. Require matching ID, recorded_state
ready and verified checks. Do not reset allocations, replay uncertain SQL
or regenerate credentials. For existing sandbox scopes follow the reuse
path, skip creation, initial writes and migrations and read the existing v2 row.

## Deployment

- Infrastructure creates the catalog and TLS-required accounts for approved
  sources. The dev catalog is bmdev followed by the application name and
  the login is app followed by the resource ID. Resolve these in the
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
  and claim for /data. The K3s request is database-only. Do not request
  filesystem allocation from the shared writer. The issuer owns other
  secrets. BMOps certificate issuance retains its key on the service.
  Termination and renewal need separate operator procedures.
- Workload removal retains enrollment, identities, database, vault,
  delivery, volume and data. Revocation needs credential-owner approval.
  Destruction requires a separate data-owner and infrastructure decision
  after checking consumers, retention and backups.

## Approved runtime modules

None. Use the released CLI externally and select the DB Server component
for Python database access. Pinning never executes deployment commands.

## Acceptance checks

1. Verify offline delivery of this contract and the secret-free example.
   Generation must leave infrastructure and existing application files alone.
2. On each authorized fresh target, prove scope denial, verified inspection,
   startup failure without delivery and TLS write and read after delivery.
   Deny ALTER and GRANT. Verify runtime access separately from status.
3. Restart and repeat provisioning. Fail a migration, verify v1 remains
   readable, then correct it and read v2. Remove and reinstall the workload.
   Verify the same enrollment, credential and row. On K3s also read the
   file after planned handover in both directions with the server online.
4. Record target, client, deployed digest, consumer revision, cleanup and
   remaining risks. Separate fixture evidence from live deployment results.
