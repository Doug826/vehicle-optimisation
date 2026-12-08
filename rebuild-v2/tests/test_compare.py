"""v2: the comparison methods and their regression cases."""
import json
import math

import numpy as np
import pytest

from fiesta import compare as X
from fiesta import model as M
from fiesta.config import Case, SimResult, load_config
from fiesta.optimise import optimise_profile
from fiesta.timematch import solve_bisection

CFG = load_config()
EXP = X.load_experiment()
OPT = CFG["optimiser"]
INNER = X.inner_options(EXP, EXP["methods"]["D"])          # first run inside the window
CLOSEST = X.inner_options(EXP, EXP["methods"]["B"])        # in-window run closest to the target
HILL = np.array([0.57, 0.57, 0.57, 0.57, 0.12, 0.12, 0.12, 0.12])


@pytest.fixture(scope="module")
def rolling():
    return Case(CFG, "rolling")


class Ev:
    """The minimum the bisection needs: a counted run() and the case."""

    def __init__(self, case):
        self.case, self.sims, self.seen = case, 0, []

    def run(self, th):
        self.sims += 1
        self.seen.append(np.array(th, float))
        return self.case.run(th)


def bisect(case, shape, opt=INNER, nominal=None, lo=OPT["throttle_min"], hi=OPT["throttle_max"]):
    ev = Ev(case)
    kb = X.k_bounds(shape, lo, hi, opt["bound_margin"])
    return solve_bisection(ev, shape, opt, nominal, kb[0], kb[1]), ev


# ------------------------------------------------------------------ the original's rules are kept
def test_method_a_is_the_original(rolling):
    o = optimise_profile(rolling, 2, OPT, 30)
    rec, run = X.run_search(Case(CFG, "rolling"), 2, OPT, EXP["methods"]["A"], {}, 30)
    assert rec["sims"] == o["sim_calls"] and rec["shapes_scored"] == o["outer_nfev"]
    assert run.energy_J == o["result"].energy_J and np.array_equal(run.throttle, o["result"].throttle)


def test_flat_start_simplex_is_the_original_rule():
    n, p = 8, float(OPT["outer_perturbation"])
    rlo, rhi = OPT["ratio_clip"]
    rng = np.random.default_rng(OPT["simplex_seed"] + n)
    expect = [np.ones(n)]
    for i in range(n):
        v = np.ones(n)
        v[i] += rng.uniform(-p, p)
        expect.append(np.clip(v, rlo, rhi))
    got = X.start_simplex(np.ones(n), np.random.default_rng(OPT["simplex_seed"] + n), p, rlo, rhi)
    assert np.array_equal(got, np.array(expect))


def test_inherited_start_simplex_is_full_dimensional():
    x0 = np.array([1.0, 1.0, 2.0, 2.0, 0.0, 0.18, 2.6, 0.18])
    s = X.start_simplex(x0, np.random.default_rng(1), 1.0, 0.0, 2.0)
    assert np.linalg.matrix_rank(s[1:] - s[0]) == len(x0)


def test_scale_interval_keeps_every_throttle_inside_the_limits():
    lo, hi = OPT["throttle_min"], OPT["throttle_max"]
    shape = HILL / HILL.max()
    k_lo, k_hi = X.k_bounds(shape, lo, hi, 1e-9)
    for k in (k_lo, k_hi):
        assert np.all(k * shape > lo) and np.all(k * shape < hi)
    assert X.k_bounds(np.array([1.0, 0.05]), lo, hi, 1e-9) is None       # needs > 1 to lift 0.05 above 0.1
    assert X.k_bounds(np.array([1.0, 0.0]), lo, hi, 1e-9) is None        # zero throttle is never allowed


def test_bisection_never_simulates_outside_the_limits(rolling):
    for opt in (INNER, CLOSEST):
        res, ev = bisect(rolling, HILL / HILL.max(), opt)
        assert res.found
        assert all(np.all(th > OPT["throttle_min"]) and np.all(th < OPT["throttle_max"]) for th in ev.seen)


def test_bisection_search_scores_out_of_range_shapes_with_the_flat_penalty(rolling):
    from fiesta.optimise import PENALTY
    s = X.Search(rolling, OPT, "bisection", INNER)
    assert s.energy_objective(np.array([1.0, 0.01])) == PENALTY and s.sims == 0     # no admissible throttle
    assert s.energy_objective(np.array([1.0, -0.5])) == PENALTY
    assert s.energy_objective(np.array([1.0, 1.0])) < PENALTY


# ------------------------------------------------------------------ simulator invariants
def test_hand_calculated_shaft_work():
    assert M.shaft_energy(100.0, 200.0, 2.0) == pytest.approx(40_000.0)
    rpm = 200.0 / M.TWO_PI_60
    assert 100.0 * rpm * M.TWO_PI_60 * 2.0 == pytest.approx(40_000.0)


def test_split_section_equivalence(rolling):
    a = rolling.run(HILL, record=True)
    for v in (X.refine(HILL), X.refine(HILL, 4)):
        r = rolling.run(v, record=True)
        assert r.energy_J == a.energy_J and r.time_s == a.time_s and r.shifts == a.shifts
        assert np.array_equal(r.trace, a.trace, equal_nan=True)


def test_update_period_default_changes_nothing(rolling):
    c2 = Case(CFG, "rolling", {"controller.update_period_s": 0.1})
    assert c2.run(HILL).energy_J == rolling.run(HILL).energy_J


def test_update_period_must_be_whole_steps():
    with pytest.raises(ValueError):
        Case(CFG, "rolling", {"simulation.dt_s": 0.03, "controller.update_period_s": 0.1})


def test_finer_step_keeps_controller_period():
    c = Case(CFG, "rolling", {"simulation.dt_s": 0.025, "controller.update_period_s": 0.1})
    assert c.C[M.C_CTRL_EVERY] == 4 and c.C[M.C_NH] == 40
    d = c.run([0.44], record=True).trace_dict()
    decided = np.isfinite(d["fc_hold_rpm"][:-1])
    assert decided[::4].all() and not decided[1::4].any()


def test_ideal_locked_drivetrain_shaft_power_equals_wheel_power():
    c = Case(CFG, "rolling", {"vehicle.driveline_efficiency": 1.0})
    d = c.run([0.5], record=True).trace_dict()
    locked = (d["clutch_slip"][:-1] == 0) & (d["torque_Nm"][:-1] > 0)
    shaft = d["shaft_power_W"][:-1][locked]
    wheel = d["wheel_force_N"][:-1][locked] * d["v_m_s"][:-1][locked]
    assert np.allclose(shaft, wheel, rtol=1e-12)


def test_lower_rpm_alone_saves_no_work():
    """Same wheel force and road speed in 4th and 5th: shaft power identical (efficiency 1)."""
    c = Case(CFG, "rolling", {"vehicle.driveline_efficiency": 1.0})
    P, v, F = c.P, 20.0, 800.0
    powers = []
    for g in (4, 5):
        G = c.ratios[g - 1] * P[M.V_FD]
        T = F * P[M.V_R] / (G * P[M.V_ETA])
        powers.append(T * M.locked_rpm(v, g, P, c.ratios) * M.TWO_PI_60)
    assert powers[0] == pytest.approx(powers[1], rel=1e-12) == pytest.approx(F * v, rel=1e-12)


# ------------------------------------------------------------------ time-match regression cases
def test_bracketed_target_found(rolling):
    res, ev = bisect(rolling, np.ones(4))
    assert res.found and abs(res.run.time_s - 120) <= 0.1 and res.sims == ev.sims <= 12


def test_closest_acceptance_is_no_further_from_the_target(rolling):
    first, _ = bisect(rolling, HILL / HILL.max(), INNER)
    closest, _ = bisect(rolling, HILL / HILL.max(), CLOSEST)
    assert first.found and closest.found
    assert abs(closest.run.time_s - 120) <= abs(first.run.time_s - 120) + 1e-12


def test_bisection_uses_fewer_sims_than_the_original_time_match(rolling):
    shape = HILL / HILL.max()
    a = X.Search(rolling, OPT)
    th, _ = a.matched(shape / shape[0], True)
    b = X.Search(rolling, OPT, "bisection", CLOSEST)
    th_b, _ = b.matched(shape / shape[0], False)
    assert th is not None and th_b is not None and b.sims < a.sims


def test_unreachable_target_reports_best_residual():
    c = Case(CFG, "rolling", {"simulation.target_time_s": 30.0})
    res, ev = bisect(c, np.ones(4))
    assert not res.found and res.message.startswith("no feasible scale found")
    assert math.isfinite(res.best_residual) and res.best_residual > 30
    assert ev.sims <= INNER["bisect_max_sims"]


def test_unfinished_low_throttle_run_is_late_failure(rolling):
    r = rolling.run(0.02 * np.ones(4))
    assert not r.finished and r.status_name in ("stalled", "timeout")
    res, _ = bisect(rolling, np.ones(4), nominal=0.02, lo=0.0)      # floor lifted so 0.02 may be tried
    assert res.points[0].status != "finished" and res.points[0].residual == math.inf
    assert res.found                                                 # it probes upward and recovers


class _JumpCase:
    """r(k) with a gear-switch jump at k = 0.5 that skips the time band entirely."""
    target, tol, length = 120.0, 0.1, 1609.344

    def run(self, th):
        k = float(np.max(th))
        t = 150.0 - 40.0 * k if k < 0.5 else 117.0 - 10.0 * (k - 0.5)     # 130 -> 117 at 0.5
        return SimResult(M.FINISHED, t, self.length, 10.0, 1e5 * k, 4 if k < 0.5 else 3, 1, np.asarray(th))

    def feasible(self, r):
        return r.finished and abs(r.time_s - self.target) <= self.tol + 1e-9


@pytest.mark.parametrize("opt", [INNER, CLOSEST])
def test_synthetic_gear_jump_skipping_band_is_reported(opt):
    res, _ = bisect(_JumpCase(), np.ones(1), dict(opt, bisect_max_sims=60))
    assert not res.found
    assert any(line.startswith("jump:") for line in res.log)
    assert res.best_residual == pytest.approx(3.0, abs=1e-3)       # best is just after the jump (117 s)


# ------------------------------------------------------------------ ladders
def test_method_c_replays_inherited_profile_identically():
    cfg = json.loads(json.dumps(CFG))
    cfg["optimiser"]["budgets"]["full"] = {"1": 15, "2": 40, "4": 60}
    base = X.baseline(cfg, "rolling")
    recs = X.run_ladder(cfg, EXP, "C", "rolling", [1, 2, 4], "full", base["energy_J"])
    assert all(r["inherited_replay_identical"] for r in recs[1:])
    assert recs[2]["cumulative_sims"] == sum(r["sims"] for r in recs)
    e = [r["energy_kJ"] for r in recs]                      # the inherited profile can only be improved on
    assert e[1] <= e[0] + 1e-9 and e[2] <= e[1] + 1e-9
    lo, hi = OPT["throttle_min"], OPT["throttle_max"]
    assert all(lo < min(r["throttle"]) and max(r["throttle"]) < hi for r in recs)
    assert all(abs(r["residual_s"]) <= cfg["simulation"]["time_tolerance_s"] + 1e-9 for r in recs)


def test_matched_finish_speed_meets_both_conditions():
    cfg = json.loads(json.dumps(CFG))
    cfg["optimiser"]["budgets"]["full"]["4"] = 60
    base = X.baseline(cfg, "rolling")
    r = X._finish_job((cfg, EXP, 4, base))
    tol = EXP["finish_speed"]["tolerance_m_s"]
    assert abs(r["finish_m_s"] - base["finish_speed_m_s"]) <= tol + 1e-9
    assert abs(r["residual_s"]) <= cfg["simulation"]["time_tolerance_s"] + 1e-9
    assert r["energy_kJ"] <= r["baseline_kJ"] + 1e-9


def test_rapid_reversal_counter():
    t = np.arange(10) * 0.5
    g = np.array([3, 3, 4, 3, 3, 3, 3, 3, 4, 4])     # up then down within 0.5 s, then up later
    assert X.rapid_reversals(g, t, 2.0) == 1
    assert X.rapid_reversals(g, t, 0.25) == 0
