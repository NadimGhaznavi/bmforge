# BMForge

BMForge is an engineering library for teams working with AI agents. Projects
pin the decisions they need as offline skills and own the code that implements
them. BMForge uses the Unified Software Development Process (USDP) to connect
each decision to a use case, design and evidence.

Start with [our Unified Process](skills/bmforge/references/usdp.md).
See how the architect and agent reason about a late schedule change,
[how the work overlaps](skills/bmforge/references/usdp/workflows.svg)
and [what one decision affects](skills/bmforge/references/usdp/traces.svg).
Each project skill carries the orientation and linked topics offline.

## Open the relay workspace

With the [desktop environment](pages/bmforge-browser.md#run-from-a-checkout)
installed, run `scripts/bmforge --project /absolute/path/to/checkout`
from BMForge. The [BMSMTP prototype](docs/up/UC-002.md) needs a local
relay checkout. The default browser still reads its MariaDB model.

Choose a goal and follow it through **Use case**, **Analysis**, **Design**
and **Implementation**. Open a linked source file or use **New file** to
add a text file. **Rescan** compares file contents to your last review.
It shows affected goals and leaves unlinked changes visible.

**Send** invokes a signed-in `codex` CLI from your PATH in read-only mode.
Use it only on a checkout you want Codex to inspect. The question, selected
scenario, file path when selected, recent turns and recorded decisions
form the context. Keep secrets out of the conversation. A response can
suggest another view. **Record decision** lets you edit and accept a
proposal. Only an explicit file save writes into the checkout.

The bundled model is a draft. The prototype keeps conversations and
decisions in the desktop user's local data directory, separately for each
checkout. It has no voice mode or automatic code editing.

## Follow a change

An application owner wants a new skill without losing local work.
[SK-03](docs/up/SK-03.md) describes what belongs to the owner.
[The manager](skills/bmforge/scripts/manage.py) installs the selected pin.
[TC-SK-03-04](tests/model.toml) checks that the owner's uncommitted source
edit, release script, instructions and Git references survive.

On Linux with Python 3.11 or later and Git, run that example from the
repository root. The example uses disposable local Git repositories.

```sh
python3 -m venv .venv
scripts/test --case TC-SK-03-04 --list
scripts/test --case TC-SK-03-04
```

## Explore the project

- [Use the engineering library](https://bmforge.osoyalce.com) or [select a skill](skills/bmforge/SKILL.md).
- [Trace a scenario](docs/up/README.md) through design, implementation and tests.
- [Run the full suite](docs/up/testing.md) with the browser, database and offline installation fixtures.
- [Find missing evidence](docs/up/UP-01.md) with `scripts/test --coverage --list`, even when the suite passes.
- [Browse BMForge's use cases](pages/bmforge-browser.md) in the read-only desktop application.
- [Review the candidate](docs/up/candidate.md), [proposed USDP features](docs/up/next-steps.md) and [changelog](CHANGELOG.md).
