# BMForge 0.36.1 · Begonia

[Project guide](README.md) · [Amber baseline](candidate.md) · [Checkpoint](SK-04.md)

Review the changes since v0.36.0 (`5b48f770cadc`) on
`feat/maint-0.36.1`. The owner selected Begonia and authorized the
candidate commit, push and DevLog publication.

## Release decision

[SK-03](SK-03.md) covers the offline checker and recovery instructions.
The manager ships with the entry point and is copied into managed
projects. Publication leaves existing copies unchanged. Keep the single
strict bundle reader for installation and comparison. Only the checker
can proceed to the next skill after a missing input. No compatibility
paths, new dependencies or changes to the desktop or deployment are needed.

On Linux, a disposable project pinned from `a3ffd1210119` stopped at
`provision.sh` against the Amber snapshot. The working tree checker
reported the removed file, containerization and HTTP updates and the
manager update. The original manager verified the pins afterward.
All seven TC-SK-03-08 checks passed, including refusal to install from
incomplete sources. The [two downstream observations](UP-01.md#open-observations)
remain with DB and ZeroMQ adopters.

Require full discovery and the release checkpoint on the exact clean
commit. Record results in local checkpoint metadata before publication.
Confirm remote branches, tag and DevLog afterward. Consumer upgrades
and deployments remain separate decisions.
