"""Stable keys for the desktop browser's English source catalogue."""

from enum import StrEnum


class DText(StrEnum):
    APP_TITLE = "app.title"
    VIEW_TITLE = "view.title"
    VIEW_DESCRIPTION = "view.description"
    PROJECT = "project.label"
    USE_CASES = "use_cases.label"
    OVERVIEW = "overview.label"
    ACTOR = "actor.label"
    GOAL = "goal.label"
    PRECONDITION = "precondition.label"
    POSTCONDITION = "postcondition.label"
    BASIC_FLOW = "basic_flow.label"
    READ_ONLY = "read_only.label"
    DRAFT = "draft.label"
    EMPTY = "empty.message"
    DIAGRAM_ERROR = "diagram.error"
    DIAGRAM_VERSION = "diagram.version"
    STARTUP_ERROR = "startup.error"
    READY = "startup.ready"
