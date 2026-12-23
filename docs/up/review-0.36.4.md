# BMForge 0.36.4 · Dahlia

[Project guide](README.md) · [Camellia baseline](review-0.36.2.md) · [Checkpoint](SK-04.md)

Review `feat/maint-0.36.3` from v0.36.2 (`a5d8563`). The architect chose
0.36.4 and authorized publication. The [approval rule](../../AGENTS.md)
covers the candidate commit and push after checking every path. Keep
interactive confirmation and the checkpoint for the exact clean commit.

## Resource verification

[SK-01](SK-01.md#container-resources) covers the operator's need in
[#43](https://github.com/NadimGhaznavi/bmforge/issues/43). Missing resources
must fail verification even when provisioning could create them. Reuse the
ownership checks and Credentials delivery comparison. Return before SQL
planning and never apply credential steps. [TC-CON-05 and TC-CON-06](../../tests/test_containerization.py)
passed with disposable homes and substitute providers on Linux. The tests
compare provider calls and filesystem metadata across success and failure.
They establish no live database privileges or consumer adoption.

Tracing `bundle_paths` identified two affected packages. Containerization
0.6.0 supplies the operation and Project supplies the release check and
guide. Keep the release check aligned in BMForge and its offline template.
[SK-03](SK-03.md) covers generated and attached projects. Existing owners
choose when to replace scripts. Credentials and native deployment are unchanged.

## Verification and handoff

The working-tree rehearsal passed all 107 cases and 326 methods with no
blocked or unmodeled checks. After an initial Qt startup failure, the
offscreen run used software rendering with GPU acceleration disabled.
The earlier [GIF discovery fix](testing.md) points to the existing Pillow
pin. Include the GIF cases in full discovery. Run the clean candidate with
Python 3.13, offscreen Qt, local wheels and separate MariaDB schemas on a
private socket. Record the final results with the candidate ID in the local
checkpoint. The two [application observations](UP-01.md#open-observations)
concern unchanged transaction and ZeroMQ contracts. Verify release refs and
DevLog recording afterward. Deployment and live provider checks remain with
application owners.
