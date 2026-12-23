---
title: Track project work with DevLog
lang: en
locale: en-US
language_name: English
translation_key: bmforge-component-dl
component_id: "bmforge.dl"
spec_version: "0.3.0"
spec_status: "draft"
---

Select `bmforge-dl` once per project. A maintainer can then ask for a
change, commit, merge or release in ordinary language. The agent runs
the installed DevLog client. The owner retains control of which changes
may be committed, merged, pushed or released.

## Start work

Check the checkout root, branch, GitHub `origin` and working changes.
Run `dl start` before every new or resumed task and wait for success.
All work counts, including discussion, read-only review, skill installation
and standalone requests to commit, merge or release. Start before installing
`bmforge-dl` itself when the owner selects it. The agent runs the client.
The skill manager leaves tracking to the agent. DevLog selects or resumes
the task.

## Perform the approved operation

Starting work grants no Git or release permissions. If the owner has
authorized only implementation, leave the work uncommitted. When an
operation is authorized, invoke its wrapper once with the intended arguments.

- **Finish without a Git operation.** Run `dl close` once when a task
  such as discussion, installation, verification or uncommitted editing
  finishes. It retains active time for the repository's running or paused
  task without changing files, index or refs. Never discard time with
  `dl cancel` or create an empty commit. Successful commits and merges
  already close their tasks. Start again before further work.
- **Commit and push.** Check staged, unstaged and untracked files and the
  push destination. `dl commit "$message"` stages all changes, commits,
  records completion and then pushes. Stop for unrelated changes, a
  partial commit or missing push approval. Preserve the working tree and
  index while resolving the scope with the owner.
- **Merge.** Confirm the current destination and the requested source.
  `dl merge "$branch" "$message"` creates a local `--no-ff` merge commit
  and completes the task without a push. A conflict or an already merged
  branch leaves the task open. Report the actual Git state.

## Publish from one request

An explicit `dl publish` request authorizes each required `dl commit` and
push within the agreed release scope, checkpoint recording after a pass
and publication. The agent performs these steps without asking again.
Respect explicit restrictions. Standalone operations, unrelated work and
deployment require separate approval.

1. Apply the commit checks above before each candidate commit. Skip
   committing on a clean tree. After each successful commit and push,
   run `dl start` before continuing with release verification.
2. Complete the full release review and checkpoint on the exact clean
   commit. If approved corrections change the candidate, repeat step 1
   and review the new commit. Record only the final verified pass.
3. Verify DevLog selects the intended `scripts/new-release.sh`. Run
   `dl publish "$version" "$codename"` once, appending a requested next
   branch only when specified. Keep interactive confirmation. The script
   owns its internal merges, release commit, tag and pushes.
4. Publication records new tags and leaves the timer running. Verify
   published refs and DevLog recording separately, then run `dl close`.

## Recovery

Stop on a missing client, failed start or failed operation. Never bypass
DevLog or repeat a mutation to repair its record. Inspect the checkout,
commit IDs, task result and relevant refs before reporting what succeeded.

- For an uncertain start or close, check `dl status` and reconcile the
  repository and task ID before taking further action. A failed close
  after publication is a tracking issue. Preserve the published release.
- If Git created a commit or merge but recording is uncertain, use
  `dl commit --record "$full_sha"` for that verified commit. This records
  it without another commit or push. Handle an outstanding push separately
  within the owner's authorization.
- If publication succeeded but tag recording failed, inspect
  `dl releases sync --dry-run`. Use `dl releases sync` within the approved
  scope of local tags. Never republish to recover tracking.

## Approved runtime modules

None. This optional development workflow uses the existing DevLog CLI,
Git and project release script. It requires no other BMForge skill,
application import, hook or change to release tooling. The pin records
the specification version. DevLog installation and configuration remain
outside skill setup.

## Acceptance checks

- Ask separately for a discussion, read-only review, skill installation
  and a resumed fix without mentioning the timer. Observe a successful
  `dl start` before each task, including the first installation of this
  skill. Withhold the client or fail the start and verify work stops.
- Install the skill alone and verify the offline instructions. Check that
  the manager issues no additional tracking commands and preserves existing
  files and refs. An unselected project keeps its ordinary workflow.
- Close a running task and a paused task. Verify retained active time,
  unchanged Git state and no second close after commit or merge.
- Request publication alone with a clean candidate, with pending work
  and with a correction during review. Expect zero, one and two candidate
  commits and pushes respectively. Verify tracking restarts after each,
  only the final clean commit passes, and one close follows verification.
- In disposable checkouts, authorize each operation separately. Verify
  one recorded commit and push, a two-parent merge with unchanged remote
  refs, and one confirmed release with the original arguments and tag.
  Check that a missing checkpoint blocks publication.
- Withhold push permission or include unrelated work. Verify that no
  staging, commit or push occurs. Interrupt recording after a commit or
  release and verify recovery preserves the original IDs.
