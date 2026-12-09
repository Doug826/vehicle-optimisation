"""Vectorised copy of the reference simulation.

Runs many throttle profiles in lock-step with numpy. Every arithmetic
operation is the same, in the same order, as ``vehopt.model.simulate``, so
the results are bit-for-bit identical (the tests check this). All profiles in
one call share N, the route and the course.

Cars that have arrived are dropped from the working arrays, so the cost per
step falls as the batch finishes.
"""
import math

import numpy as np

from . import car
from .terrain import Terrain


def simulate_batch(throttles, route_length, course="flat", terrain=None,
                   max_steps=200_000):
    """Simulate M profiles at once.

    throttles : array (M, N)
    Returns a dict of arrays of length M: energy, time, steps, finished,
    tau (continuous arrival time) and min_position.
    """
    U = np.atleast_2d(np.asarray(throttles, dtype=float))
    M, n_sec = U.shape
    L = float(route_length)
    if terrain is None:
        terrain = Terrain(course, L)
    sec_len = L / n_sec
    dt = car.DT
    ratios = car.GEAR_RATIOS
    fd = car.FINAL_DRIVE
    radius = car.TYRE_RADIUS
    circ = car.TYRE_CIRCUMFERENCE
    rolling = terrain.rolling
    slope = terrain.slope
    last_cell = terrain.n_cells - 1
    rpm_grid, torque_tab, power_tab = car.RPM_GRID, car.TORQUE_NM, car.POWER_KW

    # outputs
    out_energy = np.full(M, np.nan)
    out_time = np.full(M, np.nan)
    out_steps = np.zeros(M, dtype=np.int64)
    out_finished = np.zeros(M, dtype=bool)
    out_tau = np.full(M, np.nan)
    out_xmin = np.zeros(M)

    # working state for the cars still driving
    idx = np.arange(M)
    x = np.zeros(M)
    v = np.zeros(M)
    energy = np.zeros(M)
    gear = np.zeros(M, dtype=np.int64)
    xmin = np.zeros(M)
    Uw = U
    t = 0.0
    steps = 0

    flat_u = Uw.ravel()
    row_start = np.arange(M) * n_sec
    while idx.size and steps < max_steps:
        x_prev = x
        t_prev = t

        # 1. Section and throttle (floor, then clamp to the sections that exist)
        sec = np.minimum(np.maximum(np.floor(x / sec_len).astype(np.int64), 0), n_sec - 1)
        u = flat_u[row_start + sec]

        # 2. Engine speed
        wheel_rpm = v * 60.0 / circ
        ratio = ratios[gear]
        rpm = wheel_rpm * ratio * fd

        # 3. Drive force
        # same arithmetic as car.efficiency: np.round(rpm, -2) is rint(rpm / 100) * 100
        r = np.rint(rpm / 100.0) * 100.0
        eff = np.maximum(-2.2e-8 * r * r + 2.3e-4 * r + 0.18, 0.0)
        step_eff = eff * u
        force = np.interp(rpm, rpm_grid, torque_tab) * eff * u * ratio * fd / radius

        # 4. Resistance
        cell = np.minimum(np.maximum(np.floor(x / 10.0).astype(np.int64), 0), last_cell)
        resistance = car.DRAG_K * (v * v) + rolling[cell] + slope[cell]

        # 5. Speed
        a = (force - resistance) / car.MASS
        v = v + a * dt
        v = np.where(v < 0.0, 0.0, v)

        # 6. Position
        dx = v * dt + 0.5 * a * dt * dt
        x = x + dx

        # 7. Energy
        de = force * dx
        energy = energy + de

        # 8. Downshift
        gear = np.where((gear > 0) & (rpm < car.DOWNSHIFT_RPM), gear - 1, gear)

        # 9. Upshift
        can = gear < car.TOP_GEAR
        if can.any():
            nxt = np.minimum(gear + 1, car.TOP_GEAR)
            n_ratio = ratios[nxt]
            n_rpm = wheel_rpm * n_ratio * fd
            n_force = np.interp(n_rpm, rpm_grid, torque_tab) * step_eff * n_ratio * fd / radius
            up = can & (n_force - resistance > 0.0) & (np.interp(n_rpm, rpm_grid, power_tab) * dt < de)
            gear = np.where(up, nxt, gear)

        # 10. Time
        t = t + dt
        steps += 1
        xmin = np.minimum(xmin, x)

        done = x >= L
        if done.any():
            d = np.nonzero(done)[0]
            gi = idx[d]
            out_energy[gi] = energy[d]
            out_time[gi] = t
            out_steps[gi] = steps
            out_finished[gi] = True
            span = x[d] - x_prev[d]
            safe = np.where(span > 0, span, 1.0)
            out_tau[gi] = np.where(span > 0, t_prev + dt * (L - x_prev[d]) / safe, t)
            out_xmin[gi] = xmin[d]
            keep = ~done
            idx, x, v, energy, gear, xmin = idx[keep], x[keep], v[keep], energy[keep], gear[keep], xmin[keep]
            Uw = Uw[keep]
            flat_u = Uw.ravel()
            row_start = np.arange(idx.size) * n_sec

    if idx.size:   # hit the step cap
        out_energy[idx] = energy
        out_time[idx] = t
        out_steps[idx] = steps
        out_tau[idx] = t + (L - x) / np.maximum(v, 1e-3)
        out_xmin[idx] = xmin

    return {"energy": out_energy, "time": out_time, "steps": out_steps,
            "finished": out_finished, "tau": out_tau, "min_position": out_xmin}
