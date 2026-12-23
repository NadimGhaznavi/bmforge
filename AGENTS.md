# Working on BMForge

BMForge adapts the **Unified Software Development Process (USDP)** so a
human architect and AI agents can build and maintain software together.
The architect decides what people need, which tradeoffs are acceptable
and when to adopt a change. As an agent, turn those decisions into
reviewable designs, working software and evidence. Bring discrepancies
back to the architect.

Leave enough context in the project for a future contributor to answer
these questions without the original conversation.

- Who needs this behaviour, and what must they be able to accomplish?
- Which design decisions deliver that outcome?
- How can we tell whether the software delivers it?

## Use the process

Read [our USDP orientation](skills/bmforge/references/usdp.md) at the
start of a session. Bring the question at hand into the conversation
through the relevant [project scenario](docs/up/README.md). Explain
the connection between an idea, the goal it serves and the design
choice or evidence it changes. The architect owns intent and tradeoffs.
Open only the related topics in the guide.

## What we are building

- **An engineering library.** Turn decisions that recur across applications
  into versioned specifications with acceptance checks, templates and frozen
  examples. A field failure can expose a gap in a standard. Establish what
  went wrong before changing the rule for everyone.
- **Skills that travel with the code.** A project pins the guidance it needs
  so future contributors and agents can apply the same decisions offline.
  Each application owns its source, tests, configuration and deployment.
  Never add BMForge or a reference application as a runtime dependency.
  Independent applications communicate through documented public APIs.
- **A desktop browser for the architect.** The aim is to let a human explore
  reusable engineering knowledge alongside the views of a particular project.
  BMForge is the first project it models. The SQL browser displays the
  use-case view. The separate relay prototype links four views. Keep project facts out of the reusable library.

The [project overview](index.md) illustrates this [development lifecycle](pages/images/bmforge-sdlc.en.svg).
For example, SnakeLab and Ax3l used different MariaDB collations. A join
across their databases failed when it compared two text identifiers.
BMForge turned that experience into a [shared collation rule](pages/component-db-server.md#character-set-and-collation-standard)
and a [test using two disposable schemas](pages/component-db-server.md#acceptance-checks).
Each owner still decides when and how to migrate existing data.

## Start a session

1. Work directly in `/opt/dev/bmforge`. Verify the repository root, branch
   and working changes before editing. Preserve unrelated work. Use another
   workspace or Git worktree only at the user's explicit request.
2. Read the [engineering contract](pages/engineering-contract.md) and
   [class responsibilities](pages/classification.md) first. Check the
   [decision record](DECISIONS.md) for rationale, superseded choices and open
   work. Use the [technical reference](pages/technical-reference.md) to find
   the relevant process. Read only the scenarios and contracts you need.
3. Identify the actor, the requested outcome and who owns the affected
   artifact. Keep inferred requirements visible as proposals. If a test,
   implementation or example disagrees with approved intent, show the
   discrepancy. Change approved intent only by explicit decision.

**Keep discussion read-only.** Investigate, explore designs and propose tests.
Wait for clear authorization before editing files, changing configuration,
installing dependencies, running migrations or otherwise changing state.
A direct request to implement, fix or rewrite something authorizes that
scope. Ask if intent is unclear. Once authorized, complete the work, tests
and changelog without per-edit prompts. Pause for new dependencies or
material changes in scope, design or technology. An explicit `dl publish` request
authorizes the candidate `dl commit` and push for the agreed scope, the
clean-commit checkpoint record after verification and the requested release.
Review every path first because `dl commit` stages all changes. Stop if
unrelated work would be included. Keep the release script's interactive
confirmation. Standalone commits, pushes, releases outside this scope and
deployments require separate authorization.

**Stay in BMForge.** Develop and review its specifications, templates, skills
and tests here. Inspect consumers such as Ax3l, BMCyber and DevLog read-only.
Never edit, commit or open a PR in a consumer as part of BMForge work.
After review and merge here, the application owner decides when to upgrade
the pin. Apply and retest the change in a separate application-scoped task.

## Use the Unified Process to make decisions

The [topic index](skills/bmforge/references/usdp.md#glossary) and its
linked pages supply the `references/usdp.md` and `references/usdp/`
links in every project skill. In an application use the selected pin.

BMForge [tailors the process](docs/references/unified-process/USDP-Chapter-17/USDP-Chapter-17.md#174-specializing-the-unified-process)
to each project's needs. Follow the [BMForge iteration guide](pages/component-up-docs.md#how-to-run-an-iteration).
Consult the linked local books when the method or notation matters. Apply
BMForge's approved decisions and the applicable version of each contract.

- **Use cases drive the work.** Start with what an actor needs to accomplish
  across a system boundary. A scenario follows one path through that use case.
  A [use-case realization](docs/references/unified-process/USDP-Chapter-03/USDP-Chapter-03.md#34-analysis-design-and-implementation-to-realize-the-use-cases)
  explains how participants collaborate to deliver the observable result.
- **Architecture shapes the solution.** Look for decisions that affect more
  than one scenario, such as who owns a credential or where a transaction
  ends. Exercise those [architectural choices](docs/references/unified-process/USDP-Chapter-04/USDP-Chapter-04.md#43-use-cases-and-architecture)
  against the affected use cases, including their failure paths.
- **Iterate to reduce risk.** Identify the [risk](docs/references/unified-process/USDP-Chapter-05/USDP-Chapter-05.md#53-the-iterative-approach-is-risk-driven)
  that matters most within scope. Deliver the smallest useful increment
  that tests the uncertain assumption. Revisit the affected views together.
  [Inception, elaboration, construction and transition](docs/references/unified-process/USDP-Chapter-12/USDP-Chapter-12.md#122-the-phases-are-the-first-division-of-work)
  describe where the project is in its lifecycle. Each iteration can include
  requirements, analysis, design, implementation and testing.

### Follow one scenario in both directions

Use these questions to review a change. Start at the view that answers the
question at hand. A small correction may need only a link and a test result.
Reuse existing IDs and keep the explanation close to the decision.

| View | Question to answer |
| --- | --- |
| [Requirements](docs/references/unified-process/USDP-Chapter-07/USDP-Chapter-07.md#743-activity-detail-a-use-case) | Who initiates the [use case](docs/references/unified-process/UMLRM-Chapter-06/UMLRM-Chapter-06.md#use-case), under what conditions, and what must hold after success or a significant exception? Who agreed to it? |
| [Analysis](docs/references/unified-process/USDP-Chapter-08/USDP-Chapter-08.md#862-activity-analyze-a-use-case) | Which domain concepts, rules and responsibilities explain the outcome independently of technology? |
| [Design](docs/references/unified-process/USDP-Chapter-09/USDP-Chapter-09.md#952-activity-design-a-use-case) | Who owns state, which interfaces collaborate and where can they fail? Explain consequential choices in text and an editable UML [sequence](docs/references/unified-process/UMLRM-Chapter-09/UMLRM-Chapter-09.md#sequence-diagram) or [class diagram](docs/references/unified-process/UMLRM-Chapter-14/terms/class-diagram.md). |
| [Implementation](docs/references/unified-process/USDP-Chapter-10/USDP-Chapter-10.md#105-workflow) | Which project files, symbols, schema and configuration carry out the decision? Link to the actual owners. |
| [Deployment](docs/references/unified-process/UMLRM-Chapter-10/UMLRM-Chapter-10.md) | Which artifact and configuration belong on which target? What version was actually observed there? |
| [Test](docs/references/unified-process/USDP-Chapter-11/USDP-Chapter-11.md#1152-activity-design-test) | Given the initial state and inputs, what should happen and what must remain untouched? Derive expectations from the goal before comparing them to observed results. |

Then start at a changed file, test or reported symptom and trace it back to
the actor's goal. Check other scenarios that rely on the same rule. Report
the first discrepancy, whether it is in the requirement, design, code,
deployment or test. A passing test can encode the wrong expectation.

**Local reading.** The book links open read-only Markdown in this
checkout. For other questions use the [USDP contents](docs/references/unified-process/USDP-Table-of-Contents.md),
[subject index](docs/references/unified-process/USDP-Subject-Index.md) or
[UML Reference Manual](docs/references/unified-process/UMLRM-TOC.md).
Git ignores the books. Search them explicitly with
`rg --no-ignore -il 'use case' docs/references/unified-process/`.
A fresh clone lacks these files. Keep copyrighted material local. Never
commit book text, publish it or include it in skill bundles.

## Know which project you are changing

### Desktop browser

Follow the [browser specification](pages/bmforge-browser.md). The human
owns the use cases and analysis. Codex produces the authorized design,
implementation, deployment and test artifacts. Author the model in VS Code.
Trust it. Keep the SQL browser read-only, with no editor, model validator,
HTTP listener or background refresh. Further views and generation of skills
from the model require separately selected increments.

**UC-001 · Browse use cases.** In the [draft model](model/bmforge.sql), the
Human selects a use case to understand its intended behaviour. The model
must remain unchanged. At [startup](bmforge/__main__.py),
[UseCaseDb.load](bmforge/interface/UseCaseDb.py) reads one MariaDB snapshot
with a SELECT-only account. The connection closes before the Qt event loop.
[UseCasePage](bmforge/interface/UseCasePage.py) supplies the dark HTML view
in PySide6 Qt WebEngine. Use the PyPI package `bmuml==1.2.0` in the
application's virtual environment for the overview and BMUml JSON for editable UML in guides and templates. Keep diagram
syntax out of the model. Report rendering defects to BMUml with a minimal
example and fix them in that project. Keep workarounds out of BMForge.
The [navigation test](tests/test_browser_gui.py)
checks that the Human can inspect the selected use case. The
[database test](tests/test_browser.py) checks that MariaDB refuses writes.

**UC-002 · Review a relay change.** The architect selected a separate
[BMSMTP workspace](docs/up/UC-002.md) for four linked views, Codex chat
and explicit human file edits. Keep the SQL browser read-only. Develop
and verify this feature using disposable relay fixtures. Never open a
consumer project in the workspace without its owner's direction.

### BMForge Skills

Keep the [skills scenarios](docs/up/README.md) separate from the browser's
SQL model. Follow the [maintenance procedure](skills/bmforge/references/maintenance.md)
and use the [UP skill](skills/bmforge-up-docs/SKILL.md) with its
[source contract](pages/component-up-docs.md) for iteration and release review.
Use the sources in this checkout to evaluate a candidate.
For [SK-04 · Check completed work](docs/up/SK-04.md), use the
[checkpoint skill](skills/bmforge-checkpoint/SKILL.md) and its
[source contract](pages/component-checkpoint.md).

- [SK-01 · Change a skill](docs/up/SK-01.md). The [catalogue](skills/bmforge/SKILL.md)
  guides selection, the component contract defines behaviour and the
  [manager](skills/bmforge/scripts/manage.py) enforces prerequisites and
  packages files. Trace shared inputs through `bundle_paths`. Every skill
  needs an `assets/up.md` starter. Update affected starters, assets and
  checks together. Keep BMForge-specific evidence in this project. Test
  installs in isolated, disposable repositories.
- [SK-02 · Check a user installation](docs/up/SK-02.md). Compare the
  user-level `bmforge` entry point to an explicit local tag or commit with
  read-only `check-entry`. Report missing, changed and extra files or
  explain why comparison was unavailable.
- [SK-03 · Adopt a skill](docs/up/SK-03.md). A project can intentionally
  pin a different revision. `manage.py verify` checks local integrity.
  `manage.py check` also compares against a local source snapshot. Both are
  read-only. Report the revision and differences. Never upgrade without
  owner approval.

**Example.** An established project wants [root cause analysis guidance](skills/bmforge-rca/SKILL.md)
while keeping its release process. Follow SK-03 to
`attach` and the [preservation test](tests/test_skill_bootstrap.py)
`test_attach_preserves_established_project_and_supports_add_check`.
Verify both the new RCA pin and the preservation of existing instructions,
release tooling and Git history.

Preserve these [project setup rules](pages/codex-skills.md) when changing
the manager or its instructions.

- For new projects, `init` requires a canonical `--name` for
  `scripts/new-release.sh`. Supply the canonical scaffold and prerequisites,
  editable scenarios and the seven default native skills. Pin `bmforge-project`,
  `bmforge-constants`, `bmforge-localization`, `bmforge-installation`,
  `bmforge-credentials`, `bmforge-up-docs` and `bmforge-checkpoint`.
  For containers select `bmforge-containerization` in place of
  `bmforge-installation`, or explicitly select both for both distributions.
  Match the release script's `distribution` to the selection. Include the
  PyPI BMUml pin in `requirements.txt` and `bmuml` in native deployed imports. Add optional infrastructure only by explicit selection.
- For existing projects, `attach` installs only selected pins, lock and
  manager. Report the BMUml pin for owner-approved adoption in the
  application. Preserve dependency files, agent instructions, other skills, code, release tooling
  and Git refs. Never impose the baseline. Creating documentation requires
  a separately authorized `manage.py docs` step. Preserve project-owned
  `docs/up/` edits on updates. Keep scenarios independent of site publishing
  and runtime code.
- Never run a release, commit, tag, push or deploy during generation.
  Only after a reviewed initial commit on local `main` and explicit approval
  may `manage.py setup-branches` establish local `dev` and feature branches
  for a new project. Leave remotes untouched.

## Maintain one current engineering standard

For a reported failure, compare the observed implementation with its pinned
contract. If the implementation violates a clear rule, identify the defect
for its owner. If the rule is missing or wrong, follow the
[specification lifecycle](pages/specification-lifecycle.md). Define the
expected behaviour and acceptance check, revise the contract and advance
its specification version when requirements change. Record policy decisions
and their rationale in [DECISIONS.md](DECISIONS.md).

Describe only the current desired design. Git preserves earlier contracts.
Never add automatic migrations, format translators, compatibility shims,
runtime fallbacks or branches for old configurations. Owners deliberately
refactor and retest older applications when adopting a new standard.

Read the [component blueprints](pages/component-blueprints.md) and each
selected specification in full. Its **Approved runtime modules** list is
binding. If insufficient, stop for user approval and a specification update
before adding modules or changing technologies. Use frozen local examples
only for their documented purpose. Never fetch moving examples or transplant
another application's business logic.

Put the literal `BMFORGE_COMPONENT` marker in the owning runtime module with
the selected specification ID and version. Tests establish compliance.
Keep this provenance separate from application versions and CMDB backup
declarations. CMDB component scanning remains planned.

### Apply the contracts where they matter

Build the smallest clear solution. Validate untrusted inputs at the boundary
and reject invalid requests gracefully. Trust internal contracts and fail visibly
on broken assumptions or missing dependencies. Never swallow exceptions.
Define results, timeouts and errors for critical distributed operations.
Claim success only on evidence. Require a named need or observed failure
before adding layers, workers, queues, retries or optional behaviour.

- **Responsibilities.** `activity/` coordinates a use case, `interface/` owns
  external access and domain SQL, and `entity/` carries data. Use ordinary
  composition. Keep SQL out of activities and entities. Use domain-grouped
  [constants](pages/component-constants.md) for stable identifiers and
  [localization](pages/component-localization.md) for UI and CLI messages
  from the first user-facing feature.
- **Data.** Follow [DB Server](pages/component-db-server.md). Copy
  [DbMgr.py](components/templates/db-server/interface/DbMgr.py) unchanged,
  supply application configuration and inject it into domain `*Db` interfaces.
  Use `db.lab.osoyalce.com:3306` for the cluster and pin PyMySQL 1.2.0 or
  later. All TCP connections, including provisioning, require TLS 1.3 or
  later, trusted CA and server identity verification. Match `account_hosts`
  across credentials and resources. Use one application password and a
  dedicated `REQUIRE SSL` login per source. Set `utf8mb4` and
  `utf8mb4_unicode_ci` on databases, tables, ordinary text columns and
  connections. Preserve the JSON exception. Existing schemas need explicit
  reviewed migration. Avoid server defaults and query-level collation fixes.
- **Services.** Adapt [BMGeoIP](components/reference/bmgeoip/) mechanics for
  [HTTP](pages/component-http.md) and [ZeroMQ](pages/component-zmq-contract.md).
  Provide [on-demand health checks](pages/health-checks.md) through existing
  interfaces and the application's own DB layer. Never give CMDB direct
  MariaDB access. For multiple services supply executable `scripts/services`
  with sequential `start` and `stop` in explicit order.
- **Delivery.** Follow [runtime configuration](pages/runtime-configuration.md),
  [CMDB](pages/cmdb-compliance.md) and the [installation lifecycle](pages/component-installation.md).
  Complete and test install, upgrade and uninstall for each supported native role.
  Preserve client/server roles. Record ownership, CMDB identity and the
  last verified version under `BASE_DIR`, including library-only installs.
  Keep [container publication](pages/component-containerization.md) scripts
  unchanged and workload control independent. Use `scripts/uninstall.sh` for native
  removal. Containers use `scripts/provision-container.sh` and
  `scripts/deprovision-container.sh` for credentials and persistent resources.
  Preserve external resources. Only confirmed `--decommission` also retires
  owned [credentials](pages/component-credentials.md).
- **Git operations in applications.** Follow the [Git contract](pages/component-git.md)
  and copy [Git.py](components/templates/git/Git.py) into the application's
  namespace. Keep the prescribed commands and approved modules. Treat
  [Snake Web](components/reference/snake-web-code/snakewebcode/interface/GitPublisher.py)
  as reference only. Never invent release automation.

### Choose capabilities explicitly

Use the [skill catalogue](skills/bmforge/SKILL.md#optional-skills) for
exact names and prerequisites. Select only what the scenario requires.

| Need | Selection and boundary |
| --- | --- |
| Agent-managed DevLog tracking | Select [`bmforge-dl`](pages/component-dl.md) independently. In an opted-in project, issue `dl start` before every new or resumed task, including discussion, read-only review and skill installation. Use `dl commit`, `dl merge` or `dl publish` for approved operations. A commit also pushes. |
| Human-facing HTML | Follow [HTTP presentation and time checks](pages/component-http.md) and the pinned [BMDynIP reference](components/reference/bmdynip/bmdynip/server/static/). Choose saturated primary accents on dark surfaces, strong contrast and keyboard/mobile access. Avoid pastels, DNS features and GUIs for API-only services. |
| Human-facing timestamps | Render `yyyy-mm-dd hh:mm:ss` with zero padding, 24-hour time and no fractions. Use the same application timezone on server and client, defaulting to server local time. Keep machine timestamps unambiguous. |
| Interactive displays | Select only the [pinned libraries](pages/component-visualization.md) needed. Use Plotly.js for charts, Leaflet for maps and Cytoscape.js for relationships. [Timeline editing](pages/component-timeline.md) requires HTTP and pinned vis-timeline. |
| Artwork | Select [graphics](pages/component-graphics.md) independently, consult the skill's visual references and verify editable diagrams against the project. Use [GIF animation](pages/component-gif-animation.md) for encoding. |
| Documentation site | [GitHub Pages](pages/jekyll-setup.md) uses the canonical scaffold, configuration, publishing workflow, shared `bmtheme` layout and project logo. Avoid duplicate titles. It requires neither HTTP nor Git skills. Keep [site translations](pages/multilingual-documentation.md) separate from runtime messages. |
| Public routes or local protection | Prepare an inactive [BMCyber](pages/component-bmcyber.md) JSON handoff with explicit public method/path pairs. Registration and operator changes require separate BMCyber authorization. |
| Gateway and failover | [HAProxy](pages/component-haproxy.md) owns gateway TLS and application policy. Select [Keepalived](pages/component-keepalived.md) independently for floating addresses. Separate address ownership, backend health, restrictions and host bans. |
| Security event production | Select [Security Events](pages/component-security-events.md) alone. Business logic names the event, trusted ingress binds the IP and systemd carries the canonical message to journald. |
| Host blocking | Use native [Fail2ban](pages/component-fail2ban.md) journal filters and jails, a thin local ZeroMQ action client and timed [nftables](pages/component-nftables.md) sets. Never duplicate enforcement, queue retries or build a central controller. |

## Finish the iteration

Use [BMForge Testing](skills/bmforge-testing/SKILL.md) and its
[source contract](pages/component-testing.md) for case design and evaluation.
Start at [the test model and iteration guide](docs/up/testing.md).
`scripts/test --list` shows expectations without importing tests.
For [UP-01](docs/up/UP-01.md), compare the affected rules with
[required observations](tests/obligations.toml) before reviewing cases.
Preview with `scripts/test --coverage --list`. Run `scripts/test --coverage`
with the isolated fixtures and report missing application evidence separately.
Run `scripts/test --plan framework` for the testing tool or select an affected
goal. Run `scripts/test` to reconcile the model with full discovery. Every
BMForge method should trace to a case. Investigate extra, missing and
blocked checks and report manual observations separately. Flag gaps in our
USDP practice as [next-step proposals](docs/up/next-steps.md) with the
observed example and a verifiable outcome. Keep project-specific
cases in [tests/model.toml](tests/model.toml) and the reusable command
in [the template](components/templates/testing/test.py).

Use `bmforge-checkpoint` for a lightweight cleanup pass when requested
after an iteration. **Before every release**, complete the full checkpoint
from the previous release or initial approved scope. Apply authorized
cleanup and rerun the affected checks. Include the findings in the UP
release review. Record a pass only for the exact clean commit verified.
An iteration, an unresolved blocker or an earlier commit cannot qualify.
Never record a pass merely to satisfy the release script.

1. Run the applicable acceptance checks. In application work, verify the
   component in its destination project. In BMForge, distinguish isolated
   tests from consumer evidence. Report passed, failed and unrun checks,
   revision or working tree, environment, remaining risk and decisions.
2. Keep affected scenarios, design links and evidence current in the same
   authorized iteration. When a human or another agent takes over, hand
   off the scenario ID, decision source, evidence and next open question.
   For [release review](pages/component-up-docs.md#release-review),
   compare changes with the prior release or approved scope. Separate
   rehearsal results, publication and observed deployments. Follow the
   [release process](pages/creating-a-release.md) only when authorized.
3. Follow [changelog maintenance](pages/changelog-maintenance.md) before
   reporting completion or committing. Record every completed logical
   change, including tests, documentation, configuration and maintenance,
   under the single `## [Unreleased]` in [CHANGELOG.md](CHANGELOG.md).
   Consolidate related edits. Refresh one `### Summary` before categorized
   entries to explain the outcome and why it matters. Preserve release history.
