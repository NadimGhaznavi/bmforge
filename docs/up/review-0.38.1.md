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

## Verification and adoption

On Linux with Python 3.13.5 the new regression reproduced both refusals
before the fix. All 22 SK-03 cases passed after it. TC-SK-03-04 verified
ten pins through both paths in disposable repositories, including local
integrity and comparison against the fixture source. The two open
[application observations](UP-01.md#open-observations) concern unchanged
database and ZeroMQ contracts. Record full discovery against the exact
clean candidate in the local release checkpoint.

Publication delivers the manager and setup guidance. Existing user
installations and project managers retain their previous behavior until
their owners adopt the change. No runtime or deployment inputs change.
