# BMSMTP credential feedback · 2026-12-15

This field report informed BMForge's [credential](pages/component-credentials.md)
and [container installation](pages/component-containerization.md#install-and-uninstall)
reviews. The original session transcript is available in Git at `18b2ed6`.
The observations describe the relay at the time of review.

The five selected skills matched the local BMForge snapshot `3fe8cb01bbb8`.
Six relay tests passed with a cached `v0.1.0` image, disposable certificates
and a loopback SMTP server. These checks covered authenticated delivery,
unauthorized clients, upstream failures, failover and image installation.
They did not exercise live FreeIPA or K3s provisioning, reuse or revocation.

| Priority | Observation | What to verify during adoption |
| --- | --- | --- |
| High | The operator created Gmail and TLS Secrets manually. The helper delivered a single `value` key while the workload mounted `msmtprc`, `tls.crt` and `tls.key`. | Identify the issuer and delivery owner for each secret. Check the mounted names and contents on upgrade. |
| High | The installer handled image files only. The decommission preview rejected its arguments with exit 2. | Run credential operations on the authorized provisioner. Keep them independent of image construction and rollout. |
| Medium | Readiness checked only a TCP connection. | Exercise a non-sending authenticated handshake and SMTP greeting on each node. Verify Gmail authentication separately. |
| Medium | CMDB, stunnel and the service each declared port 2465 independently. | Compare the rendered overlays and listener settings with the CMDB declaration. |
| Low | Trust export used inline English help and errors. | Localize operator messages while preserving PEM data and protocol identifiers. |

The proposed lifecycle check provisions twice without rotation, verifies
delivery during upgrade, removes and reinstalls with the same credentials,
then decommissions after removal. Externally issued credentials must survive.
Application adoption and live verification remain with the application owner.
