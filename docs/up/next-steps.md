# Proposed USDP features

[Project guide](README.md) · [Evidence](candidate.md) · [Testing method](testing.md)

The architect selected UP-01 for the first experiment. The remaining
proposals describe observed gaps and how to judge a solution.

## UP-01 · Find an obligation without evidence

**[Pilot implemented](UP-01.md).** A test designer can start at an agreed
outcome and find the observations needed on each target. Two
[application observations](UP-01.md#open-observations) remain open.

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
[separate observation](review-0.31.0.md#verification). Ask a second reviewer
to identify what remains unproven using only the project artifacts.

## UP-02 · Follow a discrepancy through retest

A maintainer needs the original expectation, first disagreement,
responsible role and evidence of resolution, even across iterations.

The [stale postcondition](testing.md#initial-iteration) and the
[rollback and attachment experiments](review-0.31.0.md#challenging-the-checks)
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

## UP-04 · Review a change in required evidence

The architect needs to distinguish a resolved gap from a narrower claim.
In the [disposable accounts project](../../tests/test_testing.py), three
cases passed while REFUSE lacked application evidence. Changing only
`requires` from `["driver", "app"]` to `["driver"]` turned 3 of 4 into
3 of 3 and returned success. The command accurately described the edited
inventory. No evidence had been added. Detecting that change in scope
still depends on manual comparison.

**Acceptance.** Compare the proposed inventory with the last agreed scope.
Identify the removed target, affected rule and scenarios, prior owner and
decision authorizing retirement. Distinguish an unexplained removal, an
approved narrowing of scope and a new observation that actually closes
the gap. Keep the checks and their results identical in the first two runs.

## UP-05 · Check references in the reader's environment

The [offline trial](SK-05.md#evaluation) found that a reference valid on
the documentation site can be unusable in an installed skill. The USDP
guide now links entirely within its own text. Other technical material
still needs a broader review. For example, the engineering contract in
a standalone DB Server pin uses site markup for classification, which
is present locally, and credentials, which is a separate selection.

**Acceptance.** Follow the same decision from a source checkout, a
standalone pin and an adopted project page without access to the site.
Distinguish available local guidance, an unselected capability and a
missing required artifact. An optional reference must never trigger an
installation or require a network lookup. Deliberately break a topic
link and verify the review identifies the referring skill and destination.

## UP-06 · Show alternatives and repetitions in a single sequence

**Resolved through [BMUml #1](https://github.com/NadimGhaznavi/bmuml/issues/1).**
The [dispatch example](../../skills/bmforge-up-docs/references/example.md)
and starter use guarded replies. The [coverage review](UP-01.md#design)
groups the lookup and report for each observation. [TC-SK-05-03](testing.md#diagram-definitions)
checks both definitions. BMUml tests rendering and keyboard navigation.

**Acceptance.** In BMUml, show the accepted and refused replies under
separate guards in an `alt` fragment. Show the lookup and report inside
a `loop` for each observation, leaving suite execution outside the loop.
Verify message order and keyboard selection in both examples. Use the
public rendering API.

## UP-07 · Resume a design conversation from either end

The container discussion started with scripts. We missed the distinction
between preparing a resource and putting a release into service. The
[orientation](SK-05.md) now illustrates reasoning across models. Link
checks alone leave the effect on a fresh agent open.

**Proposed trial.** Give one reader an operator goal and another a
failure from the same mixed deployment, with only the project and one
pin. Can each explain the shared decision, identify a different plausible
design and tell the architect which observation would distinguish them?
After the architect changes one assumption, both should be able to
explain what changes and what still holds.
