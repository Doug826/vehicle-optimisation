"""Courses: one grade (rise over run) per 10 m cell (brief section 3)."""

import math

import numpy as np

CELL = 10.0  # metres per grade cell

COURSES = ("flat", "downhill", "uphill", "mixed")


def n_cells(route_length):
    """Enough 10 m cells to cover the route."""
    return int(math.ceil(route_length / CELL))


def make_course(name, route_length):
    """Return the array of grades for a named course over a route length."""
    n = n_cells(route_length)
    if name == "flat":
        return np.zeros(n)
    if name == "downhill":
        return np.full(n, -0.03)
    if name == "uphill":
        return np.full(n, 0.03)
    if name == "mixed":
        grades = np.zeros(n)
        starts = np.arange(n) * CELL
        grades[(starts >= 2500) & (starts < 5000)] = 0.083
        grades[(starts >= 5000) & (starts < 7500)] = -0.083
        return grades
    raise ValueError(f"unknown course {name!r}; expected one of {COURSES}")


def elevation(grades):
    """Height profile (m) at the cell boundaries, for plotting only."""
    return np.concatenate([[0.0], np.cumsum(np.asarray(grades) * CELL)])
