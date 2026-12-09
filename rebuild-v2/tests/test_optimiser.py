"""Tests of the feasibility rules and the optimiser on small cases."""
import numpy as np
import pytest

from vehopt import optimise
from vehopt.model import simulate
from vehopt.problem import Problem, accumulated_times, LO, HI


def test_allowed_step_counts_follow_float_accumulation():
    # 2001 steps accumulate to 200.0999999999929 (inside), 1999 to 199.8999... (outside)
    assert list(Problem(2000, 200, "flat", 1).feasible_steps) == [2000, 2001]
    assert list(Problem(10_000, 1100, "mixed", 1).feasible_steps) == [10999, 11000]
    t = accumulated_times(2001)
    assert abs(t[2001] - 200) <= 0.1 and abs(t[1999] - 200) > 0.1


def test_evaluate_flags_limits_and_window():
    p = Problem(1609.344, 200, "flat", 2)
    ev = p.evaluate([[0.8425, 0.1568], [1.0, 0.5], [0.1, 0.9], [0.5, 0.5]])
    assert p.n_sims == 4
    assert not ev.feasible[1]          # throttle of exactly 1 is not allowed
    assert not ev.feasible[2]          # nor exactly 0.1
    assert not ev.feasible[2] and ev.violation[2] >= 1000   # 0.1 cannot pull away: rolls back
    assert not ev.feasible[3] and ev.violation[3] > 1   # 240 s: too slow, stopped at the cap
    for i in (0, 1):
        r = simulate([[0.8425, 0.1568], [1.0, 0.5], [0.1, 0.9], [0.5, 0.5]][i], 1609.344, "flat")
        assert ev.energy[i] == r.energy
        on_time = r.finished and abs(r.time - 200) <= 0.1
        assert (ev.violation[i] == 0) == on_time
    assert ev.feasible[0]


def _small_problem_settings(monkeypatch):
    monkeypatch.setattr(optimise, "SCAN_POINTS", 3000)
    monkeypatch.setattr(optimise, "ROUNDS_BASE", 60)
    monkeypatch.setattr(optimise, "ROUNDS_PER_DIM", 10)


def test_baseline_beats_a_fine_grid(monkeypatch):
    """N = 1 on a short route: the scan-and-zoom answer meets the target and
    no point of an independent, finer grid does better."""
    _small_problem_settings(monkeypatch)
    L, T = 300.0, 55.0
    p = Problem(L, T, "flat", 1)
    tr, _ = optimise.baseline(p)
    r = simulate(tr.x, L, "flat")
    assert abs(r.time - T) <= 0.1 and 0.1 < tr.x[0] < 1
    grid = np.linspace(LO, HI, 20_000)[:, None]
    q = Problem(L, T, "flat", 1)
    ev = q.evaluate(grid)
    assert ev.feasible.any()
    assert tr.energy <= ev.energy[ev.feasible].min() + 1e-9


def test_two_sections_beat_brute_force_grid(monkeypatch):
    """N = 2 on a short route, compared with a 200 x 200 grid over the box."""
    _small_problem_settings(monkeypatch)
    L, T = 300.0, 55.0
    res = optimise.solve_chain(L, T, "flat", [1, 2], log=lambda s: None)
    best = res[-1]
    a = np.linspace(LO, HI, 200)
    A, B = np.meshgrid(a, a, indexing="ij")
    q = Problem(L, T, "flat", 2)
    ev = q.evaluate(np.c_[A.ravel(), B.ravel()])
    grid_best = ev.energy[ev.feasible].min()
    assert best.feasible
    assert best.energy <= grid_best * (1 + 1e-4)
    assert best.energy < res[0].energy        # two sections help on this route


def test_chain_never_gets_worse_and_answers_check_out(monkeypatch):
    _small_problem_settings(monkeypatch)
    L, T, course = 600.0, 145.0, "uphill"
    res = optimise.solve_chain(L, T, course, [1, 2, 4], log=lambda s: None)
    energies = [r.energy for r in res]
    assert all(b <= a for a, b in zip(energies, energies[1:]))
    for r in res:
        assert r.feasible
        assert np.all((r.throttles > 0.1) & (r.throttles < 1.0))
        ref = simulate(r.throttles, L, course)
        assert abs(ref.time - T) <= 0.1
        assert ref.energy == r.energy


def test_scale_slack_keeps_coasting_sections():
    X = np.array([[LO, 0.5, 0.9]])
    Y = optimise.scale_slack(X, 0.1)
    assert Y[0, 0] == LO
    assert Y[0, 1] == pytest.approx(LO + (0.5 - LO) * 1.1)
    assert Y[0, 2] == pytest.approx(min(HI, LO + (0.9 - LO) * 1.1))
