---
title: Changelog
lang: en
locale: en-US
language_name: English
translation_key: bmforge-changelog
permalink: /CHANGELOG/
---

## [Unreleased]

### Summary

BMForge now uses the same Next Rel release instructions from the user
and project copies of the DevLog skill. Maintainers tracing deployment
dependencies can follow the CMDB guide to the authoritative CWM definitions.

### Changed

- Recorded the CWM source decision and both outage checks for #49.
  The installation guide points to BMCWM’s worked example. Application
  declarations stay unchanged.
- Adopted `bmforge-dl` 0.5.0 from Jabbah (v0.41.0) and verified both
  installations against the tagged package. The Graphics pin and project
  manager remain unchanged.

## [0.41.0] - 2027-01-01 @ 08:07

### Summary

Release owners using the DevLog skill can give just the version.
The agent gets a codename from Next Rel after the checkpoint passes
and keeps it if the same release needs another attempt.

### Changed

- Updated `bmforge.dl` to 0.5.0 with Next Rel instructions, a release
  scenario and isolated checks for supplied names, failed issuance,
  refill warnings and retries. Existing release scripts stay unchanged.

## [0.40.2] - 2026-12-31 @ 15:52

### Summary

The sidebar now names Bear & Moose so readers know where the link leads.

### Changed

- Rename the sidebar link from “My Website” to “Bear & Moose” and keep its destination unchanged.

## [0.40.1] - 2026-12-30 @ 05:14

### Summary

Readers can follow one architect’s decisions across three independent
applications and see how each uses BMForge and requests IT services.

### Changed

- Redraw both homepage diagrams and update their descriptions. BMDynIP,
  MyCount and DevLog each have a Codex agent, pinned skills and a GitHub
  repository. Use curved arrows and a taller homepage view to separate
  the architect’s approval from the agents’ Kerberos requests to BMOps.
  Show FreeIPA provisioning and rollout to K3s. Link to the three
  applications and the account of working with AI at Bear & Moose.
- Document the project boundaries and check that each diagram reproduces
  from source with the same three projects and connections.

## [0.40.0] - 2026-12-27 @ 06:35

### Summary

Readers can follow a participant between BMForge scenarios and trace each
diagram to its editable source. The same Bear & Moose browser works from
a local file or a GitHub Pages site.

### Added

- UP Docs 0.11.0 supplies the BMUml build pin and the page used by BMForge.
  Both homepages lead to the interactive model. The build checks compare
  all 11 views with their sources and reject a damaged input.

### Changed

- GitHub Pages 0.3.0 excludes raw UP sources and reference books. BMForge
  checks the built assets before upload. Sites without public views keep
  the ordinary workflow.
- To adopt, review the UP pin and source list, install the build requirement
  separately and follow two views back to their revision. For a public
  model add the page and build step before Jekyll. Existing application
  dependencies and project scenarios stay under owner control.

## [0.39.6] - 2026-12-27 @ 02:10

### Summary

Maintainers can follow a later deployment check from a scenario or
issue while preserving the evidence used for an earlier release.

### Changed

- Clarified project and issue links in the offline UP guidance. Added a
  dispatch example, tested both paths to the same observation and recorded
  the BMOps reading trial and release review for
  [#48](https://github.com/NadimGhaznavi/bmforge/issues/48).

## [0.39.5] - 2026-12-26 @ 12:08

### Summary

Architects and agents can use the offline UP skill to decide which
assumption to check first, how much to model and whether an iteration
met its goal.

### Changed

- Updated UP documentation to 0.10.0. The examples trace a rejected edit
  back to the editor, check label clearance and show how to verify that
  navigation still works after a refusal. Added an independent reading
  trial and offline checks for the examples, iteration assessment and
  release review in [#47](https://github.com/NadimGhaznavi/bmforge/issues/47).
  Recorded the package and test environment review in SK-05.

## [0.39.4] - 2026-12-26 @ 06:21

### Summary

The DevLog skill explains how to account for active work across tasks
and why concurrent sessions can make time estimates less precise.

### Changed

- Clarified when to start tracking, how to minimize gaps between tasks
  and why agents should follow the same procedure during concurrent sessions.
  Recorded the offline checks and release rehearsal in SK-01.

## [0.39.3] - 2026-12-25 @ 08:18

### Summary

The Project skill directs agents to use the Unified Process from the
first discussion through release. Agents go directly to BMOps for IT
services and managed image publication so operators can approve the
release and verify both registry copies before rollout.

### Changed

- Updated Containerization 0.9.0 and generated guidance to route publication
  through BMOps. Added an offline regression check for direct publication
  instructions and reviewed the publisher receipt against BMOps v0.3.0.
- Put the actor's goal and scenario before architecture in the Project
  skill and starter. Check that guidance in a generated project.
- Retired the duplicate `bmforge-bmops` package, provisioning instructions
  and examples. Linked the BMOps handoff from setup and project guidance.
- Kept integrity checks available for retired pins. Source comparisons
  flag missing catalogue entries and continue with the remaining skills.
- Mapped shared responsibilities across skills. Aligned the transaction
  evidence review with DB Server 0.7.0 and tested the IT handoff and
  preservation of existing files in disposable projects.
- Refreshed BMForge's DevLog and Graphics pins, project manager and
  workstation entry point to v0.39.2.

## [0.39.2] - 2026-12-24 @ 17:42

### Summary

Native and K3s dev projects can request a database through BMOps and
reuse it after reinstall. Application scripts no longer need DBA access.
Operators verify delivery and migrations before checking workload health.

### Added

- Added the optional bmforge-bmops skill, a BMOps v0.1.2 request example,
  an editable scenario and checks for offline adoption and preservation.

### Changed

- Updated DB Server 0.7.0, Installation 0.6.0, Credentials 0.3.0 and
  Containerization 0.8.0 to keep database administration with infrastructure.
  Retained non-database secret management and image publication.
- Removed application resource scripts and their release requirements.
  Test rejection of infrastructure inputs, issuer ownership and each
  distribution in isolated projects.

## [0.39.1] - 2026-12-24 @ 16:08

### Summary

Agents can now check whether the application participates before creating
a use case. This keeps outside work out of the model while preserving
useful read-only inquiries.

### Changed

- Updated the shared offline guide and UP documentation 0.9.0 starters
  to distinguish outside work, a standalone inquiry and a response within
  another flow. Added delivery and preservation checks and a separate
  offline reading trial for [#46](https://github.com/NadimGhaznavi/bmforge/issues/46).

## [0.39.0] - 2026-12-24 @ 04:31

### Summary

Agents now pause when a defect or missing capability belongs to another
project we own. The architect can arrange one upstream fix before consumers
build separate workarounds. DevLog descriptions focus on the work and result.

### Added

- Added the ownership check to the engineering contract, offline guide,
  BMForge instructions, new project instructions and RCA workflow. Documented
  the handoff and tested delivery through the skill packages.

### Changed

- Clarified when to mention DevLog in task descriptions and Git subjects.
  Added a check that the installed skill includes this guidance.

## [0.38.1] - 2026-12-24 @ 03:03

### Summary

Existing projects can pin all seven native skills without generating
application files or replacing their release tooling. Release reviews
now cover the test environment, and BMForge checks its diagrams without
requiring a desktop stack.

### Changed

- Extended `bmforge.checkpoint` 0.2.0 and `bmforge.testing` 0.3.0 to review
  test ownership, fixtures and dependencies. Full discovery names unused
  procedures and unmapped methods, including passing checks.
- Updated `bmforge.up-docs` to 0.8.0. Replaced BMForge's Qt test with
  structural checks for editable diagrams. Removed BMUml, PySide6 and
  shiboken6 from test requirements. Application dependencies are unchanged.

### Fixed

- Allowed explicit selection of `bmforge-project`, `bmforge-constants`
  and `bmforge-localization` through both `attach` and `add`. Documented
  the ten-skill setup from [#45](https://github.com/NadimGhaznavi/bmforge/issues/45)
  and tested both paths with local integrity and source checks. See the
  [Orchid review](docs/up/review-0.38.1.md) for adoption and verification.

## [0.38.0] - 2026-12-23 @ 04:17

### Summary

One DevLog timer covers discussion, analysis and implementation through
testing for each issue. Agents keep temporary repositories out of live reports and
describe the outcome even when work ends without Git.

### Changed

- Updated `bmforge.dl` to 0.4.0 with a worked example, fixture isolation
  rules and installation checks. Require a description in the daily report
  for every completed task. Adoption requires DevLog support for descriptive
  closure, which 2.1.0 lacks.

## [0.37.3] - 2026-12-23 @ 04:04

### Summary

Non-root containers can read application files and run tracked commands
copied from the release checkout without special host permissions.

### Fixed

- Limited the build context permission change to Git in
  `bmforge.containerization` 0.7.0. Documented the modes, added regression
  checks for private publication files and readable payloads, and verified
  the fix in an offline Podman image ([#44](https://github.com/NadimGhaznavi/bmforge/issues/44)).

## [0.37.1] - 2026-12-23 @ 03:40

### Summary

Agents can finish verification and publication in DevLog without making
an extra commit. One explicit `dl publish` request covers the commits
and pushes needed to prepare the agreed release.

### Changed

- Updated `bmforge.dl` to 0.3.0, its starter, project and release guidance,
  installation tests and Hyacinth release review. Agents review every path, restart tracking after
  each candidate commit, verify the final clean commit and run `dl close`
  after publication checks or other work that finishes without a commit.

## [0.37.0] - 2026-12-23 @ 03:09

### Summary

BMUml 1.3.0 now runs the read-only desktop browser. BMForge retains the
project model and installs the engineering library without Qt, a database
login or a desktop command. The architect retired the relay workspace.

### Changed

- Moved the launcher, settings example, UI and desktop tests to BMUml.
  Updated the project guide, lifecycle checks, CMDB description and
  release review. The library installer refuses existing desktop manifests.
- Tested the model transaction directly with the canonical database manager
  and kept offline guide rendering in the test environment.

### Removed

- Retired the BMSMTP review workspace, editor, chat integration and fixtures.
  Existing operator files and review history are untouched.

## [0.36.4] - 2026-12-23 @ 02:53

### Summary

Operators can verify container resources and credential delivery without
DBA access or changes to existing settings. One explicit BMForge publication
request also covers the candidate commit and push. The test guide explains
how to restore GIF test discovery when the local
environment lacks Pillow.

### Added

- Added `scripts/verify-container.sh` to Containerization 0.6.0 for #43.
  Updated the skill, runbook, scenario, project generator and release checks.
  Added tests for ownership, delivery and unchanged resources across all recipes.

### Changed

- Clarified BMForge release authorization and documented the Dahlia review.

### Fixed

- Documented the missing `PIL` import and the focused check for all three
  GIF cases using the existing Pillow pin in `requirements-test.txt`.

## [0.36.2] - 2026-12-23 @ 02:37

### Summary

DevLog now counts time spent discussing a project, reviewing it and
installing skills, even when the task involves no edits.

### Fixed

- Require a successful `dl start` before every new or resumed task in
  opted-in projects, including the first installation of `bmforge-dl`.
  Updated the draft to 0.2.0 and checked the setup guide, generated
  instructions and offline package in disposable projects.

## [0.36.1] - 2026-12-23 @ 02:25

### Summary

A missing template no longer hides other skill updates or the manager
update. Owners can check older projects from a trusted BMForge checkout
while keeping their installed files intact.

### Fixed

- Report the affected skill and missing input, finish the offline comparison
  and exit with status 2 for incomplete results. Document recovery and test
  renamed and missing templates, local edits and installation refusal (#42).

## [0.36.0] - 2026-12-22 @ 06:25

### Summary

The BMSMTP workspace prototype brings a text conversation and four
linked views into one window. The architect and agent can discuss
how a decision affects design, deployment and tests. Each skill carries
a short visual introduction to this way of working offline.

Native and container deployments now have separate commands. Container
operators can prepare credentials and storage independently of publishing
an image or rolling it out.

### Added

- Open a BMSMTP checkout with `--project` to explore a draft relay model,
  inspect and edit text files, review external changes and record decisions
  locally. Read-only Codex chat can suggest a related view. The original
  SQL browser remains available with no project argument.
- Exercise the desktop interaction, external changes, file protections,
  chat failures and installed launcher with disposable relay fixtures.

### Changed

- Updated Unified Process Documentation to 0.7.0. New project instructions
  introduce our human–AI workflow. Linked topics and two illustrations
  show how the work overlaps and how a shared rule connects six models.
  Installation tests check offline navigation and detect edited topics.
- Split Installation and Containerization in specification 0.5.0. Native
  scripts retain their existing roles. Containers use `provision-container.sh`
  and `deprovision-container.sh`. Both distributions keep credentials on
  ordinary removal and retire them only after confirmed decommission.
- Set both `config` and `database` to `null` in `container.json` for
  credential delivery alone. An empty config object still requests storage.
- Updated project setup, skill bundles, guides and scenarios for native,
  container-only and combined distributions. Release preflight checks the
  selected scripts without running them. Added tests for selection, release
  refusal, resource ownership and credential delivery failures.

## [0.35.0] - 2026-12-21 @ 05:27

### Summary

BMForge’s English and Ukrainian site and the GitHub Pages skill now
share the Bear & Moose layout. Each project keeps its logo, content and
URLs. Owners choose when to upgrade the skill and apply the new theme.

### Changed

- Updated the Pages contract to 0.2.0, the skill catalogue, setup guides
  and scenario starter. The scaffold selects `NadimGhaznavi/bmtheme`,
  adds a subtitle and leaves the logo and author profile to the theme.
- Updated multilingual guidance for explicit language links and localized
  home paths. Guide links now apply the project base path once.
- Extended the installation checks and test model to cover the new
  scaffold alongside preservation of existing sites. Recorded the
  [Zaffre release review](https://github.com/NadimGhaznavi/bmforge/blob/v0.35.0/docs/up/candidate.md).
- Selected `NadimGhaznavi/bmtheme` for the site and removed settings and
  button styles specific to the previous theme.
- Updated the homepage renderer, both SVGs and their maintenance guide.
  The navigation check now verifies the theme and catches duplicate
  branding in either language.

## [0.34.0] - 2026-12-21 @ 04:32

### Summary

Visitors can start with Codex, browse the catalogue or see the desktop
application from either homepage. A diagram shows how skills travel with
the code, and a screenshot shows BMForge browsing its own use cases.

### Added

- Pinned DevLog and Bear & Moose graphics guidance for this repository
  from v0.33.0. DevLog tracks authorized work. The graphics skill supplies
  the shared artwork and composer for the editable diagrams in `diagrams/`.

### Changed

- Shortened the English and Ukrainian homepages, updated site metadata
  and linked the detailed lifecycle diagrams from both technical references.
  Added desktop navigation and documented DevLog adoption in Ukrainian.
- Extended the existing navigation check to cover both languages and
  their images. Kept editable foregrounds out of the published site.

## [0.33.0] - 2026-12-20 @ 20:27

### Summary

BMForge and new Python applications now get BMUml from PyPI. The desktop
and editable guides use the same package for offline diagrams. Projects
can also opt in to have Codex manage DevLog tracking.

### Added

- Added the optional `bmforge-dl` skill. Codex starts tracking when work
  begins and uses DevLog for authorized commits, merges and releases.
  Documented recovery after partial failures and added checks for independent
  installation and preservation of existing release tooling.

### Changed

- Pinned `bmuml==1.2.0` in BMForge and the application scaffold. Installation
  0.3.0 verifies the deployed import. Setup checks cover file collisions
  and the adoption notice for existing projects, which retain their files.
- Updated Unified Process documentation to 0.6.0. The guides and templates
  use editable BMUml JSON with guarded replies and loops. Qt tests cover
  diagram rendering, keyboard order and selection in the read-only browser.

### Removed

- Retired the bundled Mermaid renderer and its license. The offline upgrade
  test checks removal of the old files and loads BMUml from the app's venv.

## [0.32.0] - 2026-12-20 @ 17:32

### Summary

Each BMForge skill now includes an offline guide to reasoning from a
user's goal to a working system. Projects can also see which agreed
outcomes still lack evidence even when every existing test passes.

### Added

- Added **USDP for agents** with five workflows, a linked glossary and two
  editable diagrams following a disputed schedule change. Each skill links
  to the relevant topic in its own pin, including when attached alone.
- Added `scripts/test --coverage` and a project inventory for database
  transactions, ZeroMQ recovery and the testing command itself. A preview
  shows which cases exist without running them.
- Added checks for transaction visibility across two MariaDB connections,
  rollback after a rejected insert, the desktop reader's commit and the
  rollback rule delivered in the DB Server skill. The write tests require
  a separate disposable schema.

### Changed

- Updated Unified Process documentation to 0.4.0. The project index and
  starters lead to the local guide. Added checks for offline navigation,
  guide integrity and update reporting across shared skills. Flagged
  site-specific links in other technical guidance for review under UP-05.
- Updated the optional `bmforge-testing` specification and offline skill
  to 0.2.0. The worked example, review guidance and UP-01 evaluation
  distinguish inspections, substitutes and execution on a real target.
  The framework tests now remove the final case and its check to verify
  that the missing observation stays visible. Recorded UP-04 to review
  changes in which observations a project requires.
- Made the driver reject a write in the transaction test. This exposed a
  deliberately suppressed write exception that passed the earlier checks.
- Consolidated the offline skill and test evidence in the Plum release
  review and retained the separate Ochre review.

## [0.31.0] - 2026-12-20 @ 16:48

### Summary

BMForge now traces its tests to use cases and engineering rules. A project
can adopt the same method offline, preserve its own work and review the
exact commit before release.

### Added

- Added the optional `bmforge-testing` skill with a USDP testing standard,
  a worked model, an evaluation starter and a standalone unittest command.
  Projects can attach it offline without replacing their own tools.
- Added `scripts/test`, test requirements and a project model covering
  the desktop, engineering library, skill adoption, deployment and release
  rehearsals. The command checks for missing results, discovers additional
  tests and isolates cached bytecode on each run.
- Added `bmforge-checkpoint` for optional iteration cleanup and mandatory
  release review. New projects receive it by default. Existing projects
  can attach it independently. The release scripts in BMForge and its
  project template reject missing or stale reviews before publication.

### Changed

- Connected the README, English and Ukrainian guides, UP scenarios and
  skill maintenance procedure to test plans and evaluations. Recorded
  controlled faults and proposed USDP improvements for missing evidence,
  retests and build identification.
- The browser installer selects the scripts it ships explicitly. The
  test launcher, test model and development dependencies stay in the checkout.
- Rewrote the agent guide around BMForge's goals, with worked examples
  from the desktop browser and skill adoption. Links lead directly to
  the relevant sections of the local Unified Process and UML books.
- Excluded `docs/references/unified-process/` from Git so the read-only
  books stay local. The published site already excludes `docs/`.
- Bootstrap and release rehearsals now share real package inputs. Check
  the identities, navigation, approved modules and acceptance sections
  of packaged contracts. Rehearse testing and UP adoption from a local tag.
- Grouped browser steps by use case in one pass. Tests cover ordered
  steps and empty flows across multiple cases.
- Simplified ownership checks in both installers and reused one offline
  wheel fixture for initial installation and dependency upgrades.
- Retired obsolete DevLog setup notes and a stale browser failure report.
  Preserved the BMSMTP findings and proposed acceptance checks with the
  project evidence.

### Fixed

- The project and template metadata checkers require explicit filesystem,
  database and listener inventories. Use empty tuples when adopting the
  checker in a project with no resources in a category.
- Strengthened checks for stale selection details, MariaDB write refusal,
  unchanged models after uninstall, rollback errors, owner edits during
  skill attachment and unavailable installation comparisons.
- BMForge and its project template reject truncated checkpoint records
  and embedded NUL bytes before fetching. Both scripts recheck branch
  ancestry after confirmation to catch unreviewed changes on `dev` or `main`.
- Skill setup now shares one pinning procedure, refuses uncommitted inputs
  and protects existing agent instructions and redirected skill directories.
- The project installer copies constants before checking deployed imports.
  A failed install or upgrade still leaves the success marker unchanged.
- Selective deployments validate prior ownership before copying and only
  remove files listed in the previous manifest. Temporary writes preserve
  neighboring files. The tools check release history against source constants
  and read the last installed version from its success marker.

## [0.30.0] - 2026-12-20 @ 14:33

### Summary

BMForge now uses its own Unified Process guidance to review skill changes.
Maintainers can trace a requirement to its tests and compare a user's
installation with a release while leaving project decisions and pins intact.

### Added

- Compare the user-level BMForge skill with a selected local Git revision
  using `check-entry`. Report missing, changed and extra files separately.
- Group available project skill updates by changed source file in `check`.
  Only intact pins supply evidence for a file-level comparison.
- Trace skill maintenance, distribution and project adoption through
  BMForge's own scenarios and an isolated release rehearsal.

### Changed

- Make each skill's package inputs available for impact analysis through
  the same file map that builds its offline bundle.
- Separate setup and maintenance instructions. Unified Process Documentation
  0.2.0 guides each role through test design, release review and verification
  of deployment evidence.

### Fixed

- Preserve final newlines when testing released package metadata and follow
  the component catalogue when checking visualization skill navigation.
- Check the actual security event producer delivered to a project without
  depending on how the packaging function is written.

## [0.29.0] - 2026-12-19 @ 16:45

### Summary

Application teams can now prepare BMCyber registrations for specific public
endpoints, local journal protection or both. Gateway teams can select
HAProxy and Keepalived independently for routing and address failover.

### Added

- Package independent HAProxy and Keepalived `0.1.0` specifications with
  scenario starters, catalogue entries, acceptance checks and offline tests
  for selection, pin integrity and project documentation.
- Add `bmforge-bmcyber` 0.1.0 for BMCyber v0.4.8 with an inactive version 1
  example, a review scenario and offline installation tests. Update HTTP
  0.6.0 and related skill guidance to distinguish trusted visitor requests,
  private probes and local enforcement.

## [0.28.0] - 2026-12-19 @ 07:55

### Summary

Applications and provisioning tools now verify the MariaDB cluster over
TLS 1.3. A single application credential can serve multiple approved
client networks while access remains restricted to those sources.

### Changed

- Update DB Server 0.6.0, Credentials 0.2.0 and Containerization 0.3.0
  with a verified cluster connection, matching `account_hosts` declarations,
  TLS-required logins and per-source grants. Cover certificate failures,
  interrupted rotation and revocation, and adopt the canonical manager and
  PyMySQL 1.2.0 in the BMForge browser.
- Check component specifications through the technical catalogue and the
  authoritative ZeroMQ contract so the module and version checks run.

## [0.27.0] - 2026-12-16 @ 04:33

### Summary

Architects can follow a use case through analysis and design to the project
files and tests, then trace a change back to its original purpose.

### Added

- Include `bmforge-up-docs` 0.1.0 in the new-project baseline. Supply editable
  scenarios for selected skills, an application template and an illustrated
  review example. Existing projects can create missing pages offline without
  replacing local decisions. Cover pin integrity, links and rollback in tests.

## [0.26.0] - 2026-12-15 @ 18:21

### Summary

Native and container projects now share one uninstall command. Uninstall
destroys application data and keeps credentials for reuse. Operators can
also retire owned credentials immediately or after a previous uninstall.

### Added

- Pin `bmforge-credentials` 0.1.0 for new projects. Include a non-secret
  manifest and scripts for FreeIPA Vault, dedicated MariaDB accounts,
  protected files and K3s Secrets. Support explicit adoption in existing projects.

### Changed

- Installation and containerization 0.2.0 use `scripts/uninstall.sh` for
  destructive cleanup. Remove the separate container removal script. Preview
  with `--check` and confirm `--decommission` before revoking credentials.
  Cover ownership, cancellation, repeated removal and reuse with local fixtures.
- Remove the browser's installed settings on uninstall while preserving the
  administrator's original configuration, database and login.

## [0.25.0] - 2026-12-15 @ 03:13
Codex now works directly in `/opt/dev/<repo>` by default. The BMForge
entry point, core project skill and generated instructions reserve
separate worktrees for explicit requests.

### Summary

Projects can publish a release image to BMConHub with one command and
manage their data separately using the same scripts across projects.

### Added

- Optional `bmforge-containerization` 0.1.0 skill, release recipe, diagnostic
  runbook and tested scripts for verified publication, repeatable provisioning
  and complete removal of owned data while retaining credentials.

## [0.24.0] - 2026-12-13 @ 04:44

### Summary

Introduce BMForge's own desktop browser with a first, read-only use-case view
and an installed `bmforge` command managed through its installation lifecycle.
Keep the locally installed entry-point skill aligned with the published source
so new ZeroMQ skill bundles include the complete technical contract.
Projects can now share the Bear & Moose landscape and diagram conventions while
keeping their own logo, labels and connections editable.

### Added

- Install an owned `/usr/local/bin/bmforge` command targeting the deployed
  browser launcher and isolated runtime. Preserve unrelated commands, verify
  the executable before recording installation success, and remove the owned
  command on uninstall. Cover ownership and actual PATH execution in tests.
- Add a PySide6 Qt WebEngine browser backed by MariaDB, with a local Mermaid
  renderer, localized dark web presentation, and a project-local SQL snapshot
  containing a single draft use case for human review. Document the USDP
  ownership boundary and the intentionally incremental browser scope.
- Cover database read-only access, actual Qt/Mermaid rendering, keyboard
  navigation, and offline installation lifecycle with focused browser tests.
- Optional `bmforge-graphics` skill and `bmforge.graphics` 0.1.0 specification
  with pinned artwork, four SVG templates, a standalone SVG composer, worked
  examples and checks for installation, integrity and diagram composition.

### Changed

- Extend BMForge's existing installation lifecycle with an owned Python
  environment, preserved database configuration, deployed-model readiness
  checks, and cleanup that retains the separately administered database.
- Refresh the installed BMForge skill manager from published revision
  `7554b12a17332876f69d845fa752c4945cf6a3a0` (`0.23.1`), including the corrected
  ZeroMQ specification path.

## [0.23.1] - 2026-11-10 @ 17:57

### Summary

Make the ZeroMQ component easier to understand and inspect through diagram-led
use cases, analysis roles, design elements and links to pinned source code.
Keep the full `0.4.0` technical contract authoritative for pinned Codex skills.

### Changed

- Replace the dense human-facing ZeroMQ page with a compact traceability draft,
  two dark-themed diagrams and links from requirements to reference classes.
- Move the unchanged technical requirements and acceptance checks to a dedicated
  contract page, and point skill installation and technical guidance to it.
  No ZeroMQ runtime requirements, dependencies or specification version change.

## [0.23.0] - 2026-11-03 @ 17:31

### Summary

Show how a project ships its development knowledge alongside its source code.
Keep both human-facing homepages brief and replace the stage-card diagrams with
English and Ukrainian architecture views in the BMDynIP visual style.

### Changed

- Show the human architect, AI agent, project repository, pinned component skills,
  contributors and independent application runtime with icons and labeled flows.
  Include source distribution with bundled skills and reviewed specification
  feedback, without changing BMForge's implementation or component contracts.
- Explain the contributor benefit in both homepages while shortening the
  surrounding copy; preserve the technical-reference navigation and shared theme.

## [0.22.2] - 2026-11-01 @ 06:00

### Summary

Add native English and Ukrainian SVG architecture diagrams in the established dark
osoyalce visual style, so both BMForge homepages explain the SDLC and its
continuous-improvement loop at a glance.

### Fixed

- Release issue.

### Changed

- Replace the English homepage's temporary HTML flow with an accessible SVG.
  Give Ukrainian visitors the same concise overview and a localized SVG.
  Move the former Ukrainian technical catalogue to its own reference page.
- Remove superseded homepage-specific CSS; keep SVGs self-contained, with
  no new Jekyll, runtime or JavaScript dependencies.


## [0.22.0] - 2026-11-01 @ 05:36

### Summary

Keep BMForge's security-event integration standards clean and current: emit
timestamp-free journal messages, match Fail2ban's actual journal-prefixed lines,
and validate the native service end to end. Application updates are explicit
refactors, not compatibility migrations.
The site now separates the brief human-facing SDLC overview from the full
agent-facing engineering reference.

### Changed

- Replace the dense homepage with a responsive SDLC flow and explicit feedback
  loop; retain the existing task index, component catalogue and links in a
  dedicated technical reference without changing runtime specifications.
- Advance Security Events to draft `0.1.1`: omit embedded timestamps from the
  canonical `MESSAGE` and use journald's trusted event time; keep one
  fire-and-forget emit call and no application ban state.
- Advance Fail2ban to draft `0.3.1`: use the native 1.1.x `common.conf` journal
  prefix with unit-scoped matching, separate config/bindings/journal/filter
  checks, and two distinct countable-event acceptance cases with independent
  thresholds and overlapping-jail behavior.
- Define only the current owned native `.conf` defaults and separate operator
  `.local` overrides. Conflicting effective settings fail validation; legacy
  configurations are refactored by consuming applications, never migrated by
  BMForge.
- Add `manage.py verify` to check locally pinned skill and manager hashes
  without Git, network, cache freshness checks or writes, while leaving the
  original Git-based `check` for update discovery.
- Clarify current-spec-only adoption in agent guidance and lifecycle policy.

### Added

- Add realistic journal metadata fixtures and offline regression tests for
  native journal prefixes, fixed event names, IPv4/IPv6 and unit scoping, plus
  no-Git pin-integrity tests. Native live journal/Fail2ban acceptance remains
  required on a disposable systemd host.


## [0.21.2] - 2026-10-31 @ 17:44

### Summary

Separate application security-event publication from ban enforcement using
native systemd journald as the sole event channel. An application emits one
semantic event; Fail2ban, BMCyber and nftables retain their existing ownership
of native counting, local ban requests and kernel enforcement.

### Added

- Introduce optional `bmforge-security-events` with draft `0.1.0`
  specification, tiny stdlib-only Python producer asset, trusted request-context
  binding, fire-and-forget semantics and strict single-line journal formatting.
  The skill can be installed/attached independently without HTTP, ZMQ,
  Fail2ban or nftables.
- Add unit and pinned-skill regression tests covering isolated/nested/concurrent
  request contexts, IPv4/IPv6, invalid source/event injection, independent
  skill setup, offline asset pinning and update notifications.

### Changed

- Advance Fail2ban to draft `0.3.0`: native `backend = systemd`, unit-scoped
  `journalmatch`, explicit host journal dependencies, native per-IP
  `findtime`/`maxretry` and end-to-end tests from actual application requests
  rather than log-file fixtures. Keep the existing ZMQ prerequisite only in
  the blocking project, and leave kernel blocking unchanged.
- Advance HTTP to draft `0.5.1` with optional trusted client-source handling
  at the request boundary: verified proxy peers, overwritten headers,
  IPv4/IPv6 normalization and request-context isolation.
- Update the BMForge component catalogue, Codex entry-point guidance, manager
  bundle, blueprint, decision record and installation-independent acceptance
  workflow. Application repositories and production hosts remain untouched.


## [0.21.1] - 2026-10-31 @ 11:33

### Summary

Make the production Python virtual-environment contract enforceable by the BMForge
installer and explicit for all consuming application entry points, not just the
systemd service.

### Changed

- Advance the installation specification to draft `0.1.3`. Verify host
  `venv`/`ensurepip` prerequisites without requiring application packages
  globally, and use the installed Python environment for requirements,
  dependency checks and configured service/client imports.
- Track `venv_owned` before creation, reject unowned or checkout-backed
  environments and editable/development dependencies, and keep failed
  installation or upgrade attempts from advancing successful-version markers.
- Require the complete deployed runtime path in systemd, CLI/client launchers,
  Fail2ban actions and health probes. Runtime must work after the development
  checkout becomes unavailable; no new deployment framework is introduced.
- Expand lifecycle tests for read-only `--check`, dependency and import
  failures, environment ownership and cleanup, developer venv exclusion, and
  an offline pinned-wheel upgrade with checkout-independent imports.
- Correct the installation contract test's outdated bootstrap manager location.
- Clarify the BMForge-first repository boundary in agent guidance: consuming
  repositories are read-only references until their owners pin the new skill
  and request independent application changes.

## [0.21.0] - 2026-10-31 @ 10:35

This release is named for the element **Bohrium (Bh)**. Bohrium honors Niels Bohr, whose atomic model transformed our understanding of electrons.

### Summary

Isolate deployed Python dependencies under each application's `/opt/prod` installation instead of depending on a development checkout.

### Changed

- Advance installation specification to draft 0.1.2; add an opt-in production `.venv` to the existing installer template, with declared requirements installed before the successful-version marker.
- Require runtime service paths to use deployed Python and code, exclude source virtual environments, and document lifecycle and independence checks.


## [0.20.0] - 2026-10-31 @ 08:22

This release is named for the element **Rutherfordium (Rf)**.Rutherfordium honors 
Ernest Rutherford, whose experiments revealed the atomic nucleus.

### Summary

Give project documentation sites one reusable GitHub Pages standard, with shared
dark styling, required project branding and a concise, pinned site scaffold.

### Added

- Add optional `bmforge-github-pages` with draft `0.1.0` guidance, configuration,
  homepage/README/guide templates and publishing workflow. Bundle the complete
  resources for offline use through the existing skill manager without selecting
  application HTTP or Git components.

### Changed

- Require each site's own logo, consistent baseurl-aware navigation, wide content,
  author sidebar and front-matter titles without duplicate headings. Trim unused
  configuration boilerplate and document preserving existing sites on adoption.
- Restrict manual Pages workflow runs to `main` as well as push-triggered builds;
  keep scaffold Markdown out of BMForge's published pages.

## [0.19.1] - 2026-10-31 @ 05:50

This release is named for the element **Mendelevium (Md)**. Mendelevium honors Dmitri Mendeleev, whose periodic table anticipated the existence of several undiscovered elements.

### Summary

Keep timed blocking stateless in the service: Fail2ban requests a block, the
service chooses its duration, and the kernel holds and expires the entry.

### Changed

- Advance Fail2ban and nftables to draft `0.2.0`: use ban-only actions,
  accept repeated requests after restarts, and remove application source claims,
  saved deadlines, replay suppression and lifecycle tracking.
  Fail2ban ticket expiry and stop hooks leave enforcement untouched.

## [0.19.0] - 2026-10-31 @ 04:26

This release is named for the element **Fermium (Fm)**. Fermium was discovered 
in debris from the 1952 hydrogen-bomb test and named after physicist Enrico Fermi.


### Summary

Allow applications to use named local sockets for ZeroMQ request/reply messaging
while keeping the existing protocol, client behavior and TCP option.

### Changed

- Extend `bmforge-zmq` to draft `0.4.0` with configurable TCP or local IPC
  endpoints for clients, servers and health probes. Define filesystem access,
  single-instance startup, socket cleanup and consuming-project acceptance
  checks without new runtime modules or changes to the IP-only network schema.

## [0.18.0] - 2026-10-30 @ 20:41

### Summary

Add small, selectable skills for independent per-host blocking: application
security logs feed Fail2ban, a thin local ZMQ action requests bans, and nftables
enforces timed IP entries.

### Added

- Add optional `bmforge-nftables` and `bmforge-fail2ban` skills with draft 0.1.0
  contracts, focused runtime inventories and consuming-project acceptance checks.
  Scope them to owned timed ban sets and the native log/filter/jail/action path;
  leave broader tool features upstream.
- Require explicitly selected or already pinned ZMQ for Fail2ban before any
  installer writes. Keep nftables independently selectable and preserve existing
  pinned skills. Extend the catalogue, decision record and installer checks.

## [0.17.1] - 2026-10-30 @ 04:42

This release is named for the element **Actinium (Ac)**. Actinium-225 is being 
studied for targeted alpha-particle cancer therapies.

### Summary

Standardize local-time HTTP displays and MariaDB text comparison settings so
timestamps are consistent and cross-database SQL avoids collation mismatches.

### Changed

- Advance HTTP to draft `0.5.0`: display local `yyyy-mm-dd hh:mm:ss` timestamps
  with a 24-hour clock and no fractional seconds, using the application's local
  timezone consistently across server and browser views. Align timeline at
  `0.2.0`, preserving unambiguous API timestamps and UTC persistence.
- Advance DB Server to draft `0.5.0`: pin `utf8mb4` / `utf8mb4_unicode_ci` for
  database defaults, tables, character columns and canonical PyMySQL connections;
  require effective-setting checks and cross-database join validation on adoption.
  Existing application upgrades and data migrations remain deliberate operations.

## [0.16.0] - 2026-10-30 @ 03:00

This release is named for the element **Astatine (At)**. Astatine is so rare and radioactive that only tiny amounts exist naturally at any given moment.

### Summary

BMForge now defines a standard for editing timeline objects with vis-timeline, using the application's HTTP server and preserving application-owned validation and persistence.

### Added

- Add the optional `bmforge-timeline` skill and draft `bmforge.timeline` 0.1.0 contract, pinning vis-timeline 8.5.6 JavaScript/CSS with editing callbacks, acknowledged saves, locked objects, precise keyboard forms and explicit timezone rules.
- Require `bmforge-http` for timeline during init, attach and add; reject missing prerequisites before any writes and preserve an already pinned HTTP skill.

### Fixed

- Use real canonical templates in the bootstrap test fixture so release-scaffold checks can run instead of failing on placeholder constants.

## [0.15.0] - 2026-10-28 @ 17:40

This release is named for the element **Tantalum (Ta)**. Tantalum resists 
corrosion so well that it is used in demanding chemical equipment and electronic 
capacitors.

### Summary

Multi-service applications now have one standard command for starting and stopping
their services in sequence.

### Changed

- Require an executable `scripts/services start|stop` for applications with more
  than one service, using explicit command sequences without dependency awareness.
  Include the rule in pinned project guidance and generated agent instructions.

## [0.14.1] - 2026-10-28 @ 04:53

- Updated README.

## [0.14.0] - 2026-10-27 @ 04:12

This release is named for the element **Lanthanum (La)**. Lanthanum is used in 
specialized optical glass for camera lenses.

### Summary

Existing applications can now attach individual pinned BMForge skills without adopting
BMForge's greenfield architecture, release scaffolding or agent instructions.

### Added

- Introduce `manage.py attach --components` for established Git repositories: preserve existing `AGENTS.md`, application files and `.agents/` content; install only selected optional skills and the standard local pinning/check manager.
- Reuse `add` and offline `check` for attached projects, reject new-project branch setup, and cover preservation, conflicts, symlinks and partial-failure rollback with regression tests.
- Explain new-project versus existing-project workflows in the Codex skill and website documentation.

## [0.13.0] - 2026-10-26 @ 19:23

This release is named for the element **Barium (Ba)**. Barium compounds make 
some fireworks glow green, while barium sulfate is used as a contrast agent 
in medical imaging.

### Summary

Codex now requires a clear implementation go-ahead, so exploring a design or
agreeing on a specification cannot accidentally trigger code changes. The rule
is included in new projects through generated agent guidance and pinned skills.

### Changed

- Establish scope-bound implementation authorization across BMForge guidance,
  engineering contract, entry-point and project skills, and generated
  `AGENTS.md`. Allow read-only planning, recognize direct user requests without
  magic words, and require renewed approval for material deviations while
  keeping commit, release and deployment decisions separate.
- Add bootstrap regression checks for the generated authorization gate and
  notification-only updates to pinned engineering guidance.

## [0.12.3] - 2026-10-26 @ 05:20

This release is named for the element **Tellurium (Te)**. Tellurium is used in certain solar cells, particularly cadmium telluride photovoltaic panels.

### Summary

The concise Codex quick-start is now available in Ukrainian, and Ukrainian readers can reach it from the localized BMForge homepage. Agent-facing skills, commands and technical contracts remain in English.

### Added

- Translate the human-facing Codex quick-start into Ukrainian, with matching `translation_key`, a distinct localized permalink and a link back to the Ukrainian homepage.

### Fixed

- Link the Ukrainian homepage to its localized quick-start and remove the duplicate `# BMForge` heading where front matter already supplies the page title.

## [0.12.2] - 2026-10-26 @ 05:06

This release is named for the element **Antimony (Sb)**.  Antimony compounds are used in some flame-retardant formulations to help slow burning.

### Changed

- Website pages: Deleted headers where the title was the same (causes dupe display).

## [0.12.1] - 2026-10-26 @ 04:52

This release is named for the element **Tin (Sn)**. Tin has helped preserve food for centuries as a protective coating on steel cans.

### Summary

Codex now has one `$bmforge` entry point for new applications. Users install it once and select components through Codex; project-local pinning and setup remain handled by the skill.

### Changed

- Rename the user-level bootstrap from `bmforge-new-project` to `bmforge`, move its manager, update source paths and regression tests, and remove the old entry point without a compatibility alias.
- Reduce the public quick-start guide and homepage to installation and invocation instructions; keep component selection, branch setup and offline update management within the skill.
- Refresh the README, Ukrainian homepage and agent guidance to reflect implemented Codex skills and the correct installation locations.

## [0.12.0] - 2026-10-25 @ 16:14

This release is named for the element **Cadmium (Cd)**. Cadmium gives some pigments brilliant yellow and red colors, although its toxicity limits their use.

### Summary

Codex can now investigate production defects with the optional `bmforge-rca` skill: collect evidence over read-only SSH, then reproduce, debug and fix locally. Production hosts remain unchanged, and fixes follow the normal release and upgrade process.

### Added

- Add optional `bmforge-rca` to the pinned skill installer ([#16](https://github.com/NadimGhaznavi/bmforge/pull/16)), with SSH collection of logs and database dumps into local scratch storage. Require database queries, reproduction, debugging and fixes to run locally; prohibit remote file changes, SQL queries, service restarts and deployments during RCA. Include bootstrap regression coverage for pinned installation and notification-only update checks.

## [0.11.1] - 2026-10-25 @ 11:05

This release is named for the elemenbt **Rhodium (Rh)**.  Rhodium is prized in catalytic converters for helping reduce harmful vehicle emissions.

### Summary

Changelog maintenance is now mandatory for every completed project change, and meaningful improvements get a concise summary as they happen. The policy travels with pinned BMForge skills and newly generated agent instructions rather than relying on release-time reminders.

### Changed

- Require changelog entries for every completed logical change, including small code, test, documentation, configuration and maintenance work; use `### Summary` for individual meaningful improvements rather than only large releases.
- Embed the rule in the engineering contract, agent guidance, project skills, release documentation and the BMForge decision record.
- Advance HTTP Display Server to `0.4.0` with dark, saturated, high-contrast styling for human-facing GUIs; API-only services remain presentation-free.
- Bundle the changelog maintenance guide inside the pinned `bmforge-project` skill for offline use; existing projects retain their pinned guidance until explicitly updated.

### Added

- Cover generated changelog instructions and read-only detection of updated pinned changelog guidance in bootstrap regression tests.
- Pin BMDynIP's HTML/CSS from `2077300e7ee20de5328164115a277f353ed19579` for new HTTP skills, with spec and bootstrap regression checks.

## [0.11.0] - 2026-10-25 @ 05:51

This release is named for the element **Germanium (Ge)**. Germanium helped power the earliest transistors before silicon became the dominant semiconductor.

### Summary

BMForge skill update checks now work offline from a clean local `main` checkout. The check reports the cached revision, so `CURRENT` describes that snapshot rather than live GitHub freshness.

### Changed

- Use `~/.cache/bmforge-upstream` for `manage.py check`, with `BMFORGE_SOURCE` and `--source` overrides, without cloning or fetching; reject missing, dirty or non-`main` sources.
- Keep installed-skill integrity checks independent of source availability, preserving `LOCALLY MODIFIED` warnings when the cache is unavailable.
- Document cache creation, separate `git pull --ff-only` refreshes, local-source bootstrap and the `--source` workaround for older pinned managers; existing installations remain pinned until a user-approved upgrade.

### Added

- Add hermetic regression coverage for cached and unavailable offline checks, source validation, environment overrides and local modification reporting.

## [0.10.1] - 2026-10-25 @ 04:40

This release is named for the element **Zinc (Zn)**. Zinc protects steel from rust in galvanization by corroding preferentially to the iron beneath it.

### Added

- Link to osoyalce.com off the main index.md file.

### Fixed

- Correct the changelog's release-section grouping by consolidating duplicate `Fixed` headings in 0.10.0

## [0.10.0] - 2026-10-24 @ 22:43

### Added

- Introduce optional GIF Animation component (draft `bmforge.gif-animation` 0.1.0) with a Pillow encoder template, source-pinned Snake Web example, Codex skill, bootstrap integration and animation round-trip checks.
- Add a safe, read-only `setup-branches --dry-run` plus user-approved local `setup-branches` for the first `dev` and `feat/maint-0.1.0` branches after the project's initial commit; never commit or push automatically.
- Add bootstrap branch-safety regression tests and update the Codex runbook.

### Fixed

- Require ZeroMQ input validation to reject escaped lone Unicode surrogates without terminating a REQ/REP worker; add malformed-then-valid acceptance checks (draft ZMQ spec 0.3.1).
- Require role-and-operation-specific installation preflight, including accurate `--check` results for missing server provisioning commands (draft installation spec 0.1.1).
- Synchronize static PEP 621 `pyproject.toml` `[project].version` with application `VERSION` in the canonical release script and BMForge's own release script, rejecting drift before branch merges.
- Preserve tool-only `pyproject.toml` files and existing release-branch, tag, changelog and atomic-push behaviour; add release regression tests.
- Clarify that client-only installed CMDB metadata must not claim server-owned databases or listeners.


## [0.9.0] - 2026-10-24 @ 17:55

This release is named for the element **Titanium (Ti)**. Titanium combines high strength with low density and excellent corrosion resistance, making it valuable in aircraft and implants.


### Added

- Promote install/upgrade/uninstall completion to a **fourth mandatory greenfield skill** (`bmforge-installation`, draft spec 0.1.0), while keeping bootstrap itself deployment-disabled.
- Specify a standard installed version/CMDB identity under `/opt/prod/<project>`, including custom libraries and client-only installations.
- Specify optional client/server installation roles and role-preserving upgrades based on pinned DevLog examples; explicitly require a tested uninstall for every selected role.
- Add a minimal metadata-only installation lifecycle test, pinned DevLog role examples, contract tests and read-only skill update regression coverage.

### Changed

- Add component provenance to the existing generic file-installer template without changing its deployment algorithm or the release script.


## [0.8.2] - 2026-10-24 @ 17:19

This release is named for the element **Scandium (Sc)**. Small additions of scandium can make aluminium alloys stronger and lighter for aerospace applications.

### Added

- Bootstrap an executable project-specific `scripts/new-release.sh` by adapting the existing BMForge release template without changing its Git release workflow.
- Create its prerequisites from standard templates: version constants, changelog, CMDB checker and executable, deployment-disabled lifecycle scripts.
- Require a canonical application `--name`, refuse pre-existing or symlinked targets, and keep release-template updates notification-only.
- Add bootstrap tests for permissions, Bash syntax, exact template adaptation, metadata validity and read-only update checks.


## [0.8.0] - 2026-10-24 @ 15:10

This release is named for the element **Calcium (Ca)**. Known for it's presence in teeth and bones, it's also required to make your muscles move, to make your heart beat.

### Added

- Define separate draft constants (`bmforge.constants`) and runtime application localization (`bmforge.localization`) specifications and Codex skills.
- Pin source examples from Snake Lab and BMGeoIP for typed constant groups, and Minimal Mistakes plus the blog for language-selection and translation-display patterns.
- Provide an application-owned, standard-library `Localizer.py`, stable `DText` keys and an English JSON catalogue for new apps.
- Install constants and localization as part of the greenfield baseline, without auto-upgrading existing projects or changing the approval-only update policy.
- Add localization and bootstrap tests for locale resolution, translation fallback, protected placeholders, pinned assets and notification-only updates.


## [0.7.0] - 2026-10-24 @ 14:25

This release is named for the element **Potassium (K)**. Potassium is essential for nerve signals and muscle function, including keeping your heart beating normally.

### Added

- Add a global `bmforge-new-project` Codex bootstrap skill and six project-local skills for architecture, HTTP, ZeroMQ, MariaDB, Git and display visualizations.
- Add a pinned per-project skill manager and source-content lock file; read-only update checks report changes without applying updates.
- Add a concise greenfield skill setup guide and twelve hermetic tests for skill selection, pinning, safe installation and update notification.


## [0.6.0] - 2026-10-24 @ 13:45

This release is named for the element **Argon (Ar)**. Argon takes up nearly 1% of the air we breathe and is used to shield welds from unwanted chemical reactions.

### Added

- Document the USDP-inspired Activity / Interface / Entity classification and package responsibility rules.
- Supply a canonical application-independent MariaDB `DbMgr.py` to copy verbatim into consuming apps, with unit tests for connections, transactions, read-only mode and application-mediated health.
- Pin MyCount Activity (`CollectVisit`), Interface (`VisitDb`) and Entity (`Visit`) files to illustrate real usage of the classification.
- Define an optional display-visualization component with approved browser libraries: Plotly.js 4.1.1 for plots, Leaflet 1.9.4 for maps, and Cytoscape.js 3.34.3 for network/relationship graphs.
- Pin unchanged MyCount and CMDB visualization reference files and locally bundle the approved Cytoscape.js artifact and licence for reuse.
- Document capability selection, fixed versions, Codex approval boundaries and rendering acceptance checks separately from the Python HTTP component.

### Changed

- Specify the layered database access pattern: `activity` → domain `interface/*Db` → `interface/DbMgr` → MariaDB, with entities passed through layers.
- Advance draft DB Server specification to `0.4.0`; DB connection settings are resolved by each app and injected, with no app-specific imports in the manager.

## [0.5.0] - 2026-10-24 @ 12:25

### Added

- Specify the exact approved runtime modules and their roles for HTTP Display Server, ZeroMQ REQ/REP, and DB Server.
- Require Codex to obtain approval and revise the component specification before adding or substituting infrastructure libraries.
- Introduce a `Git` component (`bmforge.git`, draft spec 0.1.0) with two operations: managed-file publishing and repository-wide add/commit/push.
- Copy the original Snake Web `GitPublisher` into a pinned local snapshot; provide a standalone Git CLI template and local Git integration tests.

### Changed

- Advance the three draft component specifications to `0.3.0`; keep component-specific technology choices separate from application business logic.

## [0.4.1] - 2026-10-24 @ 10:54

This release is named for the element **Phosphorus (P)**. Phosphorus was first isolated from urine in 1669 by an alchemist searching for the philosopher's stone. (Maybe it should be called **Phoolorus**?).

## [0.4.0] - 2026-10-24 @ 10:32

This release is named for the element **Silicon (Si)**. Silicon is the backbone of modern computer chips and is the second most abundant element in Earth's crust.

### Added

- Specify simple, on-demand application health checks for HTTP, ZeroMQ, and application-mediated DB Server monitoring; CMDB sees green/red without direct MariaDB access.
- Establish the lean, fail-fast engineering contract and specification traceability policy for component-owning modules.
- Record BMForge architecture decisions and explicitly track Codex skills and CMDB component scanning as future work.

### Changed

- Advance the three draft component specifications to `0.2.0` for the new health-check contract.
- Name the database component `db-server` while retaining its MariaDB implementation contract.
- Reorganize the website for task-first Codex navigation and mark the initial HTTP, ZeroMQ, and MariaDB contracts as draft version 0.1.0.

## [0.3.0] - 2026-10-21 @ 03:47

This release is named for the element **Boron (B)**. Boron compounds help give heat-resistant borosilicate glass its remarkable durability!

### Changed

- Document the runtime configuration contract for future applications: constants supply defaults, production JSON supplies persistent overrides, and shared resolution supports application tools and CMDB discovery.
- Align CMDB compliance with current metadata, scan, persistent component, database, and backup behavior; accept software classifications without a fixed vocabulary while recommending `application` for new projects.
- Add a network configuration process covering literal listener defaults, shared runtime resolution, production overrides, installation, restart, and deployment verification, with CMDB network discovery explicitly pending.
- Add empty listener declarations to starter and BMForge constants and validate declared listener roles, IPv4 addresses, and ports in both metadata checkers.

## [0.2.0] - 2026-10-19 @ 04:35

The **Rosetta** release is named for the *ESA comet exploration mission*.

### Added

- A standard install, upgrade, and uninstall contract with guarded starter scripts for new projects.
- BMForge file deployment under `/opt/prod/bmforge`, including readable CMDB metadata, managed-file ownership, retained unowned files, and a successful-version marker.

### Changed

- Require executable, committed install, upgrade, and uninstall entry points during release preflight.

## [0.1.0] - 2026-10-19 @ 04:06

The **Queqiao** release is named for the *Chinese lunar communications relay*.

### Summary

Establish BMForge as a shared development reference for coding agents working on new and existing projects. Provide focused processes and reusable templates for documentation, CMDB compliance, maintenance, and releases.

### Added

- Jekyll configuration and GitHub Pages publishing guides and templates.
- Multilingual documentation guidance, with English metadata prepared during setup and translation deferred until project completion.
- CMDB naming, installation, and metadata standards, including the required `CMDB_TYPE = "Application"`, a constants template, and a metadata checker.
- Release setup and publishing processes, a reusable release script, and optional deployment impact tracking with tests in disposable projects and local Git remotes.
- A day-to-day changelog maintenance process covering unreleased entries, summaries, and the handoff to release tooling.
- BMForge's own CMDB constants, metadata checker, and release script, using the shared templates.

### Changed

- Organize documentation by task, with separate guides linked from the project index.

---

[Back]({{ site.baseurl }}{% link index.md %})


