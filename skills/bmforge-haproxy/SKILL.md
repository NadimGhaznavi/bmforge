---
name: bmforge-haproxy
description: Specify native HAProxy TLS termination, trusted visitor addresses, per-application HTTP limits and healthy backend pools for a public gateway.
---

# HAProxy HTTPS Gateway

Read `references/specification.md` and `references/engineering-contract.md`.
This optional skill pins guidance only. No other component is required.
Do not install packages or change a host during skill selection.

- Declare permitted hostnames, path and method pairs, framing and byte limits, source rates, abuse policy, backend checks and timeouts per application. Reject ambiguous routes and unknown requests.
- Verify source preservation at the router. Replace untrusted forwarding headers, restrict backend peers and verify identity across every hop. Verify certificates on frontend and encrypted backend paths, including probes. Keep keys in the credential delivery system.
- Isolate stick tables by application across aliases. A local violation never automatically becomes a gateway or host ban. Keep public-wide policy explicit. Host nftables rules have broader scope. Treat counters as node-local.
- Validate with `haproxy -c -f <candidate>` before reload. Verify the live service and exercise the specification's two-application checks, rejected requests, pool failures, certificate rotation and recovery on an isolated target.
- Mark the consuming project's owning interface with `BMFORGE_COMPONENT = {"id": "bmforge.haproxy", "spec_version": "0.1.0"}`. Record the native version, actual results and pending checks before adoption.
