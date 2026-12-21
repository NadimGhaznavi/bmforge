# BMForge v0.35.0 · Zaffre

[Project guide](README.md) · [Wisteria review](review-0.33.0.md) · [Testing](testing.md)

## Scope and criteria

Compare the candidate with v0.34.0 Xanadu at
`b1488ca3028bcbea0cfd05a4b47bbb256c4f28f5`. The architect selected
[bmtheme](../../DECISIONS.md) first for this site and then for the
[Pages skill](../../pages/jekyll-setup.md). A reader should see one
project masthead, reach a guide and return in the chosen language.
A project owner must be able to install the guidance without changing
any website files.

## Package impact

- [SK-01](SK-01.md) changes nine inputs to `bmforge-github-pages` 0.2.0.
  The entry point describes the new theme. Selection, prerequisites,
  the manager and publishing workflow stay unchanged. The theme supplies
  layout and scenery at build time. Keep the graphics pin unchanged.
- [SK-03](SK-03.md) preserves project files on attachment. The owner
  applies the scaffold separately. Keep the project's domain, base path,
  translations, logo and counter identifier.
- BMForge’s [homepage diagrams](../../diagrams/README.md) keep their
  editable foregrounds and dark canvas for standalone reading. The site
  renders the frame once. No desktop, model, database, deployment or
  runtime localization changes are needed.

## Verification

On the working tree, TC-SK-03-18 rejected the former scaffold, then passed
all four methods with the revised package. It checks new project setup,
attachment, update notification and refusal on a missing resource.
TC-SK-01-02 checks the two BMForge homepages and their navigation.

A disposable Jekyll 4.3.4 build used the local bmtheme 0.1.0 layout and
assets at `99f6012` in place of the remote fetch, without optional plugins.
At both the domain root and `/project`, the rendered site had one logo,
one MyCount script, working guide and return links, and a localized home
link. A single-language guide had no language selector. The BMForge site
preview also covered phone and desktop widths. These are local observations.

## Release decision

The owner authorized the commit, push and DevLog publication. Use the
[full checkpoint](SK-04.md) to record the exact clean commit and results
after verification. Treat the two [adopter observations](UP-01.md#open-observations)
separately. Verify the published refs and DevLog record, then stop.
Consumer upgrades and site changes belong to their owners.
