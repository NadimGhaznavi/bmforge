"""The human-facing definition of one use case."""

from dataclasses import dataclass


@dataclass(frozen=True)
class UseCase:
    id: str
    title: str
    actor_id: str
    actor_name: str
    goal: str
    precondition: str
    postcondition: str
    basic_flow: tuple[str, ...]
