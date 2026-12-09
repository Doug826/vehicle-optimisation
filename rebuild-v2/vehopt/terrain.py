"""Courses (brief section 3): one grade per 10 m cell."""
import math

import numpy as np

from . import car

CELL = 10.0   # m per grade cell

COURSES = ("flat", "downhill", "uphill", "mixed")


def grades(course, route_length):
    """Grade (rise over run) for every 10 m cell that covers the route."""
    n = max(1, math.ceil(route_length / CELL))
    start = np.arange(n) * CELL          # start position of each cell
    if course == "flat":
        g = np.zeros(n)
    elif course == "downhill":
        g = np.full(n, -0.03)
    elif course == "uphill":
        g = np.full(n, 0.03)
    elif course == "mixed":
        g = np.zeros(n)
        g[(start >= 2500.0) & (start < 5000.0)] = 0.083
        g[(start >= 5000.0) & (start < 7500.0)] = -0.083
    else:
        raise ValueError(f"unknown course {course!r}; choose from {COURSES}")
    return g


class Terrain:
    """Per-cell resistance terms, precomputed once.

    rolling[i] = Crr * m * g * cos(theta_i)   (rolling resistance, N)
    slope[i]   = m * g * sin(theta_i)          (grade force, N; negative downhill)
    with theta_i = atan(grade_i).
    """

    def __init__(self, course, route_length):
        self.course = course
        self.route_length = float(route_length)
        self.grade = grades(course, route_length)
        theta = np.arctan(self.grade)
        self.rolling = car.CRR * (car.MASS * car.G * np.cos(theta))
        self.slope = car.MASS * car.G * np.sin(theta)
        self.n_cells = len(self.grade)

    def cell(self, x):
        """Cell index floor(x / 10), clamped to the cells that exist."""
        i = math.floor(x / CELL)
        return min(max(i, 0), self.n_cells - 1)
