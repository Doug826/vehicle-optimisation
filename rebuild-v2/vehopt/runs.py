"""The run set from brief section 6."""
from dataclasses import dataclass

MILE = 1609.344


@dataclass(frozen=True)
class RunSpec:
    name: str
    route_length: float   # m
    target: float         # s
    course: str
    ns: tuple


RUNS = (
    RunSpec("B", 2000.0, 200.0, "flat", (1, 2, 4, 8, 16, 32)),
    RunSpec("C130", MILE, 130.0, "flat", (1, 2, 4, 8, 16, 32)),
    RunSpec("C160", MILE, 160.0, "flat", (1, 2, 4, 8, 16, 32)),
    RunSpec("C200", MILE, 200.0, "flat", (1, 2, 4, 8, 16, 32)),
    RunSpec("E", 10_000.0, 1100.0, "mixed", (1, 2, 4, 8, 16)),
    RunSpec("U", MILE, 300.0, "uphill", (1, 2, 4, 8)),
)

BY_NAME = {r.name: r for r in RUNS}
