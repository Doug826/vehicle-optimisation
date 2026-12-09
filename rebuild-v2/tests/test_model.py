"""Tests of the reference model (brief sections 2-4)."""
import math

import numpy as np
import pytest

from vehopt import car
from vehopt.batch import simulate_batch
from vehopt.model import simulate
from vehopt.terrain import Terrain, grades


# ---- car data and curves --------------------------------------------------

def test_wheel_size():
    assert car.TYRE_DIAMETER == pytest.approx(0.6208, abs=1e-12)
    assert car.TYRE_RADIUS == pytest.approx(0.3104, abs=1e-12)
    assert car.TYRE_CIRCUMFERENCE == pytest.approx(math.pi * 0.6208, abs=1e-12)


def test_curves_have_56_points():
    assert len(car.RPM_GRID) == 56
    assert car.RPM_GRID[0] == 1000 and car.RPM_GRID[-1] == 6500


@pytest.mark.parametrize("rpm, expected", [
    (1000, 119.0), (1050, 127.1), (1100, 135.2), (1450, 170.0),
    (0, 119.0), (500, 119.0),            # below the table: end value held
    (6500, 121.6), (9000, 121.6),         # above the table: end value held
    (6450, (128.5 + 121.6) / 2),
])
def test_torque_interpolation(rpm, expected):
    assert car.torque(rpm) == pytest.approx(expected, rel=1e-12)


@pytest.mark.parametrize("rpm, expected", [
    (1000, 12.5), (1150, (15.6 + 18.7) / 2), (5700, 92.0), (6500, 82.8), (7000, 82.8), (0, 12.5),
])
def test_power_interpolation(rpm, expected):
    assert car.power_kw(rpm) == pytest.approx(expected, rel=1e-12)


def _eff(r):
    return max(-2.2e-8 * r * r + 2.3e-4 * r + 0.18, 0.0)


@pytest.mark.parametrize("rpm, rounded", [
    (0, 0), (49, 0), (51, 100), (1049.9, 1000), (1050.1, 1100), (2549, 2500), (5227, 5200),
])
def test_efficiency_uses_rpm_rounded_to_100(rpm, rounded):
    assert car.efficiency(rpm) == pytest.approx(_eff(rounded), rel=1e-12)


def test_efficiency_values_and_floor():
    assert car.efficiency(0) == pytest.approx(0.18)
    assert car.efficiency(1000) == pytest.approx(0.388)
    # far beyond the useful range the quadratic goes negative and is held at 0
    assert car.efficiency(12000) == 0.0


# ---- terrain --------------------------------------------------------------

def test_courses():
    assert np.all(grades("flat", 2000) == 0)
    assert np.all(grades("downhill", 2000) == -0.03)
    assert np.all(grades("uphill", 1609.344) == 0.03)
    assert len(grades("uphill", 1609.344)) == 161
    g = grades("mixed", 10_000)
    assert len(g) == 1000
    assert g[249] == 0 and g[250] == 0.083 and g[499] == 0.083
    assert g[500] == -0.083 and g[749] == -0.083 and g[750] == 0


def test_terrain_forces():
    t = Terrain("uphill", 1000)
    th = math.atan(0.03)
    assert t.slope[0] == pytest.approx(1144 * 9.81 * math.sin(th), rel=1e-12)
    assert t.rolling[0] == pytest.approx(0.013 * 1144 * 9.81 * math.cos(th), rel=1e-12)
    assert t.cell(25.0) == 2 and t.cell(-3.0) == 0 and t.cell(1e9) == t.n_cells - 1


# ---- single steps by hand -------------------------------------------------

def test_first_step_by_hand():
    u = 0.5
    r = simulate([u], 1000, "flat", max_steps=1, trace=True)
    force = 119.0 * 0.18 * u * 3.417 * 3.941 / 0.3104          # rpm 0: torque 119, eff 0.18
    resistance = 0.013 * 1144 * 9.81                           # no drag at rest
    a = (force - resistance) / 1144
    v = a * 0.1
    dx = v * 0.1 + 0.5 * a * 0.1 ** 2
    assert r.trace["v"][1] == pytest.approx(v, rel=1e-12)
    assert r.trace["x"][1] == pytest.approx(dx, rel=1e-12)
    assert r.energy == pytest.approx(force * dx, rel=1e-12)
    assert r.time == pytest.approx(0.1)
    assert r.steps == 1


def test_upshift_compares_kw_with_joules():
    """The first upshift happens as soon as the next gear still accelerates,
    because power in kW x dt is tiny next to the step energy in J. With the
    units made consistent (W) the same step would not shift."""
    tr = simulate([1.0], 500, "flat", trace=True).trace
    k = int(np.argmax(tr["gear"] > 1))          # first entry in 2nd gear
    v_before, x_before, x_after = tr["v"][k - 1], tr["x"][k - 1], tr["x"][k]
    wheel = v_before * 60 / car.TYRE_CIRCUMFERENCE
    rpm = wheel * 3.417 * 3.941
    force = car.torque(rpm) * car.efficiency(rpm) * 1.0 * 3.417 * 3.941 / car.TYRE_RADIUS
    de = force * (x_after - x_before)
    n_rpm = wheel * 1.958 * 3.941
    assert car.power_kw(n_rpm) * 0.1 < de            # the reference rule: shifts
    assert car.power_kw(n_rpm) * 1000 * 0.1 > de     # watts: would not shift
    assert k < 30                                    # and it happens early


def test_gears_change_by_one_and_stay_in_range():
    for course, u in [("flat", 0.7), ("mixed", 0.45), ("uphill", 0.95), ("downhill", 0.2)]:
        g = simulate([u], 3000 if course != "mixed" else 10_000, course, trace=True).trace["gear"]
        assert g.min() >= 1 and g.max() <= 6
        assert np.all(np.abs(np.diff(g)) <= 1)


# ---- whole journeys -------------------------------------------------------

def test_time_is_accumulated_by_adding_dt():
    r = simulate([0.7234], 2000, "flat")
    t = 0.0
    for _ in range(r.steps):
        t += 0.1
    assert r.time == t                  # bit-for-bit ...
    assert r.steps == 2001
    assert r.time != 2001 * 0.1         # ... which is not the same as steps x dt
    assert r.time < 200.1               # and is why 2001 steps meets a 200 s target


def test_energy_balance_on_flat():
    """Drive work = kinetic energy at the end + work against drag and rolling,
    to within the error of the reference's position update."""
    r = simulate([0.6], 1500, "flat", trace=True)
    x, v = r.trace["x"], r.trace["v"]
    dx = np.diff(x)
    drag = car.DRAG_K * v[:-1] ** 2
    roll = 0.013 * 1144 * 9.81
    losses = np.sum((drag + roll) * dx)
    ke = 0.5 * 1144 * v[-1] ** 2
    assert r.energy == pytest.approx(losses + ke, rel=0.01)


def test_uphill_energy_covers_climb_and_rolling():
    """Up a 3% hill the drive work must at least pay for the height gained
    and the rolling resistance (drag and final kinetic energy come on top)."""
    L = 1609.344
    r = simulate([0.95], L, "uphill")
    assert r.finished
    th = math.atan(0.03)
    floor = 1144 * 9.81 * (math.sin(th) + 0.013 * math.cos(th)) * L
    assert r.energy > 0.99 * floor
    assert r.energy < 1.3 * floor       # and the car is slow, so not much more


def test_stalled_car_is_capped_and_creeps_back():
    """At low throttle the car cannot pull away up a 3% hill. Its speed is held
    at 0 but the 1/2 a dt^2 term moves it backwards: the quirk is kept, and
    the step cap stops the loop."""
    r = simulate([0.3], 1609.344, "uphill", max_steps=500)
    assert not r.finished and r.steps == 500
    assert r.min_position < 0 and r.energy < 0


def test_repeating_throttles_reproduces_coarse_result_exactly():
    rng = np.random.default_rng(3)
    for course, L in [("flat", 1609.344), ("mixed", 10_000), ("flat", 2000)]:
        u = rng.uniform(0.4, 0.95, 4)
        a = simulate(u, L, course)
        b = simulate(np.repeat(u, 4), L, course)
        assert a.energy == b.energy and a.time == b.time


@pytest.mark.parametrize("course, L, n", [
    ("flat", 1609.344, 1), ("flat", 2000, 8), ("mixed", 10_000, 4),
    ("uphill", 1609.344, 3), ("downhill", 1000, 5),
])
def test_batch_matches_reference_bit_for_bit(course, L, n):
    rng = np.random.default_rng(n)
    U = rng.uniform(0.1001, 0.9999, (12, n))
    b = simulate_batch(U, L, course, max_steps=15_000)
    for i in range(len(U)):
        r = simulate(U[i], L, course, max_steps=15_000)
        assert r.energy == b["energy"][i]
        assert r.time == b["time"][i]
        assert r.steps == b["steps"][i]
        assert r.finished == b["finished"][i]
        assert r.min_position == b["min_position"][i]
        assert r.tau == pytest.approx(b["tau"][i], rel=1e-12)


def test_batch_rounding_matches_np_round():
    r = np.r_[np.random.default_rng(0).uniform(0, 8000, 100_000), np.arange(0, 8000, 50.0)]
    assert np.array_equal(np.round(r, -2), np.rint(r / 100.0) * 100.0)
