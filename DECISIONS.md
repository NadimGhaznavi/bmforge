---
title: BMForge Design Decisions
lang: en
locale: en-US
language_name: English
translation_key: bmforge-decisions
permalink: /decisions/
---

# BMForge decision record

## 2027-01-01 — Follow CWM association ends for deployment dependencies

For [#49](https://github.com/NadimGhaznavi/bmforge/issues/49) the architect
chose the published [OMG CWM 1.1, Volume 1](https://www.omg.org/spec/CWM/1.1/PDF/#page=50)
as the authority across projects. Read Figure 3-2 with §§5.7.1.4 and
5.7.4.8. Guessing from the names alone reverses maintenance impact.
For a single API that uses a database, taking the database offline puts
the API at risk. Taking the API offline implies no dependency in reverse.

[BMCWM](https://github.com/NadimGhaznavi/bmcwm/blob/main/cwm/field-guide.md)
owns the example. Each inventory implementation verifies its own
deployment links. [SK-01](docs/up/SK-01.md#deployment-dependencies)
keeps the [installation guidance](pages/cmdb-compliance.md#declare-persistent-data)
focused on what an application declares.

## 2027-01-01 — Use Next Rel for unnamed DevLog releases

The architect selected AI's Next Rel mini-app for the
[DevLog skill](pages/component-dl.md#publish-from-one-request). A release
owner can now supply just the version. Each successful lookup consumes
a name, so the agent waits for the final checkpoint and reuses the name
if publication stops. A supplied name needs no lookup. Failed issuance
blocks publication. Ordinary tracking and skill setup stay independent
of Next Rel. The agent passes the result through the existing CLI,
leaving queue management with AI and publication with the project.

## 2026-12-27 — Browse the same project views locally and on Pages

The architect could not tell whether a screenshot represented the
current design. Use [BMUml]({{ '/pages/component-up-docs/' | relative_url }}#browse-the-project-model)
to build the interactive browser from reviewed project Markdown. Give
readers a source range and revision for each view. Keep one editable
definition. BMUml owns the builder and interactions. The project chooses
the inputs and bmtheme supplies the site identity.

[SK-05](https://github.com/NadimGhaznavi/bmforge/blob/main/docs/up/SK-05.md#browse-the-project-model) follows the same
checkout manager through the success and refusal in SK-02. An isolated
documentation build keeps the application pin and the separate SQL
desktop model unchanged. A project without a site needs only local files.

## 2026-12-26 — Choose the first check by risk

In [BMUml's Holding scenario](https://github.com/NadimGhaznavi/bmuml/blob/990eb4d87c0b89155210f90c9ac0e9a53275ef3c415311a6d31932152da8a49f/docs/up/UC-002.md#uc-002a--follow-an-association-class)
the path and box represent one element. Its single keyboard choice was a
product decision. Keeping the box on one side was a test assumption that
a narrow rendering exposed. The team identified the risk in design and
first exercised it during implementation.

For [#47](https://github.com/NadimGhaznavi/bmforge/issues/47), put the
[iteration guidance](pages/component-up-docs.md#how-to-run-an-iteration)
in the UP pin. Choose a small early check that could change the design.
Keep separate workflow commits optional and use the existing evidence
to assess issue acceptance. The release checkpoint remains independent.
[SK-05](docs/up/SK-05.md#iteration-trial) tests whether an agent can use
these decisions offline.

## 2026-12-25 — Request image publication through BMOps

The architect approved directing application agents to BMOps for image
publication. A direct invocation on Sally can produce a valid BMConHub
receipt while bypassing approval, replication and inventory.
[BMOps v0.3.0](https://github.com/NadimGhaznavi/bmops/blob/v0.3.0/docs/up/UC-033.md)
owns those operations and their recovery. Keep the standard publisher
and its receipt format. The [container contract](pages/component-containerization.md#request-publication)
requires a verified image before a separately authorized rollout.
[SK-01](docs/up/SK-01.md#container-publication) covers the offline handoff.

## 2026-12-24 — Direct application agents to BMOps

The architect made BMOps the enterprise IT department. BMForge directs
application agents to [BMOps](pages/component-bmops.md), which operates
the infrastructure and owns its skill and service catalogue. The
application team defines the outcome and verifies it.

This supersedes packaging a second `bmforge-bmops` skill. It fell behind
when [BMOps v0.2.0](https://github.com/NadimGhaznavi/bmops/blob/v0.2.0/docs/up/UC-007.md)
introduced later database requests. [BMOps #5](https://github.com/NadimGhaznavi/bmops/issues/5)
owns the rename and independent adoption. Preserve existing pins.
[RecCity](docs/up/UP-01.md#infrastructure-evidence) illustrates when to
stop and report a missing service.

## 2026-12-24 — Request IT services by outcome

The architect wants BMOps to offer IT services that an application can
choose independently and extend over time. An application owner should be
able to request a reachable HTTPS endpoint today and add a database later
without replacing the endpoint. The owner describes the client outcome
and deployment constraints. Infrastructure owns how to supply the service.
The application team owns its workload and verifies the outcome.

[RecCity's first deployment](docs/up/UP-01.md#infrastructure-evidence)
exposed a discovery gap. Offer [BMOps](pages/component-bmops.md) for dev
HTTPS even when the application needs no database. Keep the selection
explicit and independent of distribution. For each service distinguish
what the released provider verifies, what an operator still needs to
deliver and what the client must observe.

BMOps v0.1.2 issues certificates and retains their keys. End-to-end HTTPS
still needs an agreed ingress and renewal procedure. A new enrollment can
combine resources, but a later change conflicts. Preserve the original
services and track [additions upstream](https://github.com/NadimGhaznavi/bmops/issues/3).
Keep [skill dependencies](docs/up/SK-01.md#which-skills-rely-on-this-rule)
in the maintenance review. They introduce no new application prerequisites.

## 2026-12-24 — Use BMOps for dev infrastructure

The architect moved provisioning to infrastructure and required a complete
native and K3s demonstration before adoption. [BMOps v0.1.2](https://github.com/NadimGhaznavi/bmops/issues/2#issuecomment-8048267324)
showed that a verified database can still leave a workload unable to start.
Require separate delivery, migration and application checks. Preserve the
allocation through removal so reinstall can read existing data.

This supersedes application-side database provisioning and destruction,
container resource scripts and their release gates. Keep image publication,
non-database credentials and application migrations with their existing
owners. Select [BMOps](pages/component-bmops.md) explicitly for dev.
Its example stays in the pin because sandbox scopes are already allocated.
Existing projects choose adoption separately. See [SK-01](docs/up/SK-01.md#container-resources).

## 2026-12-24 — Check participation before naming a use case

In [issue #46](https://github.com/NadimGhaznavi/bmforge/issues/46) the
architect identified an interaction entirely between an operator and
another system. Giving it an application use-case ID would put the
operator’s investigation in the application’s scope. Exclude it entirely.
For interactions the application participates in, ask whether its response
has independent value. A separate inquiry can qualify even without a write.

[SK-05](docs/up/SK-05.md#scope-trial) exercises both decisions in a single
optional pin. The shared guide teaches the distinction before the UP
documentation skill prompts an author to create a scenario.

## 2026-12-24 — Resolve shared defects and gaps at their source

The architect observed that a workable local solution can hide a missing
capability in a project we own. A second consumer then faces the same
problem. [Check ownership](pages/engineering-contract.md#check-upstream-ownership)
during design and diagnosis. Pause for the architect to decide on an
upstream issue and repair. Keep adoption and verification with the consumer.
[SK-05](docs/up/SK-05.md) carries this decision into offline work.

## 2026-12-24 — Review test ownership before each release

The architect extended [SK-04](docs/up/SK-04.md) to the entire test
environment after a headless rendering failure during Orchid preparation.
A passing or registered test can outlive its purpose. Require evidence
before retiring it and verify the remaining suite without its private setup.

BMForge owns editable diagram content. BMUml owns keyboard and renderer
behaviour. A viewer application tests its own integration. This supersedes
the BMForge guide rendering requirement. Keep the BMUml dependency in
generated applications. The [Orchid review](docs/up/review-0.38.1.md)
records what was checked and which evidence belongs elsewhere.

## 2026-12-24 — Let existing projects select every core skill

For [SK-03](docs/up/SK-03.md), the architect approved explicit selection
of any catalogue skill through both `attach` and `add`. This supersedes
the optional-only restriction of 2026-10-27. [Issue #45](https://github.com/NadimGhaznavi/bmforge/issues/45)
showed that treating new-project defaults as exclusions prevented owners
from obtaining project, constants and localization guidance independently
of scaffolding. Keep defaults confined to `init` and preserve prerequisite
and collision checks.

## 2026-12-23 — Describe tracked outcomes and isolate test repositories

The architect counts the entire task, including conversation, analysis,
planning, implementation and testing. Replies and directory changes do
not end it. The agent judges when to finish one entry and start another
for an independent issue, even within a single conversation.

The architect identified two problems in the daily report. “Completed”
hid the result of a review. A disposable repository appeared as a project.
[DevLog guidance](pages/component-dl.md) keeps live time on the project
that owns the work and requires isolated tracking for tests. A GitHub
origin alone cannot distinguish a fixture from a real assignment.

The architect requires a description on every completed task. Use the
commit or merge subject or supply the outcome directly on close. A chat
summary alone is insufficient. DevLog 2.1.0 cannot store a description
on close. Pause at the end of work pending support to avoid recording
idle time or losing the opportunity to describe the task. Adding a task description to the client,
service and report belongs to DevLog. [SK-01](docs/up/SK-01.md#devlog-task-tracking)
separates the guidance checks from that application decision.

## 2026-12-23 — Keep the publisher private and its image payload readable

[Issue #44](https://github.com/NadimGhaznavi/bmforge/issues/44) exposed
a gap in [container publication](pages/component-containerization.md#publish-on-sally).
The publisher's 0077 mask also applied to Git. Plain copies carried
owner-only files into the image, where the runtime user could not read them.
Use 0022 only for the clone inside the 0700 workspace. Git preserves the
tracked executable distinction. This avoids recursive permission changes,
host ACL setup and wider access to publication records. [SK-01](docs/up/SK-01.md#container-publication)
records the evidence and adoption boundary.

## 2026-12-23 — Close completed tasks and prepare publication in DevLog projects

The architect extends [BMForge's publication decision](#2026-12-23--one-approval-for-bmforge-publication)
to projects adopting [bmforge.dl 0.3.0](pages/component-dl.md). One explicit
`dl publish` request covers each required candidate commit and push, including
in-scope review corrections. Each commit ends tracking, so restart before
checking the new candidate. Keep path review, the exact-commit checkpoint
and interactive confirmation. A checkpoint request alone grants no Git authority.

Verification and publication can finish without a Git operation that closes
the task. Use `dl close` to retain that time without manufacturing a commit.

## 2026-12-23 — Move the desktop to BMUml and retire the relay workspace

The architect assigned the read-only PySide6 application to BMUml so the
browser and its renderer can be maintained together. BMForge retains
[the project model](model/bmforge.sql), reusable engineering knowledge and
guide checks. [UC-002](docs/up/UC-002.md) is retired. Neither project
ships relay editing or agent chat. Keep earlier installations and operator
data untouched until their owners choose to remove them. The
[Edelweiss review](docs/up/review-0.37.0.md) traces the checks in both projects.

## 2026-12-23 — Verify existing resources without DBA access

[Issue #43](https://github.com/NadimGhaznavi/bmforge/issues/43) exposed a gap
for DevLog operators. Provisioning previews allow missing paths and require
DBA access for database recipes. [Containerization 0.6.0](pages/component-containerization.md#verify-existing-resources)
requires existing owned paths and delegates delivery checks to Credentials.
Live grants and workload upgrades remain separate operator responsibilities.

## 2026-12-23 — One approval for BMForge publication

The architect's explicit `dl publish` request covers the required candidate
commit and push within the agreed scope. Repeating the approval adds no
decision. [Project instructions](AGENTS.md) retain path review, the full
checkpoint and interactive confirmation. This decision applies only here.

## 2026-12-23 — Count all project work in DevLog

The architect requires every task in a project that selects [DevLog](pages/component-dl.md)
to count. Waiting for an edit loses time spent on discussion, read-only review
and skill installation. The agent starts tracking before work, including the
first installation of the skill. The manager stays independent of DevLog.
Tracking grants no permission to change project files or publish.

## 2026-12-23 — Keep offline comparisons independent

[SK-03](docs/up/SK-03.md) uses the running manager’s bundle definitions.
A renamed input can invalidate one comparison while other updates remain
observable. Report partial results with exit 2 and keep installation strict.
A trusted source manager can read an older project’s lock without replacing
its checker or guessing how to translate paths.

## 2026-12-22 — Review BMSMTP through a shared desktop workspace

The architect selected a [single-project prototype](docs/up/UC-002.md).
Four perspectives share a scenario so the person and agent can refer to
the same responsibility while discussing a change. Reuse PySide6, BMUml
and the installed Codex client. The SQL browser keeps its original scope.

Use local review state for the prototype. This gives the architect a
place to retain decisions without making an unrequested project edit.
It leaves sharing reviewed changes across desktops open. A file rescan
can recover existing links. Whether a design still holds is a human
decision. Only use disposable projects in development and release tests.

## 2026-12-22 — Orient agents in our Unified Process

The architect wants the process to guide reasoning from the first
conversation. A skill can explain a technique while leaving the agent
unable to relate it to the user's goal. [SK-05](docs/up/SK-05.md)
therefore teaches one system through connected perspectives. The agent
can start with a symptom, an idea or a requirement. The architect owns
intent. Keep the useful abstractions and link to the actual implementation.

Replace the December 20 single-file choice with a short orientation and
linked explanations and figures inside every pin. New project instructions
lead there. Preserve the independent pins and existing project instructions.
The application examples are illustrations, including the placement of
container workloads. Container discovery by CMDB is outside this scope.

## 2026-12-22 — Separate native and container lifecycles

The architect chose separate commands because upgrading an image belongs
to the orchestrator. This supersedes the shared uninstall decision of
December 15 and the use of native wrappers for stateless containers.
[Installation 0.5.0](pages/component-installation.md) owns native installs.
[Containerization 0.5.0](pages/component-containerization.md) owns
`publish-container.sh`, `provision-container.sh` and `deprovision-container.sh`.
Both use the same credential component and keep credentials on ordinary
removal. Only confirmed decommission retires owned credentials.

[Setup](docs/up/SK-03.md) defaults to native distribution. Explicit
container selection replaces that default. Selecting both generates
both sets of scripts. The release check reads the declared distribution
so a missing script cannot silently change the required set.
[SK-01](docs/up/SK-01.md#container-resources) traces the resource operations.

## 2026-12-22 — Allow stateless container installations

BMForge's container helper always created a private resource tree.
The BMSMTP relay needs only credential delivery on the provisioner.
The architect approved credential-only installation.
In [Containerization 0.4.0](pages/component-containerization.md)
and [Installation 0.4.0](pages/component-installation.md), both `config`
and `database` set to `null` mean no persistent resources. An empty object
still requests a tree so an operator can start with empty settings.
The same wrappers manage credentials. Image publication and workload
rollout stay separate. [SK-01](docs/up/SK-01.md#container-resources)
records the checks.

## 2026-12-21 — Standardize new Pages sites on bmtheme

The architect extended BMForge’s site choice to the
[GitHub Pages skill](pages/jekyll-setup.md) for consistent documentation
across projects. Contract `bmforge.github-pages` 0.2.0 replaces the theme
and branding rules in the October 31 decision. The remote theme owns the
masthead, landscape, language links and responsive author profile. Each
project supplies its identity, content, URLs and MyCount identifier.

A new pin delivers the scaffold. The owner decides when to upgrade and
apply it in each project. Keep the existing publishing workflow and the
separate runtime localization contract.

## 2026-12-21 — Let bmtheme frame BMForge’s documentation

The architect selected [bmtheme](https://github.com/NadimGhaznavi/bmtheme)
for BMForge’s own site. Its single layout supplies the project identity,
landscape, language links and author profile. Repeating the frame in the
[homepage diagrams](diagrams/README.md) made each look like a second page.
Keep the architecture and its labels visible without the frame. This
decision covers the BMForge site only. The reusable Pages scaffold and
the graphics skill retain their own contracts.

## 2026-12-20 — Let the agent manage DevLog in selected projects

The architect wants to request work without managing the timer or
remembering wrappers. Make [`bmforge-dl`](pages/component-dl.md) an
independent optional skill. The agent issues `dl start` when authorized
work begins. DevLog owns task selection and resumption. The agent uses
`dl commit`, `dl merge` and `dl publish` for the approved operations.
Keep project release scripts and the application's Git component intact.

The owner still controls publication. A DevLog commit stages all changes
and pushes, so a local-only commit request cannot authorize that command.
A merge stays local. Publishing records release tags without completing a
task. Preserve those effects and report partial results without repeating
the operation.

## 2026-12-20 — Use BMUml for BMForge diagrams

The architect chose BMUml for the desktop and the editable diagrams in
guides and skill templates. This supersedes the renderer choice in the
November desktop decision. BMForge owns the project records, their mapping
to diagram elements and the selected case. BMUml owns notation, layout,
interaction and rendering defects. Reproduce library defects at its public
API and send them to the BMUml project for repair. Keep one renderer.

The architect chose the PyPI package for BMForge and application onboarding
so each client can install the renderer with its other dependencies. This
supersedes the separate host installation. The [desktop](pages/bmforge-browser.md)
uses the public asset paths. The SQL model and read-only UC-001 scope stay intact.

[Installation 0.3.0](pages/component-installation.md) starts Python apps
with `bmuml==1.2.0` in [requirements.txt](templates/project/requirements.txt)
and checks the deployed import. [Attachment](docs/up/SK-03.md) reports the
pin for an owner-approved change and preserves existing dependency files.
The seven baseline skills stay the same. Applications never import BMForge.

[UP documentation 0.6.0](pages/component-up-docs.md) supplies editable
JSON alongside prose. The package implements the [requested sequence
fragments](https://github.com/NadimGhaznavi/bmuml/issues/1). The skill
carries no renderer. A reader can follow a scenario offline from one pin.

## 2026-12-20 — Make USDP guidance available within every project skill

The architect wants an agent to use the same process vocabulary across
projects, including when the source repositories and books are unavailable.
Maintain **USDP for agents** as one original Markdown reference. Its links
stay within the guide. Each skill points to a relevant topic and carries
its own copy through the existing shared inputs. This preserves independent
attachment and allows projects to retain intentionally different revisions.
The lock protects each copy. A change to the source affects every pin.

[Unified Process Documentation]({{ site.baseurl }}{% link pages/component-up-docs.md %})
0.4.0 owns the guide's delivery and acceptance criteria. Keep the five
workflows distinct from lifecycle phases. Keep project decisions and
verification results out of the shared example. No new prerequisite,
application dependency or automatic update follows from this decision.

## 2026-12-20 — Keep required observations independent of the suite

The architect selected UP-01 after the Ochre review. All discovered
methods had cases, yet the ZeroMQ recovery check inspected guidance and
the database rollback check observed driver calls. Neither could show
the effect in an adopting application.

In [Testing from use cases]({{ site.baseurl }}{% link pages/component-testing.md %}#review-required-evidence)
0.2.0, keep the agreed obligations, scenarios and required targets in a
project inventory that survives case retirement. A designer reviews
this scope against the source. A case can support several rules on one
target. Each required observation needs its own evidence and owner.
Run the inventory review separately from full discovery so the architect
can see both an intact suite and a gap in what it establishes.

Keep the testing skill optional. A consuming project decides which
observations apply to it and authorizes its own checks. The pilot
changes neither release policy nor any deployed application.

## 2026-12-20 — Apply one standard to the release candidate

The architect asked for a clean reference project and delegated this
iteration to Codex. Apply the same test design to the library, skills,
desktop and release tooling. In BMForge, account for every discovered
method. Retain full discovery so an unexpected method remains visible.
A complete inventory still leaves the designer responsible for comparing
assertions with the actor's need. Capture missing USDP capabilities as
proposals in the project review before introducing tooling.

Follow [release setup]({{ site.baseurl }}{% link pages/release-setup.md %})
for the metadata checker. A missing declaration cannot distinguish an
empty inventory from forgotten data. Require explicit `CMDB_COMPONENTS`,
`CMDB_DATABASES` and `CMDB_NETWORK` in both BMForge and the template.
Use `()` where there are none. Retire the exception for existing projects.
This concerns local verification on adoption. CMDB scanning, installed
pins and application data remain under their respective owners' control.

## 2026-12-20 — Test from a project-owned model

The architect delegated the testing iteration, including its design
decisions, to Codex. Start with [Testing from use cases]({{ site.baseurl }}{% link pages/component-testing.md %})
0.1.0. In the desktop selection test, a stale postcondition survived a
successful run. The two records shared the value and the check never
inspected it. Reviewing the actor's expected observations exposed the gap.

Keep cases independent of the procedures and executable methods that
exercise them. Select required cases before running a build. Leave skipped,
missing and manual evidence visible. Keep full discovery during adoption
so a new model cannot silently drop an existing regression. The test
designer still has to challenge the assertions.

Use the same process for the test command and the skill. BMForge consumes
the standalone unittest template directly. Projects can keep other tools.
Make `bmforge-testing` selectable independently while testing adoption.
Keep the seven core pins and the existing checkpoint policy. Revisit
baseline selection after evidence from a consuming application. No
application imports, browser changes or release permissions follow.

## 2026-12-20 — Require a checkpoint for the reviewed release commit

The architect requested a complete cleanup and verification pass before
release, including direct invocations of the release script. The new
`bmforge.checkpoint` 0.1.0 skill owns that work. A lighter iteration pass
is optional. UP documentation 0.3.0 incorporates the findings into release
review. New projects receive the seventh baseline skill. Existing owners
may attach it alone and adopt the script in a separate project change.

Record the passing review's exact commit and one line of evidence inside
the checkout's Git metadata. A tracked receipt would itself change the
candidate. Recheck after interactive confirmation and merge the reviewed
commit. Each clone needs its own record. The check enforces the reviewer's
declaration and cannot independently judge the work. Keep the normal
release confirmation and publication permissions separate. See
[Checkpoint]({{ site.baseurl }}{% link pages/component-checkpoint.md %}).

## 2026-12-20 — Apply USDP to skill maintenance and release review

Maintain BMForge Skills as a project under `docs/up/`. Its scenarios describe
skill maintenance, the user-level entry point and project adoption. They
are independent of the browser's application data. Use the source skills
directly in BMForge so a maintainer can exercise a candidate before it is
published. Keep that evidence out of the reusable starters.

One entry point selects the work. The existing `bmforge-up-docs` skill owns
the iteration and release review method. Assign activities by responsibility
and allow the person or agent performing them to change. Component contracts
own technical choices. Keep the review proportional to the affected goals.

The repository, user-level installation and each project can intentionally
run different revisions. Compare a global installation with an explicit
local revision. Verify a project's pins against its own lock and check
currency against a named local snapshot. Report differences without assuming
the latest release was intended. Publication and each adoption remain
independent owner decisions. Group file differences by package input
when the installed copy matches its lock. For a modified pin the lock
can establish a difference at bundle level only.

## 2026-12-19 — Register applications through BMCyber's version 1 declaration

Offer `bmforge-bmcyber` 0.1.0 independently for application teams. The
reviewed file in BMCyber's `applications/` directory is the integration
point. The skill pins an inactive example. Registration needs no runtime
module, deployment automation or access to the blocking service.

Use BMCyber v0.4.8 semantics. Only explicit method and path pairs are
public. HTTP 0.6.0 separates private health probes from attributed visitor
requests, including analytics without security events. Gateway policy
features outside the JSON contract remain separate infrastructure work.

Routing and journal protection can be reviewed independently. A valid
route cannot establish local journal delivery or effective source blocking.
Keep verification separate from operator activation. Preserve the existing
Security Events wire contract and use the intersection of the producer
and registration event vocabularies.

## 2026-12-19 — Separate public request policy from address failover

Offer HAProxy and Keepalived as independent draft components. HAProxy
terminates TLS and restricts requests within the selected application.
A public gateway denial requires its own policy. A host firewall ban
has wider impact. Keepalived checks local service readiness so a failed
application pool does not move the address for every other application.

VRRP moves the address without transferring connections or enforcement
state. Require consumers to measure service interruption and document
partition behavior. Keep host names, thresholds, credentials and network
assignments in the consuming project.

## 2026-12-19 — Verify MariaDB transport and manage every authorized source

DevLog verified the cluster certificate and TLS 1.3, but its pinned manager
omitted TLS and both provisioning helpers modeled one source. DB Server
0.6.0 uses the cluster endpoint `db.lab.osoyalce.com:3306` in deployment
configuration. Approve `ssl` and PyMySQL 1.2.0 or later to require verified
TLS 1.3 or later before TCP authentication. Keep local sockets explicit.
The BMForge browser adopts the same canonical manager.

Credentials 0.2.0 and Containerization 0.3.0 use `ipaddress` to validate
the same disjoint source set. One credential covers all TLS-required
source accounts for one schema. Every DBA call verifies the CA and server
name over TLS 1.3. Preflight all accounts and grants. Preserve both
password candidates through partial rotation and retire credentials last.
Consumers review existing ownership before adopting the new declarations.


## 2026-12-16 — Keep intent and implementation traceable in each project

Adopt `bmforge.up-docs` as the sixth baseline skill. Each selected skill
owns its pinned scenario template. The application owns the editable copy
and its links to code, configuration and tests. Keep application-specific
goals in the same review format. Mark inferred intent for the architect
to review so a defect cannot silently redefine a requirement.

Bootstrap and subsequent component selection in new projects create
starters. Existing projects opt in separately to create missing pages.
Preserve project edits and keep reviews independent of runtime tooling.

## 2026-12-15 — One uninstall path and a separate credential lifetime

Adopt `bmforge.credentials` as the fifth baseline skill. Keep a non-secret
declaration in the project and use FreeIPA Vault at provisioning time.
Credentials survive removal and are reusable on a fresh install.

Installation owns the only uninstall entry point. It erases the application's
configuration, persistent data, schema and grants in both deployment models.
Only confirmed `--decommission` also revokes dedicated credentials. Preserve
external resources in both modes. A delayed decommission uses the source
manifest and independently verified credential ownership. This supersedes
the separate container removal policy below.

## 2026-12-13 — Separate image publication from resource ownership

Pin one optional `bmforge-containerization` bundle. Projects own a release
recipe and diagnostic runbook. Keep the scripts identical across projects
so an approved upgrade replaces the same files. Sally publishes immutable
release tags using the existing BMConHub recorder. Neither publication nor
skill attachment provisions resources or changes a workload.

The original container resource removal policy was superseded on 2026-12-15.

## 2026-12-13 — Pin the Bear & Moose artwork with the graphics specification

A description alone gave projects inconsistent diagrams. Ship one landscape,
a common header and editable vector content with the optional `bmforge-graphics`
skill. The project supplies its logo and owns its diagram sources. Embed all
artwork in each finished SVG so the file travels without the skill or a website.
Use the existing pin and update checks for the entire bundle. Keep runtime
visualization libraries and site publishing separate.

## 2026-12-13 — Work in the local development checkout

Use `/opt/dev/<repo>` directly for development. Codex should see the
operator's current branch and local edits. Creating an isolated checkout
or worktree requires an explicit request. Keep the default in the entry
point, core project skill and generated instructions. Existing project
files remain under the owner's control when attaching skills.

## 2026-11-21: BMForge's own incremental desktop browser

Expose the installed desktop application through `/usr/local/bin/bmforge`,
an explicitly owned link to its deployed launcher. Resolve the link before
selecting the application directory and interpreter. Check command ownership
before changes, verify the deployed command before recording success, and
remove only the owned command during uninstall.

Build BMForge as its first project carrying application-specific USDP view
data. The human owns use cases and analysis; Codex produces design,
implementation, deployment and test artifacts. Keep stock library material
separate from application-specific model content while using consistent views.

The desktop application is a read-only browser. Authoring remains in VS Code;
successful browsing can incidentally expose gross defects, but does not make
the application a validator, test runner or editing tool. MariaDB holds the
underlying model. The first slice reads one project and its draft use case;
future skill-file generation will consume the same model in a separately
authorized increment.

Use PySide6 Qt WebEngine to host HTML/CSS/JavaScript, retaining the existing
dark web design language. Keep model semantics independent of rendering
syntax. The December BMUml decision supersedes the initial renderer choice.
The stock visualization contract for consuming applications is unchanged.

## 2026-11-01: clean current security journal contract, without migration machinery

**No legacy compatibility in BMForge.** The authoritative specification defines
one current implementation. Applications pinned to older specifications are
refactored and retested deliberately when their owners adopt the new skills.
Do not add legacy config parsers, ownership-schema translators, file-backend
fallbacks or compatibility branches to BMForge. Retain historical versions
through Git rather than in runtime code.

**Native journal format.** Advance the independent producer to specification
`0.1.1`: its canonical `MESSAGE` is exactly
`SECURITY event=<name> ip=<trusted-address>`, with **no application timestamp**.
Journald owns event time and trusted service metadata. Advance Fail2ban to
`0.3.1`: the journal backend produces a hostname/identifier/PID prefix and
uses Fail2ban 1.1.x `common.conf` with `logtype = journal` and
`%(__prefix_line)s`. Do not match an unprefixed `MESSAGE` as though it were
the entire native line. Use unit-scoped `journalmatch`.

**Native configuration.** Project-managed current defaults use owned
`filter.d/*.conf`, `jail.d/*.conf` and `action.d/*.conf` files. Operators
can use separate `*.local` overrides; native effective settings must still
satisfy the journal-only contract. Conflicts fail preflight, not silently
migrate. Retired owned files are handled by each application's explicit,
approved deployment plan, with unowned files preserved.

**Acceptance.** Distinguish parsing (`fail2ban-client -t/-d`), daemon Python
systemd bindings, actual journal records/unit metadata, and native
`fail2ban-regex` matches. Exercise two distinct countable events with
independent Fail2ban thresholds and overlapping-jail ban requests, but no
application counters, state, retries or additional nftables validation gate.

**Offline pin integrity.** Add `manage.py verify` for local hash checks with
no Git, network or writes. The existing Git-based `check` command remains
responsible for update discovery from the separately maintained upstream cache.
This is a new, minimal native operation, not a MyCount-specific compatibility
implementation.


## 2026-10-31: journald security-event producers without enforcement dependencies

**Producer separation.** Add independently selectable `bmforge-security-events` (draft
`bmforge.security-events` specification `0.1.0`) and a small Python template.
An application's business logic calls only `emit("abuse")`; it does not know
IP addresses, rate limits, delivery retries, caching, bans, ZMQ, Fail2ban or
nftables. The existing trusted request ingress adapter binds and restores
the validated numeric source; business activities never pass source IPs to
the publisher. No universal abuse threshold or second security daemon is
introduced. The producer has **no BMForge component prerequisites**.

**Delivery.** Select the **systemd journal as the single official security-event
channel**. The application's existing logger emits one canonical line through
the service's stdout/stderr stream. Native Fail2ban (`0.3.0`) consumes unit-scoped
journal entries with `backend = systemd` and `journalmatch = _SYSTEMD_UNIT=...`.
It owns `findtime`, `maxretry`, jail tickets and the ban-only ZMQ action in the
blocking project; it still requires ZMQ **there**, not in the event producer.
The host Fail2ban daemon needs its native `python3-systemd` backend. No extra
app logging files, rotation, file backend, queues, ack protocol or fallbacks.

**Trust and tests.** HTTP `0.5.1` describes explicitly trusted proxy peers,
overwritten forwarded headers, numeric IPv4/IPv6 normalization and request-local
context. Test producer formatting, spoof resistance, native journal receipt,
Fail2ban parsing and an application-originated event through the existing
blocking-service request. Basic nftables IP blocking is **already covered by
the blocking component's contract**, not a new gate for producer integration.
Journal delivery is best effort and subject to native rate limits; do not
promise guaranteed bans. Native journald/Fail2ban verification remains a
required consuming-host acceptance check when that host is available.

**Repository boundary.** Implement the reusable specifications, template and
skill packaging in BMForge only. MyCount, BMCyber and all other applications
adopt their pinned skill updates in separate, user-authorized tasks.


This file preserves design decisions that should not disappear into conversations. It is a record, not a replacement for the authoritative contracts linked below.

## 2026-10-31: a selectable GitHub Pages site standard

Consolidate the existing Jekyll setup and publishing conventions into the optional
`bmforge-github-pages` skill, draft `bmforge.github-pages` specification `0.1.0`.
Bundle the concise configuration, homepage/README/guide templates, existing
publishing workflow and documentation guides through the normal pinned-skill
manager. Select it independently of application HTTP and Git components.
Installation only pins the resources; applying them preserves existing site
content, translations and required project settings.

Use the shared Minimal Mistakes fork, dark skin, wide single-page content and
author sidebar. Every project site has its own logo under `pages/images/`, used
by both configuration and homepage. Front-matter titles must not be repeated as
body H1 headings. Keep common styling in the theme, project identity and content
in the project, and remove unused upstream configuration boilerplate. Prepare
English language metadata without generating unrequested translations.

Keep builds on GitHub and publication on `main`, including manual workflow runs.
Do not add local Jekyll dependencies or alter Pages settings, DNS, releases or
consuming sites as part of skill installation. File checks and live deployment
verification remain separately reported. Existing pins change only by approval.

## 2026-10-31: kernel-owned block state and ban-only detection actions

Advance the Fail2ban and nftables contracts to draft `0.2.0`. Applications log events, Fail2ban detects abuse and requests a block, and the local blocking service chooses the duration. The kernel's timed nftables entry is the sole live enforcement state. Keep no application ban map, per-source claims, saved deadlines, duplicate tracking, expiry timers, persistence or recovery/replay subsystem. Repeat requests after a restart are acceptable, including a fresh full duration; a source identifier is diagnostic metadata only.

Fail2ban's `bantime` governs its native detection ticket, independently of enforcement duration. Unban, stop and flush hooks leave blocks untouched. Restored tickets may send ordinary ban requests without special replay suppression. Service restarts preserve kernel entries, while reboot or external table removal loses them without reconstruction; subsequent detection can request a new block. Explicit administrative removal remains available. This supersedes the source-claim and ban/unban requirements in the initial 2026-10-30 decision.

## 2026-10-31: optional named local IPC for ZeroMQ

Extend the existing ZMQ client/server contract to draft `0.4.0` with an application-selected `ipc:///absolute/path.sock` endpoint alongside TCP. Preserve REQ/REP, envelopes, validation, bounded calls and health semantics. Keep existing TCP defaults; IPC selection does not create a second listener or a fallback. PyZMQ already supplies IPC, so the approved runtime-module inventory is unchanged.

The application's deployment lifecycle owns the runtime directory, restrictive ownership/permissions and umask, one server instance per path, and safe stale-socket recovery. Clients only connect. Use filesystem sockets rather than abstract names when relying on filesystem access controls, and account for libzmq's ability to replace an existing IPC binding. Keep paths in application configuration without extending the IP-only `CMDB_NETWORK` schema or inventing a port. Consuming applications validate both transport behavior and actual local-user access boundaries before adoption.

## 2026-10-30: minimal per-host security-log blocking skills

**Boundary.** Applications log a trusted security event; native Fail2ban filters/jails detect it and invoke a thin action client using the existing BMForge ZMQ contract. The blocking service on the same host owns policy and source claims; nftables enforces IPv4/IPv6 bans with native element timeouts. Each internet-facing host operates independently. No centralized controller or firewalld dependency is needed.

**Small supported subset.** Add optional draft `bmforge.fail2ban` and `bmforge.nftables` 0.1.0 contracts. Define only the log/filter/jail/action path and one owned table with timed address sets, drop rules, removal and inspection. Do not reproduce either tool's feature catalogue, detection engine or general administration API. The service preserves independent jail claims; the action wrapper contains no firewall or policy logic. A database, dashboard, escalation rules and durable recovery subsystem are not implicit requirements.

**Selection and validation.** `bmforge-fail2ban` requires an explicitly selected or already pinned `bmforge-zmq`; `bmforge-nftables` is independently selectable. Use existing pre-write prerequisite checks, pinned bundles and approval-only updates. These are draft implementation contracts, not an implemented or deployed blocking service; validate native detection and enforcement in the standalone consuming project.

## 2026-10-30: local HTTP timestamps and consistent MariaDB collations

**Time display.** HTTP human-facing timestamps use local time and the numeric format `yyyy-mm-dd hh:mm:ss`, with a 24-hour clock and no fractional seconds. Use the application's configured local timezone, defaulting to the server's OS local timezone, consistently in server-rendered pages and browser widgets. This is presentation policy; UTC persistence, offset-bearing API timestamps and protocol headers retain their own contracts. Advance HTTP to draft `0.5.0` and align timeline at `0.2.0`, removing its previous UTC display option. Use stdlib `datetime`/`zoneinfo` and existing browser capabilities without a new third-party date library.

**Database comparison.** SnakeLab's `run_id` used `utf8mb4_unicode_ci` while Ax3l's `process_id` used `utf8mb4_uca1400_ai_ci`, causing cross-database SQL comparison failures. Pin `utf8mb4` / `utf8mb4_unicode_ci` throughout application database defaults, tables, text columns and connections. Both DDL and PyMySQL connections name the pair explicitly, independent of MariaDB version defaults. Advance DB Server and its canonical manager to draft `0.5.0`; acceptance includes inspecting effective settings and a cross-database text join. Changing a default or connection does not convert existing columns. Consuming applications adopt through owner-approved upgrades and explicit migrations where required.

## 2026-10-30: timeline editing standard and HTTP prerequisite

Use **vis-timeline 8.5.6** with matching standalone JavaScript and CSS for editing timeline objects. The optional `bmforge-timeline` skill pins the `bmforge.timeline` draft 0.1.0 contract, including acknowledged saves, server-side validation, locked objects, precise form editing and explicit time semantics. Applications own their records and persistence.

Timeline requires `bmforge-http`. The manager checks explicitly selected and already installed skills before writing files; it rejects a missing prerequisite instead of silently adding infrastructure or overwriting a pinned HTTP skill. This is a skill-installation dependency, not service orchestration. HTTP alone remains sufficient for applications without timeline editing.

## 2026-10-28: simple service start/stop sequencing

Applications with more than one service provide an executable `scripts/services`
with `start` and `stop`. Each action runs the application's commands sequentially
in an explicit order, so operators do not have to discover systemd units manually.
Dependency awareness is not required. Carry this rule in the engineering contract,
project skill and generated agent instructions; each application owns its script.

## 2026-10-27: attach selected skills to established applications

**Reason.** R3el needs BMForge's read-only production RCA guidance without adopting an unrelated greenfield architecture or replacing its existing agent and release practices. This is a concrete existing-application use case, not a request for framework migration.

**Boundary.** Add a distinct `manage.py attach` operation. It installs only explicitly selected optional skills with the existing lock file and manager; preserve `AGENTS.md`, other local skills, application files, existing branches and release tooling. New-project `init` remains unchanged and keeps its mandatory baseline. Attached repositories support subsequent `add` and read-only `check`, but not `setup-branches`. Refuse path conflicts and avoid partial attachment on failures. Attachment alone does not authorize coding, remote access, commits or deployment.

## 2026-10-26: one Codex entry-point skill

**User experience.** The global `bmforge` skill is the single public entry point for a new repository. It describes the available `bmforge-*` skills and lets Codex install the selected, pinned project-local bundles. Users invoke `$bmforge` instead of managing component installers themselves. Manager commands, branch operations and update-cache details remain agent-facing; public documentation covers only installation, invocation and the resulting guarantees. No legacy `bmforge-new-project` alias or existing-application adoption workflow is maintained.

## 2026-10-26: explicit implementation authorization

**Human control.** Codex may investigate read-only, discuss possibilities and
propose specifications before implementation is authorized. None of those
activities implicitly grants permission to change files. A clear user directive
to implement an agreed scope opens the gate without a prescribed phrase; the
agent then executes the approved work without repetitive per-file approval.
New dependencies and material scope or architecture changes require another
decision. Permission to implement does not imply permission to commit, push,
release or deploy.

**Propagation.** The gate belongs in BMForge's engineering contract and
agent instructions, the single entry-point and baseline project skills, and
the generated project `AGENTS.md`. Existing projects retain pinned guidance
until deliberately updated; read-only update checks report new policy.

## 2026-10-24: agent-first BMForge

**Purpose.** BMForge teaches Codex the desired software-development process and construction patterns. It is not a shared library or an orchestration platform. Every destination application owns its generated or adapted code. Cross-project integrations use documented public APIs only.

**Construction.** Component specifications define required behaviour and acceptance tests; pinned example code lives inside BMForge. Skills will eventually package the instructions for Codex. The contracts remain authoritative so independent copies do not drift.

**Engineering priorities.** Lean implementations, contract trust, explicit distributed-operation results, and visible fail-fast errors outrank speculative resiliency. Validate at untrusted boundaries. No unrequested feature layers. See `pages/engineering-contract.md`.

**Traceability.** Component-owning modules declare a literal `BMFORGE_COMPONENT` with stable ID and specification version. Published specification versions must remain retrievable. A future CMDB source scanner can report application/spec relationships and outdated versions; a version marker does not prove compliance. See `pages/specification-lifecycle.md`.

**Current scope.** HTTP and ZeroMQ remain draft `0.3.0`; DB Server is draft `0.4.0` with a canonical application-independent `DbMgr.py`, and Git is separately versioned. The implementations and pinned examples will be validated by consuming applications. DevLog will test whether the contracts are sufficient.

## 2026-10-24: minimal application health checks

**Monitoring.** Running applications answer on-demand health checks through their existing HTTP or ZeroMQ interface. HTTP `GET /health` returns `200` (green) or `503` (red) and identifies required component failures. The DB Server check runs inside the application on its configured connection; CMDB never logs into MariaDB for this check. No dedicated health service, background polling, retry engine, or self-recovery architecture. See `pages/health-checks.md`.

## 2026-10-24: explicit approved runtime modules

**Technology decisions.** Every component's specification defines the complete approved Python module inventory for its reusable infrastructure, with roles and local frozen examples. A consuming application's business activities are not covered by a component's module list. Codex must not add a new infrastructure package, switch to Django or another server, replace PyZMQ/PyMySQL, or change architecture merely to satisfy a task. If a required capability is missing, stop and obtain user approval, then change the specification or add another component before coding. Plotting, mapping and network visualization now have a dedicated optional component; GeoIP-client and logging patterns remain separate candidates, not hidden dependencies of HTTP/ZeroMQ/DB Server. The original three draft contracts are advanced to `0.3.0`.

## 2026-10-24: Git component

**Scope.** A separate Git component supports exactly two operations: `Publish` (approved generated files in a dedicated checkout, based on the frozen Snake Web `GitPublisher`) and `Commit` (`git add . -v`, `git commit -m <message>`, `git push` from the caller's repository root). Its standalone template and integration tests are versioned in BMForge. The implementation uses Python standard-library modules plus the Git CLI, not GitPython. Publishing checks and retries are deliberate features of the proven publisher; ordinary commit has no hidden fetch, merge or recovery behaviour. No Git server or monitor endpoint is required. Spec: `pages/component-git.md` (draft 0.1.0).

## 2026-10-24: USDP-inspired class classification and canonical MariaDB DAL

**Responsibility model.** New application code classifies substantial classes as **Activity** (business processing and orchestration), **Interface** (technology bridges and domain-level data access), or **Entity** (data values). These are the project's terms inspired by the Unified Software Development Process's responsibility separation, not framework base classes. Composition and clear source packages carry the classification; no class registry or metadata framework. See `pages/classification.md`.

**MariaDB data access.** Each new database-backed app copies the exact canonical `components/templates/db-server/interface/DbMgr.py` into `<app>/interface/DbMgr.py`, unchanged. Project-specific configuration is supplied by the application. One or more domain interfaces (`VisitorDb`, `MiningDb`, `GeoIpDb`) own the SQL and use the shared manager by constructor composition. Activities call the domain interfaces; entities remain inert data. App-specific interfaces never acquire their own driver connections or bypass `DbMgr`. This is a revised draft DB Server contract `0.4.0`, not an instruction to retrofit all deployed apps immediately.

**Provenance.** The original BMGeoIP reference remains a historical example, and MyCount `VisitDb`, `CollectVisit` and `Visit` are pinned locally to show the three roles. A future CMDB scanner can use the existing `BMFORGE_COMPONENT` marker for component-spec tracing; source classification does not require a new runtime marker.

## 2026-10-24: approved display visualization libraries

**Purpose.** Define the exact approved browser libraries for the visual capabilities already used across MyCount and CMDB: **Plotly.js 4.1.1** for plots, charts and time-series; **Leaflet 1.9.4** for geographic maps; and **Cytoscape.js 3.34.3** for interactive network and relationship graphs. The libraries are selected by need, not automatically attached to every HTTP server. Python's `plotly` package is not required because MyCount renders Plotly in the browser. Jinja2 remains a separate, optional HTTP rendering technology; CMDB uses basic placeholder substitution. See `pages/component-visualization.md` (draft specification 0.1.0).

**Provenance and delivery.** The original MyCount templates and CMDB graph code are pinned inside BMForge at source commits `90574cd838ba43499a825c6a193b43cbc485c91c` and `43438d9c41949ef70a635884a9bd6885d5c5f22c`. Plotly.js and Leaflet are loaded through version-specific CDN URLs in MyCount; CMDB vendors Cytoscape.js and its licence locally, with exact assets copied into BMForge. These are source references and approved dependencies, not runtime cross-project imports.

**Scope.** Codex must obtain owner approval to substitute or upgrade a visualization library, to add a frontend build/framework, or to introduce an alternative plotting backend. Browser visualization has no separate server, HTTP listener or health endpoint. Future CMDB asset/version scanning is separate work and is not added here.

## 2026-10-24: GIF animation component

**Boundary.** Generate animated GIFs from application-rendered image frames using a separate optional `bmforge.gif-animation` component. The consuming application renders frames and owns camera capture, timing policy, storage and publication. BMForge provides a copyable Python `GIFAnimation` interface template, not a cross-application GIF service.

**Technology and provenance.** Pillow 12.3.0 (`PIL.Image`), `io` and `pathlib` are the approved encoder dependencies. Preserve indexed image palettes where supplied; use cumulative GIF centisecond timing to avoid drift; support byte and file output. The Snake Web `SimulationAnimation` is frozen as an actual source reference, with no Snake-specific code in the template. The skill is optional and pinned; the specification is draft 0.1.0. See `pages/component-gif-animation.md`.

## 2026-10-24: installable Codex component skills

**Greenfield workflow.** A global `bmforge` skill uses a deterministic Python/Git bootstrap tool to install `bmforge-project` and only explicitly selected component skills in a new repository's `.agents/skills/`. The generated `AGENTS.md` supplies start-of-session architecture and update-check instructions. The chosen component's contract and references are **copied locally at a pinned source SHA**; BMForge remains neither a runtime dependency nor a shared framework. No application, service or database is generated by installing skills. Use an application such as DevLog only as a conceptual example, not as an implicit target.

**Updates.** The project carries an independent manager and lock of per-skill content fingerprints and source commits. A read-only `check` compares installed skill content against a separately refreshed local BMForge `main` checkout and notifies Codex of relevant changes, local modifications or unavailable checks. It **never silently upgrades**. The bootstrap tool has no implicit upgrade command; upgrades require user approval and separate review. Adding *new* skills is an explicit command that will not overwrite existing ones. See `pages/codex-skills.md`.

## 2026-10-24: constants and runtime localization from greenfield

**Constants.** Specify domain-grouped `<app>/constants/D<Name>.py` classes with stdlib `typing.Final`, `enum.StrEnum` and `enum.IntEnum`, using Snake Lab and BMGeoIP as frozen examples. Do not introduce an elaborate constants metaclass or treat incidental literals as magic; machine-facing identifiers remain stable regardless of display language. The `bmforge-constants` contract is draft `0.1.0`.

**Runtime localization.** Every new application prepares stable `DText` message keys, an English UTF-8 JSON catalogue and a standard-library, request-scoped `Localizer` from the beginning. Manual choice takes precedence over language preferences, language fallback uses explicit parent tags only, and missing translated messages fall back to English. No automatic translation, Jekyll dependencies, extra Python packages or invented second-language catalogues. The minimal-mistakes fork and blog are pinned as design references, but their *static Jekyll documentation* translation process remains separate. The `bmforge.localization` contract is draft `0.1.0`.

**Bootstrap.** `bmforge-project`, `bmforge-constants`, and `bmforge-localization` are the three greenfield baseline skills; optional HTTP, ZMQ, DB, Git and visualization components remain explicitly selected. Existing installed projects retain their pinned skills. The update checker continues to notify only and never auto-upgrades.

## 2026-10-24: release scaffolding during greenfield bootstrap

**Reuse the original wheel.** The bootstrap now adapts `templates/project/scripts/new-release.sh` with the user's explicit canonical Python application name, preserving its tested feature → dev → main workflow, annotated tags and atomic release push. This is the same mature process running in Snake Lab, BMGeoIP, CMDB, MyCount and other applications. Repository slugs are not reliable application names, so the name is required.

**Prerequisites, not release execution.** Bootstrap copies the existing changelog, CMDB checker, literal version metadata, and the executable lifecycle scripts plus the disabled install.py template. It makes no branch changes, commits, pushes, tags, deployments or release invocations. Pre-existing files and symlink destinations are never overwritten.

**Pinned and notification-only.** Original release templates and guides are included inside `bmforge-project` so project-local update checks report template changes. Generated files are application-owned and are never automatically replaced. Already initialized projects retain their pinned content until an approved, reviewed upgrade.

## 2026-10-24: use DevLog to close installation lifecycle gaps

**Observed evidence.** The first BMForge skill consumer, DevLog, reuses the canonical DbMgr and Localizer unchanged and follows the approved UI/ZeroMQ/DAL contracts. Its deployment required extra application-specific work: a client-only `install.sh -server HOST`, a separate `install-server.sh`, a saved `conf/installation.json` role, and role-preserving upgrades. The pinned GitHub revision has **no `uninstall.sh`**. This demonstrates a missing *installation completion requirement*, not a reason to transplant DevLog's deployment helper as a mandatory library.

**Fourth greenfield baseline.** Install `bmforge-installation` alongside project, constants and localization. The new contract requires all three lifecycle operations to be implemented and tested after actual application requirements are known. Bootstrap still creates **inert** installer scripts, never touches an installed host, and never triggers release publication.

**Minimal and split roles.** Every successful installation, including a client or custom library, owns `D<Name>.BASE_DIR` and records a last-successful `.deployment-version`, a readable CMDB constants file and a managed-file ownership record. Adapt the existing BMForge `install.py` for source-only or metadata-minimal distribution. Optional separate `install-server.sh` and client/server role-aware deployment are only for applications whose requirements demand them. Client upgrades never silently acquire server dependencies or services; uninstall must be implemented for every supported role. Pin DevLog source as reference evidence, not a runtime dependency, and do not change DevLog.

**Version and failure integrity.** Where a package also declares a `pyproject.toml` version, validate that it matches `D<Name>.VERSION`; only advance installed-version markers after verification. A release preflight that merely checks scripts are executable does not certify deployment readiness. Keep BMForge's read-only skill update mechanism and original release workflow unchanged.

## 2026-10-24: package metadata follows the canonical release version

**Root cause from DevLog.** BMForge's release script updated the application constant but did not synchronize a package's PEP 621 `[project].version`. This created a potential disagreement between installed package metadata and CMDB's version. Preserve the release script's existing Git workflow; add an optional literal-version preflight check and update `pyproject.toml` in the same release commit as constants/changelog. Reject mismatched, duplicated or dynamic `[project].version` instead of silently shipping divergence. Projects with tool-only `pyproject.toml` files remain supported. Regression tests use disposable Git remotes. This decision belongs to **BMForge**, while application-specific deployment and release notes remain owned by DevLog.

**Role-aware inventory observation.** DevLog also demonstrated that a client-only installation cannot advertise local server databases or listeners simply because the canonical source constants describe the complete application. Require installed CMDB declarations to reflect the installed role, without changing source identifiers or software version. This is a contract clarification, not a shared runtime dependency.

## 2026-10-24: contract-directed invalid input, preflight and release branches

**ZeroMQ boundary.** DevLog's independent audit demonstrated that syntactically valid JSON with a lone escaped Unicode surrogate can reach application code, fail UTF-8 encoding, and be treated as a fatal worker error. Extend the ZMQ draft specification to `0.3.1`: the transport must reject all invalid Unicode scalar values, including nested values and object keys, with `invalid_request` and continue serving. A subsequent valid request on the same listener is mandatory acceptance evidence. Application handler failures remain visibly fatal.

**Role-aware installation preflight.** A fresh DevLog server installation omitted the required `mariadb` executable from its preflight, allowing a false-positive `--check` and failure after side effects. Revise the installation draft specification to `0.1.1`: preflight must validate every executable required by the selected role **and operation**, before host changes, including the dry-run path. Client-only installation and non-provisioning upgrades must not require server DB administration commands.

**Safe local Git branch bootstrap.** The Git release contract prescribes `main → dev → feat/maint-...`, but the new-project skill originally left all branch setup manual. Add a project-local `setup-branches` action to `manage.py`, explicitly offered **after a reviewed first commit on local `main`**. Provide a read-only `--dry-run` and refuse uncommitted/unborn or existing/remote-tracked refs. The action creates local `dev` and the approved feature branch, **without committing, tagging, pushing or modifying the remote**. No automatic branch setup occurs during initial file generation.

**Application implementation:** Fix the two DevLog defects in DevLog's own repository with its own tests and changelog. Preserve project-local pinned skills and the BMForge update-notification policy; do not silently upgrade consuming applications.

## 2026-10-25: offline BMForge skill update comparison

**Problem.** A fresh GitHub clone on every Codex session creates an unnecessary network dependency. Some Codex execution environments cannot reach GitHub even while the installed skills are fully usable.

**Separation.** Use a single dedicated clean BMForge checkout on `main` as a locally cached source snapshot. Refresh its Git history independently of Codex sessions. The project-local `manage.py check` remains read-only and now compares only against a local checkout, defaulting to `~/.cache/bmforge-upstream`; an explicit `BMFORGE_SOURCE` or `--source` can select another clean checkout. A stale cache cannot certify the latest GitHub state, so the check reports the local source revision.

**Integrity.** Dirty and non-`main` source checkouts are rejected to avoid treating in-progress development as published standards. Installed skill content is still checked against its pinned fingerprint separately: `LOCALLY MODIFIED` is not cleared by a source refresh. Existing project-local managers remain pinned until an owner-approved upgrade.

## 2026-10-25: changelog completeness and timely summaries

**Decision.** Updating `CHANGELOG.md` is part of completing every logical change, including small code, test, documentation, configuration, and maintenance changes. Entries belong in the current `Unreleased` section during the same work item, not in a later release-preparation pass. Related edits may be consolidated; separate completed changes should not disappear from the record.

**Narrative.** Create or refresh a single `### Summary` routinely for meaningful features, bug fixes, reliability or workflow improvements, even if only one change is involved. Keep the summary accurate as additional work accrues. A purely trivial edit need not have a redundant summary.

**Distribution.** The policy lives in the engineering contract, the maintenance guide, BMForge's own agent instructions, the pinned project skill, and generated project `AGENTS.md`. Bundle the maintenance guide for offline use and report its revisions through existing approval-only pinned-skill checks. No new release automation or retroactive rewriting of released history is required.

## 2026-10-25: dark GUI design standard for the HTTP component

**Purpose.** New HTTP applications with human-facing HTML should start with a coherent dark interface inspired by BMDynIP's practical operational layout and readable panels, forms and tables. This is presentation guidance, not transport technology or a mandate for API-only projects to create a GUI.

**Color choice.** Let the implementing AI select each application's dark palette. Prefer saturated primary hues and strong contrast, **avoid pastels**, and provide accessible status, focus, and responsive behavior. Do not require BMDynIP's exact colors or copy its business functionality.

**Reference and traceability.** Pin the BMDynIP HTML/CSS snapshots at `2077300e7ee20de5328164115a277f353ed19579` into the project-local HTTP skill and advance `bmforge.http-server` to `0.4.0`. The rule applies to new implementations; no existing application is modified or migrated.

## Work not yet implemented

- Package any future BMForge components as additional Codex skills only when required; existing global/bootstrap and component skills are implemented but still require real Codex-session validation.
- Implement CMDB-side polling of application health endpoints and simple red/green reporting; BMForge defines the application contract only.
- Add optional static CMDB component discovery and comparison reporting. Do not conflate architectural component metadata with `CMDB_COMPONENTS` filesystem backup declarations.
- Continue using real application implementations to validate component and lifecycle contracts, and publish immutable specification revisions after validation.

## Changing a decision

When a new requirement changes an engineering principle or architectural boundary, update the relevant contract and amend this record with the reason. Keep historical decisions visible rather than silently rewriting their rationale.
