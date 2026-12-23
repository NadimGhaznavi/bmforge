# BMForge 0.37.3 · Iris

[Project guide](README.md) · [Previous review](review-0.37.1.md) · [Checkpoint](SK-04.md)

Review from v0.37.1 (`f1dac47`). [SK-01](SK-01.md#container-publication)
covers the publisher change requested in [#44](https://github.com/NadimGhaznavi/bmforge/issues/44).
RecCity identified the risk in preflight. BMForge reproduced it independently.

## Permission checks

On Linux with Python 3.13.5, TC-CON-01 exposed 0700 package directories
and 0600 modules after a tagged clone without a default ACL. It passed
after limiting the 0022 mask to Git. The workspace and receipt directory
stayed 0700, the lock and receipt files 0600. The command substitutes
also check that a failed smoke test prevents a push.

For a separate offline check, use the same tagged fixture with a local
Python 3.13 slim image, plain `COPY` of the package and probe, and
`USER 65532:65532`. Substitute the registry lookup, give the build a
disposable local name, disable pulls and build networking, and stop after
the publisher's read-only, network-disabled smoke test. Remove the test image.

The original publisher produced a permission error opening the probe.
With the fix the user imported the module, read the asset and ran the
executable. Podman reported root-owned files with modes 0644 for the
module and asset and 0755 for the package and executable. No registry
or catalog writes occurred.

## Release decision

Only the containerization pin consumes the changed template and contract.
Keep the existing command runner and Git's executable handling. No recursive
permission repair, new dependency, resource change or release script change
is needed. The mode check and real image exercise distinct boundaries.
[SK-03](SK-03.md) leaves adoption and live verification with each project.

Verify the clean commit with full discovery, private MariaDB fixtures,
offscreen Qt and the offline image check. Record the exact result in the
local checkpoint. The [open application observations](UP-01.md#open-observations)
cover unchanged database and ZeroMQ rules. No deployment is planned.
