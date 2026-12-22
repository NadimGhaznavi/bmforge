---
title: BMForge Desktop Browser
lang: en
locale: en-US
language_name: English
translation_key: bmforge-browser
---

BMForge is also its own first project: a human-facing browser for the library
and project-local USDP views. Components, processes, model data and skill files
are authored through VS Code. The desktop application reads the model and
presents it, assuming its contents satisfy their contracts.

## BMSMTP workspace

The architect also selected a separate [relay workspace](../docs/up/UC-002.md).
Run `scripts/bmforge --project /absolute/path/to/checkout` for this mode.
Keep the SQL browser as the default. The workspace uses the existing Qt
and Python modules below. The installed Codex CLI supplies text inference
only on an explicit send. File edits belong to the human.

Choose a scenario and perspective, then type a question. The reply can
select a related perspective. If you moved on while waiting, the reply
offers a link back instead. **Record decision** saves the text you
approve for that goal. The local review includes the conversation,
selection, decisions and file fingerprints. On Linux these live in
`$XDG_DATA_HOME/bmforge/reviews/`, normally under `~/.local/share`.
They are private to this desktop user and keyed by checkout path. Clear
conversation preserves recorded decisions. Keep secrets out of chat.

**Rescan** compares visible regular files up to 1 MiB with the review
baseline, including new and missing files. Hidden paths, symlinks and
Python bytecode caches are outside this view. **Mark reviewed** updates
the selected file's baseline. A changed path can affect several goals.
An unlinked file warrants discussion. The draft relationships remain
unchanged until a model revision. **Open file** and **New file** cover
UTF-8 text in existing project directories. The editor refuses stale saves.

The workspace uses the Codex CLI on PATH with an existing login. A turn
can access project evidence and sends context to the configured provider.
The selected scenario, focus, six recent messages and recorded decisions
travel with the question. The client uses an ephemeral read-only session
and a three-minute limit. After a failure the draft question remains
available. No chat is sent on launch, rescan or file save.

## First increment: use-case view

The initial application displays only BMForge's use-case view. It has one
draft, **UC-001: Browse use cases**, with the **Human** primary actor, a goal,
precondition, ordered basic flow and postcondition. The human owns this content
and reviews it before further elaboration. Its project-local SQL snapshot is
[model/bmforge.sql](../model/bmforge.sql); these are BMForge application records,
not new stock library components.

Select a use case in the sidebar or the BMUml overview to read its
description. The overview shows the system boundary, actors and their
associations with use cases. Tab into the diagram, move with the arrow
keys and press Enter to select. Selecting an actor or clearing the diagram
highlight leaves the last case available to read.

The human owns use cases and analysis. Codex produces design, implementation,
deployment and test artifacts within the authorized scope. This first
increment implements the use-case browser; the other views and database-driven
agent-skill generation remain later increments.

## Application design and implementation

| Responsibility | Application artifact |
| --- | --- |
| Startup and resource lifetime | [Module entry point](../bmforge/__main__.py) |
| External connection settings | [Configuration](../bmforge/interface/Configuration.py) |
| MariaDB mechanics | [DbMgr](../bmforge/interface/DbMgr.py), unchanged canonical copy |
| Domain SQL and model loading | [UseCaseDb](../bmforge/interface/UseCaseDb.py) |
| Model values | [UseCase](../bmforge/entity/UseCase.py) and [UseCaseView](../bmforge/entity/UseCaseView.py) |
| Localized presentation | [UseCasePage](../bmforge/interface/UseCasePage.py), [HTML](../bmforge/ui/index.html), [CSS](../bmforge/ui/style.css) and [JavaScript](../bmforge/ui/app.js) |
| Desktop host | [BrowserWindow](../bmforge/interface/BrowserWindow.py) and [BrowserPage](../bmforge/interface/BrowserPage.py) |

The browser loads one consistent database snapshot at startup. `UseCaseDb`
groups the ordered steps by use-case ID in one pass. A use case with no
steps has an empty flow. The browser closes its connection before entering
the Qt event loop. Relaunch after changing the
model. There is no HTTP listener, background polling, automatic model update,
content validation workflow or model editing UI. Operational `--check` reads
the same view and required local assets without opening a window.

`overviewData` projects the snapshot into a BMUml use-case diagram. Each
actor appears once. Separate occurrence IDs distinguish actors, cases
and associations even when database IDs coincide. Each case carries its
record ID as `modelId`. Both navigation paths select the same in-memory
record. Layout and rendering belong to BMUml. Report a defect there with
the failing diagram and library version.

<details>
<summary>Select a case from the sidebar · BMUml sequence</summary>

```json bmuml
{
  "type": "sequence",
  "title": "Select a case from the sidebar",
  "lifelines": [
    {"id": "human", "name": "Human"},
    {"id": "page", "name": "Use-case page"},
    {"id": "overview", "name": "BMUml"}
  ],
  "messages": [
    {"id": "m1", "from": "human", "to": "page", "label": "Choose a sidebar entry"},
    {"id": "m2", "from": "page", "to": "overview", "label": "selectModel(case ID)"},
    {"id": "m3", "from": "overview", "to": "page", "label": "Selection with modelId", "kind": "signal"},
    {"id": "m4", "from": "page", "to": "page", "label": "Look up the snapshot record"},
    {"id": "m5", "from": "page", "to": "human", "label": "Show the selected case", "kind": "reply"}
  ]
}
```

</details>

Approved application dependencies are **PySide6 6.12.0**, **PyMySQL 1.2.0**
and **BMUml 1.2.0** from PyPI with its packaged browser assets. The Qt application uses `QtCore`,
`QtWidgets`, `QtWebEngineCore` and `QtWebEngineWidgets`; Python support uses
`argparse`, `dataclasses`, `enum`, `html`, `json`, `logging`, `os`, `pathlib`,
`sys`, `typing` and the unchanged canonical DB/localization module inventories.
This is the browser's own renderer choice; the stock visualization component's
Cytoscape contract for other applications is unchanged. Follow the shared
[dark web GUI contract](./component-http.md), without adding an HTTP server.

## Run from a checkout

Use Linux, Python 3.11 or newer, a working desktop session, and a MariaDB server.
[UseCasePage](../bmforge/interface/UseCasePage.py) loads `bmuml.STYLESHEET`
and every file in `bmuml.SCRIPTS` in package order before `app.js`.
Qt reads those files locally from the application's virtual environment.
Install the pinned Python packages into a checkout-local virtual environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

On a development MariaDB instance, restore the SQL snapshot into a **new**
`bmforge` database. The snapshot deliberately refuses an existing database;
it is not an upgrade or merge script:

```sh
mariadb < model/bmforge.sql
```

Have the database administrator provision a dedicated account with **SELECT
only** on `bmforge.*` and `REQUIRE SSL` for each approved TCP source. Copy [the connection example](../conf/bmforge.example.json)
to `conf/bmforge.json`. Use `db.lab.osoyalce.com:3306` for the lab cluster
and set `database.ssl_ca` to the absolute path of the trusted PEM CA bundle.
TCP requires TLS 1.3 and verified server identity. For a local socket,
replace `database.ssl_ca` with an absolute `database.unix_socket` path. The configuration file
contains a password environment-variable name, never the password. Export that
variable through your shell's normal secret handling before launching:

```sh
scripts/bmforge --config conf/bmforge.json --check
scripts/bmforge --config conf/bmforge.json
```

The launcher always uses the virtual environment beside its installed code.
Startup and `--check` refuse a missing or mismatched deployment marker and
missing, unreadable or empty assets. The GUI checks the loaded library
version and displays rendering errors. Only the GUI executes JavaScript.
English UI labels use the unchanged localizer and application-owned catalogue.

## Installation lifecycle

The existing installer deploys the browser and its isolated Python runtime,
alongside the library documentation and project-local SQL snapshot. It exposes
the executable as `bmforge` through an owned `/usr/local/bin/bmforge` link to
the deployed launcher. Provision
the external MariaDB database and SELECT-only account first. On the first
installation, provide the prepared connection configuration with `--config`.
The password environment variable must be available to the installer and the
launched browser. An upgrade uses the retained installed configuration.

The installer checks configuration and host Python before copying files,
installs pinned dependencies, imports deployed modules, and reads the actual
project view through the deployed `bmforge` command before advancing the successful
version marker. A failure preserves the previous success marker. `--check`
performs prerequisite checks without installing packages or opening the GUI.
Uninstall removes the owned command, virtual environment, deployed files and
installed connection settings. The operator owns the original settings,
external login and model database. Both removal modes preserve them.
Removing the owned environment also removes this application's BMUml copy.

Follow [installing BMForge](./installing-bmforge.md) for the commands and
[installation lifecycle](./component-installation.md) for ownership rules.
Releases, publishing and real-host deployment require separate authorization.

## Verification of this increment

The boundary checks cover configuration, rendering, model text, ordered
steps and the required template copies. MariaDB tests check the model,
collation and read-only account. The GUI check exercises the installed BMUml
renderer, keyboard selection in both directions, shared actors, inert text
and a narrow window.
The offline lifecycle check uses the pinned wheels to exercise installation,
reinstallation, a failed upgrade without a false success marker, successful
upgrade, execution with the source checkout unavailable, and repeat uninstall
preserving the external model and removing installed configuration. It also
checks that an upgrade removes the retired renderer files from the manifest
and disk. The checkout records the iteration evidence in
`docs/up/testing.md` under **BMUml adoption**.

The deployed-command checks also cover ownership, refusal to overwrite an
unrelated executable or broken link, read-only preflight, upgrades, and command
removal. The offline lifecycle test invokes `bmforge` through PATH with the
source checkout unavailable and with spaces in installation and command paths.

Preview the [test cases]({{ site.baseurl }}{% link pages/component-testing.md %})
with `scripts/test --use-case UC-001 --list`. Run them by omitting
`--list`. The selection check uses different values for every field.
The database check requires the specific permission error and compares
the complete model before and after the attempted update. A separate
check observes one commit and no active transaction after loading the
snapshot through the read-only connection. The offline
lifecycle check also compares the original and final model snapshots.

Set `BMFORGE_TEST_CONFIG` to a dedicated test database configuration and
provide the configured password variable. Set `BMFORGE_GUI_TEST=1` for Qt
and point `BMFORGE_TEST_WHEELS` at the offline runtime wheels. Missing
prerequisites leave the corresponding cases blocked. The tests never
provision or modify a production database.

---

[Documentation index](../index.md)
