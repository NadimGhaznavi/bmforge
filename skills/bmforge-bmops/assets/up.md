# UC-BMOPS · Obtain the dev services an application needs

[Project scenarios](../README.md) · [bmforge-bmops](../../../.agents/skills/bmforge-bmops/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Identify the application, environment, owner, operator and target.

## Use case

An owner requests the services needed for this iteration. What must a
client be able to do after delivery? Which existing services must keep
working if a new request fails?

[Analysis](#analysis) · [Design](#design) · [Artifacts](#artifacts) · [Acceptance](#acceptance)

## Analysis

Keep one row per requested service. Distinguish the recorded state,
live inspection, delivery and client access.

| Client outcome and placements | What BMOps supplies | Operator and remaining delivery | Client check and result |
| --- | --- | --- | --- |
| | | | |

## Design

- **HTTPS.** For certificate issuance alone, omit the database. Record who
  establishes DNS, routing and any VIP, who terminates TLS and how the
  endpoint obtains and renews its certificate. BMOps retains its private
  key. Leave deployment blocked where a handoff is unresolved.
- **MariaDB.** Identify the restricted login, trust delivery, separate
  migration identity and retained data. Keep grants with infrastructure.
- **Storage.** Confirm the provider and retained path or volume for each
  target. Identify who checks access after a host change.

For an existing enrollment compare the requested services with the approved
set. BMOps v0.1.2 refuses a later database addition. Preserve the
existing enrollment and report the conflict.

## Artifacts

Link the approved secret-free request, enrollment ID, operator handoff
and application checks. For new scopes adapt the
[TLS-only example](../../../.agents/skills/bmforge-bmops/assets/bmops-https.json)
or [database example](../../../.agents/skills/bmforge-bmops/assets/bmops.json).
Leave unused services out.

## Acceptance

Test scope denial, uncertain replies and missing delivery. For HTTPS verify
the hostname, trusted certificate and identifiable application response from
a client on each intended placement. Check readiness separately. For a
database test TLS readback, denied DDL, migration failure and repair. Verify
retained resources on reinstall and storage after planned handover if used.

**Evidence** — Not run. Record client, revision, image, target, outcome and remaining gaps.
