# BMSMTP — BMForge compliance review

I've completed a read-only sweep of the project against the upgraded BMForge standards, including the application code, deployment manifests, credential management, release tooling, documentation and tests.

**BMSMTP has a solid foundation, but it isn't fully aligned with the current BMForge standards.** The largest gaps are in release management, containerization, installation lifecycle and specification traceability.

I would preserve the existing relay architecture and bring the surrounding engineering infrastructure up to standard.

## 1. Compliance summary

| Area | Assessment | Priority |
|---|---|---|
| BMForge skill integrity | 🟢 Compliant | — |
| DevLog integration | 🟢 Installed | — |
| Application architecture | 🟡 Partial | Medium |
| Constants | 🟡 Partial | Medium |
| Localization | 🟢 Compliant for current CLI scope | — |
| CMDB metadata | 🟢 Compliant | — |
| CMDB validation | 🟠 Outdated | High |
| Credential management | 🟠 Partial compliance | High |
| Installation lifecycle | 🔴 Significant gap | High |
| Containerization | 🔴 Standard tooling absent | High |
| Release management | 🔴 Mandatory checkpoint missing | High |
| Runtime configuration | 🟠 Partial compliance | Medium |
| Application health | 🟠 Limited verification | High |
| UP documentation | 🟠 Outdated format and incomplete coverage | Medium |
| Automated testing | 🟡 Good foundation, missing coverage | Medium |
| Changelog discipline | 🟢 Compliant | — |

## 2. Missing BMForge skills and dependencies

All seven installed skills passed integrity verification and are current against cached BMForge revision `a3ffd1210119`.

However, the project predates several newer BMForge standards.

| Missing component | Recommendation |
|---|---|
| `bmforge-checkpoint` | **Install.** Required for the current release process. |
| `bmforge-containerization` | **Adopt.** BMSMTP is an excellent candidate for this component, subject to resolving its stateless deployment model. |
| `bmforge-testing` | **Install.** Establish standard test design, execution and evidence collection. |
| `bmuml==1.2.0` | **Adopt.** Required by the updated Python documentation baseline. |

There is currently no project-level `requirements.txt`. The upgraded installation skill includes the approved dependency template.

I would keep BMUml out of the relay runtime image. Its role here is supporting project documentation.

## 3. Release management

**Priority — High**

The existing [new-release.sh](/opt/dev/bmsmtp/scripts/new-release.sh) predates the mandatory BMForge release checkpoint.

I compared it directly with the upgraded pinned template.

The current script lacks:

- `--record-checkpoint` support.
- Verification of the exact reviewed commit.
- Rejection of missing, malformed or stale checkpoint records.
- Revalidation after interactive confirmation.
- Protection against the feature branch changing between review and merge.
- Checkpoint evidence in the release confirmation summary.

These are meaningful differences in release behaviour.

### Recommended changes

1. Install `bmforge-checkpoint`.
2. Upgrade the project-owned release script from the current approved template.
3. Preserve BMSMTP's project-specific settings.
4. Integrate the DevLog publication workflow.
5. Test the complete process in a disposable Git repository with a local remote.

No changes are needed to the existing branch naming convention.

**References:** [Release specification](/opt/dev/bmsmtp/.agents/skills/bmforge-project/references/creating-a-release.md) · [Current release template](/opt/dev/bmsmtp/.agents/skills/bmforge-project/assets/release/scripts/new-release.sh)

## 4. Containerization

**Priority — High**

This is probably the largest area of work.

The current project uses a [Dockerfile](/opt/dev/bmsmtp/Dockerfile), manually documented Podman commands and manually maintained Kubernetes manifests.

BMForge now provides a standardized container publication and resource-management process.

### Missing standard artifacts

| Artifact | Current state |
|---|---|
| `Containerfile` | Uses Dockerfile |
| `.containerignore` | Uses `.dockerignore` |
| `container.json` | Missing |
| `scripts/container_tool.py` | Missing |
| `scripts/publish-container.sh` | Missing |
| `scripts/provision.sh` | Missing |
| `docs/container.md` | Missing |
| BMConHub publication recorder integration | Missing |

### Build reproducibility

The current build starts from:

```dockerfile
FROM docker.io/library/debian:trixie-slim AS runtime
```

The base image is selected by a mutable tag. The Debian packages are also installed without version locks.

The current BMForge container standard calls for:

- A digest-pinned base image.
- Locked dependencies.
- OCI source, version and revision metadata.
- Verification of the release tag.
- An isolated test checkout.
- Offline image smoke testing.
- Publication of the tested image ID.
- Digest verification and publication receipts.
- BMConHub catalog recording.
- Safe recovery following an interrupted publication.

Some of these outcomes have already been achieved manually for the existing deployment. They need to become repeatable project capabilities.

### Important architectural decision

BMSMTP is stateless. It has no database, persistent application data, spool or shared storage.

The standard BMForge container resource helper assumes an owned filesystem tree, even for a database-free application.

I would resolve that discrepancy before adopting the component. Creating unused persistent storage solely to satisfy a template would undermine the current design.

The existing separation between image publication, credential provisioning and Kubernetes rollout should remain intact.

## 5. Installation lifecycle

**Priority — High**

The project currently implements:

| Command | Actual behaviour |
|---|---|
| `install.sh` | Provision credential deliveries |
| `upgrade.sh` | Verify credential deliveries |
| `uninstall.sh` | Retain credential deliveries |
| `uninstall.sh --decommission` | Remove owned credential deliveries |

All three wrappers are executable and functional within their existing scope.

However, the upgraded BMForge installation contract is now **0.3.0**.

The following are missing:

- A project-owned `scripts/install.py`.
- The installation component provenance marker.
- Integration with the standard container resource helper.
- A defined lifecycle for any owned non-credential resources.
- A complete installation and removal inventory.
- Standard installation acceptance coverage for the selected topology.

The current Dockerfile does correctly install the relay payload under `/opt/prod/bmsmtp` and create its version marker.

### Recommendation

Adapt the existing BMForge installation framework for BMSMTP's container-based topology.

Preserve these ownership boundaries:

| Responsibility | Owner |
|---|---|
| Versioned relay payload | Container build |
| External credential issuance | FreeIPA and credential issuers |
| Credential delivery | Provisioner |
| Workload deployment | Kubernetes operator |
| Runtime availability | K3s DaemonSets |
| Image publication | BMConHub publication process |

There should be no second native relay installation on Sally.

**References:** [Installation contract](/opt/dev/bmsmtp/.agents/skills/bmforge-installation/references/specification.md) · [Current installation scenario](/opt/dev/bmsmtp/docs/up/components/installation.md)

## 6. Credential management

**Priority — High**

The existing credential implementation already handles several important requirements well.

- External credential ownership.
- Kerberos principal and realm verification.
- Kubernetes context verification.
- Idempotent provisioning.
- Server-side dry runs.
- Conditional replacement and deletion.
- Explicit decommission confirmation.
- Credential retention during ordinary uninstall.
- Recovery following partial operations.
- Diagnostic redaction.

These behaviours should be preserved.

### Confirmed discrepancies

#### Outdated component marker

[scripts/credentials.py:17](/opt/dev/bmsmtp/scripts/credentials.py#L17) still declares:

```python
BMFORGE_COMPONENT = {
    "id": "bmforge.credentials",
    "spec_version": "0.1.0"
}
```

The installed specification is **0.2.0**.

The implementation needs to be reviewed and brought into alignment before advancing the marker.

#### Incomplete manifest validation

I tested the existing manifest parser with synthetic inputs.

| Input | Observed result | Required result |
|---|---|---|
| Unknown top-level field | Accepted | Reject |
| Credential collection supplied as a list | Unhandled `AttributeError` | Controlled validation error |

The current implementation validates individual declarations more thoroughly than it validates the overall manifest.

#### Installation integration

The updated standard installer expects a credential preparation and confirmation interface. The current BMSMTP helper implements its own orchestration through `execute()` and `plan()`.

The two implementations cannot simply be combined unchanged. The integration needs to preserve BMSMTP's existing target checks, conditional writes and external credential ownership.

#### Certificate validation

The current [identity validation](/opt/dev/bmsmtp/scripts/credentials.py#L134) checks the leaf certificate, matching private key and expiration.

The operator separately verifies the certificate chain, DNS name and server purpose.

I recommend moving those checks into the provisioning acceptance process so that an incorrect identity is detected before delivery.

#### Additional coverage

Add tests for:

- Expired certificates and incorrect node identities.
- Incorrect Kerberos realm.
- Malformed and unexpected manifest structures.
- Empty or incorrectly typed source vaults.
- Concurrent Secret replacement and deletion.
- Retirement while pods remain after DaemonSet removal.
- Provider timeouts.
- Repeated and interrupted decommission.

BMSMTP does not need the new MariaDB credential functionality.

## 7. CMDB compliance

**Priority — High for the checker, low for metadata**

The existing [DBMSMTP.py](/opt/dev/bmsmtp/bmsmtp/constants/DBMSMTP.py) is in good shape.

Both the current checker and the upgraded BMForge checker accepted the actual metadata.

The application correctly declares:

- Canonical application identity.
- Literal version and codename.
- `/opt/prod/bmsmtp` installation root.
- Empty persistent component inventory.
- Empty database inventory.
- SMTPS listener on `0.0.0.0:2465`.

However, the project-owned [check-cmdb.py](/opt/dev/bmsmtp/scripts/check-cmdb.py) is outdated.

I verified this experimentally by removing individual declarations from in-memory copies of the constants source.

| Missing declaration | Current checker | Updated BMForge checker |
|---|---|---|
| `CMDB_COMPONENTS` | Accepts | Rejects |
| `CMDB_DATABASES` | Accepts | Rejects |
| `CMDB_NETWORK` | Accepts | Rejects |

**Recommendation:** Upgrade the checker and add regression tests for each mandatory inventory.

We should also establish how CMDB discovers the application inside its container deployment. Valid source metadata alone does not demonstrate successful CMDB discovery.

## 8. Architecture and constants

**Priority — Medium**

The runtime architecture is appropriately small.

```text
Application
    │
    │ Authenticated TLS
    ▼
 stunnel
    │
    ▼
 msmtpd
    │
    ▼
 msmtp
    │
    │ Verified STARTTLS
    ▼
 Gmail
```

There is no reason to replace this with a Python SMTP implementation or introduce additional infrastructure.

The main architectural concern is the growing responsibility of [scripts/credentials.py](/opt/dev/bmsmtp/scripts/credentials.py).

It currently contains:

- Manifest parsing.
- Provider execution.
- Credential validation.
- Kubernetes interaction.
- FreeIPA interaction.
- Lifecycle orchestration.
- Operator command processing.
- Diagnostic filtering.

As the installation integration is completed, these responsibilities should be separated where that improves maintainability and testing.

### Constants

Several application-specific identifiers remain embedded in the scripts:

- Project slug.
- Relay node names.
- Credential identifiers.
- Lifecycle actions.
- Kubernetes ownership annotation.
- Provider timeout.
- Client issuer name.
- Manifest paths.

These should be organized into meaningful domain-specific constants using `Final` and `StrEnum` where appropriate.

The existing `DBMSMTP` and `DText` patterns provide a good starting point.

### Service management

I would treat the two DaemonSets as two deployments of one relay service. The per-connection `msmtpd` and `msmtp` processes are part of that service.

I see no current justification for introducing `scripts/services` or a separate service supervisor.

## 9. Runtime configuration and health

**Priority — High for health, medium for configuration**

### Network configuration

The listener is currently represented independently across:

- [DBMSMTP.py](/opt/dev/bmsmtp/bmsmtp/constants/DBMSMTP.py)
- [stunnel.conf](/opt/dev/bmsmtp/relay/stunnel.conf)
- [Dockerfile](/opt/dev/bmsmtp/Dockerfile)
- [relay.yaml](/opt/dev/bmsmtp/k8s/base/relay.yaml)

The existing listener tests are valuable because they detect disagreement between these representations.

BMForge's runtime configuration standard also describes shared resolution of defaults, production configuration, validation and restart behaviour.

BMSMTP currently relies on static configuration and Kubernetes manifests. We need to establish how the BMForge runtime configuration contract applies to this containerized relay.

I would favour a single validated source for the listener settings while retaining Kubernetes-native deployment.

### Application health

The current Kubernetes readiness probe is:

```yaml
readinessProbe:
  tcpSocket:
    port: smtps
  periodSeconds: 30
```

This verifies that a TCP connection can be established.

It does not establish that:

- An authorized application can authenticate.
- The relay provides an SMTP greeting.
- The Gmail configuration is usable.
- A message can be submitted successfully.
- The upstream accepts the submission.

The recent writable `/tmp` problem illustrates why this distinction matters. A relay can accept TCP connections while failing to prepare mail.

I recommend defining separate verification levels.

| Check | Purpose |
|---|---|
| TCP listener | Basic process availability |
| TLS verification | Server identity and trust |
| Authenticated SMTP greeting | Authorized client access |
| Offline configuration validation | Required files and configuration |
| Controlled end-to-end submission | Actual relay acceptance |

The automated health mechanism should remain bounded and avoid sending real mail. There is no need for a separate HTTP monitoring service.

## 10. Documentation and Unified Process

**Priority — Medium**

The existing [scenario index](/opt/dev/bmsmtp/docs/up/README.md) and component documentation provide a useful foundation.

The updated `bmforge-up-docs` specification is now **0.6.0**.

### Required updates

- Convert existing Mermaid diagrams to editable BMUml JSON.
- Add the approved BMUml dependency.
- Complete the unverified Project and UP documentation starters.
- Trace release management to its actual scripts and acceptance checks.
- Add container publication and deployment scenarios.
- Document installation ownership and failure behaviour.
- Establish traceability for the CMDB checker and credential wrapper.
- Record test inputs, expected outcomes, observed results and tested revisions consistently.
- Distinguish historical deployment evidence from the current working tree.

### Proposed scenario inventory

| Scenario | Status |
|---|---|
| UC-RELAY — Submit an authenticated alert | Existing |
| UC-CREDENTIALS — Manage credential deliveries | Existing |
| UC-INSTALLATION — Prepare and retire a relay | Expand |
| UC-CONSTANTS — Maintain listener consistency | Existing |
| UC-LOCALIZATION — Display operator messages | Existing |
| UC-DL — Track project work | Existing, unverified operations |
| UC-PUBLISH — Publish a verified container image | New |
| UC-DEPLOY — Deploy and upgrade both relays | New |
| UC-TRUST — Enroll, renew and revoke application access | New |
| UC-HEALTH — Verify relay availability | New |
| UC-RELEASE — Review and publish a release | New |

The [README](/opt/dev/bmsmtp/README.md) and [Cheatsheet](/opt/dev/bmsmtp/Cheatsheet.md) should subsequently be reconciled with those scenarios. There is currently some duplication and inconsistent use of explicit Kubernetes contexts.

## 11. Testing

**Priority — Medium**

The project currently contains **21 automated tests**.

I ran the 14 tests that could be exercised using disposable fixtures and local configuration rendering without running the relay image.

| Test group | Passed |
|---|---:|
| Credential management | 9 |
| Localization | 3 |
| stunnel listener configuration | 1 |
| Rendered Kubernetes overlays | 1 |
| **Total** | **14** |

Additional checks passed:

- All seven BMForge pin integrity checks.
- Current and upgraded CMDB metadata validation.
- Python syntax parsing.
- Shell syntax validation.
- Local documentation file links.
- Both Kubernetes overlays' node and credential mappings.
- Git whitespace validation.

The remaining seven tests require a built container image or running disposable relay containers. I did not run them during this read-only review.

### Missing test coverage

| Area | Required coverage |
|---|---|
| Release | Checkpoint enforcement, candidate changes, release metadata and branch ancestry |
| CMDB | Missing and malformed inventory declarations |
| Container | Reproducibility, publication receipts, recorder failure and recovery |
| Installation | Ownership, preflight, failed operations and complete lifecycle |
| Credentials | Additional validation and interruption cases |
| Trust export | Incomplete IPA results, expired credentials, revoked identities and invalid issuer |
| Health | Missing configuration, unusable dependencies and failed SMTP preparation |
| Kubernetes | Node identity, mounted credentials, trust configuration and workload security settings |

## 12. Outstanding operational verification

The existing documentation establishes that both relays were deployed and reported Ready on December 19.

There are still operational questions to close.

| Item | Current evidence |
|---|---|
| Application version | `0.2.2` |
| Deployed image reference | `v0.2.0` |
| Both relay endpoints | Previously verified |
| Unauthorized client rejection | Previously verified |
| Authorized application greeting | Outstanding |
| Gmail submission | Outstanding |
| End-to-end mail receipt | Outstanding |
| OCSP stapling | Unresolved |
| Writable `/tmp` correction | Present in working tree, live verification outstanding |
| CMDB discovery | Unverified |

The application version and deployed image version can legitimately differ because the intervening releases include tooling changes. The important requirement is to maintain explicit evidence of which artifact is deployed and what it contains.

I did not contact FreeIPA, K3s, Gmail, CMDB or BMConHub during this review.

---

# Recommended implementation plan

I would tackle the work in five iterations.

| Iteration | Scope |
|---|---|
| **1. Engineering baseline** | Install checkpoint and testing skills, upgrade release tooling and CMDB checker, establish BMUml dependency, update project instructions. |
| **2. Credential and code compliance** | Strengthen manifest validation, reconcile credential specification 0.2.0, centralize constants, expand tests. |
| **3. Container and installation lifecycle** | Resolve the stateless resource ownership decision, adopt containerization, implement standard publication and lifecycle integration. |
| **4. Runtime verification** | Improve configuration ownership, health verification, trust lifecycle and Kubernetes acceptance coverage. |
| **5. Final compliance review** | Complete cross-scenario traceability, run the full test suite and perform the mandatory release checkpoint when preparing the next release. |

Documentation and changelog updates should accompany every iteration.

**My recommendation is to start with Iteration 1.** It establishes the engineering controls we will use to make and verify all subsequent changes, without disturbing either running relay.

No project files were changed during this review. The existing uncommitted work remains intact.
