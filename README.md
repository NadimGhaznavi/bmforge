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

## Browse the project model

Open the [BMForge use cases](pages/bmforge-browser.md) in BMUml 1.3.0 or
later. Run `scripts/bmuml --config conf/bmforge.json` in the BMUml checkout.
The engineering library runs without a desktop installation.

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
- [Run the full suite](docs/up/testing.md) with the guide rendering, database and offline installation fixtures.
- [Find missing evidence](docs/up/UP-01.md) with `scripts/test --coverage --list`, even when the suite passes.
- [Browse BMForge's use cases](pages/bmforge-browser.md) in the read-only desktop application.
- [Review the candidate](docs/up/review-0.37.0.md), [proposed USDP features](docs/up/next-steps.md) and [changelog](CHANGELOG.md).
