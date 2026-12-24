# BMForge 0.39.0 · Quamash

[Project guide](README.md) · [Previous review](review-0.38.1.md) · [Checkpoint](SK-04.md)

## Scope since v0.38.1

The [architect's decision](../../DECISIONS.md#2026-12-24--resolve-shared-defects-and-gaps-at-their-source)
puts the ownership question before a local workaround. Walking through
[SK-05](SK-05.md#ownership-during-design-and-diagnosis) with the same
broken link gives three decisions. Correct bad site data locally within
scope. Pause for BMTheme when the shared layout mishandles valid input.
If the input is unknown, report that uncertainty before editing. A missing
shared capability also triggers the pause. The example is hypothetical.

[SK-01](SK-01.md) traces the orientation to the entry point and all 26
project skills. Each project pin also carries the engineering contract.
Keep the short reminders in new project instructions and RCA because
agents encounter the decision during both design and investigation.
The existing package mapping suffices. The manager changes only the new
project text. [SK-03](SK-03.md) preserves owner instructions on attachment.
The earlier DevLog wording change also ships, with a distinct installation
check for task descriptions. Neither change alters runtime or deployment.

## Evidence and limits

The working tree passed `scripts/test --coverage UPSTREAM-OWNER` on
Linux with Python 3.13.5. TC-SK-05-01 checks the packaged guidance.
TC-SK-03-01 and TC-SK-03-17 exercise generated instructions and the RCA
pin. These checks establish delivery. Whether an agent pauses in a real
incident remains observable in the adopting project.

Keep the disposable Git and terminal fixtures for setup, preservation
and release confirmation. Keep the synthetic journal for Fail2ban,
Pillow for frame checks and PyMySQL for the private MariaDB model and
transaction schemas. The substitute driver covers exception identity
that row visibility alone cannot prove. No obligation or prerequisite
was retired. The [two application observations](UP-01.md#open-observations)
remain with consumers of unchanged DB and ZeroMQ contracts.

Record final discovery and coverage against the clean candidate in the
local checkpoint. Publication leaves installed entry points, existing
instructions and project pins under their respective owners' control.
