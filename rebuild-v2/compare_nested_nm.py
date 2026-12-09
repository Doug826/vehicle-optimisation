"""Re-create the nested Nelder-Mead method described in brief section 5 and
run it on the same model, so the two methods can be compared like for like.

This is my reading of the description, not the original code:

* inner: Nelder-Mead over a scale s (start 1.0, xatol = fatol = 0.01)
  minimising |time - target| for throttles r * s * 0.5, scoring 1e10 if a
  throttle leaves (0.1, 1);
* the inner result is scored 1e10 if its time is more than 0.1 s out,
  otherwise it is the energy;
* outer: Nelder-Mead over the ratios r from all ones (xatol = 0.01,
  fatol = 1000 J) minimising that score.

Every simulation goes through the plain reference model, one at a time, as
the original would. Usage:

    python compare_nested_nm.py B C200 U      # runs to compare (default: all)
    python compare_nested_nm.py E:4           # run E only up to N = 4

Results go to results/nested_nm/.
"""
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import minimize

from vehopt.model import simulate
from vehopt.runs import BY_NAME, RUNS
from vehopt.terrain import Terrain

BIG = 1e10


def nested_nm(route_length, target, course, n):
    terrain = Terrain(course, route_length)
    count = [0]
    cap = int(target * 10) + 2000

    def sim(u):
        count[0] += 1
        return simulate(u, route_length, course, terrain=terrain, max_steps=cap)

    def inner(r):
        def miss(s):
            u = np.asarray(r) * s[0] * 0.5
            if np.any(u <= 0.1) or np.any(u >= 1.0):
                return BIG
            res = sim(u)
            return abs(res.time - target) if res.finished else BIG
        out = minimize(miss, [1.0], method="Nelder-Mead", options={"xatol": 0.01, "fatol": 0.01})
        u = np.asarray(r) * out.x[0] * 0.5
        if out.fun > 0.1 or np.any(u <= 0.1) or np.any(u >= 1.0):
            return BIG, u
        res = sim(u)
        return res.energy, u

    best = {"e": np.inf, "u": None}

    def outer(r):
        e, u = inner(r)
        if e < best["e"]:
            best.update(e=e, u=u)
        return e

    t0 = time.time()
    minimize(outer, np.ones(n), method="Nelder-Mead", options={"xatol": 0.01, "fatol": 1000.0})
    return best["e"], best["u"], count[0], time.time() - t0


def main(names):
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "nested_nm")
    os.makedirs(out_dir, exist_ok=True)
    for item in names:
        name, _, max_n = item.partition(":")
        spec = BY_NAME[name]
        rows = []
        for n in spec.ns:
            if max_n and n > int(max_n):
                break
            e, u, sims, wall = nested_nm(spec.route_length, spec.target, spec.course, n)
            ok = u is not None and np.isfinite(e) and e < BIG
            if ok:
                r = simulate(u, spec.route_length, spec.course)
                ok = r.finished and abs(r.time - spec.target) <= 0.1 and r.energy == e
            rows.append({"N": n, "energy_J": float(e) if ok else None, "met_target": bool(ok),
                         "throttles": None if u is None else [float(v) for v in u],
                         "simulations": sims, "wall_s": wall})
            print(f"{name} N={n}: E={e if ok else float('nan'):.1f} J  met={ok}  sims={sims}  {wall:.1f}s",
                  flush=True)
        with open(os.path.join(out_dir, f"{name}.json"), "w") as fh:
            json.dump({"run": name, "results": rows}, fh, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:] or [r.name for r in RUNS])
