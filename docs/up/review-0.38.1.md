# BMForge 0.38.1 · Orchid

[Project guide](README.md) · [Previous review](review-0.38.0.md) · [Checkpoint](SK-04.md)

## Scope and findings

The change since v0.38.0 (`07deec1`) addresses [issue #45](https://github.com/NadimGhaznavi/bmforge/issues/45).
An established project needs the same guidance as a new project while
keeping its own files and release process. The architect approved both
paths in [SK-03](SK-03.md#acceptance).

The manager subtracted all seven defaults and restored only four.
Removing that second list lets the catalogue govern explicit selection.
Keep the exception for native installation in `init` because the owner
can request both delivery methods. Prerequisite, duplicate and collision
checks still apply. The former test that rejected `bmforge-project`
encoded the defect. Retain the separate single-skill test to detect
unrequested pins and changes to owner files or Git refs.

## Test environment

During the release review the architect extended [SK-04](SK-04.md)
to cover passing tests and their dependencies. The first headless run
aborted in Qt. Software rendering made the test pass, but the review
found that it mixed two owners’ responsibilities.

- [BMUml AC-17](https://github.com/NadimGhaznavi/bmuml/blob/cc3e59b/tests/browser.js)
  exercises keyboard navigation, order and accessible guards. Inspected
  its source without running that project. BMForge has no viewer to
  integrate. Removed the GUI flag, BMUml, Qt and shiboken test pins.
  The Python application scaffold retains its independent BMUml requirement.
- [SK-05](SK-05.md#acceptance) still needs the 14 editable diagrams in
  nine documents. In-memory changes to the starter exposed a duplicate
  ID, bad endpoint, missing message and reversed order. Keep the
  installation check for the two distinct replies in the delivered pin.
- Reviewed the model, discovery, helpers and setup. Keep the journal sample
  for Fail2ban, the local Git fixtures for skill and release checks, Pillow
  for GIFs and PyMySQL for the isolated model and transaction schemas.
  The launcher and standalone template share one implementation.
- In a disposable review, two passing checks shared an account helper.
  Without a withdrawal decision both stayed in scope. Given retirement
  of the screen, removed its test, display module and data. The remaining
  check passed and then detected an injected negative balance. TF-07
  separately demonstrated that discovery had omitted the names of a
  passing extra and an unused manual procedure. Both now appear until
  cleanup. Review findings leave test exit status unchanged.

The affected bundles are checkpoint 0.2.0, testing 0.3.0 and UP docs
0.8.0. No new application dependency or release script change is needed.

## Verification and adoption

On Linux with Python 3.13.5 the new regression reproduced both refusals
before the fix. All 22 SK-03 cases passed after it. TC-SK-03-04 verified
ten pins through both paths in disposable repositories, including local
integrity and comparison against the fixture source. A working-tree rehearsal with
only PyMySQL 1.2.0 and Pillow 12.3.0 in a disposable Python environment
passed 97 cases and 307 methods. No unused procedure or extra method
was reported. All 12 local coverage observations passed. The two open
[application observations](UP-01.md#open-observations) concern unchanged
database and ZeroMQ contracts. Record full discovery against the exact
clean candidate in the local release checkpoint.

Publication delivers the manager and setup guidance. Existing user
installations and project managers retain their previous behavior until
their owners adopt the change. No runtime or deployment inputs change.
