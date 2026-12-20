# Skill maintenance

## Compare the user-level entry point

Use the manager in a trusted BMForge checkout. Supply the intended local tag
or commit and the actual installed directory. Ask for the target if a decision
depends on which version the owner intended. An exploratory comparison may
name a candidate explicitly. It establishes no adoption policy.

```sh
python3 -B skills/bmforge/scripts/manage.py check-entry \
  --source . --revision v0.29.0 --installed "$HOME/.agents/skills/bmforge"
```

Compare the complete tracked `skills/bmforge/` tree at that revision.
The command reads local Git objects and installed files, without importing
the installed manager. It needs no application checkout or upstream refresh.

| Exit | Evidence | Next decision |
| --- | --- | --- |
| 0 | Same file names and bytes at the resolved commit | Record the target and the installation checked. Several releases may share identical files. |
| 1 | JSON lists `missing`, `changed` and `extra` paths | Distinguish an intentional pin from an unexpected difference with the owner. |
| 2 | Comparison unavailable | Report the cause. Do not claim a match or a deployment. |

Keep [project checks](setup.md#project-checks) independent. A global match
says nothing about a particular project's manager, editable pages or pins.

## Maintain the skills in BMForge

Work in the BMForge checkout. Read its `docs/up/README.md` and use its
`skills/bmforge-up-docs/SKILL.md` for the affected scenario. The source
contract for that skill is `pages/component-up-docs.md`. Project-specific
review evidence belongs in the checkout, never in a distributed starter.

1. **Analyze the change.** Identify the actor's outcome and the affected
   skill, shared contract, prerequisite or installer rule. Use
   `bundle_paths(name)` in `skills/bmforge/scripts/manage.py` to find each
   pin that consumes a changed file. Check the global entry point separately.
2. **Design the test.** State an observable success, a refusal or failure,
   and what must remain untouched. Use the project scenario as the source
   of the expectation. Reuse the smallest applicable test procedure.
   Use `skills/bmforge-testing/SKILL.md` and the project's test model to
   plan and evaluate affected cases. Include the full discovery run when
   changing shared inputs.
3. **Implement within authorization.** Keep selection guidance in the
   catalogue, installation rules in the manager, and component behaviour
   in its contract. Update the affected starter, assets and tests together.
   Advance the component specification when the required behaviour changes.
4. **Review the candidate.** Use `skills/bmforge-checkpoint/SKILL.md`
   optionally after an iteration and in full before every release. Include
   its findings and verification in the UP release review. Exercise the
   candidate through a disposable installation and check what a fresh
   agent can read there. Verify that a prior installation remains intact.
   A rehearsal does not establish publication or live adoption.
5. **Report the outcome.** Identify the revision, evidence, gaps and owner
   decisions. Keep publication, global installation and each consumer's
   upgrade separate. Never repair a discrepancy by silently changing a pin.

For a change to shared guidance, identify affected packages directly
from the working tree. Substitute the repository-relative input path.

```sh
python3 -B - pages/health-checks.md <<'PY'
import runpy, sys
manager = runpy.run_path("skills/bmforge/scripts/manage.py")
for name in manager["SKILLS"]:
    for dest, source in manager["bundle_paths"](name).items():
        if source == sys.argv[1]:
            print(name, dest)
PY
```

This covers declared package inputs. For edits to the manager itself,
exercise the catalogue, installation and release tests. Compare actual
bundles before and after a packaging refactor.
