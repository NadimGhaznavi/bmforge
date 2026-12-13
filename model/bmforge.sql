-- BMForge's project-local USDP use-case snapshot. Restore into a NEW database.
-- Author changes in VS Code; the desktop browser only SELECTs from this model.
CREATE DATABASE bmforge CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bmforge;

CREATE TABLE project (
    id VARCHAR(64) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE TABLE actor (
    project_id VARCHAR(64) NOT NULL,
    id VARCHAR(64) NOT NULL,
    name VARCHAR(255) NOT NULL,
    PRIMARY KEY (project_id, id),
    FOREIGN KEY (project_id) REFERENCES project(id)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE TABLE use_case (
    project_id VARCHAR(64) NOT NULL,
    id VARCHAR(64) NOT NULL,
    actor_id VARCHAR(64) NOT NULL,
    title VARCHAR(255) NOT NULL,
    goal TEXT NOT NULL,
    precondition TEXT NOT NULL,
    postcondition TEXT NOT NULL,
    PRIMARY KEY (project_id, id),
    FOREIGN KEY (project_id, actor_id) REFERENCES actor(project_id, id)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE TABLE use_case_step (
    project_id VARCHAR(64) NOT NULL,
    use_case_id VARCHAR(64) NOT NULL,
    position INT UNSIGNED NOT NULL,
    description TEXT NOT NULL,
    PRIMARY KEY (project_id, use_case_id, position),
    FOREIGN KEY (project_id, use_case_id) REFERENCES use_case(project_id, id)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

START TRANSACTION;
INSERT INTO project VALUES (
    'bmforge', 'BMForge',
    'A human-facing browser for reusable engineering processes, components, and project-specific USDP views.'
);
INSERT INTO actor VALUES ('bmforge', 'human', 'Human');
INSERT INTO use_case VALUES (
    'bmforge', 'UC-001', 'human', 'Browse use cases',
    'Understand what the application is intended to do by browsing its use cases.',
    'The BMForge project model is available.',
    'The human has inspected the selected use case. The model is unchanged.'
);
INSERT INTO use_case_step VALUES
    ('bmforge', 'UC-001', 1, 'The human opens BMForge.'),
    ('bmforge', 'UC-001', 2, 'BMForge presents the project use-case overview and list.'),
    ('bmforge', 'UC-001', 3, 'The human selects a use case.'),
    ('bmforge', 'UC-001', 4, 'BMForge displays its actor, goal, precondition, basic flow, and postcondition.');
COMMIT;
