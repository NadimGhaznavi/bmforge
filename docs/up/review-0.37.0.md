# Edelweiss · BMForge 0.37.0

[Project guide](README.md) · [Dahlia baseline](review-0.36.4.md) · [Checkpoint](SK-04.md)

The architect moved the [UC-001 browser](../../pages/bmforge-browser.md)
to [BMUml 1.3.0](https://github.com/NadimGhaznavi/bmuml/blob/v1.3.0/docs/up/UC-003.md)
and retired [UC-002](UC-002.md). Review the candidate against v0.36.4
(`9908680`). The SQL model remains here, unchanged. No deployment or
migration of operator settings, database contents or review history is part
of publication.

## Ownership and evidence

- BMUml owns the launcher, connection settings, Qt WebEngine UI and native
  desktop lifecycle. The Freesia candidate passed 19 desktop and 9 library
  tests plus browser acceptance and scenario rendering. The release tag
  resolved to `cc3e59b`. The installed 1.3.0 wheel passed distribution
  checks. The PyPI and Pages workflows succeeded.
- BMForge owns [the library payload](../../scripts/install.py).
  [TC-INS-02](../../tests/test_installation.py) checks that no desktop
  command or virtual environment appears and that an existing desktop
  manifest stops install, upgrade and removal. The first rehearsal exposed
  missing argument parsing after the desktop options were removed.
  Restoring parsing fixed TC-INS-01, including all three help commands.
- [TC-UC-001-08](../../tests/test_db_transactions.py) exercises the
  canonical manager directly against the disposable model. BMUml checks
  its own snapshot loader, refused writes and keyboard selection.
  [SK-05](SK-05.md) still needs Qt for [guide rendering](../../tests/test_guide_diagrams.py).
  Keep those dependencies in the test environment. No reusable skill,
  application template or renderer pin changes in this release.
- The retired workspace had no remaining caller. Remove the editor,
  agent integration, review persistence and synthetic relay tests together.
  Historical reviews link to the version that exercised them.

## Release decision

The iteration plan passed 33 cases and 63 methods on Linux with Python 3.13,
private MariaDB sockets and offscreen Qt. Verify the full clean candidate
and record exact results in the release checkpoint. The [two adopter
observations](UP-01.md#open-observations) concern unchanged write rollback
and ZeroMQ contracts. Check remote refs and DevLog recording separately.
