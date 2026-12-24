---
name: bmforge-bmops
description: Plan dev IT services for native or K3s applications. Use BMOps v0.1.2 for TLS-only certificate requests, MariaDB, storage, enrollment, provisioning and inspection. Plan HTTPS even without a database.
---

# Request dev IT services

Apply [our Unified Process](references/usdp.md). Start with the application
scenario and [service choices](references/specification.md).
Pinning grants no authority to contact the lab.

1. Ask what the operator must demonstrate to the user. For HTTPS, identify
   the stable name, routing, TLS termination, renewal and application probe.
   A certificate alone cannot make the service reachable.
2. Select only the services needed in this iteration. A [new enrollment](references/specification.md#request-and-verify)
   can request [TLS alone](assets/bmops-https.json), [MariaDB](assets/bmops.json),
   private storage or a combination. Replace example names. Check storage
   policy separately. Keep secrets, permissions and hostnames out.
3. Check existing enrollment before planning additions. v0.1.2 accepts
   only exact replay. Stop on a changed requirement, preserve working
   resources and report the gap to the architect before any workaround.
4. Distinguish public offline validation, owner enrollment, operator
   provisioning, recorded status and live inspection. Follow the
   [handoff](references/specification.md#deployment) for each service.
   Keep the client and operator credentials outside the workload.
5. Verify the application outcome independently. For SQL use bmforge-db-server
   and operator-run migrations. Use bmforge-credentials for separately
   delivered non-database secrets. Record scope, approvals, versions,
   observed results and unresolved responsibilities in the project.
