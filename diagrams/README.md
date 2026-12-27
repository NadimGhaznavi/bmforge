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

The site uses [bmtheme](https://github.com/NadimGhaznavi/bmtheme) for the
logo, mountains and footer. [The homepage renderer](render.py) uses the
pinned graphics composer, removes the duplicate header and scenery, and
crops the view to the architecture. The dark canvas keeps the white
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
