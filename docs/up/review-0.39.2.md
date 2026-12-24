# BMForge 0.39.2 · Violet

[Project guide](README.md) · [Rose](review-0.39.1.md) · [Checkpoint](SK-04.md)

## Scope since v0.39.1

The [decision](../../DECISIONS.md#2026-12-24--use-bmops-for-dev-infrastructure)
moves database provisioning out of generated applications. [SK-01](SK-01.md#container-resources)
traces the new ownership boundary. [SK-03](SK-03.md) covers independent
selection, combined generation and existing projects. The shared engineering
contract reaches every project skill. The optional BMOps pin alone supplies
the request example. It never enrolls the project. Rehearse adoption in a
disposable checkout before replacing any application pin or release tool.

## Checkpoint findings

- The release script and project template both required obsolete container
  commands. Keep the two copies for standalone operation and generation.
  Check the publisher for containers and the three native wrappers for
  native applications. Rehearse each combination with local Git remotes.
- Remove database and resource administration from the publisher and
  credential helper, including DBA options, simulated grant tables, private
  client configuration and deletion fixtures. The old TC-CON-02–06
  operations and account rotation belong outside the application. TC-CON-02
  now rejects infrastructure inputs before external access. TC-CRED-01–02
  retain confirmation, redaction, private delivery, drift and issuer checks.
  Keep the IPA and Kubernetes substitutes for those checks.
- The native installer owns its local state trees. Delivered database
  files and infrastructure data stay outside them. Keep filesystem,
  role, failed upgrade and offline wheel checks. Only the DbMgr provenance
  marker changed. Retain the driver substitute for failures and PyMySQL
  with two private MariaDB schemas for real visibility and model reads.
- Keep independent checks for diagrams, guide links, optional bundles,
  security filters, localization, decoded GIFs with Pillow, the test launcher,
  deployment metadata and interactive release confirmation. The removed
  simulator had no exclusive package dependency. No consumer checkout,
  operator policy or installed skill is a prerequisite for discovery.

## Evidence and limits

The v0.1.2 validator accepted the pinned example offline as
bmdevbmsandboxnative. The [upstream results](https://github.com/NadimGhaznavi/bmops/blob/v0.1.2/docs/up/Workload.md#results)
cover two live dev workloads, failed delivery, migration recovery,
reinstall and planned K3s handover with the NFS server online. They do
not establish arbitrary host support, storage failover, QA or production.

The working-tree rehearsal passed full discovery on Linux with Python
3.13.5. After review an additional native delivery check passed with
TC-CRED-02. BMOPS-PIN passed. The [two existing consumer observations](UP-01.md#open-observations)
still require application rollback and live ZeroMQ evidence. Neither
behaviour changed. Record exact clean-candidate counts in the local
checkpoint. Publication does not deploy a workload or upgrade any pins.
