# BMForge project guide

[Ide review](review-0.39.3.md) · [Violet review](review-0.39.2.md) · [Rose review](review-0.39.1.md) · [Quamash review](review-0.39.0.md) · [Orchid review](review-0.38.1.md) · [Jasmine review](review-0.38.0.md) · [Iris review](review-0.37.3.md) · [Hyacinth review](review-0.37.1.md) · [Edelweiss review](review-0.37.0.md) · [Dahlia review](review-0.36.4.md) · [Camellia review](review-0.36.2.md) · [Begonia review](review-0.36.1.md) · [Amber review](candidate.md) · [Zaffre review](review-0.35.0.md) · [Wisteria review](review-0.33.0.md) · [Plum review](review-0.32.0.md) · [Test guide](testing.md) ·
[Next-step proposals](next-steps.md) · [Decision record](../../DECISIONS.md)

Follow a goal to the design, implementation and tests that realize it.
BMUml displays the project model separately from the skills. The test model
uses their existing identifiers and the library's component IDs.
Use [our Unified Process](../../skills/bmforge/references/usdp.md)
to discuss what a decision means across the affected views.

| Start here | Decision | Evidence |
| --- | --- | --- |
| [UC-001 · Browse use cases](../../pages/bmforge-browser.md) | Can the Human inspect the selected case without changing the project? | [Desktop draft](../../model/bmforge.sql) and [BMUml verification](review-0.37.0.md#ownership-and-evidence) |
| [SK-01 · Change a skill](SK-01.md) | Which requirements and packages does the change affect? | [Contracts and their clients](SK-01.md#which-skills-rely-on-this-rule) · [Package review](candidate.md#package-impact) |
| [SK-02 · Check a user installation](SK-02.md) | Does an installed entry point match the requested release? | [Earlier release comparisons](review-2026-12-20.md#installation-evidence) |
| [SK-03 · Adopt a skill in a project](SK-03.md) | Which files may change and what stays with the owner? | [Offline adoption](review-0.36.1.md) |
| [SK-04 · Check completed work](SK-04.md) | Has the whole release candidate been reviewed and verified? | [Release decision](review-0.36.2.md) |
| [SK-05 · Use USDP offline](SK-05.md) | Can an agent reason about an unfamiliar scenario using only its project? | [Offline trial](SK-05.md#evaluation) and [diagram checks](testing.md#diagram-definitions) |
| [TF-01–08 · Test a build](testing.md) | What would expose a wrong result, and which cases have evidence? | [Test evaluation](testing.md#evaluation) |
| [UP-01 · Find missing evidence](UP-01.md) | Which agreed outcomes still need an observation, and who can supply it? | [Review of required evidence](UP-01.md#evaluation) |

The [maintenance procedure](../../skills/bmforge/references/maintenance.md)
uses the [UP skill](../../skills/bmforge-up-docs/SKILL.md) and its
[source specification](../../pages/component-up-docs.md). The project uses
source files to review its own changes. It distributes only the reusable
instructions and assets.

## Browse the project model

From the root of a clean BMForge checkout, use a documentation virtual
environment with the [build requirement](../../skills/bmforge-up-docs/assets/requirements-model.txt)
installed. Run the following commands and open the printed file in a browser.

```sh
output=$(mktemp -d)
scripts/build-model --revision "$(git rev-parse HEAD)" --logo pages/images/bmforge.png --output "$output" &&
  printf '%s\n' "$output/index.html"
```

Start with **Compare an installed entry point**. Select **Checkout manager**
and follow it to the refusal in [SK-02](SK-02.md#design). The two paths
share a manager. Only one can report the differences. Check the source
range below each diagram. See [SK-05](SK-05.md#browse-the-project-model)
for the selection and checks. The SQL model for UC-001 remains separate.

## Review in either direction

Choose a goal above or search here for a changed path or symbol. For example,
start at `assets/SecurityEvents.py` in SK-01, follow the packaging decision
to its acceptance case, then inspect the delivered bytes in the test.
For installation discrepancies, establish whether the target is a user's
entry point or a project's pinned copy before choosing a check.

A person or agent can perform the analysis, design, implementation or test
work. At handoff, retain the scenario ID, the decision under review and the
evidence so far. The repository owner decides publication. Each installation
owner decides adoption. [Earlier skills review](review-2026-12-20.md) ·
[BMSMTP field report](bmsmtp-2026-12-15.md) ·
[Policy](../../DECISIONS.md) · [Changelog](../../CHANGELOG.md)
