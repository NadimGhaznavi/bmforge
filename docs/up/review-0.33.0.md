# BMForge v0.33.0 · Wisteria

[Project guide](README.md) · [Plum review](review-0.32.0.md) ·
[Test guide](testing.md) · [Open proposals](next-steps.md)

## Scope and criteria

The architect chose **0.33.0 Wisteria** for the changes since **v0.32.0 Plum**
at `3de28da671536d4c0ed33b2d044344afb405bcc4`. Review both the desktop
and skills against the [decisions](../../DECISIONS.md). The Human must be
able to inspect the model offline. A new Python project must receive the
same renderer dependency, and an established project must retain its files.
The agent must use DevLog only in projects that select it.

## Package impact

The [manager](../../skills/bmforge/scripts/manage.py) maps 186 inputs to
320 files across 26 pins. All 309 prior destinations remain. The optional
DevLog skill adds nine. The project and installation skills each carry the
same [requirements template](../../templates/project/requirements.txt)
so either pin can be read offline. The scaffold writes it once.

| Area | Review and disposition |
| --- | --- |
| [UC-001](../../pages/bmforge-browser.md) | The package owns its stylesheet and script order. Removed the host marker probe, duplicate version checks and vendored renderer. Keep the deployed import and the visible diagnostic for rejected views. The model and database permissions are unchanged. |
| [SK-01](SK-01.md#devlog-task-tracking) and [SK-02](SK-02.md) | Retain the shared blueprint and guide in each pin. The entry point updates selection, setup and the manager. The optional DevLog skill delegates to the existing release script. Check selection, failure recovery and the disposable release rehearsal. |
| [SK-03](SK-03.md) | Installation 0.3.0 pins BMUml in Python apps. Preserve seven baseline skills, disabled deployment and refusal on collisions. Attach reports the required pin while preserving application files, history and release tooling. |
| [SK-05](SK-05.md) and [UP-01](UP-01.md) | UP documentation 0.6.0 uses editable BMUml and the public fragment operators. Keep prose for offline readers. No renderer is distributed inside a skill. |
| [SK-04](SK-04.md) | The canonical release script remains unchanged. Recheck the complete clean candidate and capture the evidence in the local checkpoint. |

## Verification

On Linux and Python 3.13.5 the working tree based on `050410b` passed
the iteration plan with 36 cases and 64 methods. See the
[desktop and diagram observations](testing.md#bmuml-adoption) and
[DevLog rehearsal](SK-01.md#devlog-task-tracking). The first full run
exposed a source-only installation fixture inheriting the Python default.
It now declares its intended profile explicitly. The five payload checks
passed on rerun. All 27 skill definitions passed validation.

For the committed candidate, exercise a generated project's requirements
from the offline wheel set. Repeat iteration, regression, full discovery
and the [coverage review](UP-01.md#open-observations). Require every
BMForge case and observation to pass, with no extra methods. The inventory
must report the two unimplemented application observations explicitly.
Only an adopting project can demonstrate rollback of its own domain write
and recovery of its running ZeroMQ worker.

## Release decision

The owner authorized the candidate commit, feature push and publication
through DevLog. Record the full ID and verification results only after
the clean commit passes. Verify the annotated tag, published main and dev
branches, next local branch and DevLog recording separately. A release
does not update the global skill, existing projects or live installations.
