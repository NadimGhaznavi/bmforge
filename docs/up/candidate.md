# BMForge v0.32.0 · Plum

[Project guide](README.md) · [Previous release](review-0.31.0.md) ·
[Test guide](testing.md) · [Open proposals](next-steps.md)

## Scope and criteria

The owner selected **0.32.0 Plum** for the changes since **v0.31.0 Ochre**
at `1f757642dffe2b031abf99441ea713f3a12908f5`. The release addresses two
questions an agent should be able to answer using the project alone.

1. [SK-05](SK-05.md) — How do I apply the Unified Process to this decision?
   Every skill must include the guide. An application with a single
   optional skill must be able to use it offline.
2. [UP-01](UP-01.md) — What remains unproven when the tests pass?
   Removing the last case must expose the missing observation. Each
   observation must identify its target, affected scenarios and owner.

Require the complete BMForge suite and both new capabilities to pass.
In the broader inventory, require an accurate account of what the library,
desktop and adopting applications each establish. Hold publication if
a BMForge observation is absent, fails or is blocked, or if a substitute
can hide a missing application result.

## Package impact

The [manager](../../skills/bmforge/scripts/manage.py) delivers 309 files
across 25 project pins, including all 283 destinations from Ochre. Each
pin gains [USDP for agents](../../skills/bmforge/references/usdp.md).
The testing pin also gains a worked [inventory](../../skills/bmforge-testing/assets/obligations.toml).
The separate user entry point includes the guide and the revised manager.

| Affected area | Review finding |
| --- | --- |
| [SK-01](SK-01.md) and [SK-02](SK-02.md) | One source supplies all copies through the common package inputs. Keep each copy because a single pin must work offline. The catalogue, engineering contract and blueprint direct the reader to the local process guidance. |
| [SK-03](SK-03.md) and [SK-05](SK-05.md) | UP documentation 0.4.0 updates the index, scenario starters and worked example. The project skill points to the local release review. The seven baseline choices and prerequisites remain unchanged. Attach preserves owner files and creates no project pages. |
| [TF-02 through TF-08](testing.md) | Testing 0.2.0 adds a separate review of required evidence. Keep discovery independent so a lost test can be distinguished from a failed test. The offline project copy must report a lost link without changing its pin. |
| [UC-001](../../pages/bmforge-browser.md) and DB Server | Additional checks observe a reader commit, interrupted writes and duplicate-key rollback across independent sessions. The browser, SQL model, canonical manager and deployment payload are unchanged. |
| [SK-04](SK-04.md) | Rehearse publication only to a disposable remote. Check that the entry point and pins come from the same revision. The release script and its checkpoint rules are unchanged. |

## Verification

The [iteration results](SK-05.md#verification) cover 99 passing cases and
305 methods, with every method accounted for. The [fault comparison](UP-01.md#challenge-the-write-failure-check)
exposed a suppressed write exception that the earlier checks missed.
The [independent reading trial](SK-05.md#evaluation) distinguished a
possible overcharge from an observed defect. Review exposed a site-only
process link and a missing catalogue identifier. Both were corrected.
The [remaining navigation proposal](next-steps.md#up-05--check-references-in-the-readers-environment)
concerns other technical guidance.

Repeat the iteration, regression and full discovery commands on the clean
candidate with the [isolated fixtures](testing.md#run-the-checks). Check
the exact package contents and all 26 skill definitions. Reconcile the
scope of `scripts/test --coverage` with the [inventory](../../tests/obligations.toml).
The expected result is 12 successful observations and two explicit
[application gaps](UP-01.md#open-observations), with exit 2. A complete
application review still requires a domain write failure and recovery
of a running ZeroMQ worker in the adopting project. Plum claims neither.

## Release decision

The owner authorized publication through DevLog. The iteration results
belong to the working tree. Record the [full checkpoint](../../pages/component-checkpoint.md)
only for the clean commit that passed the release review. The local
record holds that ID and the repeat results. Verify the annotated tag,
both published branches and release metadata after publication. Existing
projects and user installations retain their current pins until their
owners choose to upgrade.
