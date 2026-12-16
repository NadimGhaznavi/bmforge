I’ll use the BMForge project, constants, localization, credentials, and installation skills for a read-only review. I’ll first check which revisions are available, then compare the implementation against them and report findings with file references.

Ran terminal command: rg --files -g '"'!*.lock'"' | head -220

Ran terminal command: cat .agents/skills/bmforge-{project,constants,localization,installation,credentials}/SKILL.md

Ran terminal command: git status --short --branch

Ran terminal command: ls -la .agents/bmforge

Ran terminal command: python3 .agents/bmforge/manage.py check --project .
Tool execution failed: Exit code 2

Ran terminal command: python3 .agents/bmforge/manage.py check --project .

Ran terminal command: python3 .agents/bmforge/manage.py verify --project .

Ran terminal command: cat README.md bmsmtp/constants/DBMSMTP.py .agents/bmforge/lock.json

Ran terminal command: nl -ba scripts/install.py

Ran terminal command: rg -n '"'^def |''^class |def test_|''^##'"' tests scripts/export-client-trust.py CHANGELOG.md

Ran terminal command: cat Dockerfile k8s/base/relay.yaml relay/session relay/stunnel.conf

Ran terminal command: cat .agents/skills/{bmforge-credentials,bmforge-installation}/references/specification.md

Ran terminal command: rg -n -i 'container|cmdb|confirm' .agents/skills/bmforge-installation/references/{specification.md,installation-scripts.md}

Ran terminal command: cat tests/test_image_installation.py

Ran terminal command: rg -n 'class |def test_|skip|setUp|skipTest|openssl|subprocess' tests/test_relay.py

Ran terminal command: cat -n scripts/install.py | head -140

Ran terminal command: cat CHANGELOG.md; ls -la; git log -6 --oneline

Ran terminal command: rg -n -i 'CMDB_COMPONENTS|marker|container' scripts/check-cmdb.py .agents/skills/bmforge-project/references/{engineering-contract,release-setup}.md

Ran terminal command: cat -n scripts/export-client-trust.py

Ran terminal command: python3 -B -m unittest discover -s tests -p test_image_installation.py -v

Ran terminal command: python3 -B scripts/check-cmdb.py --help; nl -ba README.md | tail -52; rg -n -i 'container|localiz' AGENTS.md

Ran terminal command: cat -n tests/test_relay.py | sed -n '121,254p'; command -v podman; command -v docker
Tool execution failed: Exit code 1

Ran terminal command: nl -ba .agents/skills/bmforge-installation/references/specification.md | sed -n '83,141p'; cat scripts/{install,upgrade,uninstall}.sh

Ran terminal command: cat .agents/skills/{bmforge-localization,bmforge-constants}/references/specification.md | head -130; cat .dockerignore

Ran terminal command: cat k8s/{kustomization.yaml,neuromancer/kustomization.yaml,wintermute/kustomization.yaml}; rg -n 'container|K3s|image' .agents/skills/bmforge-project/references/{component-blueprints,engineering-contract}.md

Ran terminal command: cat -n relay/stunnel.conf; cat -n k8s/base/relay.yaml | head -45; git status --short

Ran terminal command: cat -n tests/test_relay.py | head -80

Ran terminal command: podman images --format '{{.Repository}}:{{.Tag}}'
Tool execution failed: Exit code 1

Ran terminal command: scripts/uninstall.sh --decommission --check
Tool execution failed: Exit code 2

Ran terminal command: python3 -B scripts/check-cmdb.py --name BMSMTP bmsmtp/constants/DBMSMTP.py

Ran terminal command: podman images --format '{{.Repository}}:{{.Tag}}'

Ran terminal command: CONTAINER_ENGINE=podman BMSMTP_IMAGE=registry.lab.osoyalce.com/bmsmtp:v0.1.0 python3 -B -m unittest discover -s tests -v

Ran terminal command: nl -ba .agents/skills/bmforge-credentials/references/specification.md | sed -n '10,38p'; nl -ba Dockerfile

Ran terminal command: git diff --stat v0.1.0 -- Dockerfile k8s relay tests scripts bmsmtp; git status --short

Ran terminal command: rg -n -i 'credential|install|preflight' scripts/new-release.sh .agents/skills/bmforge-project/references/creating-a-release.md | head -80

Ran terminal command: sed -n '10,55p' .agents/skills/bmforge-installation/references/installation-scripts.md; rg -n 'confirm|decommission|CONTAINER_RESOURCES' .agents/skills/bmforge-installation/assets/scripts/install.py | tail -40

Ran terminal command: nl -ba scripts/new-release.sh | sed -n '247,267p'; nl -ba bmsmtp/constants/DBMSMTP.py; cat -n .agents/skills/bmforge-credentials/references/specification.md | sed -n '65,85p'



The five pinned BMForge skills are current against the local BMForge snapshot `3fe8cb01bbb8`, and their hashes verify. **The relay passes its existing tests, but its credential and installation workflows do not yet meet the updated skills.**

| Priority | Finding | Why it matters |
|---|---|---|
| High | **Credential ownership and delivery are still manual.** The `provisioning runbook` creates the Gmail and per-node TLS Secrets directly. The project has no application credential manifest or provisioning commands. The `workload` also expects `msmtprc`, `tls.crt`, and `tls.key`, whereas the `pinned credential helper’s contract` delivers a `value` field. | Copying the templates alone would not produce Secrets the current pods can mount. The implementation needs to distinguish issuer-owned credentials from application-owned deliveries, reconcile the Secret keys with the mount paths, and verify delivery on upgrade. |
| High | **The lifecycle wrappers manage image files, not the operator’s credential lifecycle.** The `Dockerfile` runs installation during image construction. The `installer` still exposes only the old actions and `--check`. I verified that `uninstall.sh --decommission --check` exits **2** with `unrecognized arguments`. | An operator cannot preview or perform the `required decommission`, including after an ordinary uninstall. Keep image building and K3s rollout separate; credential operations belong on the authorized provisioner, not in the build or relay pod. |
| Medium | **Readiness does not verify usable credential delivery.** The `K3s readiness probe` opens a TCP socket. The stronger credentialed handshake and SMTP greeting exist only as a `manual rollout check`. | A relay can report Ready while legitimate clients cannot authenticate. Add a non-sending acceptance check for each node before proceeding to the next. A successful greeting verifies client access, not Gmail authentication; keep those results distinct. |
| Medium | **The declared listener and the deployed listener can drift.** The `CMDB declaration`, `stunnel binding`, and `K3s ports` independently specify `2465`. The `relay test` substitutes another literal rather than checking agreement. | All values agree **today**, but changing the CMDB value alone would leave the advertised and actual endpoints different. At minimum, validate the shipped configuration and both rendered overlays against the declaration. |
| Low | **The trust-export CLI bypasses the localization baseline.** Its `help and error messages` are inline English; the application has no English catalogue or stable message keys. | Apply the `localization contract` to operator-facing text only. The exported PEM, FreeIPA identifiers, and SMTP protocol should remain unchanged. No additional language is needed. |

**Verification:** The CMDB checker passed. All **6 tests passed** using the cached `v0.1.0` relay image, disposable certificates, and a loopback SMTP fixture. That covers authenticated delivery, rejection of unauthorized clients, upstream failures, failover, and the image-file lifecycle. It does not verify live FreeIPA or K3s provisioning, credential reuse, or decommission. No project files or live deployments were changed.

I’d address the first two findings together and use one acceptance test as the completion criterion: provision twice without rotating credentials, upgrade and verify delivery, uninstall and reinstall using the same credentials, then decommission after removal without revoking anything owned by an external issuer.
