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

## First increment: use-case view

The initial application displays only BMForge's use-case view. It has one
draft, **UC-001: Browse use cases**, with the **Human** primary actor, a goal,
precondition, ordered basic flow and postcondition. The human owns this content
and reviews it before further elaboration. Its project-local SQL snapshot is
[model/bmforge.sql](../model/bmforge.sql); these are BMForge application records,
not new stock library components.

Select a use case in the sidebar to read its description. A Mermaid overview
shows the actor, system boundary and use cases. Model values and associations
are stored in MariaDB; Mermaid text is generated for presentation.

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

The browser loads one consistent database snapshot at startup and closes its
connection before entering the Qt event loop. Relaunch after changing the
model. There is no HTTP listener, background polling, automatic model update,
content validation workflow or model editing UI. Operational `--check` reads
the same view and required local assets without opening a window.

Approved application dependencies are **PySide6 6.12.0**, **PyMySQL 1.2.0** and
the locally bundled **Mermaid 12.3.0**. The Qt application uses `QtCore`,
`QtWidgets`, `QtWebEngineCore` and `QtWebEngineWidgets`; Python support uses
`argparse`, `dataclasses`, `enum`, `html`, `json`, `logging`, `os`, `pathlib`,
`sys`, `typing` and the unchanged canonical DB/localization module inventories.
This is the browser's own renderer choice; the stock visualization component's
Cytoscape contract for other applications is unchanged. Follow the shared
[dark web GUI contract](./component-http.md), without adding an HTTP server.

## Run from a checkout

Use Linux, Python 3.11 or newer, a working desktop session, and a MariaDB server.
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
Connection failure, absent required model data, and missing renderer assets
surface visibly. There is no fixture-data or alternate-database fallback.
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

The installer checks configuration and host-Python prerequisites before copying,
installs pinned dependencies, imports deployed modules, and reads the actual
project view through the deployed `bmforge` command before advancing the successful
version marker. A failure preserves the previous success marker. `--check`
performs prerequisite checks without installing packages or opening the GUI.
Uninstall removes the owned command, virtual environment, deployed files and
installed connection settings. The operator owns the original settings,
external login and model database. Both removal modes leave them intact.

Follow [installing BMForge](./installing-bmforge.md) for the commands and
[installation lifecycle](./component-installation.md) for ownership rules.
Releases, publishing and real-host deployment require separate authorization.

## Verification of this increment

On 2026-11-21, the five boundary checks, three real MariaDB checks and one
real Qt WebEngine check passed. The GUI check exercises the bundled Mermaid
renderer, keyboard selection, inert text presentation and a narrow window.
An additional offline lifecycle check passed with the actual pinned wheels:
install, reinstall, failed upgrade without a false success marker, successful
upgrade, execution with the source checkout unavailable, and repeat uninstall
preserving the external model and removing installed configuration.

The deployed-command checks also cover ownership, refusal to overwrite an
unrelated executable or broken link, read-only preflight, upgrades, and command
removal. The offline lifecycle test invokes `bmforge` through PATH with the
source checkout unavailable and with spaces in installation and command paths.

Run the browser boundary tests with:

```sh
.venv/bin/python -B -m unittest discover -s tests -p test_browser.py
```

Set `BMFORGE_TEST_CONFIG` to a dedicated test database configuration to enable
the database checks. In a desktop session, also set `BMFORGE_GUI_TEST=1` and
run `test_browser_gui.py`. For `test_browser_lifecycle.py`, additionally set
`BMFORGE_TEST_WHEELS` to an offline wheel directory containing the exact pinned
requirements. Tests never provision or modify a production database.

The broader repository suite has 12 existing failures/errors reproduced on
the unchanged starting revision: stale documentation assertions, release-test
newline expectations and one installer fixture import failure. They are
separate from the passing browser increment checks.

---

[Documentation index](../index.md)
