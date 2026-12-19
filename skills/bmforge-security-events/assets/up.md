# UC-SECURITY-EVENTS · Report a security event

[Project scenarios](../README.md) · [bmforge-security-events](../../../.agents/skills/bmforge-security-events/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Confirm the project goal and record the decision before treating it as approved.

## Use case

A service reports an approved event for the current request. The producer must never attribute it to a different request.

[Analysis](#analysis) · [Design](#design) · [Artifacts](#artifacts) · [Acceptance](#acceptance)

## Analysis

The trusted ingress establishes the source. Business logic names the event. The journal records the message independently of enforcement.

## Design

Scope trusted source context to one request. Emit the approved message through the existing service logger. Keep enforcement out of the producer.

**Pinned references only** — [`SecurityEvents.py`](../../../.agents/skills/bmforge-security-events/assets/SecurityEvents.py)

## Acceptance

Run concurrent requests with distinct sources and verify attribution and context cleanup. Distinguish fixture checks from actual journal delivery.

For BMCyber, match the registration to the actual unit and event names. Record the enforcement host and evidence that it sees the original visitor packets.

**Evidence** — Not run. Link tests and record the revision and observed results.

## Artifacts

Link ingress, event vocabulary, emitter, unit configuration and integration tests.
