---
name: bmforge-up-docs
description: Apply the Unified Software Development Process (USDP) to a project change, design discussion, incident, test plan or release review. Trace a goal to implementation and deployment, or work back from observed behaviour to intent.
---

# Work from one project scenario

Use [USDP for agents](references/usdp.md#start-here) to choose a workflow
or look up a [term](references/usdp.md#glossary). Start with the relevant
project decision and scenario in `docs/up/README.md` when available.
For the full review procedure read `references/specification.md`.
See [the dispatch example](references/example.md) for a worked interaction.

## Choose the work

A role describes a responsibility. A human or an agent can take several
roles and hand work over at any point. Record who can decide an open issue.
Start with the activity that answers the question.

| Activity | What to do | What to hand back |
| --- | --- | --- |
| Establish intent | Identify the actor, trigger, outcome and consequential exception. Cite the source. | A stable goal marked approved, proposed or **inferred**. |
| Analyze | Assign responsibilities and identify shared rules across scenarios. | The collaboration and any conflicting requirements. |
| Design | Resolve ownership, interfaces, state changes and failure paths. Sketch the disputed interaction in editable UML. | The decision, affected components and observable behaviour. |
| Design tests | Derive success and exception cases from the goal before relying on current behaviour. | Inputs, expected outcomes and invariants. Identify a reusable procedure. |
| Implement | Within authorization, follow the selected component contracts. Link the symbols, configuration, deployment inputs and checks that realize the decision. | A trace from each change back to a requirement. |
| Investigate or test | Start with a reported symptom, run or changed file. Follow symbols back to the goal. Compare observations with expectations. | Revision, environment, evidence, uncertainty and the earliest discrepancy. |
| Review a release | Use **Release review** in the specification. Reconcile the mandatory `bmforge-checkpoint` release findings with the affected scenarios, including shared dependencies. | A decision for each gap and separate evidence for publication and deployment. |

## Keep the project model useful

- When the project selects `bmforge-testing`, use its cases, procedures
  and evaluation directly. Link them from acceptance. Avoid copying
  expectations or run results into a second record.
- Discuss proposals read-only until authorized. Documentation permission
  covers documentation alone. Leave implementation, publication and
  deployment under the project's own authorization rules.
- Reuse existing IDs and pages. For a new goal adapt `assets/scenario.md`
  under `docs/up/<stable-id>.md` and link it from the index. Link component
  pages where they contribute to the goal. Preserve the pinned originals.
- Write editable diagrams as BMUml JSON in `json bmuml` fences. Give each
  view a title. Use `alt` for guarded replies and `loop` for repetition.
  Explain the outcome in prose for offline readers. Python applications
  include `bmuml==1.2.0` from PyPI. Follow **Editable diagrams** in the
  specification for the asset API. Report defects to the library owner.
- New projects have starters in `docs/up/components/`. For attached projects
  with this skill, create missing starters only when authorized using
  `python3 .agents/bmforge/manage.py docs --project .`. Preserve local edits.
- Check both directions after a change. Surface missing, extra or conflicting
  behaviour. Never revise approved intent merely to make a test pass.
  Record a decision before changing it. Keep secrets and private logs out.
