---
name: bmforge
description: Select and pin BMForge skills in a new or existing project, compare an installed entry point with a release, or maintain the skills in BMForge itself.
---

# BMForge

`$bmforge` is the single user-level entry point. A project owns its pinned
skills, engineering decisions and application code. Use the project copies
for implementation. BMForge has no place in the application's runtime.

## Use the process

Apply [our Unified Process](references/usdp.md) with the human architect.
A project skill supplies engineering knowledge. The application's own
scenarios tell us whose goal it serves and why the decision matters.
Use the local orientation in the selected project pin when available.

## Choose the activity

| Goal | Procedure |
| --- | --- |
| Start a new repository, attach to an existing one, add a component or create scenarios | [Project setup](references/setup.md) |
| Verify a project's files or check for updates | [Project checks](references/setup.md#project-checks) |
| Inspect the global installation or review a change to BMForge skills | [Skill maintenance](references/maintenance.md) |
| Plan or evaluate tests | Use the project's `bmforge-testing` skill where selected. Link the observations to the affected goals. |
| Check completed work or prepare a release | Use `bmforge-checkpoint` for optional iteration cleanup and the mandatory release checkpoint. Follow the project's release review and approval rules. |
| Track work with DevLog | When the owner selects `bmforge-dl`, run `dl start` before installing it and before every new or resumed task, including discussion, read-only review and skill installation. Descriptive closure requires DevLog support beyond 2.1.0. If unavailable, pause when work stops and report the pending task. Finish work without a commit or merge with `dl close "$description"`. An explicit `dl publish` includes required in-scope commits and pushes. |
| Change application behaviour | Follow project instructions and the relevant local skills. If present, use `bmforge-up-docs` to trace the scenario in both directions. |

Use the existing local checkout at `/opt/dev/<repo>` directly. Respect the
directory name and case. Use a different workspace or a separate
Git worktree only when the user explicitly requests it.
Do not create an isolated checkout by default. Check the repository root,
current branch and local changes. Preserve unrelated work. If the checkout
is unavailable, report it before creating a copy.

## Implementation authorization gate

Investigate and discuss read-only. Get an explicit go-ahead for the agreed
setup or change. A direct request counts. Pause for new dependencies or
material scope or design changes. Implementation approval excludes commits,
pushes, releases, deployment and upgrades. In DevLog projects an explicit
`dl publish` authorizes the release and its required commits and pushes. Never upgrade on discovery.

## Select by need

For infrastructure, including HTTPS without a database, follow the
application's approved [BMOps](https://github.com/NadimGhaznavi/bmops)
skill. BMOps owns and distributes it. If the skill or service is missing,
stop and report the gap.

Explain relevant choices and their effects. Ask about unresolved selections.
Never select everything by default or add an implicit prerequisite.

### New project baseline

Existing projects can select any of these skills individually or together,
including all seven. Only new projects receive a baseline by default.

The default is native installation. For a container-only project select
`bmforge-containerization` in place of `bmforge-installation`. Select both
explicitly for both distributions. Each uses `bmforge-credentials`.

Include `bmuml==1.2.0` from PyPI in each Python application. New projects
receive `requirements.txt` with this pin. For an existing project, include
the dependency in the adoption plan and obtain approval before editing it.

| Skill | Responsibility |
| --- | --- |
| `bmforge-project` | Unified Process, architecture, engineering contract and changelog |
| `bmforge-constants` | Domain identifiers |
| `bmforge-localization` | Runtime message keys and translations |
| `bmforge-installation` | Native install, upgrade, uninstall and decommission |
| `bmforge-credentials` | Non-database credential ownership, delivery and rotation |
| `bmforge-up-docs` | Scenario review, local and Pages model browser, test design and release evidence |
| `bmforge-checkpoint` | Simplify, clean up and verify work before release or after an iteration |

### Optional skills

| Skill | Responsibility | Requires |
| --- | --- | --- |
| `bmforge-testing` | USDP test cases, procedures, execution and review of missing evidence | |
| `bmforge-http` | HTTP API or user interface | |
| `bmforge-timeline` | Editable vis-timeline objects | `bmforge-http` |
| `bmforge-zmq` | ZeroMQ request and reply over TCP or local IPC | |
| `bmforge-db-server` | MariaDB and application data access | |
| `bmforge-git` | Application Git commits and managed-file publishing | |
| `bmforge-dl` | Agent tracks tasks with `dl start` and `dl close "$description"` and wraps commits, merges and releases through DevLog. Only unnamed releases need the installed Next Rel CLI. | |
| `bmforge-github-pages` | Static documentation with bmtheme | |
| `bmforge-containerization` | Prepare release images for managed publication through BMOps | |
| `bmforge-bmcyber` | Inactive application registration for HTTPS routes or journal protection | |
| `bmforge-haproxy` | Gateway TLS and routing policy | |
| `bmforge-keepalived` | Floating IP ownership and failover | |
| `bmforge-security-events` | Producer-side security events in journald | |
| `bmforge-fail2ban` | Journal detection and local ban action | `bmforge-zmq` |
| `bmforge-nftables` | Host-local timed IP bans | |
| `bmforge-graphics` | Static diagrams and artwork | |
| `bmforge-visualization` | Charts, maps and relationship graphs | |
| `bmforge-gif-animation` | GIF encoding | |
| `bmforge-rca` | Read-only evidence collection and local investigation | |

Keep the event producer, application registration and enforcement in their
respective projects. A producer can select security events alone. Select
gateway and blocking skills only where those services run. Pinning a skill
does not register an endpoint, provision resources or activate protection.
