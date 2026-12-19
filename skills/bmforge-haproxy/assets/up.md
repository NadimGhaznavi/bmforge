# UC-HAPROXY · Route a permitted HTTPS request

[Project scenarios](../README.md) · [bmforge-haproxy](../../../.agents/skills/bmforge-haproxy/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Confirm the project goal and record the decision before treating it as approved.

## Use case

The visitor requests a public route. The proxy checks its policy and selects a healthy server. A denied request stops at the gateway.

[Analysis](#analysis) · [Design](#design) · [Artifacts](#artifacts) · [Acceptance](#acceptance)

## Analysis

The application owns route policy and business validation. HAProxy supplies the trusted visitor address and verifies encrypted backends.

## Design

Match TLS and HTTP names per request. Bind source limits to one application across its aliases. Keep other pools available during a failure.

## Acceptance

Use two applications to check isolation, forged headers, byte limits, failed TLS verification, reload and recovery.

**Evidence** — Not run. Link tests and record the revision and observed results.

## Artifacts

Link the policy, native configuration adapter, credential references and request tests.
