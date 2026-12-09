import math

import numpy as np
import pytest

from carsim import make_course, simulate
from carsim import vehicle as V
from carsim.optimise import Optimiser, PENALTY

MG = 1144 * 9.81
K_DRAG = 0.5 * 1.225 * 0.321 * 1.9


def one_step(v0, grade, throttle=0.0):
    """Run exactly one 0.1 s step (route shorter than the first step) and return
    the implied acceleration and the result."""
    grades = np.full(10, grade)
    res = simulate([throttle], 1e-9, grades, v0=v0, max_time=1.0)
    assert res.steps == 1
    return res


# --- resistance -----------------------------------------------------------

def test_resistance_flat_by_hand():
    # v = 20 m/s on the flat, zero throttle: drag 149.43 N + rolling 145.90 N
    drag = K_DRAG * 400
    assert drag == pytest.approx(149.426, abs=0.01)
    roll = 0.013 * MG
    assert roll == pytest.approx(145.89, abs=0.01)
    res = one_step(20.0, 0.0)
    a = -(drag + roll) / 1144
    v1 = 20.0 + a * 0.1
    dx = v1 * 0.1 + 0.5 * a * 0.01
    assert res.energy == 0.0
    # position after one step is not returned directly, so rebuild it from a trace
    tr = simulate([0.0], 1e-9, np.zeros(10), v0=20.0, max_time=1.0, record=True).trace
    assert tr["v"][-1] == pytest.approx(v1, rel=1e-12)
    assert tr["x"][-1] == pytest.approx(dx, rel=1e-12)


def test_resistance_slope_by_hand():
    # grade +0.03 at rest: rolling m g cos(theta) + slope m g sin(theta) = 482.36 N
    th = math.atan(0.03)
    total = 0.013 * MG * math.cos(th) + MG * math.sin(th)
    assert total == pytest.approx(482.36, abs=0.01)
    v0 = 10.0
    tr = simulate([0.0], 1e-9, np.full(10, 0.03), v0=v0, max_time=1.0, record=True).trace
    a = -(K_DRAG * v0 * v0 + total) / 1144
    assert tr["v"][-1] == pytest.approx(v0 + a * 0.1, rel=1e-12)
    # downhill: the slope term helps, so resistance = rolling - 336.5 N (net push)
    tr = simulate([0.0], 1e-9, np.full(10, -0.03), v0=v0, max_time=1.0, record=True).trace
    down = 0.013 * MG * math.cos(th) - MG * math.sin(th)
    assert down == pytest.approx(-190.70, abs=0.01)
    a = -(K_DRAG * v0 * v0 + down) / 1144
    assert tr["v"][-1] == pytest.approx(v0 + a * 0.1, rel=1e-12)


def test_zero_throttle_flat_comes_to_rest():
    res = simulate([0.0], 5000.0, make_course("flat", 5000.0), v0=20.0,
                   max_time=300.0, record=True)
    v = np.array(res.trace["v"])
    assert not res.finished
    assert v[0] == 20.0
    assert np.all(np.diff(v) <= 1e-12)          # never speeds up
    stop = int(np.argmax(v == 0.0))
    assert v[stop] == 0.0 and stop > 0
    assert np.all(v[stop:] == 0.0)              # and stays stopped


# --- engine curves --------------------------------------------------------

@pytest.mark.parametrize("rpm, expected", [
    (2000, 0.552),          # -0.088 + 0.46 + 0.18
    (1049, 0.388),          # rounds to 1000
    (1050, 0.40638),        # rounds to 1100
    (5227, 0.78112),        # rounds to 5200
    (0, 0.18),
    (20000, 0.0),           # clipped at zero
])
def test_efficiency_by_hand(rpm, expected):
    assert V.efficiency(rpm) == pytest.approx(expected, abs=1e-9)


@pytest.mark.parametrize("rpm, torque, power", [
    (1050, 127.1, 14.05),
    (1025, 123.05, 13.275),
    (4650, 169.75, 81.8 + 0.5 * (83.5 - 81.8)),
    (500, 119.0, 12.5),     # held below 1000 rpm
    (7000, 121.6, 82.8),    # held above 6500 rpm
    (6500, 121.6, 82.8),
])
def test_interpolation_by_hand(rpm, torque, power):
    assert V.torque(rpm) == pytest.approx(torque, abs=1e-9)
    assert V.power_kw(rpm) == pytest.approx(power, abs=1e-9)
    assert V.torque(rpm) == pytest.approx(np.interp(rpm, V.RPM_GRID, V.TORQUE_NM), abs=1e-12)


def test_tyre():
    assert V.TYRE_DIAMETER == pytest.approx(0.6208)


# --- time -----------------------------------------------------------------

@pytest.mark.parametrize("course, L, thr", [
    ("flat", 1000.0, [0.6]), ("flat", 1609.344, [0.4, 0.9, 0.5]),
    ("downhill", 1609.344, [0.2]), ("mixed", 10000.0, [0.95]),
])
def test_time_is_multiple_of_dt(course, L, thr):
    res = simulate(thr, L, make_course(course, L))
    assert res.finished
    assert res.time == pytest.approx(res.steps * 0.1, abs=1e-9)
    assert abs(res.time / 0.1 - round(res.time / 0.1)) < 1e-6


# --- inner search ---------------------------------------------------------

def test_inner_search_known_answer_at_start():
    # Target = the time at throttle 0.5 exactly, so the answer is s = 1.
    L, grades = 1609.344, make_course("downhill", 1609.344)
    ref = simulate([0.5], L, grades)
    opt = Optimiser(L, grades, ref.time, g=0.5)
    score, thr, res = opt.inner(np.ones(2))
    assert score == pytest.approx(ref.energy)
    assert np.allclose(thr, 0.5)


def test_inner_search_known_answer_elsewhere():
    # Downhill time falls smoothly with throttle; target the time at 0.7.
    L, grades = 1609.344, make_course("downhill", 1609.344)
    ref = simulate([0.7], L, grades)
    opt = Optimiser(L, grades, ref.time, g=0.5)
    score, thr, res = opt.inner(np.ones(1))
    assert score < PENALTY
    assert abs(res.time - ref.time) <= 0.1 + 1e-9
    assert thr[0] == pytest.approx(0.7, abs=0.02)
    assert opt.sim_count > 1


def test_inner_search_impossible_target():
    # 1000 m flat cannot be done in 75 s with throttle below 1
    L = 1000.0
    opt = Optimiser(L, make_course("flat", L), 75.0)
    score, thr, res = opt.inner(np.ones(1))
    assert score == PENALTY


def test_illegal_throttle_costs_no_simulation():
    L = 1000.0
    opt = Optimiser(L, make_course("flat", L), 150.0, g=0.5)
    score, _, _ = opt.inner(np.array([0.1]))   # 0.05 throttle: always illegal
    assert score == PENALTY
    assert opt.sim_count == 0


# --- switches -------------------------------------------------------------

def test_start_only_lookup_reads_cell_zero():
    L = 10000.0
    a = simulate([0.9], L, make_course("mixed", L), terrain_lookup="start-only")
    b = simulate([0.9], L, make_course("flat", L))
    assert a.time == b.time and a.energy == b.energy
