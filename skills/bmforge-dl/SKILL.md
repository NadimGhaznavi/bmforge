---
name: bmforge-dl
description: Use DevLog automatically for every new or resumed project task, including discussion, read-only review, skill installation, verification, commits, merges and releases. Close completed tasks and prepare required commits for dl publish.
---

# Track work with DevLog

Apply [our Unified Process](references/usdp.md).
Run `dl start` at the repository root before every new or resumed task.
Wait for success before proceeding. All work counts, including discussion,
read-only review, skill installation and standalone commit, merge or release
requests. Let DevLog handle resumption. Tracking grants no permission to edit.

Use the installed client. If the shell lacks `dl` on `PATH`, use the
native executable at `/opt/prod/devlog/bin/dl` when installed.

Handle the commands yourself. Follow the project's approvals and use the
matching command **once** for each authorized operation.

| Operation | Command | Effect |
| --- | --- | --- |
| `git commit` and push | `dl commit "$message"` | Stages all changes, commits, closes the task and pushes. Check every path and confirm push authority first. |
| `git merge` | `dl merge "$branch" "$message"` | Creates a local merge commit on the current branch and closes the task without pushing. |
| Publish with `scripts/new-release.sh` | `dl publish "$version" "$codename"` | Runs the existing script and records new release tags. Append `"$next_branch"` only when specified. The timer is unchanged. |

## Finish work

When work finishes without a commit or merge, run `dl close` once. It keeps
the running or paused task's time and leaves Git untouched. This includes
discussion, verification and completed edits left uncommitted. Never use
`dl cancel` or create a commit to stop tracking. A successful commit or
merge already closes its task. Run `dl start` before continuing work.

## Publish a release

An explicit `dl publish` request authorizes the required candidate commits
and pushes within the agreed release scope. Do not ask again for each one.
This supplies the separate commit authorization for in-scope checkpoint
cleanup and permits recording the verified pass. A review alone grants neither.
Standalone commits, unrelated changes and deployment need separate approval.

1. Review staged, unstaged and untracked paths and the push destination.
   Stop for unrelated changes or a prohibited push. Skip the commit on a
   clean tree. Otherwise run `dl commit "$message"` for the reviewed work.
2. After each successful commit, run `dl start` before verification.
   Run the full checkpoint on the exact clean commit. If review requires
   in-scope changes, repeat the path review, commit, start and checkpoint.
   Record a pass only for the final verified commit.
3. Run `dl publish` once with the approved arguments. Keep interactive
   confirmation and leave the script's internal Git commands alone.
4. Verify published refs and DevLog tag recording, then run `dl close`.
   If any step fails, stop and inspect the result before proceeding.

## Recovery

If the requested scope differs from the command's effects, stop before
running it. If `dl` is unavailable or fails, report the blocker and any
completed steps. Never fall back to a bare command or blindly retry.
Use the [recovery procedure](references/specification.md#recovery) and
include the verified result in the [handoff](references/usdp/evolution.md#handoff).
