# UC-BMOPS · Use a provisioned database

[Project scenarios](../README.md) · [bmforge-bmops](../../../.agents/skills/bmforge-bmops/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Record owner, operator, environment and target.

## Use case

An owner requests database access. A deployed workload must read its data after upgrade and reinstall. Missing delivery prevents readiness.

[Analysis](#analysis) · [Design](#design) · [Artifacts](#artifacts) · [Acceptance](#acceptance)

## Analysis

Distinguish enrollment, infrastructure readiness, inspection and workload access.

## Design

Trace the approved request to the operator, restricted runtime login and separate migration identity. Identify who delivers trust and credentials and retains storage.

## Artifacts

Link the reviewed manifest, migration files, deployment and health checks. Replace allocated names in the [example](../../../.agents/skills/bmforge-bmops/assets/bmops.json).

## Acceptance

Test denial, lost reply reconciliation, missing delivery, TLS readback, denied DDL, failed and corrected upgrade, removal and reuse. For K3s verify private data after planned handover.

**Evidence** — Not run. Record client, image, consumer, target and retained state separately.
