---
title: Use BMForge with Codex
lang: en
locale: en-US
language_name: English
translation_key: bmforge-codex-skills
---

BMForge gives Codex selectable engineering skills for new and existing applications. **Install one entry-point skill** and select only the capabilities your project needs.

## Default project workspace

Codex works directly in the local `/opt/dev/<repo>` checkout unless you
explicitly request another workspace or Git worktree. Existing changes
stay in place. This applies to development work. The upstream skill cache,
temporary test fixtures and clean release build directories have separate
purposes.

New projects receive the default in `AGENTS.md` and `bmforge-project`.
Attaching selected skills preserves existing project instructions.
The manager still respects an explicit `--project` path.

## 1. Install BMForge once

In a **Codex chat**, enter:

```text
$skill-installer install https://github.com/NadimGhaznavi/bmforge/tree/main/skills/bmforge
```

## 2. Start a new project

Open Codex in a **new Git repository** and enter:

```text
$bmforge
```

Codex will explain the available skills, ask for your application name and required components, and prepare the project. You do not need to manage individual skill installations or run setup scripts yourself.

The `bmforge` entry point lives in `~/.agents/skills/bmforge/`; selected component skills are copied into each project's `.agents/skills/` directory and pinned to a BMForge source revision. **No application is generated or deployed**, and updates require your approval.

New Python applications get `bmuml==1.2.0` from PyPI in `requirements.txt`
and the corresponding deployed import check. Setup writes these files
without running pip. Install dependencies in the application's virtual
environment with `python -m pip install -r requirements.txt`.

The UP skill also supplies a [project model browser]({{ '/pages/component-up-docs/' | relative_url }}#browse-the-project-model).
Build it separately from reviewed scenarios. A local browser needs no site.
Setup leaves publication and application dependencies under owner control.

## 3. Add a skill to an existing project

Open Codex in an established Git repository and enter `$bmforge`. Choose only the skill you need, such as `bmforge-rca` for read-only production evidence collection and local bug investigation. After you authorize the setup, Codex attaches that skill with its pinned version and local update checker.

**Existing projects retain their own `AGENTS.md`, architecture, application files, branches and release tooling.** You can request any of the seven native skills individually or together, at first setup or later. Even selecting all seven leaves the application and release scripts untouched. No baseline is selected automatically. More skills can be added later with approval; checking for newer skills never upgrades them automatically.

Include the same BMUml package when onboarding an existing Python app.
Attachment reports the pin and preserves the application's dependency files.
The owner approves the application change separately.

The pinned manager offers two read-only checks: `python3 .agents/bmforge/manage.py verify --project .` confirms **local hashes only, without Git or network**, while `... check --project .` also uses Git to compare against a separately refreshed local BMForge cache. Neither changes pins or application files.

When a template moves, an older manager can stop before reporting its
own update. Follow the [offline recovery procedure](https://github.com/NadimGhaznavi/bmforge/blob/main/skills/bmforge/references/setup.md#project-checks)
to run a trusted checkout’s manager against the project. A missing input
leaves the affected skill unresolved. The checker reports other skills
and the manager, then exits with status 2. Installation still requires
every selected input.

Native projects pin seven skills for project structure, constants,
localization, installation, [credentials]({{ site.baseurl }}{% link pages/component-credentials.md %}),
[Unified Process Documentation]({{ site.baseurl }}{% link pages/component-up-docs.md %})
and [checkpoints]({{ site.baseurl }}{% link pages/component-checkpoint.md %}).
For container-only projects select `--components bmforge-containerization`
to replace the native installation skill. Select
`--components bmforge-installation,bmforge-containerization` for both.
All three choices include an empty `credentials.json` and `scripts/credentials.sh`.
An existing project can select `bmforge-installation,bmforge-credentials`
explicitly. Attachment leaves existing scripts and infrastructure untouched.

### Let Codex manage DevLog

Ask `$bmforge` to add [`bmforge-dl`]({{ site.baseurl }}{% link pages/component-dl.md %})
to a project that uses DevLog. Codex runs `dl start` before installing it
and before every new or resumed task, including discussion, read-only
review and skill installation. Codex uses `dl commit`, `dl merge`
or `dl publish` when you authorize the operation. A commit stages all
changes and pushes. A merge stays local. An explicit `dl publish` request
covers the required commits and pushes for the agreed release. Codex
restarts tracking after each commit, keeps the checkpoint and interactive
confirmation, and runs `dl close "$description"` after verifying publication.
Read-only reviews also need a description. If the client cannot record one,
Codex pauses when work stops and reports the pending task. Keep temporary
test repositories off the live tracker.
For releases without a codename, the agent uses AI's installed
`/opt/prod/ai/bin/nextrel` once after the checkpoint passes. It keeps
the issued name for the same release across retries.
The skill needs no `bmforge-git` pin and installs no software or hooks.

## 4. Review a scenario

The generated `AGENTS.md` introduces **our Unified Process**. Every
skill carries the same orientation in `references/usdp.md`, with linked
explanations and illustrations. Even a single optional skill works offline.
An existing project keeps its own instructions. Try asking, “What other
goals would this design change affect, and why?”

Open `docs/up/README.md` and choose a goal. Try asking Codex, “Use
`$bmforge-up-docs` to trace a rejected edit back to the use case. Show
me where the design and code disagree. Leave the files unchanged.”

New projects receive an editable page for each selected skill. Adding a
component creates its page. Existing projects can attach `bmforge-up-docs`
alone, then authorize `python3 .agents/bmforge/manage.py docs --project .`
to create missing pages from local pins. Edit the project copies, keeping
the pinned templates intact.

### Plan and evaluate tests

Select [`bmforge-testing`]({{ site.baseurl }}{% link pages/component-testing.md %})
independently. Try “Use `$bmforge-testing` to identify a defect that our
existing checks could miss. Show me the smallest case that would catch it.”
Use the worked inventory and test model to identify which outcomes lack
evidence and who can supply it. The optional unittest command can show
these gaps with `--coverage`. Attaching the skill leaves the project's
tests and tools intact.

## 5. Check the finished work

After an iteration you can ask, “Use `$bmforge-checkpoint` to review this
iteration, simplify the implementation, remove confirmed leftovers and
rerun the tests.” A brief report is enough for this optional pass.

Before every release, ask for the full checkpoint covering all work since
the previous release. The canonical script requires a recorded pass for
the exact candidate commit. See [how to record a pass]({{ site.baseurl }}{% link pages/creating-a-release.md %}#verify-and-record-the-candidate).
Existing projects can attach the skill alone without changing release tooling.

## 6. Review a release

Ask “Which scenarios did we change since the last release? Show me the
test results, the effects on shared components and what remains unverified
on the deployment targets.” The [release review]({{ site.baseurl }}{% link pages/component-up-docs.md %}#release-review)
follows the changes in both directions. You can hand off an activity
without losing the original requirement or the evidence for it.

The BMForge skills use this process themselves. From a BMForge checkout,
ask “Compare my installed BMForge entry point with the local tag v0.29.0.
Leave the installation untouched.” The checkout's `check-entry` command lists
file differences against that revision. A project can still have a different
manager or component selection. Review its own pins separately. The project
check groups changes by source file for intact pins. A single shared guide
can explain many update notices. Updating either installation requires
your approval.

## Other components

For an application using BMCyber, select
[`bmforge-bmcyber`]({{ site.baseurl }}{% link pages/component-bmcyber.md %})
independently. Adapt the pinned `assets/orders.json` to request HTTPS routing,
local journal protection or both. Declare each public method and path.
Keep routing disabled and protection unverified during handoff. Select
`bmforge-http` or `bmforge-security-events` separately when implementing
the server or producer. The gateway project owns its own infrastructure.

Select [`bmforge-haproxy`]({{ site.baseurl }}{% link pages/component-haproxy.md %})
for TLS termination, request policy and backend balancing. Select
[`bmforge-keepalived`]({{ site.baseurl }}{% link pages/component-keepalived.md %})
for VRRP address failover. Either works alone. For both, use
`--components bmforge-haproxy,bmforge-keepalived` with the appropriate
manager command. Selection pins specifications and scenario templates.
It installs no daemons and changes no network settings.

Select [`bmforge-containerization`]({{ site.baseurl }}{% link pages/component-containerization.md %})
independently for Podman builds and BMConHub publication. It bundles the
publisher and recipe. Application agents request publication through BMOps.
Only the operator invokes the publisher.

For infrastructure, including HTTPS without a database, follow
[BMOps]({{ site.baseurl }}{% link pages/component-bmops.md %}).
BMOps distributes its own skill separately from the BMForge catalogue.

For a producer-only integration, select **`bmforge-security-events`** alone. It pins the [security-event producer]({{ site.baseurl }}{% link pages/component-security-events.md %}) and its small Python template: application code emits a named event, while the trusted request ingress and systemd journal handle address attribution and delivery. It does not select ZMQ, Fail2ban, nftables or a new logging service. The blocking project separately selects Fail2ban and its required ZMQ skill.

For diagrams, select **`bmforge-graphics`** on its own. Ask for a view such as
“Draw the current request path using this project’s logo.” The skill packages
[the graphics standard and examples]({{ site.baseurl }}{% link pages/component-graphics.md %}),
the Bear & Moose landscape and editable SVG templates. Attaching it leaves
existing artwork and site configuration unchanged.

For a project website, select **`bmforge-github-pages`**. It pins the
[GitHub Pages standard]({{ site.baseurl }}{% link pages/jekyll-setup.md %}),
configuration, Markdown templates and publishing workflow. The standard uses
the shared `bmtheme` layout and requires the project's own logo. Applying the
templates is a separate implementation step; existing site content and
translations are preserved. This skill does not require the application HTTP
or Git components.

---

[Back to BMForge]({{ site.baseurl }}{% link index.md %})
