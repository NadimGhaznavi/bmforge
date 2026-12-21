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

From the repository root, render into a fresh directory and compare before
replacing a published image.

```sh
preview=$(mktemp -d)
for lang in en uk; do
  python3 .agents/skills/bmforge-graphics/scripts/compose.py \
    "diagrams/project-skills.$lang.svg" --project BMForge \
    --logo pages/images/bmforge.png --output "$preview/project-skills.$lang.svg"
  cmp "$preview/project-skills.$lang.svg" "pages/images/project-skills.$lang.svg"
done
```

The separate [desktop capture](../pages/images/bmforge-uc-001.png) shows
UC-001 in the English Qt view at 1200 × 1060. It uses the
[draft model](../model/bmforge.sql) at v0.33.0 with the
[offscreen navigation fixture](../tests/test_browser_gui.py).
Review both homepages at phone and desktop widths. Open each visual at
full size and check its labels, links and alternative text.
