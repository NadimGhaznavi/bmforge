---
title: HAProxy HTTPS Gateway
lang: en
locale: en-US
language_name: English
component_id: "bmforge.haproxy"
spec_version: "0.1.0"
spec_status: "draft"
translation_key: bmforge-component-haproxy
---

**Component ID:** `{{ page.component_id }}` · **Specification:** `{{ page.spec_version }}` ({{ page.spec_status }})

## Intent and scope

Use native HAProxy in HTTP mode to terminate public TLS, apply a distinct
policy per application and balance requests across that application's healthy
servers. A backend may be a cluster ingress or a host service. Application
code owns authentication, payload semantics and business validation.
The proxy runs independently of the backend orchestrator.

Select this component independently of the BMForge HTTP server and
[Keepalived]({{ site.baseurl }}{% link pages/component-keepalived.md %}).
The consuming project owns the policy, certificates, service configuration
and rollout. Pinning this draft changes no listener or host.

## Approved runtime modules

| Origin | Module/tool | Purpose |
| --- | --- | --- |
| Host package | `haproxy` with TLS support | Native HTTP rules, stick tables, backend checks and configuration validation |
| Python stdlib | `ipaddress` | Validate configured addresses and trusted peer networks |
| Python stdlib | `pathlib` | Resolve owned configuration and credential paths |
| Python stdlib | `subprocess` | Bounded native validation with checked argument lists and no shell |

Use the application's existing installation and service controls. Record the
tested HAProxy build and TLS capabilities. Changes to this inventory require
owner approval and a revised specification. Do not add a second proxy,
embedded scripting engine or Python request handler.

## Application policy

Define one stable application ID for all its public aliases. Validate the
complete policy before rendering native configuration. Use fixed tokens,
bounded values and owned paths. Reject raw directives, control characters,
ambiguous routes, duplicate aliases across applications and missing targets.

| Policy input | Required decision |
| --- | --- |
| Public names | Exact DNS names, allowed listener ports and certificate references |
| Request rules | Allowed path and method pairs, maximum body bytes and accepted framing |
| Source limits | Rate window, threshold, table capacity and expiry, abuse threshold and restriction duration when enabled |
| Destination | Named pool, server addresses and ports, balancing algorithm and backend TLS policy |
| Availability | Finite request, connect, queue and response timeouts, health path, authority, expected status, check interval, timeout, fall and rise counts |

For example, a collection route accepting POST and a status route accepting
GET require two pairs. Authorizing both methods on both paths changes the
policy. Keep deployment names and numeric thresholds in the consuming project.

## Request processing

1. Terminate TLS with an explicit certificate set and `strict-sni`. Match
   the negotiated SNI and the HTTP authority against the approved name on
   **each request**, including reused connections. Compare normalized DNS
   case and validate any port separately. Reject missing, conflicting or
   unknown names. A wildcard certificate grants no routing permission.
   Deny unmatched requests locally. Never select another tenant by default.
2. Take the visitor IP from the transport source on a source-preserving
   path. Verify what the router actually delivers. Source NAT can hide
   visitors behind one address. If another trusted proxy is required,
   isolate its listener, restrict immediate peers and specify exactly how
   they replace and convey the address. Reject untrusted identity claims.
   Strip incoming `Forwarded`, `X-Forwarded-For`, `X-Real-IP` and any other
   identity or scheme headers the backend consumes. Set one canonical
   visitor address with `http-request set-header` and the actual scheme.
   Restrict backend access to approved proxies. Verify each additional
   ingress hop preserves this boundary.
3. Match the approved path independently of the query. Reject ambiguous
   encodings, separators and dot segments that downstream routing could
   interpret differently. Enforce method and size before forwarding.
   Reject malformed or conflicting framing. For a bounded upload require
   a valid known length within the cap and framing that enforces that
   length, or prove the entire body fits a bounded inspection buffer
   before release. Reject unsupported streaming, chunked or unknown-length
   uploads. A declared length alone cannot prove the size of an HTTP/2
   stream. HAProxy buffering can end when the buffer fills. Reject
   unsupported policy combinations at validation time. Test every enabled
   HTTP version and enforce decoded payload limits in the application.
4. Apply source limits within the selected application. Return 413 for
   oversize requests and 429 for rate violations. Keep denied requests
   away from all backends. Log the decision, application ID, trusted
   source and rule identifier without credentials, bodies or query data.
5. Route only to the selected pool. Use native HTTP health checks with
   the configured host and expected status. Remove failed servers and
   return 503 when the pool is unavailable. Avoid replay of unsafe requests.
   One failed pool must leave other applications available.

## Enforcement scope and state

Use separate native stick tables per application, keyed by trusted source,
with `http_req_rate` for the configured window. Share a table across aliases
of the same application. Cover IPv4 and IPv6. Keep rate counting separate
from any longer application restriction. Define what counts as abuse, when
a restriction starts and whether subsequent attempts extend it. Prove the
chosen expiry semantics and behavior at capacity. A table's idle expiry
can move on access. Do not represent it as an absolute deadline.

An application threshold alone never requests a firewall ban. Reserve a
gateway-wide denial for a separately approved rule or decision explicitly
covering all public applications. Scope that rule to the public listeners.
The existing [nftables adapter]({{ site.baseurl }}{% link pages/component-nftables.md %})
drops source traffic across a host, including unrelated services. Require
explicit approval of that broader scope and verify the packet source before
using it. Never block a shared proxy on the strength of a forwarded address.

[Fail2ban]({{ site.baseurl }}{% link pages/component-fail2ban.md %}) consumes
trusted local journal events under its own contract. Ordinary access logs
and remote backend journals do not satisfy it. Do not count one threshold
twice. This component adds no ban transport, persistence or replication.
Document which counters and restrictions can be lost on reload or failover.

## TLS, activation and ownership

Use the [credentials lifecycle]({{ site.baseurl }}{% link pages/component-credentials.md %})
for delivery. Keep private keys out of policies, logs and source. Validate
certificate names, chain, expiry and key match on every eligible node.
For encrypted backends require `ssl`, `verify required`, a trusted `ca-file`
and a fixed expected DNS identity. Set server SNI, `verifyhost` and health
check SNI consistently. Never derive verification names from client input.
Reject failed verification without plaintext fallback. Allow cleartext only
on explicitly approved internal paths.

Validate the complete staged configuration with `haproxy -c -f <candidate>`.
Treat a failed check as a failed change. Retain the working configuration.
After a controlled reload verify live TLS, routing and denial behavior before
claiming success. Restore and verify the previous working revision on
failure or withdraw the node if recovery fails. Rotate certificates through
the same checks. For a floating IP, prove the listener can start on a
standby without the address and cannot expose an unintended alternate path.

Keep policy data in `entity/`, rollout decisions in `activity/` and native
configuration in `interface/`. Mark the owning Python module per
[traceability]({{ site.baseurl }}{% link pages/specification-lifecycle.md %}).

```python
BMFORGE_COMPONENT = {"id": "bmforge.haproxy", "spec_version": "0.1.0"}
```

Consult the [HAProxy configuration manual](https://docs.haproxy.org/3.0/configuration.html)
and [management guide](https://docs.haproxy.org/3.0/management.html) for the
native mechanisms. Confirm behavior on the actual target build.

## Acceptance checks

Use isolated listeners, two applications, an alias and observable test
backends. Record the build, policy revision and observed results.

1. Prove certificate selection and rotation. Reject unknown SNI, mismatched
   authority on a reused connection, invalid certificates and missing keys.
   Verify every failed candidate leaves the previous listener working.
2. Test each path and method pair, ambiguous paths, empty bodies, exactly
   at and one byte above the limit, malformed lengths and unsupported
   streaming. Verify no denied request reaches a backend.
3. Send forged forwarding headers from both address families. Check the
   effective visitor at every hop, direct access denial and behavior when
   source identity is unavailable.
4. Exceed one application's limit. Its alias shares the restriction while
   a second application and a second source remain usable. Check expiry
   and capacity. Exercise an explicit gateway denial separately and verify
   management access remains outside the public rule.
5. Observe balancing, failure, pool exhaustion and recovery. Test a wrong
   backend name and an untrusted CA for both traffic and checks. Verify
   isolation during a reload and measure state loss after a node change.
