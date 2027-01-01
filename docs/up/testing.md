# Testing an iteration

[Project guide](README.md) · [Decision](../../DECISIONS.md) ·
[Specification](../../pages/component-testing.md) · [Test model](../../tests/model.toml)

## Run the checks

The launcher uses `.venv/bin/python` from the checkout. On Linux with
Python 3.11 or later, Bash and Git, create the environment once. Listing
and the framework checks work with the standard library.

```sh
python3 -m venv .venv
scripts/test --plan iteration --list
scripts/test --plan framework
```

For full verification install the [test requirements](../../requirements-test.txt)
in that environment. Use disposable MariaDB schemas for the model and transaction checks.

```sh
.venv/bin/python -m pip install -r requirements-test.txt
```

If discovery reports `No module named 'PIL'`, the GIF tests cannot load.
The test requirements above include Pillow. After installing them, run
`scripts/test --use-case bmforge.gif-animation` to verify all three GIF
cases before repeating full discovery.

| Question | Command |
| --- | --- |
| Does an unnamed release consume exactly one codename? | `scripts/test --coverage DL-CODENAME` runs the [installed example](SK-01.md#devlog-task-tracking) with command substitutes. |
| Are existing IT skills, requests and retired pins preserved? | `scripts/test --coverage BMOPS-PIN` |
| Can an agent find BMOps for HTTPS without a database? | `scripts/test --coverage BMOPS-HTTPS` |
| Does the application agent request image publication through BMOps? | `scripts/test --coverage BMOPS-PUBLISH` |
| What establishes model transaction completion? | `scripts/test --case TC-UC-001-08 --list` |
| Who can supply each required observation? | `scripts/test --coverage --list` |
| Does each skill tell the agent when to pause for an upstream fix? | `scripts/test --coverage UPSTREAM-OWNER` |
| Can readers trace the same views locally and on Pages? | `scripts/test --coverage UP-BROWSER` and [browser checks](SK-05.md#browse-the-project-model) |
| Can an agent find USDP guidance in a project offline? | `scripts/test --coverage USDP-LOCAL` |
| Does this build demonstrate a successful transaction? | `scripts/test --coverage DB-COMMIT` |
| Which declared obligations still lack evidence? | `scripts/test --coverage` |
| Does the test framework work in disposable projects? | `scripts/test --plan framework` |
| Can an operator compare a user installation safely? | `scripts/test --use-case SK-02` |
| Which model checks run here? | `scripts/test --use-case UC-001` |
| Which earlier outcomes might break? | `scripts/test --regression` |
| Did this iteration meet its automated goals? | `scripts/test --plan iteration` |
| Do all cases pass with no additional tests? | `scripts/test` |

The [guide checks](../../tests/test_guide_diagrams.py) parse the editable
diagram definitions with the standard library. [BMUml](../../pages/bmforge-browser.md)
owns the desktop and renderer tests. The model build case uses BMUml
from the test requirements. BMForge also needs Pillow for GIF checks
and PyMySQL for database checks. Automated checks need no graphical session.

Provide `BMFORGE_TEST_CONFIG` for a SELECT-only account on the disposable
[model](../../model/bmforge.sql). Use the socket format below with database
`bmforge`, its reader and a separate password variable. TC-UC-001-08
reads the draft and checks the transaction boundary.

### Transaction fixture

TC-DB-04 and TC-DB-05 require a **separate disposable schema** on a private
MariaDB Unix socket. Set `BMFORGE_TEST_TRANSACTION_CONFIG` to a JSON file
outside the checkout. For example, adjust the path and user to your fixture
and supply the password in `BMFORGE_TEST_WRITER`.

```json
{
  "database": {
    "host": "localhost",
    "port": 3306,
    "unix_socket": "/absolute/path/to/test.sock",
    "database": "bmforge_test_transactions",
    "user": "writer",
    "password_env": "BMFORGE_TEST_WRITER"
  }
}
```

Grant the fixture user SELECT, INSERT, CREATE and DROP only in that schema.
Keep the model reader SELECT-only. Each test creates an InnoDB table
named `transaction_probe`, compares two sessions and drops the table it
created. A name collision stops setup. Run these checks serially. Missing
fixture settings leave the corresponding observations BLOCKED.

## Find the decision

The [inventory](../../tests/obligations.toml) records the agreed scope of
[UP-01](UP-01.md). The [model](../../tests/model.toml) records cases,
procedures and plans. `--coverage` compares the two and runs linked cases.
The pilot leaves two application targets without cases, so this review
returns 2 even with every local fixture available.

The default run discovers all tests independently. Investigate any method
outside the model, including a passing one. Leave a new check in discovery
until its obligation has been understood. In BMForge the review target is
zero missing or additional methods. Review unused procedures by name too.
Other projects decide their own scope. At each [checkpoint](SK-04.md),
trace the environment back to the observations it supports. A fully mapped
suite can still contain obsolete tests.

| Goal for `--use-case` | Intent and boundary |
| --- | --- |
| `UC-001` | [Draft model](../../model/bmforge.sql) and [read-only transaction](../../tests/test_db_transactions.py). |
| `SK-01` to `SK-05` | [Project scenarios](README.md) cover package maintenance, inspection, adoption, release review and offline USDP guidance. |
| `TF-02` to `TF-08` | The command and skill are themselves under test. TF-01 is a separate design review. |
| `UP-01` | [Missing observations](UP-01.md) in disposable projects. Use `--coverage TEST-GAP` to include the offline skill. |
| A component ID, for example `bmforge.db-server` | Look up the [component contract](../../pages/technical-reference.md). Distinguish template tests, frozen examples and contract inspections from application acceptance. |
| `deployment-impact` | [Dependency ownership, target selection and completion](../../pages/deployment-impact-tracking.md). |
| `cmdb-compliance` | [Metadata](../../pages/cmdb-compliance.md) and [listener declarations](../../pages/network-configuration.md). |
| `release` | [Project setup](../../pages/release-setup.md) and [publication](../../pages/creating-a-release.md) exercised with local remotes. |

For example, start at `test_transaction_rolls_back_and_propagates` in
[the database checks](../../tests/test_db_mgr.py). Searching for the method
in the model leads to the `transaction` procedure, case `TC-DB-03` and
[the database rule](../../pages/component-db-server.md#acceptance-checks).
Follow it forward with `scripts/test --case TC-DB-03 --list`. Run the case
without `--list`. The fake driver establishes which calls and exceptions
reach the caller. Follow [the three obligations](UP-01.md#trace-a-transaction-change)
for the effect of real writes and the model snapshot.

## Use cases

The architect delegated this iteration to Codex, including setting the
criteria and evaluating the result. These decisions apply to the testing framework.
The desktop [draft](../../model/bmforge.sql) and the [operator's goal](SK-02.md)
remain independent sources of intent.

| ID | Actor and outcome | Significant exception or invariant |
| --- | --- | --- |
| TF-01 | A designer identifies observations that distinguish correct behaviour from a plausible defect. | A passing test that cannot distinguish them leaves a design gap. |
| TF-02 | The designer selects cases by risk and reviews the plan before running it. | Invalid references stop execution before importing tests. |
| TF-03 | An engineer reuses a procedure across cases. | Sharing cannot drop another required observation. |
| TF-04 | A tester executes a selected scope on an identified build. | An unavailable check leaves a visible gap. |
| TF-05 | The architect compares the observations with the planned outcomes. | A manual step or missing prerequisite prevents an automated pass. |
| TF-06 | A developer traces a failed case to the responsible check, then retests the repair. | The expectation stays intact. |
| TF-07 | A maintainer checks for lost coverage when changing the test model. | Full discovery names unused procedures and unmapped methods, including passing tests. An extra failure still fails the run. |
| TF-08 | An owner adopts the method in an established project. | Attachment preserves existing files, commands and Git refs. |

## Analysis

The local USDP text grounds [derivation from a use case](../references/unified-process/USDP-Chapter-03/USDP-Chapter-03.md#35-testing-the-use-cases),
[unit checks](../references/unified-process/USDP-Chapter-10/USDP-Chapter-10.md#1055-activity-perform-unit-test),
[the test model and workflow](../references/unified-process/USDP-Chapter-11/USDP-Chapter-11.md)
and [criteria set in advance](../references/unified-process/USDP-Chapter-12/USDP-Chapter-12.md#1244-plan-the-evaluation-criteria).
The book links require the local reference collection. The identifiers,
TOML format, commands and exit codes are BMForge design decisions.

A case describes what must be observed for a goal. A procedure defines
the steps. A method supplies evidence for the procedure. A plan selects
cases. One procedure may serve several cases and one case may depend on
several procedures. The tester provides observations for a particular
build. The designer evaluates their sufficiency. A missing observation
cannot establish success. A correct refusal can.

## Design

Keep shared expectations in the TOML model. Give the tester a preview
without importing tests. Use normal unittest discovery for execution so
fixtures and module-level skips behave consistently. Select exact method
IDs for focused runs. Deduplicate the required methods and then reconcile
results against **each** case. Compare against the plan even if discovery
found fewer methods than expected.

An invalid or empty selection stops before imports. A preview shows
what would run. After execution the designer compares the reported
outcomes with the plan and identifies the first discrepancy to retest.

<details>
<summary>Reject an invalid selection · BMUml sequence</summary>

```json bmuml
{
  "type": "sequence",
  "title": "Reject an invalid selection",
  "lifelines": [
    {"id": "tester", "name": "Tester"},
    {"id": "command", "modelId": "scripts/test", "name": "Project command"},
    {"id": "model", "name": "Test model"}
  ],
  "messages": [
    {"id": "m1", "from": "tester", "to": "command", "label": "Select scope and build"},
    {"id": "m2", "from": "command", "to": "model", "label": "Resolve cases and procedures"},
    {"id": "m3", "from": "model", "to": "command", "label": "Invalid or empty scope", "kind": "reply"},
    {"id": "m4", "from": "command", "to": "tester", "label": "Explain gap before imports", "kind": "reply"}
  ]
}
```

</details>

<details>
<summary>Preview the plan · BMUml sequence</summary>

```json bmuml
{
  "type": "sequence",
  "title": "Preview the plan",
  "lifelines": [
    {"id": "tester", "name": "Tester"},
    {"id": "command", "modelId": "scripts/test", "name": "Project command"},
    {"id": "model", "name": "Test model"}
  ],
  "messages": [
    {"id": "m1", "from": "tester", "to": "command", "label": "Select scope and build"},
    {"id": "m2", "from": "command", "to": "model", "label": "Resolve cases and procedures"},
    {"id": "m3", "from": "command", "to": "tester", "label": "Cases, steps and expectations", "kind": "reply"}
  ]
}
```

</details>

<details>
<summary>Evaluate a build · BMUml sequence</summary>

```json bmuml
{
  "type": "sequence",
  "title": "Evaluate a build",
  "lifelines": [
    {"id": "tester", "name": "Tester"},
    {"id": "command", "modelId": "scripts/test", "name": "Project command"},
    {"id": "model", "name": "Test model"},
    {"id": "suite", "name": "unittest"},
    {"id": "review", "name": "Designer"}
  ],
  "messages": [
    {"id": "m1", "from": "tester", "to": "command", "label": "Select scope and build"},
    {"id": "m2", "from": "command", "to": "model", "label": "Resolve cases and procedures"},
    {"id": "m3", "from": "command", "to": "suite", "label": "Discover and run selected methods once"},
    {"id": "m4", "from": "suite", "to": "command", "label": "Successes, failures, errors and skips", "kind": "reply"},
    {"id": "m5", "from": "command", "to": "model", "label": "Compare required checks per case"},
    {"id": "m6", "from": "command", "to": "review", "label": "Outcomes, gaps and additional tests", "kind": "reply"},
    {"id": "m7", "from": "review", "to": "tester", "label": "First discrepancy and retest decision", "kind": "reply"}
  ]
}
```

</details>

## Artifacts

- [Project launcher](../../scripts/test) runs the [standalone template](../../components/templates/testing/test.py).
  `read_model` and `select` resolve the scope. `Observations` records positive
  successes. `execute` reconciles the run. The [command tests](../../tests/test_testing.py)
  use independent disposable models, method logs and process exits.
- [Test model](../../tests/model.toml) names the exact methods. SK-02
  crosses [start_check_entry](../../skills/bmforge/scripts/manage.py).
- [Skill](../../skills/bmforge-testing/SKILL.md) and [manager](../../skills/bmforge/scripts/manage.py)
  deliver the reusable assets. [SK-01](SK-01.md) covers package changes,
  [SK-03](SK-03.md) covers adoption and [SK-04](SK-04.md) owns the checkpoint.
  Only the project uses this model and evaluation. The desktop, its database
  and deployed payload have no testing dependency.

## Acceptance

For the guide use [SK-05 criteria](SK-05.md#acceptance).
Run the named plan, check regressions and reconcile the full run with
the model. Record manual challenges independently.

### Initial design review (historical)

The greatest risk is getting a reassuring answer from incomplete evidence.
The initial iteration required the original 14 cases, full
discovery including existing tests, and the following independent review.
Treat a skipped required check as outstanding. Exclude live publication,
consumer adoption and deployment.

**TC-TF-01 · Challenge the selection check.** Read step 4 of UC-001 before
inspecting the test. List the changing fields. In a disposable copy of the
static assets, have `selectUseCase` set the postcondition only on the first
selection. Point the test's static directory at the copy. Check that the
test detects the stale postcondition by name and that the real assets pass
unchanged. Inspect the source of the second record to verify that the other
fields would expose the same mistake. This is a design review with a fault
experiment. Keep its evidence separate from automated case counts.

## Evaluation

### Diagram definitions

TC-SK-05-03 checks the shipped guide, scenario starter, example and project
diagrams. Compare the named paths with the definition and check the scope
of the UP-01 loop. The [Orchid review](review-0.38.1.md) records the
ownership change and the fault experiment.

### Project model browser

[SK-05](SK-05.md#browse-the-project-model) follows the same participant
across views. TC-SK-05-05 inspects the independent UP pin.
TC-SK-05-06 compares both builds to the selected
Markdown, including file and line references, and rejects damaged JSON.
The [workflow](../../.github/workflows/jekyll-gh-pages.yml) checks the
generated site before upload. Only an authorized Pages deployment can
establish what the public links serve.

On the Linux working tree based on `3828fa7`, the BMUml development
wheel built all 11 views from five files. Offscreen Chromium opened them
from disk without network resources. A Jekyll 4.3.4 rehearsal with
bmtheme `9fa8bef` under `/bmforge/` exposed a repeated base path. Using
`relative_url` once fixed the model links. The output omitted the raw
documents and retained the assets byte for byte. The rehearsal used
local theme files with remote plugins and analytics disabled.

In Chrome at 1280 pixels the manager stayed selected across both SK-02
paths and the source range changed. At 390 pixels a filtered-out result
still received focus in the first wheel. With BMUml's revised stylesheet
only the refusal remained visible and Tab and Enter reached it. Following
`scripts/test` from UP-01 opened **Preview the plan** in `testing.md`.
The working-tree suite passed 99 cases and 301 methods with disposable
MariaDB schemas. The [two application observations](UP-01.md#open-observations)
remain with their owners. This rehearsal establishes no publication.

**Release review from v0.39.6.** The PyPI wheel for BMUml 1.6.0 matched
the nine package files at its release tag. The UP-BROWSER checks and
site builds at the root and under `/bmforge/` passed with that wheel.
Only the UP and Pages bundles change. The manager also delivers the
page and pin in new installations. The separate application requirement,
native import and UC-001 database contract stay unchanged. Keep the
historic desktop capture for its provenance. Both homepage checks now
require the interactive entry and a separate desktop guide.

Keep the isolated Git remotes and wheels for release and install tests,
Pillow for GIFs, PyMySQL and socket-only MariaDB for transactions, and
command substitutes for publication and credential checks. The BMUml
wheel exercises a real build. Browser inspection covers navigation and
keyboard behaviour separately. Verify the clean commit at the release
checkpoint and confirm the live model's revision after publication.

### BMUml adoption

The following observations describe the earlier application and test suite.

The [renderer decision](../../DECISIONS.md) covers UC-001, new application
setup and the editable examples. On the working tree based on `050410b`,
Python 3.13.5 loaded BMUml 1.2.0 from its PyPI wheel. Offscreen PySide6
6.12.0 used local assets on Linux. PyMySQL 1.2.0 connected to an isolated
MariaDB 11.8.9 instance over a private socket with networking disabled.

| Scope | Observation |
| --- | --- |
| [UC-001](https://github.com/NadimGhaznavi/bmforge/blob/v0.36.4/tests/test_browser_gui.py) | Sidebar and diagram selection updated the same case. Escape cleared the highlight and preserved the record. SELECT-only access left the model unchanged. |
| [Installation](https://github.com/NadimGhaznavi/bmforge/blob/v0.36.4/tests/test_browser_lifecycle.py) | With the checkout unavailable the deployed command read the model and the deployed interpreter resolved BMUml's stylesheet and scripts within its venv. Failed upgrade preserved the success marker. Successful upgrade removed retired assets. Uninstall preserved the external model and source configuration. |
| [SK-05](SK-05.md#acceptance) | Qt rendered 13 sequences and one activity from nine documents. Enter and ArrowDown selected the shared request, both guarded replies and the repeated lookup and report in order. Execution and totals remained outside the loop. This closes [UP-06](next-steps.md#up-06--show-alternatives-and-repetitions-in-a-single-sequence). |

**Earlier observations.** On the earlier two-case fixture, clicking a goal
updated its description and sidebar selection. Clicking the shared actor
retained that case. The [TC-TF-01 challenge](#initial-design-review-historical) detected
the stale postcondition alone in a disposable UI copy. The original passed.

See the [Wisteria review](review-0.33.0.md#verification) for the package and
suite results. Deployment and consumer adoption require separate evidence.

### Earlier evaluations

See [SK-05](SK-05.md#evaluation) for the initial offline guide,
[UP-01](UP-01.md#evaluation) for the first inventory review and
[Ochre](review-0.31.0.md#verification) for the earlier sweep. The evidence
below describes the first iteration, before the rest of the methods
were traced and the plan changed.

### Initial iteration

Iteration on the working tree based on `60d95b7` on Linux, Python 3.13.5.
Qt WebEngine ran offscreen. A private MariaDB 11.8.9 instance used a Unix
socket with networking disabled. The lifecycle rehearsal used cached wheels,
including PyMySQL 1.2.0 and PySide6 6.12.0. GIF checks used Pillow 12.3.0.
Release exercises used only temporary local Git repositories.

The first regression selection passed 6 cases using 8 methods. The
iteration plan passed 14 cases using 16 methods. Full discovery passed
all 293 methods without skips, including the 277 outside the model.
These are overlapping runs. Only the 14 modeled cases have an explicit
automated trace here. The independent design review below also passed.

| Scope | Observation and disposition |
| --- | --- |
| TC-TF-01 | The original GUI test passed with a deliberately stale postcondition. With distinct records and assertions for every field, the same fault failed on the postcondition alone. The unchanged browser passed. The discrepancy was in the test. |
| UC-001 | All five cases passed. The read-only login returned MariaDB error 1142 and a subsequent read matched. With the GUI prerequisite withheld, the navigation case reported BLOCKED and exit 2. |
| SK-02 | Both cases passed. Matching, differing and unavailable installations returned distinct results. The error cases produced reasons without a comparison report. |
| TF-02 through TF-08 | Seven cases used eight methods. Shared checks ran once. A manual step remained NOT RUN. A failing additional method stopped full discovery from reporting success. The attachment preserved owner files. |

An independent agent used only the packaged skill and a disposable lending
example. A refusal returned the expected text while reducing stock. The
case caught the loss. The corrected loan passed both cases and a missing
fixture blocked one. Two further probes exposed focused execution errors.
A module skip produced a traceback and a missing method suppressed the
unaffected result. Focused and full runs now use the same discovery rules.
Replaying the trial produced two blocked cases for the skipped module and
one pass with one blocked case for the missing method.

The replay also exposed stale bytecode after a same-size edit in one second.
TC-TF-06 reproduced the opposite risk by caching the good version first.
The uncorrected runner reported two passes on broken code. With the isolated
cache it reported two failures and then two passes after repair. The
project cache remained intact.

The iteration checkpoint found that copying the scripts directory would
ship a launcher without the model. The [installer](../../scripts/install.py)
now excludes it. The [installation checks](../../tests/test_installation.py)
verify the exclusion. Kept the project launcher separate from the reusable
command so the project selects its interpreter. Kept the additional tests
until their distinct obligations can be reviewed.

The shared blueprint is an input to all 24 earlier project pins. Only the
UP pin also changes its scenario guidance. The new testing pin, entry
point and manager have separate changes. The 26 skill definitions passed
format validation. A consumer owner still needs to assess adoption in a
real project. This iteration supplies no release checkpoint or live
deployment evidence.
