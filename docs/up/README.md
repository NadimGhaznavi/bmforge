# BMForge Skills

This project covers how a maintainer changes a skill, how an operator
obtains it and how a project owner adopts it. Its boundary ends at the
project's pinned copy and editable scenarios. The desktop browser owns
its own model.

| Start here | Decision | Evidence |
| --- | --- | --- |
| [SK-01 · Change a skill](SK-01.md) | Which requirements and packages does the change affect? | [Impact and test review](review-2026-12-20.md#change-impact) |
| [SK-02 · Check a user installation](SK-02.md) | Does an installed entry point match the requested release? | [Two release comparisons](review-2026-12-20.md#installation-evidence) |
| [SK-03 · Adopt a skill in a project](SK-03.md) | Which files may change and what stays with the owner? | [Release rehearsal](review-2026-12-20.md#release-rehearsal) |
| [SK-04 · Check completed work](SK-04.md) | Has the whole release candidate been reviewed and verified? | [Checkpoint evidence](SK-04.md#evidence) |

The [maintenance procedure](../../skills/bmforge/references/maintenance.md)
uses the [UP skill](../../skills/bmforge-up-docs/SKILL.md) and its
[source specification](../../pages/component-up-docs.md). The project uses
source files to review its own changes. It distributes only the reusable
instructions and assets.

## Review in either direction

Choose a goal above or search here for a changed path or symbol. For example,
start at `assets/SecurityEvents.py` in SK-01, follow the packaging decision
to its acceptance case, then inspect the delivered bytes in the test.
For installation discrepancies, establish whether the target is a user's
entry point or a project's pinned copy before choosing a check.

A person or agent can perform the analysis, design, implementation or test
work. At handoff, retain the scenario ID, the decision under review and the
evidence so far. The repository owner decides publication. Each installation
owner decides adoption. [Review record](review-2026-12-20.md) ·
[Policy](../../DECISIONS.md) · [Changelog](../../CHANGELOG.md)
