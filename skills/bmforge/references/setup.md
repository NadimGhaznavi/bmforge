# Project setup

Use the manager beside the installed user skill for `init` or `attach`.
Run subsequent commands from the project root with its own manager.
Confirm the selected components and destination before any writes.
The owner need not know the manager syntax.

When the owner selects `bmforge-dl`, run `dl start` at the project root
before installing it. Wait for success. In opted-in projects start before
every task, including read-only checks and skill installation.

When installation ends without a commit or merge, finish with
`dl close "$description"`. If the client lacks description support
(as in DevLog 2.1.0), pause when work stops and report the pending task.

Keep tests under the owning project's timer. Never run live DevLog
commands from a disposable fixture. Use a substitute or isolated service
for tracking tests. Return to the owning checkout for live commands.

## Project checks

The manager you run decides which assets reach the pin. For a release
that adds an asset, compare the [entry point](maintenance.md#compare-the-user-level-entry-point)
with the intended revision before initial setup. For a managed project,
check the project manager against that source. An old manager can omit
an example and still write a consistent lock. Review differences with
the owner before adoption. Leave existing pins intact if a skill has
left the catalogue. Check who owns it before proposing a change.

Before the first BMForge-derived edit of a managed project in a session,
run `python3 .agents/bmforge/manage.py check --project .`. It compares local
files with the lock and looks for changes against a clean local BMForge
`main` checkout. Use an explicit `--source` or `BMFORGE_SOURCE` for an approved
local checkout. A recorded local source or `~/.cache/bmforge-upstream` may
also be used. Record the reported snapshot. The check never fetches.

If a required input is missing, report the skill and path. Exit 2 means
the comparison is incomplete even if other pins have results. An older
manager may stop at the first renamed file. From the project root, use
the manager in a trusted, clean BMForge main checkout to compare against
that same checkout. For the default cache run

```sh
source_dir="$HOME/.cache/bmforge-upstream"
python3 -B "$source_dir/skills/bmforge/scripts/manage.py" check --project . --source "$source_dir"
```

This reads the project's existing lock and leaves its manager and pins
intact. If the checkout itself lacks a required input, report the gap
to BMForge. Leave upgrades to the owner.

If Git is prohibited, use `python3 .agents/bmforge/manage.py verify --project .`.
It checks local pin and manager hashes without Git, network or writes.
Report modifications separately from available updates and unavailable
comparisons. An unavailable cache leaves currency unknown. Preserve the
pins and obtain approval separately before adoption.

For each `CHANGED INPUT`, review the source once and follow its effects
through the listed skills. A shared guide can change many packages without
changing each component's behaviour. An edited or missing pin cannot
establish which files changed upstream. The lock can still establish that
an update exists. Report either finding independently of the exit status.

## New project

Use `init` only in a new Git repository. Ask before initializing Git.
Obtain the canonical Python application class name and optional CMDB subtype
(default `Application`). Never infer the class name from the repository slug.
Refuse to overwrite `AGENTS.md` or `.agents/`.

```sh
python3 ~/.agents/skills/bmforge/scripts/manage.py init --project . --name AcmeApp
```

This installs the seven native baseline skills. For containers use
`--components bmforge-containerization`. For both distributions use
`--components bmforge-installation,bmforge-containerization`. Each receives
the shared non-database credential helper. Configure the GitHub owner in `container.json`
and supply the image build inputs. Request publication through BMOps after approval.
The release script checks the selected distribution.

For infrastructure, follow [BMOps](https://github.com/NadimGhaznavi/bmops)
separately. Leave service requests and provider skills out of BMForge setup.

For additional selections, append
`--components` with a comma-separated list. For example, timeline editing
requires explicit selection of `bmforge-http,bmforge-timeline`.
Prefer `--source "$HOME/.cache/bmforge-upstream"` when the cache is a clean
BMForge main checkout. Without a local source, initial setup can clone
published main once. Respect project network restrictions.

For a local source, `init`, `attach` and `add` refuse uncommitted changes
to the files they pin. The lock identifies the source commit for those
files. Unrelated edits can stay in the checkout.

`init` writes `bmuml==1.2.0` to the application's `requirements.txt`.
It leaves deployment disabled and runs no package installer. For native installs check that
the generated `scripts/install.py` uses that file and imports `bmuml` in the
deployed environment. For authorized environment setup, use Python 3.10+
and `python -m pip install -r requirements.txt` in the application's venv.

For interactive views follow the installed UP skill's **Browse the project
model** section. The documentation build uses its own BMUml pin. Setup
leaves the source selection, model build and site changes to the owner.

Verify the lock, local manager, pinned bundles, `AGENTS.md`, release scaffold,
credential declaration and editable `docs/up/` scenarios. Report the source
revision. This prepares files only. Leave releases and deployments alone.
After the owner reviews and commits on local main, a separately authorized
`python3 .agents/bmforge/manage.py setup-branches --project . --dry-run`
previews the local dev and feature branches. Apply only with approval by
omitting `--dry-run`. No remote branches are created.

## Existing project

Inspect the project instructions and selected paths. Preserve the project's
architecture, skills, code, dependencies, release tooling, changelog and refs.
Both `attach` and `add` accept any named catalogue skill, including all
seven native baseline skills. Select only the skills the owner requests.
Never impose the baseline. Attaching the checkpoint does not retrofit
the release script. Adoption of that change needs separate project approval.

```sh
python3 ~/.agents/skills/bmforge/scripts/manage.py attach --project . --components bmforge-rca
```

For example, to pin the full native set plus graphics, DevLog and HTTP
without generating application files, use this selection on first attachment.

```sh
python3 ~/.agents/skills/bmforge/scripts/manage.py attach --project . \
  --components bmforge-project,bmforge-constants,bmforge-localization,bmforge-installation,bmforge-credentials,bmforge-up-docs,bmforge-checkpoint,bmforge-graphics,bmforge-dl,bmforge-http
```

For a managed repository, use `add` below with only the missing names.

Include the PyPI package `bmuml==1.2.0` in the onboarding plan. Check the
application's own dependency file, lock and installer. Report any missing
or different pin and obtain approval to reconcile it and verify the deployed
import as a separate application change. Leave those files intact on attach.

Apply the same source rules as for a new project. Verify that only the
selected bundles, `.agents/bmforge/manage.py` and `.agents/bmforge/lock.json`
were added. Attachment confers no authority to change the application,
access production or run `setup-branches`.

## Managed project

For an authorized addition, run
`python3 .agents/bmforge/manage.py add --project . --components NAME`.
Prerequisites must be pinned already or explicitly selected together.
Refuse collisions. Check the new pins and confirm existing files were preserved.

Bootstrapped projects get an editable scenario per added component. In
attached projects, pin `bmforge-up-docs` explicitly and obtain separate
documentation authorization before running
`python3 .agents/bmforge/manage.py docs --project .`.
It uses local pins offline and fills missing pages. Keep project edits.
Use the local UP skill to connect those pages to actual project work.
