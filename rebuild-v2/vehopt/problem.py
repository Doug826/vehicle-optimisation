"""One optimisation problem: a route, a target time, a course and N.

Wraps the batch simulator, decides feasibility exactly as the brief does, and
counts every simulation.
"""
from dataclasses import dataclass

import numpy as np

from . import car
from .batch import simulate_batch
from .terrain import Terrain

WINDOW = 0.1                 # s, |time - target| <= 0.1
LO = 0.1 + 1e-6              # throttle limits used by the optimiser:
HI = 1.0 - 1e-6              # strictly inside (0.1, 1) with a small margin
STEP_MARGIN = 200            # extra steps simulated past the latest feasible arrival


def accumulated_times(n_steps):
    """Time after k steps, built by adding dt k times (as the model does)."""
    t = 0.0
    out = np.empty(n_steps + 1)
    out[0] = 0.0
    for k in range(1, n_steps + 1):
        t = t + car.DT
        out[k] = t
    return out


@dataclass
class Evaluation:
    energy: np.ndarray
    time: np.ndarray
    steps: np.ndarray
    tau: np.ndarray
    feasible: np.ndarray
    violation: np.ndarray     # seconds outside the allowed arrival window (0 if inside)


class Problem:
    def __init__(self, route_length, target, course, n_sections):
        self.route_length = float(route_length)
        self.target = float(target)
        self.course = course
        self.n = int(n_sections)
        self.terrain = Terrain(course, self.route_length)

        k_max = int(round(self.target / car.DT)) + 10
        times = accumulated_times(k_max)
        ok = np.nonzero(np.abs(times - self.target) <= WINDOW)[0]
        if ok.size == 0:
            raise ValueError("no step count meets the target window")
        self.k_lo, self.k_hi = int(ok[0]), int(ok[-1])
        self.feasible_steps = ok
        # Arrival happens at step K when the continuous arrival time tau is in
        # (times[K-1], times[K]], so the window on tau is:
        self.tau_lo = times[self.k_lo - 1]
        self.tau_hi = times[self.k_hi]
        self.max_steps = self.k_hi + STEP_MARGIN
        self.n_sims = 0

    def evaluate(self, X):
        """Simulate rows of X (M, n) exactly. Out-of-limit rows are infeasible."""
        X = np.atleast_2d(np.asarray(X, dtype=float))
        r = simulate_batch(X, self.route_length, self.course, terrain=self.terrain,
                           max_steps=self.max_steps)
        self.n_sims += X.shape[0]
        in_limits = np.all((X > 0.1) & (X < 1.0), axis=1)
        steps = r["steps"]
        on_time = r["finished"] & (steps >= self.k_lo) & (steps <= self.k_hi)
        no_rollback = r["min_position"] >= 0.0
        feasible = on_time & in_limits & no_rollback
        tau = r["tau"]
        viol = np.maximum(tau - self.tau_hi, 0.0) + np.maximum(self.tau_lo - tau, 0.0)
        # a car that finished in an allowed step count is inside the window even
        # if rounding puts tau a hair outside, and vice versa
        viol = np.where(on_time, 0.0, np.maximum(viol, 1e-6))
        viol = np.where(no_rollback, viol, viol + 1000.0)
        return Evaluation(r["energy"], r["time"], steps, tau, feasible, viol)
