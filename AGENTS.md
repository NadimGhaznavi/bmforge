# BMForge agent guidance

BMForge contains an **engineering specification library and its own desktop browser**. The browser is BMForge's first project using its project-local USDP view data. Every application owns its implementation; the reusable library is never a runtime dependency of consuming applications. **Specify only the current desired design:** do not add automatic legacy migrations, file-format translators, compatibility shims, runtime fallbacks or special handling for old application configurations. Deliberately refactor older consuming projects when they adopt a new BMForge specification; historical contracts remain available through their original Git revisions.

For the desktop application, follow [BMForge Browser](pages/bmforge-browser.md). The first increment is a read-only MariaDB-backed use-case view in PySide6 Qt WebEngine, with Mermaid diagrams and the existing dark web presentation contract. Author model changes in VS Code. Trust the model; do not build a model validator or editor. Keep application-specific model data separate from reusable library specifications. Add further views and skill generation only in later explicitly selected increments.

## Default project workspace

Use the local `/opt/dev/bmforge` checkout directly. Verify the repository,
branch and existing changes before editing. Preserve unrelated changes.
Use a different workspace or create a separate Git worktree only when the
user explicitly requests it.

## Repository boundary and skill adoption

Develop and review BMForge specifications, templates, skills, and their tests **in
the BMForge repository only**. Consuming projects (e.g. Ax3l and BMCyber) are
read-only references during BMForge work: inspect their code and failure reports
to improve the reusable standard, but do not modify, commit to, or create PRs in
those repositories as part of this task.

After the BMForge change is reviewed and merged, the application owner decides
when to update the project's pinned BMForge skill. Codex then applies that
updated specification inside the consuming application as a **separate**
application-scoped task. Never bypass this sequence by directly patching a
consumer when the requested work belongs to BMForge.

## Implementation authorization gate

**Discussion is not authorization to implement.** Codex may inspect the
repository read-only, explore alternatives, draft designs and propose tests
without changing project files. Do not write code, modify tests, configuration
or documentation, install dependencies, or perform other mutating work until
the user clearly authorizes implementation of the agreed scope. No special
phrase is required: a direct request to implement or fix something counts;
tentative agreement during discussion does not. If intent is unclear, ask.

After authorization, complete the agreed implementation, tests and changelog
without requesting permission for every edit. Pause for new dependencies or
material changes in design, technology or scope. Approval to implement does
not authorize commits, pushes, releases or deployments; those require separate
permission.

## Codex component skills

For changes to the skills themselves, start with the
[BMForge Skills scenarios](docs/up/README.md) and the
[maintenance procedure](skills/bmforge/references/maintenance.md).
Use the [UP skill](skills/bmforge-up-docs/SKILL.md) and its
[source contract](pages/component-up-docs.md) for the affected scenario
and release review. Keep the browser's model separate.

The user-facing [BMForge skill](pages/codex-skills.md) lives under `skills/bmforge/` and installs self-contained, pinned skills from `skills/bmforge-{project,constants,localization,installation,credentials,up-docs,http,timeline,zmq,bmcyber,haproxy,keepalived,nftables,fail2ban,db-server,git,containerization,github-pages,graphics,visualization,gif-animation,rca,security-events}/`. Its `manage.py check` is **read-only** and reports changes without applying them. For **new projects**, always install the project/constants/localization/installation/credentials/up-docs baseline and the canonical release-tooling scaffold. Require a canonical `--name` to configure `scripts/new-release.sh` and its existing prerequisites. For **existing projects**, use `manage.py attach` to install only the explicitly selected skills plus their lock and manager. Preserve all existing agent instructions, code, release tooling and Git refs; never implicitly impose the new-project baseline. Never run the release script, commit, tag, push or deploy during file generation. A user-authorized post-commit `manage.py setup-branches` operation may establish the local `dev`/feature branch lineage, but never alters remote branches or pushes automatically. Add other infrastructure only by explicit selection. Keep installer tests hermetic and require user consent for any upgrade.

For [Unified Process Documentation](pages/component-up-docs.md), include an
`assets/up.md` starter with each skill. New projects own their editable
`docs/up/` scenarios. Preserve those pages on updates. Attached projects
only create documentation through an explicitly authorized `manage.py docs`
step. Keep the documentation independent of site publishing and runtime code.

## Read only what the task needs

1. Read `pages/engineering-contract.md` and `pages/classification.md` first. Build the smallest clear implementation that satisfies the requirement, and fail visibly when internal contracts cannot be met.
2. Follow `pages/component-constants.md` for stable domain-grouped identifiers and `pages/component-localization.md` for runtime UI/CLI messages from the first user-facing feature. These are **different** from `pages/multilingual-documentation.md` (Jekyll documentation).
3. The [Installation Lifecycle](pages/component-installation.md) is mandatory: after implementing an application, complete and test install/upgrade/uninstall, preserve client/server roles if present, and produce a successful-version/CMDB identity under `BASE_DIR`, including library-only installations. DevLog is a reference, not a runtime dependency.
4. Use `index.md` to find the relevant process. For components, read `pages/component-blueprints.md` and only the needed component specifications. For chart, map or graph capabilities, also read `pages/component-visualization.md`. For animated GIF encoding, read `pages/component-gif-animation.md`. For editing timeline objects, read `pages/component-timeline.md` and require the HTTP skill; use its pinned vis-timeline standard.
5. Treat each selected component specification's **Approved runtime modules** section as a fixed implementation inventory. Copy/adapt only from that list. If it cannot meet the requirement, **pause and ask the user before adding packages or changing technologies**; don't silently swap in another framework.
6. Use locally pinned reference examples for understanding, not runtime imports. HTTP/ZeroMQ may adapt `components/reference/bmgeoip/`; **DB Server must copy `components/templates/db-server/interface/DbMgr.py` unchanged**, passing app configuration and implementing domain `*Db` interfaces around it. Never fetch moving examples or transplant source-app business logic.
7. Follow existing BMForge configuration, CMDB, install, and release processes when those concerns apply. Never add BMForge or an example project as a runtime dependency. Independent applications interact through documented public APIs.
8. When creating a BMForge-derived component, apply the literal source marker specified in `pages/specification-lifecycle.md`, using the selected specification's ID and version.
9. For a running application, implement the on-demand checks in `pages/health-checks.md` using existing HTTP/ZeroMQ interfaces and the application's own DB layer. Never give CMDB direct MariaDB access.
10. Run the component's acceptance checks in the destination project and report what actually passed, failed, or was not tested. A copied example is not a completed component.

For applications requesting BMCyber routing or local protection, select
[`bmforge-bmcyber`](pages/component-bmcyber.md). List explicit public method
and path pairs. Prepare an inactive JSON handoff. Apply registrations and
operator changes only in separately authorized BMCyber work.

For a public HTTP gateway, select [HAProxy](pages/component-haproxy.md)
for TLS and application policy. Select [Keepalived](pages/component-keepalived.md)
independently for a floating address. Keep address ownership separate from
backend health, application restrictions and host bans.

For an application that only publishes security events, read `pages/component-security-events.md` and select `bmforge-security-events` **without** a ZMQ/Fail2ban/nftables prerequisite. Business logic emits named events only; the trusted ingress adapter binds an IP and the systemd service's journald stream carries the canonical message. For blocking services, read `pages/component-fail2ban.md` and `pages/component-nftables.md`: native journal filters/jails, a thin local ZMQ action client and timed nftables address sets. Do not clone either tool, create an application retry queue, or add a centralized controller.

For image publishing, select `bmforge-containerization` and read
`pages/component-containerization.md`. Keep the canonical scripts unchanged.
Follow `pages/component-credentials.md` for all credential ownership.
Native and container projects share `scripts/uninstall.sh`. It destroys
owned application data, configuration and databases. Only confirmed
`--decommission` also retires owned credentials. Keep publication and
workload control independent.

For static diagrams and project artwork, select `bmforge-graphics` independently.
Read `pages/component-graphics.md` and the skill's visual references. Keep
technical content editable and verify it against the project before publication.

For project documentation sites, select `bmforge-github-pages` and read
`pages/jekyll-setup.md`. Use the canonical configuration, Markdown scaffold and
publishing workflow, the shared dark theme and the project's required logo.
Keep theme styling shared and avoid duplicate front-matter/body titles. This
static-site skill has no application HTTP or Git component prerequisite.

## Changelog discipline

- **Every completed logical change must update `CHANGELOG.md`**, including small code fixes, tests, documentation, configuration, maintenance and refactoring. Record it under the single `## [Unreleased]` heading in the same task, before reporting completion or committing; never defer it until release time. Consolidate related file edits into one clear entry rather than listing individual files.
- **Add or refresh `### Summary` routinely**, even when one meaningful feature, bug fix or operational improvement is the only unreleased change. Explain the outcome and why it matters in plain English. Keep one `### Summary` per unreleased or versioned section, ahead of `Added`/`Changed`/`Fixed` headings. Consult `pages/changelog-maintenance.md` before finishing a task.

## HTTP GUI appearance

For user-facing HTML, follow the HTTP component's `pages/component-http.md` design contract. Treat BMDynIP's pinned HTML/CSS as a **visual reference**: use dark surfaces, strong contrast and AI-chosen saturated primary accents, **not pastel colors**. Keep controls keyboard/mobile accessible. Do not copy its DNS features or create a GUI for an API-only service.

Display human-facing timestamps in the application's local timezone (default: server local time), using zero-padded `yyyy-mm-dd hh:mm:ss`, a 24-hour clock and no fractional seconds. Apply the same timezone in server-rendered pages and browser widgets; keep machine-facing timestamp/storage contracts unambiguous. Follow the HTTP specification's date/time acceptance checks.

## Engineering rules

- For applications with more than one service, create an executable `scripts/services` supporting `start` and `stop`. Run the application's start/stop commands sequentially in an explicit order. Keep it simple; no dependency awareness is required.
- Classify substantial classes explicitly: `activity/` orchestrates work, `interface/` owns external and domain data access, `entity/` carries data. Domain `*Db` classes compose with the unchanged `DbMgr`. Do not put SQL in activity or entity classes.
- Use `db.lab.osoyalce.com:3306` for the MariaDB cluster. Require TLS 1.3 or later, a trusted CA and verified server identity for every TCP connection, including provisioning. Pin PyMySQL 1.2.0 or later. Declare matching `account_hosts` lists for credential and resource management. Use one password and a dedicated `REQUIRE SSL` login per source.
- Pin MariaDB application databases, tables, ordinary text columns and connections to `utf8mb4` / `utf8mb4_unicode_ci` under `pages/component-db-server.md`, preserving its JSON type exception. Do not rely on server defaults or query-level collation workarounds for cross-database text joins; existing schema adoption is an explicit reviewed migration.
- Validate untrusted inputs at external boundaries. Trust established internal contracts instead of repeating defensive checks.
- Never introduce a new module, server framework, database driver, ORM, plotting library, or dependency to replace an approved component implementation without explicit user approval and a specification update. Charts use Plotly.js, geographic maps use Leaflet, and relationship graphs use Cytoscape.js at the versions listed in `pages/component-visualization.md`; select only the libraries the application requires.
- Don't swallow exceptions or invent fallbacks, retries, workers, queues, abstractions, or optional features. Include additional complexity only for a named requirement or observed failure.
- A critical distributed operation needs its defined result, timeout, and error semantics. Never claim success before it is known.
- A failed required dependency or unexpected internal state must surface clearly. Gracefully reject invalid external requests without disguising internal defects.
- When improving BMForge, distinguish implementation bugs from contract gaps. Update acceptance checks and specification versions intentionally; record policy-level decisions in `DECISIONS.md`.
- Ask before materially expanding an application's scope. This project is not a licence to build unrequested infrastructure.

For Git publishing or commits, read `pages/component-git.md` and copy `components/templates/git/Git.py` into the application's own namespace. Use only its approved modules. The frozen Snake Web `GitPublisher.py` is a source reference, not a runtime dependency. Do not invent release automation, switch Git libraries, or alter the prescribed commit commands.

For current status and unresolved work, read `DECISIONS.md`. Native component skills are available; CMDB component scanning is planned, not yet present.
