---
name: bmforge-dl
description: Use DevLog automatically when starting or resuming authorized project work, before editing, and for commit, merge and release requests even when the user does not mention dl.
---

# Track work with DevLog

Apply [our Unified Process](references/usdp.md).
Run `dl start` at the repository root when beginning or resuming an
authorized task. Wait for success before editing or running a standalone
commit, merge or release. Let DevLog handle resumption. Keep discussion,
read-only review and skill installation free of tracking commands.

Use the installed client. If the shell lacks `dl` on `PATH`, use the
native executable at `/opt/prod/devlog/bin/dl` when installed.

Handle the commands yourself. Follow the project's approvals and use the
matching command **once** for each authorized operation.

| Operation | Command | Effect |
| --- | --- | --- |
| `git commit` and push | `dl commit "$message"` | Stages all changes, commits, closes the task and pushes. Check every path and confirm push authority first. |
| `git merge` | `dl merge "$branch" "$message"` | Creates a local merge commit on the current branch and closes the task without pushing. |
| Publish with `scripts/new-release.sh` | `dl publish "$version" "$codename"` | Runs the existing script and records new release tags. Append `"$next_branch"` only when specified. The timer is unchanged. |

Keep the release checkpoint and interactive confirmation. Leave the script's
internal Git commands alone. After a commit or merge, issue `dl start` when
the next task begins. Never create a commit just to close a timer.

If the requested scope differs from the command's effects, stop before
running it. If `dl` is unavailable or fails, report the blocker and any
completed steps. Never fall back to a bare command or blindly retry.
Use the [recovery procedure](references/specification.md#recovery) and
include the verified result in the [handoff](references/usdp/evolution.md#handoff).
