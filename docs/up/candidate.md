# BMForge v0.31.0 · Ochre

[Project guide](README.md) · [Test model](../../tests/model.toml) ·
[Decisions](../../DECISIONS.md) · [Open proposals](next-steps.md)

**Iteration review · 2026-12-20.** The observations below cover the working tree on
`feat/maint-0.30.1` based on `60d95b7af380da97849b9e072b0fe49ffb15c092`.
The baseline is `v0.30.0` at `9064b69445407b13e311c2d2413a7f47151c1e6d`.
This iteration review cannot serve as a release checkpoint.

## Scope and criteria

The architect delegated design, implementation and evaluation for this
iteration. The release owner wants a project another team can study
from a clean checkout. A contributor should be able to select a case,
identify the actor or rule, see what must survive a failure and reproduce
the observation without the original conversation.

Review the changes since the baseline, including the earlier [checkpoint
and cleanup](SK-04.md#repository-wide-release-review-after-v0300).
Exercise the riskiest paths first with `scripts/test --plan iteration`,
repeat affected regressions and reconcile full discovery. Require every
selected case to pass, no missing or extra methods and detection of
the five controlled faults below. A rehearsal must stay within the
disposable project. Publication and adoption are separate decisions.

## Challenging the checks

Use one deliberate change at a time in a temporary copy of the named
input. Point the existing test fixture at it. Keep the real checkout
unchanged, compare with the original check and replay after strengthening
any weak assertion. Run the unchanged implementation as the control.

| Case and input | Deliberate error | Original observation | Final observation |
| --- | --- | --- | --- |
| TC-DB-03 · [DbMgr](../../components/templates/db-server/interface/DbMgr.py) | Raise the rollback error in place of the write failure. | Passed. The test only exercised successful rollback. | Detected. The caller must receive the original exception, with a warning about the connection. |
| TC-SK-03-04 · [attach](../../skills/bmforge/scripts/manage.py) | Replace the owner's agent instructions. | Detected. | Detected by the owner diff. |
| TC-SK-03-04 · same operation | Replace application source. | Passed. The project fixture lacked application code. | Detected with an uncommitted application edit. Compare that diff and all refs through both attach and add. |
| TC-INS-06 · [installer](../../scripts/install.py) | Advance the version marker before the first payload write. | Detected on interruption. | Detected. The control preserves the previous marker and can retry. |
| TC-SK-04-02 · [release template](../../templates/project/scripts/new-release.sh) | Omit the second checkpoint check. Revoke the pass during confirmation. | Detected in a local bare remote rehearsal. | Detected. The control stops before merge. |

The two initial false passes were test defects. The faults were never
applied to production code. The separate [selection challenge](testing.md#initial-iteration)
established why the browser fixture also needs distinct field values.

## Design and implementation review

| Boundary | Decision and evidence |
| --- | --- |
| [Test design](testing.md#design) | Keep one project command and the standalone template. Contribute explicit cases for all 277 previously unmodeled methods. Keep full discovery independent of the model. No obligation was retired. |
| [Browser](../../pages/bmforge-browser.md) | The Human's SQL model and read-only workflow stay unchanged. Compare the complete snapshot through install, failed upgrade, retry and uninstall. Ship the selected scripts and keep the test environment in the checkout. |
| [Skills](SK-01.md) | Share the real [source fixture](../../tests/skill_source.py) between packaging and release. It replaces a parallel inventory with synthetic versions that concealed the actual nftables, security event and container versions. Verify the delivered bytes independently. |
| [Catalogue](../../pages/component-blueprints.md) | The identity check inspected only three contracts. Check uniqueness across all 23 packaged specifications and require discoverable module and acceptance sections. Restore the missing Git entry. |
| [Metadata](../../pages/cmdb-compliance.md) | Removing each of the three inventories passed the old checker. Follow the explicit declarations in [release setup](../../pages/release-setup.md). TC-META-02 now rejects each omission and accepts empty tuples. |
| [Deployment](../../pages/deployment-impact-tracking.md) | Exercise prior ownership, selection, interruption and completion against isolated files. Keep source version, planned history and installed success distinct. |
| [Ownership](SK-03.md) | Retain standalone project templates, installed manager copies, frozen examples and the browser's canonical database and localization modules. Each has a separate offline consumer. Preserve [field evidence](bmsmtp-2026-12-15.md) with project records. |

## Package impact

Compared all 264 delivered files in the 23 pre-existing pins against
`v0.30.0`. The destination lists match. The shared blueprint changes
the contents of every one of those pins. The checkpoint and testing
additions bring the catalogue to 25 project pins, plus the separately
installed entry point. The seven baseline pins include checkpoint.
Testing remains an explicit selection.

Additional changes reach the project pin through release guidance and
templates, installation through the checker, installer and guides, UP
through scenario and review guidance, and security events through section
headings. The manager and entry point also change. Check existing inventory
declarations before adopting the checker. No update was applied to a
consumer. The skills exclude the project model, private books and reviews.

## Verification

Linux, Python 3.13.5, PySide6 6.12.0 with offscreen Qt WebEngine,
PyMySQL 1.2.0, MariaDB 11.8.9 on a private Unix socket with networking
disabled, Pillow 12.3.0 and cached installation wheels. All Git publication
tests used disposable local remotes. The following runs overlap.

| Command | Cases passed | Methods run | Failures, gaps or skips |
| --- | ---: | ---: | ---: |
| `scripts/test --plan iteration` | 19 | 35 | 0 |
| `scripts/test --regression` | 10 | 19 | 0 |
| `scripts/test` | 90 | 294 | 0 |

Full discovery reported zero methods outside the model. The 90 cases
include 21 unit, 32 integration, 33 system and four acceptance cases.
All 26 skill definitions passed format validation. The rehearsed release
delivered the entry point and both UP and testing pins from the same
local tag. The installed project retained its own instructions and edits.

**Additional database observation for TC-DB-03.** On the disposable
instance, use a separate account with SELECT and INSERT on two scratch
schemas. Use InnoDB tables with `utf8mb4_unicode_ci` in each. Open a
writer and independent observer through the unchanged manager. Abort
after inserting one row on each side. The original error reached the
caller and the observer found both tables empty. Repeat with a Unicode
identifier containing SQL-like text. The observer saw no rows before
commit and both rows afterwards. The join returned exactly one match
without casts or collation overrides. Inspecting column metadata also
identified the deliberately mismatched column in a third table. The
browser account retained SELECT only on its own model.

**Limits.** These observations cover the stated build and fixtures.
Substitute command logs and contract inspections do not establish live
gateway, journal, credential-provider, registry or TCP database behaviour.
Those checks belong to the applicable deployment or adopting project.
[UP-01](next-steps.md#up-01--find-an-obligation-without-evidence) describes
how to make the remaining obligations easier to see.

## GitHub release notes

Follow a change from a use case to the checks that would catch a mistake.
BMForge applies that method to its own browser, engineering library and
release tools. Try `scripts/test --case TC-SK-03-04 --list` to see what
must survive when a project adopts a skill.

- Select `bmforge-testing` to plan cases, reuse procedures and identify
  missing evidence offline. Your project keeps its own test commands.
- Review the exact commit before publication with `bmforge-checkpoint`.
  New projects receive this skill in the baseline.
- When adopting the metadata checker, declare all three inventories.
  Use `()` for an empty filesystem, database or listener inventory.

## Release decision

The owner authorized the release and chose **Ochre**. The minor version
reflects two new skills and changes to release checks.

The iteration criteria passed. Before publication the reviewer must
repeat the [full checkpoint](../../pages/component-checkpoint.md) on the
exact clean commit against the baseline. Record that commit and the
verification results in the local checkpoint. The
[release procedure](../../pages/creating-a-release.md) creates the
annotated tag and publishes the release refs. Verify them independently.
Deployment and upgrades to installed skills remain separate decisions.
