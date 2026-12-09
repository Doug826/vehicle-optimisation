"""Two-level Nelder-Mead optimiser (brief section 5).

Inner search: one scale factor s so that throttles r * s * g hit the target time.
Outer search: the N section ratios r that give the least energy.
"""

import time as _time

import numpy as np
from scipy.optimize import minimize

from .simulate import simulate

PENALTY = 1e10
TIME_TOL = 0.1      # s; journey time must be within this of the target
FLOAT_SLACK = 1e-9  # allowance for the float error of adding 0.1 s many times
THROTTLE_MIN = 0.1  # throttles must be strictly inside (0.1, 1)
THROTTLE_MAX = 1.0

INNER_OPTIONS = {"xatol": 0.01, "fatol": 0.01}
OUTER_OPTIONS = {"xatol": 0.01, "fatol": 1000.0}


def throttles_ok(thr):
    thr = np.asarray(thr, dtype=float)
    return bool(np.all(thr > THROTTLE_MIN) and np.all(thr < THROTTLE_MAX))


class Optimiser:
    """Holds the problem settings and counts every simulation call."""

    def __init__(self, route_length, grades, target, *, g=0.5,
                 terrain_lookup="position", max_time=None, sim_kwargs=None):
        self.route_length = float(route_length)
        self.grades = np.asarray(grades, dtype=float)
        self.target = float(target)
        self.g = float(g)
        self.terrain_lookup = terrain_lookup
        # A car that stalls (or rolls backwards) never finishes, so every
        # simulation is cut off here; see DECISIONS.md.
        self.max_time = float(max_time) if max_time is not None else 10.0 * self.target
        self.sim_kwargs = dict(sim_kwargs or {})
        self.sim_count = 0

    # -- simulation -------------------------------------------------------
    def simulate(self, throttles, record=False):
        self.sim_count += 1
        return simulate(throttles, self.route_length, self.grades,
                        terrain_lookup=self.terrain_lookup,
                        max_time=self.max_time, record=record, **self.sim_kwargs)

    # -- inner search -----------------------------------------------------
    def inner(self, ratios):
        """Scale the ratios to hit the target time.

        Returns (score, throttles, sim_result). score is the energy, or
        PENALTY if the target could not be hit with legal throttles.
        """
        r = np.asarray(ratios, dtype=float)
        g = self.g
        seen = {}

        def objective(sv):
            s = float(sv[0])
            thr = r * s * g
            if np.any(thr >= THROTTLE_MAX) or np.any(thr <= THROTTLE_MIN):
                return PENALTY
            res = self.simulate(thr)
            seen[s] = res
            return abs(res.time - self.target)

        opt = minimize(objective, x0=np.array([1.0]), method="Nelder-Mead",
                       options=INNER_OPTIONS)
        s = float(opt.x[0])
        thr = r * s * g
        if not throttles_ok(thr):
            return PENALTY, thr, None
        res = seen.get(s)
        if res is None:            # not expected: NM returns an evaluated vertex
            res = self.simulate(thr)
        if (not res.finished) or abs(res.time - self.target) > TIME_TOL + FLOAT_SLACK:
            return PENALTY, thr, res
        return res.energy, thr, res

    # -- outer search -----------------------------------------------------
    def optimise(self, n_sections):
        """Least-energy throttles for N sections. N = 1 is the baseline."""
        start_count = self.sim_count
        t0 = _time.perf_counter()
        best = {"score": np.inf, "thr": None, "res": None, "ratios": None}

        def outer_objective(rv):
            score, thr, res = self.inner(rv)
            if score < best["score"]:
                best.update(score=score, thr=thr, res=res, ratios=np.array(rv, dtype=float))
            return score

        info = {}
        if n_sections == 1:
            # The baseline: one ratio of 1, scaled by the inner search alone.
            outer_objective(np.ones(1))
            info["outer_iterations"] = 0
            info["outer_evaluations"] = 1
        else:
            opt = minimize(outer_objective, x0=np.ones(n_sections), method="Nelder-Mead",
                           options=OUTER_OPTIONS)
            info["outer_iterations"] = int(opt.nit)
            info["outer_evaluations"] = int(opt.nfev)
            info["outer_message"] = str(opt.message)
            info["outer_fun"] = float(opt.fun)

        hit = bool(best["score"] < PENALTY)
        res = best["res"]
        out = {
            "N": int(n_sections),
            "hit_target": hit,
            "energy_J": float(res.energy) if (hit and res is not None) else None,
            "journey_time_s": round(float(res.time), 6) if res is not None else None,
            "throttles": [float(v) for v in best["thr"]] if best["thr"] is not None else None,
            "ratios": [float(v) for v in best["ratios"]] if best["ratios"] is not None else None,
            "simulations": int(self.sim_count - start_count),
            "runtime_s": round(_time.perf_counter() - t0, 3),
        }
        out.update(info)
        return out


def closest_constant_throttle(route_length, grades, target, *, terrain_lookup="position",
                              max_time=None, sim_kwargs=None, lo=0.30, hi=0.99, step=0.005):
    """Scan constant throttles lo..hi and return the one whose time is nearest the target.

    Returns (throttle, journey_time, simulations). Ties go to the lower throttle.
    """
    max_time = 10.0 * target if max_time is None else max_time
    n = int(round((hi - lo) / step)) + 1
    best = (np.inf, None, None)
    for i in range(n):
        thr = round(lo + i * step, 6)
        res = simulate([thr], route_length, grades, terrain_lookup=terrain_lookup,
                       max_time=max_time, **(sim_kwargs or {}))
        err = abs(res.time - target) if res.finished else np.inf
        if err < best[0]:
            best = (err, thr, res.time)
    return best[1], best[2], n


def constant_reference(route_length, grades, target, *, terrain_lookup="position",
                       max_time=None, sim_kwargs=None, step=0.0005):
    """Supplementary check, not part of the brief's method: scan constant throttles
    across (0.1, 1) finely and keep those whose time is within 0.1 s of the target.

    Returns a dict with the number of hits and the lowest-energy hit, so a saving
    can still be quoted when the brief's N = 1 baseline misses the target.
    """
    max_time = 10.0 * target if max_time is None else max_time
    n = int(round((THROTTLE_MAX - THROTTLE_MIN) / step)) - 1
    hits = []
    for i in range(1, n + 1):
        thr = round(THROTTLE_MIN + i * step, 6)
        res = simulate([thr], route_length, grades, terrain_lookup=terrain_lookup,
                       max_time=max_time, **(sim_kwargs or {}))
        if res.finished and abs(res.time - target) <= TIME_TOL + FLOAT_SLACK:
            hits.append((res.energy, thr, res.time))
    out = {"step": step, "simulations": n, "hits": len(hits)}
    if hits:
        e, thr, t = min(hits)
        out.update(best_throttle=thr, energy_J=e, journey_time_s=round(t, 6),
                   hit_throttles=[h[1] for h in sorted(hits, key=lambda h: h[1])])
    return out
