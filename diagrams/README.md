# Homepage diagrams

The two project-skills foregrounds use the architecture template pinned in
[the graphics skill](../.agents/skills/bmforge-graphics/SKILL.md) at
BMForge v0.33.0. Keep the same relationships in both languages.

- [Engineering contract](../pages/engineering-contract.md) and
  [project instructions](../AGENTS.md) explain how the architect directs Codex.
- [Project setup](../pages/codex-skills.md) and
  [the manager](../skills/bmforge/scripts/manage.py) explain how a selection
  from the library becomes local skills that guide Codex.
- [The component blueprints](../pages/component-blueprints.md) and
  [installation contract](../pages/component-installation.md) explain why
  the project owns what Codex builds and deploys its own application code.

## From one architect to a K3s deployment

The architect’s sketch separates direction of development from approval
of IT operations. Each column represents one application. [BMDynIP](https://github.com/NadimGhaznavi/bmdynip),
[MyCount](https://github.com/NadimGhaznavi/mycount) and
[DevLog](https://github.com/NadimGhaznavi/devlog) each have their own
agent, skill selection and GitHub repository. The projects share a source
of standards and an IT service. The horizontal line from BMForge branches
to a separate copy of the selected skills in each project.

DevLog illustrates the third application because BMOps records its
[verified rollout](https://github.com/NadimGhaznavi/bmops/blob/v0.8.0/docs/up/UC-033.md#walleye-production-acceptance).
The diagram describes the delivery process. Actual placement and version
require separate observations for each workload.

| Arrows | What a visitor should infer | Decision or example |
| --- | --- | --- |
| Architect → each application | One person directs three agents and decides the design. | [Engineering contract](../pages/engineering-contract.md) |
| Architect → BMOps | The same person acts as operator to approve a specific request. | [Approval and recovery](https://github.com/NadimGhaznavi/bmops/blob/v0.8.0/docs/delivery.md#approve-and-recover) |
| BMForge → each set of pinned skills | Local guidance directs that application’s agent. The project owns its code and tests. | [SK-03](../docs/up/SK-03.md) |
| Application agents → BMOps | The owner’s Kerberos ticket authenticates the request. BMOps checks the grant for that project and environment. | [BMOps UC-007](https://github.com/NadimGhaznavi/bmops/blob/v0.8.0/docs/up/UC-007.md) and [SR-001](https://github.com/NadimGhaznavi/bmops/blob/v0.8.0/docs/up/SR-001.md) |
| BMOps → FreeIPA | BMOps can provision a database credential in Vault or request a TLS certificate. | [UC-010](https://github.com/NadimGhaznavi/bmops/blob/v0.8.0/docs/up/UC-010.md) and [UC-016](https://github.com/NadimGhaznavi/bmops/blob/v0.8.0/docs/up/UC-016.md) |
| BMOps → K3s | A publication request identifies a project release tag. Only a verified image is eligible for a separately approved rollout. The application runs without BMForge. | [SK-01](../docs/up/SK-01.md#container-publication) and [managed delivery](https://github.com/NadimGhaznavi/bmops/blob/v0.8.0/docs/delivery.md) |

## Render and check

The site uses [bmtheme](https://github.com/NadimGhaznavi/bmtheme) for the
logo, mountains and footer. [The homepage renderer](render.py) uses the
pinned graphics composer, removes the duplicate header and scenery, and
uses a taller crop for the homepage so the architect’s arrows can fan out
to the projects. The outer arc carries approval directly to BMOps. The
three server icons represent a cluster and make no claim about the number
of active nodes or workload placement. The dark canvas keeps the white
arrows readable when a visitor opens the SVG directly.

From the repository root, render into a fresh directory and compare before
replacing a published image.

```sh
preview=$(mktemp -d)
python3 diagrams/render.py "$preview"
for lang in en uk; do
  cmp "$preview/project-skills.$lang.svg" "pages/images/project-skills.$lang.svg"
done
```

The [project model](../pages/project-model.md) now replaces the homepage screenshot.
The historical [desktop capture](../pages/images/bmforge-uc-001.png) shows
UC-001 in the English Qt view at 1200 × 1060. It uses the
[draft model](../model/bmforge.sql) at v0.33.0 with the
[offscreen navigation fixture](https://github.com/NadimGhaznavi/bmforge/blob/v0.36.4/tests/test_browser_gui.py).
Review both homepages at phone and desktop widths. Open each visual at
full size and check its labels, links and alternative text.
`scripts/test --case TC-SK-01-02` rebuilds both images, checks the agent,
skills and repository inside each application and compares the paths.
Check the meaning and direction of each arrow against the table.

On the working tree based on `559832a`, TC-SK-01-02 and the offline
BMOPS-PUBLISH check passed. Both diagrams were inspected in Chrome at
1536 and 768 pixels. Local previews with BMTheme CSS at 1280 and 390
pixels opened the matching standalone SVG in both languages. At phone
width the paragraph provides the readable summary. This checks the site
sources only. Publication and live rollout remain separate operations.

## Offline orientation

[Workflow emphasis](workflows.svg) interprets USDP chapters 5 and 12 for
one illustrative project. The highlighted iteration crosses all five
workflows. [Traces](traces.svg) connects D-04 to the six perspectives in
[the guide](../skills/bmforge/references/usdp.md). Dashed spokes mean
correspondence in either direction. The shapes show no measured quantities.

The same render command creates compact standalone `workflows.svg`
and `traces.svg` for `skills/bmforge/references/usdp/`. Compare both
with the delivered files. Omitting the repeated artwork keeps the figures
small in independent pins. The source book figures stay local.
