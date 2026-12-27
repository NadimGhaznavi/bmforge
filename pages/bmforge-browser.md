---
title: Browse BMForge in BMUml
lang: en
locale: en-US
language_name: English
translation_key: bmforge-browser
---

For editable UP scenarios, [explore the project model]({{ '/pages/project-model/' | relative_url }}) in your web browser.

BMForge owns the [draft use cases](https://github.com/NadimGhaznavi/bmforge/blob/main/model/bmforge.sql).
BMUml 1.3.0 and later provide the read-only PySide6 browser. Follow
[BMUml UC-003](https://github.com/NadimGhaznavi/bmuml/blob/v1.3.0/docs/up/UC-003.md) for the executable, connection
example, installer and acceptance tests.

## Run from a checkout

From the BMUml checkout, prepare its desktop environment and supply the
connection file and password variable described in the linked guide.
Use a SELECT-only model account. Preview startup before opening the window.

```sh
scripts/bmuml --config conf/bmforge.json --check
scripts/bmuml --config conf/bmforge.json
```

## UC-001 · Browse use cases

The model describes BMForge's use-case view. It has one
draft, **UC-001: Browse use cases**, with the **Human** primary actor, a goal,
precondition, ordered basic flow and postcondition. The human owns this content
and reviews it before further elaboration. Its project-local SQL snapshot is
`model/bmforge.sql`; these are BMForge application records,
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

## Verification of this increment

BMForge checks the draft against a private MariaDB fixture with
`scripts/test --case TC-UC-001-08`. BMUml checks sidebar and diagram
selection, refused writes and the installed command. The architect retired
the BMSMTP workspace. Existing operator files and review history remain
with their owners.
