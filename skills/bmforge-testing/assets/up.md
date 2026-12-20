# UC-TESTING · Evaluate an iteration

[Project scenarios](../README.md) · [bmforge-testing](../../../.agents/skills/bmforge-testing/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Identify the goal, decision owner and build.

## Use case

A maintainer needs to know whether a change achieves the actor's goal
without breaking an earlier outcome. A missing prerequisite leaves the
affected case open.

## Analysis

The designer specifies observations in advance. The tester supplies
evidence. The owner resolves unclear intent and decides remaining risk.

## Design

Trace the main and exception paths to named cases. Link each to its
procedures and executable checks. Keep manual observations explicit.
Reconcile the required cases with actual results for this build.

## Artifacts

Link the project's model, procedures, tests, fixtures and evaluation.
The [example](../../../.agents/skills/bmforge-testing/assets/model.toml)
and [review starter](../../../.agents/skills/bmforge-testing/assets/review.md)
are pinned starting material.

## Acceptance

Show that a deliberately wrong result fails its case. Withhold a required
fixture and verify the review identifies the gap. Rerun the repaired case
and affected regressions. Record actual evidence and remaining decisions.
