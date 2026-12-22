---
name: bmforge-bmcyber
description: Prepare an application's BMCyber version 1 JSON registration for HTTPS load balancing, local journal protection or both. Use for bare-metal or K3s backends and existing services.
---

# Register an application with BMCyber

Apply [our Unified Process](references/usdp.md).
Identify the [system boundary](references/usdp/requirements.md#actor) where a public request first reaches the application.

Read `references/specification.md` (BMForge 0.1.0, BMCyber v0.4.8) and
`references/engineering-contract.md`. This optional skill has no prerequisites.
Pinning it creates no registration and changes no infrastructure.

1. Identify the requested capabilities and inspect the application's actual
   listeners, public routes, health response, proxy trust and event producer.
   Record missing decisions. Never infer activation from a request to register.
2. Adapt `assets/orders.json` as a reviewable `<application>.json` in the
   application work area. Replace all example values. Omit unused sections.
   Keep `enabled` and `verified` false on initial handoff. Keep secrets out.
3. For routing, read `references/health-checks.md`. List only approved
   method and literal path pairs in `load_balancing.endpoints`. Include
   required HEAD and OPTIONS explicitly. Missing or empty means deny all.
   Keep `/ready`, the health path and management routes private. Test the
   declared client header from trusted peers and the probe without it.
   Select `bmforge-http` separately when implementing that server.
4. For protection, verify local journal delivery and where the original
   packets arrive. Select `bmforge-security-events` separately to implement
   a producer. A remote journal or pod log cannot activate gateway detection.
5. Follow the acceptance checks and record what remains unverified. The
   reviewed destination is `applications/<application>.json` in BMCyber.
   Leave repository changes there, native preflight, deployment and operator
   overrides to separately authorized BMCyber work. Never install gateway
   daemons, generate jails or call the ban service in the application.
