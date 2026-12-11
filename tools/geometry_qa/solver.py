"""Conjunctive evaluation of explicitly generated geometry candidates."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable


@dataclass(frozen=True)
class Constraint:
    name: str
    evaluate: Callable[[object], bool | None]


@dataclass(frozen=True)
class CandidateResult:
    candidate: object
    failed: tuple[str, ...]
    unknown: tuple[str, ...]

    @property
    def feasible(self):
        return not self.failed and not self.unknown


def evaluate(candidates: Iterable, constraints: Iterable[Constraint]):
    """Keep witnesses and blockers for every member of a finite candidate set.

    A generator must describe its permitted domain. No conclusion is made about
    points the caller did not supply, and an empty constraint set is invalid.
    """
    constraints = tuple(constraints)
    names = [constraint.name for constraint in constraints]
    if not names or any(not name for name in names) or len(names) != len(set(names)):
        raise ValueError("Constraints must have unique nonempty names")

    for candidate in candidates:
        failed, unknown = [], []
        for constraint in constraints:
            result = constraint.evaluate(candidate)
            if result is False:
                failed.append(constraint.name)
            elif result is None:
                unknown.append(constraint.name)
            elif result is not True:
                raise ValueError(f"{constraint.name}: use an explicit boolean or unknown")
        yield CandidateResult(candidate, tuple(failed), tuple(unknown))
