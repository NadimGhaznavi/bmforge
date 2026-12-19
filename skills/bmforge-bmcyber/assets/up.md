# UC-BMCYBER · Register an application

[Project scenarios](../README.md) · [bmforge-bmcyber](../../../.agents/skills/bmforge-bmcyber/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Record the application ID, owner, requested capabilities and approval. Remove unused rows.

## Use case

An operator reviews the application's request for routing or local protection. Initial registration leaves traffic and blocking unchanged. Invalid input stops rollout.

[Analysis](#analysis) · [Design](#design) · [Artifacts](#artifacts) · [Acceptance](#acceptance)

## Analysis

| Capability | Decisions to record |
| --- | --- |
| Routing | Public DNS name, certificate coverage, exact method and path pairs, private interfaces, reachable HTTP targets, health path and status, trusted peers and client header |
| Protection | Producing unit, event meanings and exclusions, windows and thresholds, enforcement host, original packet source and exemptions |

## Design

Start with routing disabled and protection unverified. Trace one request from the gateway to the handler or one trusted event from the service journal to its local jail. Identify the operator who can activate or retire each capability.

## Artifacts

Link the reviewed declaration, relevant handler or producer, deployment settings and tests. [Example registration](../../../.agents/skills/bmforge-bmcyber/assets/orders.json)

## Acceptance

Record catalogue validation, inactive defaults and rejection of a conflict. For routing check each allowed pair, an unlisted method, an empty list, private probes, forged headers, backend failure and VIP handover. For protection check actual unit metadata, thresholds and operator activation separately. Verify removal.

**Evidence** — Not run. Link application and gateway revisions, test results and remaining gaps.
