"""One project's use-case view."""

from dataclasses import dataclass

from bmforge.entity.UseCase import UseCase


@dataclass(frozen=True)
class UseCaseView:
    id: str
    title: str
    description: str
    use_cases: tuple[UseCase, ...]
