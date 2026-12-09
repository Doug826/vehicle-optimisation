"""One simulation of the car over a route (brief section 4).

The loop is written with plain Python floats and pre-computed per-cell sin/cos
values, because it runs tens of thousands of times per optimisation. None of
that changes the arithmetic the brief describes.
"""

import math
from dataclasses import dataclass, field

from . import vehicle as V
from .terrain import CELL

DT = 0.1

TERRAIN_LOOKUPS = ("position", "start-only")
UPSHIFT_UNITS = ("kw", "w")


@dataclass
class SimResult:
    energy: float            # J, sum of drive force x step distance
    time: float              # s, time after the last step
    finished: bool           # False if max_time was reached first
    steps: int
    trace: dict = field(default=None, repr=False)


def simulate(throttles, route_length, grades, *, dt=DT, terrain_lookup="position",
             max_time=3600.0, v0=0.0, record=False, upshift_units="kw",
             no_reverse=False):
    """Drive the route with one constant throttle per equal-length section.

    throttles      : sequence of N section throttles
    route_length   : metres
    grades         : grade per 10 m cell
    terrain_lookup : "position" (default) or "start-only" (cell 0 on every step)
    max_time       : stop and report finished=False if the clock reaches this
    v0             : starting speed (0 in every brief run; used by a test)
    record         : keep a per-step trace for plotting
    upshift_units  : "kw" (default, as the brief) or "w" (fix switch: power in W)
    no_reverse     : fix switch; never let a step move the car backwards
    """
    if terrain_lookup not in TERRAIN_LOOKUPS:
        raise ValueError(f"terrain_lookup must be one of {TERRAIN_LOOKUPS}")
    if upshift_units not in UPSHIFT_UNITS:
        raise ValueError(f"upshift_units must be one of {UPSHIFT_UNITS}")

    thr = [float(t) for t in throttles]
    n = len(thr)
    sec_len = route_length / n

    m = V.MASS
    mg = m * V.G
    k_drag = 0.5 * V.RHO * V.CD * V.AREA
    crr = V.CRR
    fd = V.FINAL_DRIVE
    r_tyre = V.TYRE_RADIUS
    to_rpm = 60.0 / V.TYRE_CIRCUMFERENCE
    ratios = V.GEAR_RATIOS
    top = len(ratios) - 1
    torque = V.torque
    power = V.power_kw
    eff_of = V.efficiency
    p_scale = 1.0 if upshift_units == "kw" else 1000.0

    # per-cell slope terms; theta = atan(grade)
    sin_c = []
    cos_c = []
    for gr in grades:
        th = math.atan(float(gr))
        sin_c.append(math.sin(th))
        cos_c.append(math.cos(th))
    last_cell = len(sin_c) - 1
    start_only = terrain_lookup == "start-only"

    max_steps = int(round(max_time / dt))
    half_dt2 = 0.5 * dt * dt

    x = 0.0
    v = float(v0)
    t = 0.0
    gear = 0           # index into ratios; 0 is 1st gear
    energy = 0.0
    steps = 0

    if record:
        tr = {k: [] for k in ("t", "x", "v", "gear", "throttle", "rpm", "force")}

    while x < route_length:
        if steps >= max_steps:
            break
        # 1. section and throttle (clamped at both ends, see DECISIONS.md)
        s = int(math.floor(x / sec_len))
        if s > n - 1:
            s = n - 1
        elif s < 0:
            s = 0
        throttle = thr[s]

        # 2. engine speed
        wheel_rpm = v * to_rpm
        ratio = ratios[gear]
        rpm = wheel_rpm * ratio * fd

        # 3. drive force
        step_eff = eff_of(rpm) * throttle
        force = torque(rpm) * step_eff * ratio * fd / r_tyre

        # 4. resistance
        if start_only:
            c = 0
        else:
            c = int(math.floor(x / CELL))
            if c > last_cell:
                c = last_cell
            elif c < 0:
                c = 0
        resist = k_drag * v * v + crr * mg * cos_c[c] + mg * sin_c[c]

        if record:
            tr["t"].append(t)
            tr["x"].append(x)
            tr["v"].append(v)
            tr["gear"].append(gear + 1)
            tr["throttle"].append(throttle)
            tr["rpm"].append(rpm)
            tr["force"].append(force)

        # 5. speed
        a = (force - resist) / m
        v += a * dt
        if v < 0.0:
            v = 0.0

        # 6. position (uses the new speed, as the brief says)
        dx = v * dt + a * half_dt2
        if no_reverse and dx < 0.0:
            dx = 0.0
        x += dx

        # 7. energy
        de = force * dx
        energy += de

        # 8. downshift
        if gear > 0 and rpm < 700.0:
            gear -= 1

        # 9. upshift, checking the gear above the one after step 8
        if gear < top:
            nr = ratios[gear + 1]
            n_rpm = wheel_rpm * nr * fd
            n_force = torque(n_rpm) * step_eff * nr * fd / r_tyre
            if n_force - resist > 0.0 and power(n_rpm) * p_scale * dt < de:
                gear += 1

        # 10. time
        t += dt
        steps += 1

    res = SimResult(energy=energy, time=t, finished=x >= route_length, steps=steps)
    if record:
        tr["t"].append(t)
        tr["x"].append(x)
        tr["v"].append(v)
        tr["gear"].append(gear + 1)
        tr["throttle"].append(tr["throttle"][-1] if tr["throttle"] else thr[0])
        tr["rpm"].append(tr["rpm"][-1] if tr["rpm"] else 0.0)
        tr["force"].append(tr["force"][-1] if tr["force"] else 0.0)
        res.trace = tr
    return res
