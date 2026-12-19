---
title: BMCyber Application Registration
lang: en
locale: en-US
language_name: English
component_id: "bmforge.bmcyber"
spec_version: "0.1.0"
spec_status: "draft"
translation_key: bmforge-component-bmcyber
---

**Component ID** `{{ page.component_id }}` · **Specification** `{{ page.spec_version }}` ({{ page.spec_status }})

## Scope and ownership

Use `bmforge-bmcyber` to request HTTPS load balancing, local journal
protection or both. This contract targets the
[BMCyber v0.4.8 registration format](https://github.com/NadimGhaznavi/bmcyber/blob/v0.4.8/pages/applications.md)
at revision `1c10fccd62b40c1113c87c6e23ccc428104502c5`. Its JSON version is
the integer `1`. The skill works offline with existing servers and producers.

The application team supplies one reviewed, non-secret declaration and
evidence for the requested capabilities. Prepare the file in the application
work area. The authoritative destination is `applications/<application>.json`
in the BMCyber source checkout. Adoption there is a separate reviewed change.
BMCyber owns TLS, gateway listeners, native policy generation and service
control. Operators own certificates, routing activation, exemptions and
jail enablement. Registration never changes DNS, router forwarding or hosts.

## Approved runtime modules

None. The registration is data. Use the existing application interfaces.
Do not add a registration client, a catalogue parser, a service discovery
loop or a dependency on BMCyber or BMForge. Select HTTP or Security Events
separately to implement those capabilities. Their owning modules retain
their own provenance markers. Record registration provenance in the skill
pin and project scenario. Extra JSON fields, including markers, are invalid.

## Prepare the declaration

Adapt the pinned `assets/orders.json` example. For routing alone omit
`protection`. For journal protection alone omit `load_balancing`. Keep
both only when both are requested. Replace the example addresses, names
and policy values with reviewed application facts.

- Use one regular UTF-8 JSON file with `version`, `application` and at
  least one service section. The filename stem must equal `application`.
  Application IDs and rule names match `[a-z][a-z0-9]*(?:-[a-z0-9]+)*`.
- Use exact field names and types. Reject duplicate keys, unknown fields,
  empty rules or backend lists, duplicate hostnames, generated jail names
  or unit/event pairs across the catalogue. Disabled entries still count.
- Start with JSON booleans `enabled: false` and `verified: false` in the
  respective sections. A valid file proves neither activation nor readiness.

## HTTPS load balancing

| Field in `load_balancing` | Application decision |
| --- | --- |
| `enabled` | Enable only after a separate rollout review. Every candidate needs the gateway and a shared PEM covering its name and all enabled hostnames. |
| `hostname` | One unique DNS name without scheme, wildcard, port or path. TLS SNI and a single HTTP Host must agree. Host may include the listener port 9443. |
| `backends` | Distinct reachable HTTP targets as DNS name or IPv4 plus port, or `[IPv6]:port`. Use ports 1–65535. |
| `health_check` | Absolute GET path matching `/[A-Za-z0-9_./-]*`. Use the application's existing health check. |
| `endpoints` | Enumerate public operations as objects containing exactly `method` and `path`. Omitted or empty denies every public request, even when enabled. |
| `client_ip_header` | Optional, defaults to `X-Client-IP`. Custom names match `X-(?:[A-Za-z0-9]+-)*Client-IP`. |

### Public operations

Inventory actual handlers and callers. List only intended external operations.
Methods are uppercase `GET`, `HEAD`, `POST`, `PUT`, `PATCH`, `DELETE` or
`OPTIONS`. Declare HEAD separately from GET and browser preflight separately
from the submitted method. Each pair is unique. Paths are case-sensitive
and use the health path character set. Trailing slashes matter. Exclude
wildcards, percent escapes, repeated slashes, standalone dot or double-dot
segments, query strings and fragments. Both `/ready` and the configured
health path are forbidden for **every** method, even when disabled.

For the starter, `GET /orders?status=open` matches `GET /orders`. Neither
`HEAD /orders` nor `GET /orders/123` matches. Unlisted pairs receive 403
before reaching the backend. Review static assets and redirects explicitly.
If a required route needs dynamic path matching, flag the contract gap.
Never widen access or invent declaration keys. The application still owns
authentication, authorization, CORS, query validation, size limits and body
validation. Version 1 provides no rate or body limit fields.

### Reachability, probes and visitor identity

Use a private bare-metal listener or a reachable K3s Service endpoint
such as a restricted NodePort. Verify connectivity from **every** gateway
candidate. Loopback requires a backend on each candidate. Avoid transient
pod addresses. Only use plaintext HTTP on an approved internal path.
Version 1 has no backend TLS setting. Stop for review if encryption is required.

HAProxy sends a private GET with the registered Host and no visitor header.
Any 2xx qualifies for round-robin service. BMForge HTTP applications retain
their existing `GET /health` contract of 200 when ready and 503 on required
dependency failure. Handle the private probe without creating a visitor
or event. The gateway's loopback `/ready` checks TLS independently. Losing
an application pool must not move the VIP.

Verify the router preserves the visitor as HAProxy's TCP peer. HAProxy
strips `Forwarded`, `X-Forwarded-For` and `X-Real-IP`, overwrites the
declared header with that peer and sets `X-Forwarded-Proto` to `https`.
Restrict direct backend access. Verify the actual immediate peer at each
hop, including after K3s address translation and VIP movement. The VIP
alone does not identify the outbound peer. If another proxy is present,
prove it preserves the trusted value and prevents bypass. For visitor
attribution accept exactly one numeric IPv4 or IPv6 value from the trusted
peer. Reject missing, repeated, list-valued, malformed or untrusted claims.
Never substitute the proxy or trust a different forwarded header.

## Local journal protection

Use `protection.verified`, one `journal_unit` matching
`[a-zA-Z0-9][a-zA-Z0-9_.@-]*\.service` and a nonempty `rules` array.
Each rule has exactly four fields.

| Field | Meaning |
| --- | --- |
| `name` | Short ID. The generated `bmcyber-<application>-<name>` must fit in 64 characters. |
| `event` | Exact producer token matching `[a-z][a-z0-9_]*`. The BMForge producer also limits names to 64 characters. |
| `find_time` | Counting window in seconds, integer 1–2147483647. |
| `max_retry` | Matching events per source needed for a ban request, integer 1–2147483647. |

Define when each event fires and which requests are excluded. Bind the
trusted address at ingress. Business logic emits only a name. The service
writes a timestamp-free journal MESSAGE such as
`SECURITY event=auth_failure ip=192.0.2.20`. Journald provides time and
`_SYSTEMD_UNIT`. Fail2ban counts each rule across workers. Do not add
application counters, a ban client or direct firewall access.

Prove the actual journal and enforcement point are local to the intended
host. HTTP routing transfers no remote journals or pod logs. A backend
firewall seeing only proxy packets cannot block the visitor by header.
Leave protection unverified where either condition fails. Host bans
affect **all inbound services**. VIP movement transfers no tickets or bans.

## Review, activation and removal

In the separately authorized BMCyber checkout, validate the complete
catalogue and base policy offline with the released command.

```sh
python3 -B -m bmcyber --check-config --config conf/bmcyber.json
```

Use BMCyber's native preflight and approved install or upgrade on each
intended host. A restart reads the installed snapshot. Never edit generated
files. Review route enablement independently of journal verification.
After producer acceptance, `verified: true` permits activation. Generated
jails remain disabled. Only the operator enables individual jails through
`/etc/fail2ban/jail.d/bmcyber-<application>-<name>.local`. Preserve loopback,
management and proxy exemptions in `ignoreip` and `ban.protected_ips`.

For retirement disable overrides first, remove the rule, section or file
and apply a reviewed upgrade. Verify retired routes and generated defaults
are gone. Operator files survive and existing kernel bans expire normally.

## Acceptance checks

1. Check the selected section combination with both services initially
   inactive. Reject mismatched filenames, repeated keys, catalogue collisions,
   invalid types and reserved or duplicate pairs before activation.
2. For routing, test through real TLS with matching and mismatched names.
   Verify exact allowed pairs, query handling, required preflight, wrong
   methods, case and slash variants, private probes and empty-list denial.
   Confirm denied requests never reach the backend.
3. Verify visitor identity with forged headers, direct access attempts and
   each supported address family. Observe healthy distribution, withdrawal,
   pool outage, recovery and a planned VIP handover from an independent client.
4. For protection, exercise the real unit on a disposable host. Inspect
   `journalctl -u <unit> -o cat` and `-o verbose`. Verify the installed
   filter with `fail2ban-regex` against the unit-scoped systemd journal.
   Test exclusions, independent thresholds, expiry of the counting window,
   refusal of unverified activation and the approved local action.
5. Test removal, including an empty catalogue. Record application and gateway
   revisions, actual results and outstanding native or live checks separately.
