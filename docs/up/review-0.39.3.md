# BMForge 0.39.3 · Ide

[Project guide](README.md) · [Violet](review-0.39.2.md) · [Checkpoint](SK-04.md)

## Scope since v0.39.2

[SK-05](SK-05.md#evaluation) puts the actor and scenario first in the
Project skill. TC-SK-03-21 checks the order in a generated application.
[SK-01](SK-01.md#container-publication) gives application agents one
route to IT services, including image publication. The shared engineering
contract and blueprints reach all 26 current skills. Project, Installation,
Credentials, DB Server, HTTP and Containerization also have local changes.
The manager generates editable guidance independently of the pinned sources.

## Checkpoint findings

- Retire the duplicate BMOps package, its example and the check for
  BMForge-owned provisioning instructions. BMOps owns service procedures.
  TC-BMOPS-01 protects both an independent skill and an earlier locked
  pin. An unavailable source comparison still reports the other results.
  TC-BMOPS-02 exercises native and container projects without a database.
- TC-BMOPS-03 exposed direct publication advice in generated and pinned
  materials. Containerization 0.9.0 gives the operator sole responsibility
  for invoking the publisher. Only the provenance marker changed in the
  helper. Keep TC-CON-01 for the receipt and private checkout permissions
  and TC-CON-02 for refusals before external access.
- Keep the separately pinned DevLog and Graphics copies for offline use.
  [SK-02](SK-02.md) compares the workstation entry point separately.
  [Existing instructions](SK-03.md#which-manager-generated-the-instructions)
  and runbooks remain project-owned. Review them when adopting this change.

## Test environment and evidence

The working-tree rehearsal based on `afbbb7b` passed 96 cases and 298
methods on Linux with Python 3.13.5. The coverage review passed 16 BMForge
observations. The [two consumer observations](UP-01.md#open-observations)
still require a domain rollback and a live ZeroMQ worker. These behaviours
did not change. Record the final clean commit and rerun in the local checkpoint.

Keep the two isolated MariaDB schemas for independent transaction and
model observations, PyMySQL for the driver and Pillow for decoded GIFs.
The retired example had no exclusive dependency. Keep disposable Git
remotes for confirmation, branch and release checks, offline wheels for
native installs and command substitutes for publication and credential
failures. Diagram, asset, event, journal, localization, dependency and
test framework checks still protect independent project requirements.

In an in-memory rehearsal the [BMOps v0.3.0 reader](https://github.com/NadimGhaznavi/bmops/blob/v0.3.0/bmops/interface/Registry.py)
accepted the publisher receipt and rejected conflicting output. External
commands were simulated. This review establishes no live registry,
replication, rollout, workstation update or application adoption.
