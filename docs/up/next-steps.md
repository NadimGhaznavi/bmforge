# Proposed USDP features

[Project guide](README.md) · [Evidence](candidate.md) · [Testing method](testing.md)

These are proposals for the architect to select. Each addresses a question
that took manual reconstruction during this iteration. The examples show
how to judge a solution. They leave the representation and tooling open.

## UP-01 · Find an obligation without evidence

**First priority.** A test designer wants to start at an agreed outcome
and find the observations that would establish it on the intended target.

The initial suite passed with 277 methods outside the model. The current
model accounts for each method, yet the [ZeroMQ case](../../tests/test_component_blueprints.py)
checks the text of a recovery rule. It cannot demonstrate that a running
worker recovers. The [database case](../../tests/test_db_mgr.py) verifies a
rollback call without observing database rows. Method counts answer
neither question.

**Acceptance.** Start with two obligations from one contract. Supply
a document inspection for one, a substitute for the other and a real
consumer result for only one. Show which observations are still missing,
which belong to the library and which require the application owner.
Removing the last case for an obligation must expose the gap even when
all remaining tests pass. Follow a shared obligation back to every
scenario affected by a changed contract.

**First experiment.** Use the database transaction rule. Link success,
write failure and rollback failure to TC-DB-03. Record the separate need
to verify persisted rows on a disposable database, then supply the
[separate observation](candidate.md#verification). Ask a second reviewer
to identify what remains unproven using only the project artifacts.

## UP-02 · Follow a discrepancy through retest

A maintainer needs the original expectation, first disagreement,
responsible role and evidence of resolution, even across iterations.

The [stale postcondition](testing.md#initial-iteration) and the
[rollback and attachment experiments](candidate.md#challenging-the-checks)
were defects in the checks. The missing inventories were a discrepancy
between setup, verification policy and checker behaviour. Each required
a different correction. The classification and retest live in prose
spread across reviews.

**Acceptance.** Follow one failed observation to its original case, owner
and repair. Distinguish an injected fault, a product defect, an inadequate
test and an unresolved requirement. A passing unrelated run must leave
the issue open. Make a failed retest and a later successful retest visible
without losing the first result or disclosing private logs.

## UP-03 · Reconcile evidence for one build

A reviewer wants to know which checks, manual observations and rehearsal
results apply to the same build and environment.

The pilot and sweep both reported the same Git revision with working
changes. Their code, cases and results differed. The automated plan also
cannot decide whether the manual TF-01 experiment was satisfactory.
The release checkpoint already requires a clean commit. Development
evidence needs a way to distinguish those earlier states.

**Acceptance.** Evaluate two different working trees based on one commit.
A reviewer can tell the runs apart, identify a missing manual observation
and see which environment supplied each result. Evidence from one build
cannot complete the other. A rehearsal stays separate from publication
and from observation on a deployment target.
