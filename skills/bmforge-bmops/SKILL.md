---
name: bmforge-bmops
description: Declare dev infrastructure with BMOps v0.1.2 and verify native or K3s database delivery, migration, recovery and reuse.
---

# Request application infrastructure

Apply [our Unified Process](references/usdp.md). Read
[the contract](references/specification.md) and the project scenario.
Select independently. Pinning grants no authority to contact the lab.

1. Identify the application owner, operator, target and approved dev scope.
   Adapt [the example](assets/bmops.json) into a project-owned request.
   Replace both allocated names. Keep credentials and privileges out.
2. Separate offline validation, enrollment, operator provisioning, recorded
   status, live inspection and application health. Reconcile uncertain results.
3. Keep privileged delivery and migration execution on the operator side.
   Use bmforge-db-server for application SQL. Keep non-database secrets
   with bmforge-credentials. Never bundle the BMOps client in the workload.
4. Exercise the failure, upgrade and reuse checks in the contract. Record
   actual revisions, scope and limitations in the project scenario.
