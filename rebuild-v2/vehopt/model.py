"""The reference simulation (brief section 4), written as plainly as possible.

This is the referee. It follows the ten steps of the brief one by one,
quirks included:

* the position update uses the *new* speed plus 1/2 a dt^2, so a car held at
  zero speed by a negative acceleration still creeps backwards;
* energy is drive force times the position change of the step;
* the upshift test compares power in kW times dt against an energy in J;
* efficiency is read at the engine speed rounded to the nearest 100 rpm;
* time is built by adding dt every step, so it carries floating-point
  rounding exactly as the reference does.

The only addition is a step cap (``max_steps``) so a car that stalls cannot
loop forever. A capped run is returned with ``finished=False``.

``vehopt.batch`` is a vectorised copy of this function used by the optimiser.
The tests check that the two agree exactly.
"""
from dataclasses import dataclass, field
import math

import numpy as np

from . import car
from .terrain import Terrain

DEFAULT_MAX_STEPS = 200_000      # 20,000 s of simulated time


@dataclass
class SimResult:
    energy: float          # J
    time: float            # s, accumulated by adding dt
    steps: int
    finished: bool         # reached the end of the route before the cap
    tau: float             # continuous arrival time (interpolated), s
    min_position: float    # lowest position reached, m (negative = rolled back)
    trace: dict = field(default=None, repr=False)


def simulate(throttles, route_length, course="flat", terrain=None,
             max_steps=DEFAULT_MAX_STEPS, trace=False):
    """Run the reference model for one throttle profile.

    throttles    : sequence of N section throttles
    route_length : m
    course       : 'flat', 'downhill', 'uphill' or 'mixed'
    terrain      : optional prebuilt Terrain (saves rebuilding it)
    max_steps    : step cap for cars that never arrive
    trace        : if True, keep per-step position, speed, time, gear, throttle
    """
    thr = [float(u) for u in throttles]
    n_sec = len(thr)
    if n_sec < 1:
        raise ValueError("need at least one throttle")
    L = float(route_length)
    if terrain is None:
        terrain = Terrain(course, L)
    sec_len = L / n_sec
    dt = car.DT

    x = 0.0
    v = 0.0
    t = 0.0
    energy = 0.0
    gear = 0             # 0 is 1st gear
    steps = 0
    x_prev = 0.0
    t_prev = 0.0
    x_min = 0.0
    log = {"x": [0.0], "v": [0.0], "t": [0.0], "gear": [1], "throttle": []} if trace else None

    while x < L and steps < max_steps:
        x_prev, t_prev = x, t

        # 1. Section and throttle
        sec = min(max(math.floor(x / sec_len), 0), n_sec - 1)
        u = thr[sec]

        # 2. Engine speed
        wheel_rpm = v * 60.0 / car.TYRE_CIRCUMFERENCE
        ratio = car.GEAR_RATIOS[gear]
        rpm = wheel_rpm * ratio * car.FINAL_DRIVE

        # 3. Drive force at the wheel
        eff = float(car.efficiency(rpm))
        step_eff = eff * u                    # the step's "efficiency"
        force = float(car.torque(rpm)) * eff * u * ratio * car.FINAL_DRIVE / car.TYRE_RADIUS

        # 4. Resistance
        cell = terrain.cell(x)
        resistance = car.DRAG_K * (v * v) + terrain.rolling[cell] + terrain.slope[cell]

        # 5. Speed
        a = (force - resistance) / car.MASS
        v = v + a * dt
        if v < 0.0:
            v = 0.0

        # 6. Position
        dx = v * dt + 0.5 * a * dt * dt
        x = x + dx

        # 7. Energy
        de = force * dx
        energy = energy + de

        # 8. Downshift
        if gear > 0 and rpm < car.DOWNSHIFT_RPM:
            gear -= 1

        # 9. Upshift (kW x dt compared with J, as in the reference)
        if gear < car.TOP_GEAR:
            nxt = gear + 1
            n_ratio = car.GEAR_RATIOS[nxt]
            n_rpm = wheel_rpm * n_ratio * car.FINAL_DRIVE
            n_force = float(car.torque(n_rpm)) * step_eff * n_ratio * car.FINAL_DRIVE / car.TYRE_RADIUS
            if n_force - resistance > 0.0 and float(car.power_kw(n_rpm)) * dt < de:
                gear = nxt

        # 10. Time
        t = t + dt
        steps += 1
        if x < x_min:
            x_min = x
        if trace:
            log["x"].append(x)
            log["v"].append(v)
            log["t"].append(t)
            log["gear"].append(gear + 1)
            log["throttle"].append(u)

    finished = x >= L
    if finished and x > x_prev:
        tau = t_prev + dt * (L - x_prev) / (x - x_prev)
    elif finished:
        tau = t
    else:
        tau = t + (L - x) / max(v, 1e-3)     # rough extrapolation, only a guide
    if trace:
        log = {k: np.asarray(val) for k, val in log.items()}
    return SimResult(energy, t, steps, finished, tau, x_min, log)
