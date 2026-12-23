# BMForge 0.37.1 · Hyacinth

[Project guide](README.md) · [Previous review](review-0.37.0.md) · [Checkpoint](SK-04.md)

Review from v0.37.0 (`d5ed3f4`). The architect requested publication
through DevLog. [SK-01](SK-01.md#devlog-task-tracking) traces the
decision to the skill, release guidance and installation checks.

## Package impact

- Keep the command sequence in `bmforge-dl` 0.3.0. Its standalone pin
  must explain both closure and publication. The entry point and
  `bmforge-project` clarify authorization for the same request so the
  agent can act without asking again for each required push.
- Keep [SK-03](SK-03.md) adoption independent. No manager, release script,
  dependency or deployed pin changes. The existing checkpoint still
  requires authority beyond a review request and a clean verified commit.
  The explicit publish request supplies that authority.
- TC-DL-01 and TC-DL-02 passed on Linux with Python 3.13.5. They inspect
  disposable installations. Check the actual DevLog 2.1.0 task transitions
  separately from tag recording and remote publication.

## Release decision

Verify the committed candidate with full discovery, a private MariaDB
fixture and offscreen Qt. Keep the exact result in the local checkpoint.
The [two open application observations](UP-01.md#open-observations)
concern unchanged database and ZeroMQ contracts. No deployment is planned.
