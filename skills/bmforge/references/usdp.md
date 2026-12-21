# USDP for agents

A dispatcher opens a collection scheduled for 09:00. While the editor is
open, the driver leaves. The dispatcher tries to save 10:00. **Which time should
the driver see?**

That question connects five kinds of work. The Unified Software Development
Process (USDP) gives us a way to keep the answer intact as it travels from
an agreement with a person to a running system. In this fictional project,
decision D-04 says departure closes editing. Both readers should still see
09:00. The dispatcher should learn why the edit failed.

## Start here

| What brought you here? | Start with | Leave the next person |
| --- | --- | --- |
| A request with two plausible meanings | [Requirements](#requirements) | A concrete example the decision owner can settle |
| A rule shared by several features | [Analysis](#analysis) | The responsibility and everyone who relies on it |
| A dispute over where to enforce a rule | [Design](#design) | An interaction that handles the difficult case |
| An authorized change to a build | [Implementation](#implementation) | The owning files, integration point and checks |
| A passing suite or a reported failure | [Testing](#testing) | What the evidence establishes and what remains open |
| Work already in progress | [Traceability](#traceability) and [handoff](#handoff) | The next decision and its owner |

Jump to [phases](#phase), [iteration](#iteration) or the [glossary](#glossary).
Read the section that answers the immediate question. Use the project's
own decisions and its selected skill for the technical contract.

**Working with the architect.** Identify who can settle a disputed outcome.
As an agent, separate what the owner agreed, what you inferred and what you
observed. You can design and test the same change. Keep the expectation
independent of your implementation so the next reviewer can challenge it.

## How to work

**Let a use case drive the work.** Pick one outcome a person or another
system depends on. Follow one success and the exception most likely to
invalidate the design. A second client can expose a rule enforced only
in the first client's screen.

**Test the architecture against that outcome.** Look for a decision that
many paths depend on. Here the schedule must settle competing edits and
departures. If every client makes its own decision, two clients can give
different answers.

**Work in increments.** Choose the smallest change that will settle a
consequential uncertainty. Agree on the observation that would change
your mind. Exercise it early and use the result to choose the next step.

### Phase

A phase describes which decision matters most across a stretch of the
project. Each phase can contain several iterations and all five workflows.

| Phase | Decision to support |
| --- | --- |
| Inception | Is the problem worth solving, for whom and within what scope? |
| Elaboration | Can the proposed architecture handle the most consequential risks? |
| Construction | Does the integrated product deliver the agreed capabilities? |
| Transition | Can the intended users adopt and operate it on their actual targets? |

### Iteration

An iteration is a bounded effort with an objective and an evaluation.
An **increment** is what the product gains. For the dispatch example,
an iteration might deliver one working path that refuses a stale save
through the real schedule interface. A design review can settle which
path to build while its execution remains unverified.

### Risk

Name the uncertain assumption, the harm if it is false and a cheap way
to find out. Here a driver could follow an obsolete schedule. Arrange
departure *between* opening and saving. Testing only an editor opened
after departure would miss the race.

## Core workflows

Workflows describe activities that create or revise related artifacts.
Start wherever the uncertainty lies. A test result can send you back to
analysis, and designing that test may expose a missing requirement.

### Requirements

Read the request and the relevant decision. Identify the [actor](#actor),
system boundary and trigger. Write a [use case](#use-case) in the actor's
language. Walk through a success and a [scenario](#scenario) where the
outcome changes. Check any [supplementary requirement](#supplementary-requirement).

**Hand back** who agreed to what, including the state that must survive
a refusal. If the rule says only “until departure”, ask which event counts
as departure. Mark your interpretation as inferred until the owner decides.

### Analysis

Start from the [scenario](#scenario). Name the domain concepts and assign
responsibilities without choosing a library or storage engine. Who knows
the route state? Who can accept a change? Who needs the answer?

**Hand back** a [use-case realization](#use-case-realization) in domain
terms. Dispatch proposes a new time, the schedule decides whether the
route is open and both readers depend on the same accepted time. Check
other ways to reschedule, such as an import.

### Design

Take the collaboration and the project's constraints. Assign state,
operations and failure decisions to concrete participants. Choose where
the decision takes effect and what a caller can know if a reply is lost.

**Hand back** the interface contract and the reason for the boundary.
Here the schedule interface must decide eligibility and save together.
Checking once when the form opens leaves a window for departure.

The driver leaves between the initial read and the save. The schedule
refuses the edit and both readers still see 09:00. Expand the example
for its editable BMUml JSON. The same events are described here so a
reader can follow the decision offline without a diagram viewer.

Python applications include `bmuml==1.2.0` from PyPI. Load the packaged
`bmuml.STYLESHEET` and each path in `bmuml.SCRIPTS` in order. Pass the
JSON object to `bmuml.render(host, view)` in a visible, empty element.

<details>
<summary>Departure while the editor is open · BMUml sequence</summary>

```json bmuml
{
  "type": "sequence",
  "title": "Departure while the editor is open",
  "lifelines": [
    {"id": "dispatcher", "name": "Dispatcher"},
    {"id": "editor", "name": "Editor"},
    {"id": "schedule", "name": "Schedule"},
    {"id": "driver", "name": "Driver"}
  ],
  "messages": [
    {"id": "m1", "from": "dispatcher", "to": "editor", "label": "Open collection"},
    {"id": "m2", "from": "editor", "to": "schedule", "label": "Read collection"},
    {"id": "m3", "from": "schedule", "to": "editor", "label": "09:00, route open", "kind": "reply"},
    {"id": "m4", "from": "driver", "to": "schedule", "label": "Record departure"},
    {"id": "m5", "from": "schedule", "to": "driver", "label": "Departure confirmed", "kind": "reply"},
    {"id": "m6", "from": "dispatcher", "to": "editor", "label": "Save 10:00"},
    {"id": "m7", "from": "editor", "to": "schedule", "label": "Request 10:00"},
    {"id": "m8", "from": "schedule", "to": "editor", "label": "Route started, retain 09:00", "kind": "reply"},
    {"id": "m9", "from": "editor", "to": "dispatcher", "label": "Explain refusal and show 09:00", "kind": "reply"},
    {"id": "m10", "from": "driver", "to": "schedule", "label": "Reload collection"},
    {"id": "m11", "from": "schedule", "to": "driver", "label": "09:00", "kind": "reply"}
  ]
}
```

</details>

### Implementation

With authorization, follow the design to the owning symbols, schema and
configuration. Use the project's pinned contracts for technical choices.
Integrate the smallest working path. Exercise the unit that decides and
the callers that depend on it.

**Hand back** links to the actual implementation, the build exercised
and what still needs integration. Here, follow the editor's save request
to the conditional write and back to the displayed refusal. Check the
import path too if it shares that operation.

### Testing

Before reading assertions, use the agreed outcome to design a
[test case](#test-case). Pick a [procedure](#test-procedure) that would
expose a plausible defect. Compare the result with the expectation on
the named build. Distinguish a missing check from a check that failed.

**Hand back** evidence and its limits. First show an edit before departure
can succeed. Then reproduce the stale save. Inspect the explanation and
reload both views independently. A refusal message alone could hide a
committed change. If only the message was observed, the stored time
remains an open question.

## Glossary

[Goals and behaviour](#goals-and-behaviour) ·
[Structure and collaboration](#structure-and-collaboration) ·
[Work and evidence](#work-and-evidence)

### Goals and behaviour

[Actor](#actor) · [Use case](#use-case) · [Scenario](#scenario) ·
[Conditions](#conditions) · [Supplementary requirement](#supplementary-requirement)

#### Actor

A role outside the system that interacts with it. One person can be both
dispatcher and driver. Identify the role at the boundary under review.
An agent implementing the editor is a project [worker](#worker), even
when the dispatcher is the actor.

#### Use case

A goal an actor achieves through the system, including significant
alternatives. “Reschedule a collection” includes acceptance and refusal.
Name the goal so it survives a redesign of the editor.

#### Scenario

One particular path through a use case. Give enough starting state and
event order to replay it. “Departure before save” and “save before
departure” exercise the same use case with different expected results.

#### Conditions

A **precondition** is assumed when a path starts. A **postcondition**
describes the resulting state. An **invariant** must hold across the
relevant operations. An open route at load time tells you nothing about
its state at save time. Identify when each condition must hold.

#### Supplementary requirement

A constraint that can apply across use cases, such as a response deadline
or an accessibility need. Link it to the affected paths and obtain a
measurable criterion from its owner before claiming compliance.

### Structure and collaboration

[Realization](#use-case-realization) · [Architecture](#architecture) ·
[Baseline](#architectural-baseline) · [Subsystem](#subsystem) ·
[Interface](#interface) · [Component](#component) · [Deployment](#deployment)

#### Use-case realization

The collaboration that delivers a use case. In [analysis](#analysis),
explain who has the knowledge and responsibility to decide. In
[design](#design), show the participants, messages and state changes
that carry out that decision. Follow the same exception through both.

#### Architecture

The structural decisions that constrain many changes or carry substantial
risk. A use case is **architecturally significant** when it tests one of
those decisions. Try a second client against the same schedule owner.

#### Architectural baseline

An agreed, demonstrable foundation for further development. Identify the
version, significant decisions and scenarios exercised in a working build.
A diagram alone leaves the feasibility question open.

#### Subsystem

A coherent part of the system with a responsibility and exposed services.
Describe scheduling by what callers can request and which decisions it
owns. Look inside only when an internal choice matters to the outcome.

#### Interface

The operations and guarantees available across a boundary. Specify inputs,
results and failure meaning. In BMForge, an **interface class** handles
external access, an **activity class** coordinates a goal and an **entity**
carries domain values. These are local implementation conventions.

#### Component

An identifiable implementation unit, such as a module or executable.
Locate the unit actually used by the build. A BMForge component contract
states what the project must supply. A copied template still needs checks
in its destination.

#### Deployment

The placement of a build and its configuration on a target. Distinguish
the intended mapping, the published version and the version observed
there. Record which one the evidence establishes.

### Work and evidence

[Workflow](#workflow) · [Worker](#worker) · [Artifact](#artifact) · [Traceability](#traceability) ·
[Test case](#test-case) · [Test procedure](#test-procedure) ·
[Evidence](#evidence) · [Discrepancy](#discrepancy)

#### Workflow

A set of related activities with a shared purpose. An **activity** is
a piece of work a role carries out on an artifact. Designing a refusal
case is an activity in the testing workflow. It can happen while the
architect is still deciding the requirements.

#### Worker

A project role responsible for an activity and its results. A human or
agent may perform several roles. State when you are proposing a design,
testing it or reporting a decision made by someone else. Authority comes
from the project and the user's instructions.

#### Artifact

A work product another person can inspect or use. A **model** organizes
related facts about the system. A **view** selects the facts relevant to
a question. Link to the owning artifact so later edits have one home.

#### Traceability

The ability to recover why something exists and how to check it. Starting
at a changed operation, find its callers and the decision each relies on.
Then follow the decision forward to the cases that could expose a mistake.

For D-04, follow the late edit to the conditional write and the build
that contains it. Independently derive the refusal case from the rule.
Run that case on the identified build and compare both readers’ times
with the agreed 09:00.

<details>
<summary>Check the observed time against D-04 · BMUml activity</summary>

```json bmuml
{
  "type": "activity",
  "title": "Check the observed time against D-04",
  "nodes": [
    {"id": "start", "type": "initial"},
    {"id": "decision", "type": "action", "name": "Read decision D-04"},
    {"id": "scenario", "type": "action", "name": "Trace departure before save"},
    {"id": "split", "type": "fork"},
    {"id": "write", "type": "action", "name": "Locate the conditional write"},
    {"id": "build", "type": "action", "name": "Identify the build"},
    {"id": "test", "type": "action", "name": "Derive the refusal case"},
    {"id": "combine", "type": "join"},
    {"id": "observe", "type": "action", "name": "Read both times after refusal"},
    {"id": "compare", "type": "action", "name": "Compare with D-04"},
    {"id": "end", "type": "final"}
  ],
  "flows": [
    {"id": "f1", "source": "start", "target": "decision"},
    {"id": "f2", "source": "decision", "target": "scenario"},
    {"id": "f3", "source": "scenario", "target": "split"},
    {"id": "f4", "source": "split", "target": "write"},
    {"id": "f5", "source": "write", "target": "build"},
    {"id": "f6", "source": "build", "target": "combine"},
    {"id": "f7", "source": "split", "target": "test"},
    {"id": "f8", "source": "test", "target": "combine"},
    {"id": "f9", "source": "combine", "target": "observe"},
    {"id": "f10", "source": "observe", "target": "compare"},
    {"id": "f11", "source": "compare", "target": "end"}
  ]
}
```

</details>

#### Test case

What must be demonstrated under stated conditions. Include inputs, action,
expected observations and what must remain unchanged. A single obligation
may need several cases on different targets.

#### Test procedure

How to set up, act, observe and clean up. A **test component** automates
some or all of that procedure. A **test plan** selects the cases, resources
and criteria for an iteration. Preserve the case when replacing the tool.

#### Evidence

An observation tied to a build, environment and procedure. Reading a rule,
exercising a substitute and observing a real client answer different
questions. Name the boundary and the next observation still needed.

#### Discrepancy

A disagreement between expected and observed behaviour. Find the first
point where the two diverge. Check the expectation, design, implementation,
environment and test before assigning a defect. Preserve the original
example for retest and check other callers of the same rule.

## Handoff

Leave the decision, supporting observation, uncertainty and next owner
beside the project scenario. For example, “UC-07, D-04. Build 18 showed
the refusal in the editor. The driver view was unavailable. The application
tester still needs to reload it and confirm 09:00.”

Keep proposals distinct from approved intent. A request for analysis
permits a finding and a proposed check. Follow the project's authorization
rules before changing files, accessing a target or publishing anything.
