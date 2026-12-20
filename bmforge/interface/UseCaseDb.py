"""Read the project's use-case model through the canonical DbMgr."""

from bmforge.entity.UseCase import UseCase
from bmforge.entity.UseCaseView import UseCaseView


class UseCaseDb:
    def __init__(self, database):
        self.database = database

    def load(self, project_id):
        with self.database.transaction(read_only=True):
            projects = self.database.query(
                "SELECT id, title, description FROM project WHERE id = %s", (project_id,)
            )
            if not projects:
                raise LookupError(f"Required project model is missing: {project_id}")
            cases = self.database.query(
                "SELECT u.id, u.title, u.actor_id, a.name AS actor_name, "
                "u.goal, u.precondition, u.postcondition "
                "FROM use_case u JOIN actor a ON a.project_id = u.project_id AND a.id = u.actor_id "
                "WHERE u.project_id = %s ORDER BY u.id", (project_id,)
            )
            steps = self.database.query(
                "SELECT use_case_id, description FROM use_case_step "
                "WHERE project_id = %s ORDER BY use_case_id, position", (project_id,)
            )
        flows = {case["id"]: [] for case in cases}
        for step in steps:
            flows[step["use_case_id"]].append(step["description"])
        use_cases = tuple(UseCase(**case, basic_flow=tuple(flows[case["id"]])) for case in cases)
        return UseCaseView(**projects[0], use_cases=use_cases)
