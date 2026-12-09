"""Run Doug's original university optimiser (investigation 2a.py) without editing it.

The script's own model and optimiser functions (simulate, gear checks, timeObjective) are executed
unchanged. Only its run-time settings are supplied here, as the bottom of the original file does:
journeyDistance, targetTime, segments, terrain, and the starting throttle guess.

Usage: python run_original.py ORIGINAL_SCRIPT OUT.json --target 160 --sections 1 2 4 8 16 [--terrain 1] [--distance 1609.344] [--guess scan|0.5]
"""
import argparse, json, sys, time
import numpy as np
from scipy.optimize import minimize

ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("out")
ap.add_argument("--distance", type=float, default=1609.344)
ap.add_argument("--target", type=float, default=160.0)
ap.add_argument("--sections", type=int, nargs="+", default=[1, 2, 4, 8, 16])
ap.add_argument("--terrain", default="1")
ap.add_argument("--as-written-penalty", action="store_true",
                help="keep the original's tuple return in scaling(); a crash then rejects the whole ratio vector")
ap.add_argument("--guess", default="scan", help="'scan' (constant throttle closest to the target) or a number, e.g. 0.5 as in the original")
a = ap.parse_args()

src = open(a.script, encoding="utf-8").read().replace("\r\n", "\n")
# keep everything above the script's own run block ("throttle1Guess = 0.5 / ratios = ...")
src = src.split("throttle1Guess = 0.5\nratios")[0].replace("print(help(terraChoice))", "")
# scaling() returns the tuple (1e10, None) for an out-of-range throttle, which scipy rejects with an
# error. By default, return the number 1e10 instead, as intended. This edits the text in memory only;
# the file itself is untouched.
TUPLE = "            return 1e10, None\n        _, totalTime"
if not a.as_written_penalty:
    assert src.count(TUPLE) == 1
    src = src.replace(TUPLE, "            return 1e10\n        _, totalTime")
ns = {"__name__": "original"}
exec(compile(src, a.script, "exec"), ns)
ns["terrain"], _ = ns["terraChoice"](a.terrain)
ns["journeyDistance"] = a.distance
ns["targetTime"] = a.target

calls = {"n": 0}
_sim = ns["simulate"]
def counted(th):
    calls["n"] += 1
    return _sim(th)
ns["simulate"] = counted

def set_sections(n):
    ns["segments"] = n
    ns["segmentDistance"] = a.distance / n

# Starting guess: the original hard-codes throttle1Guess = 0.5, which its inner Nelder-Mead cannot
# move far enough from at this target (see README). Use the constant throttle that meets the target.
if a.guess == "scan":
    set_sections(1)
    grid = np.round(np.arange(0.30, 0.995, 0.005), 3)
    times = [ns["simulate"](np.array([g]))[1] for g in grid]
    guess = float(grid[int(np.argmin(np.abs(np.array(times) - a.target)))])
else:
    guess = float(a.guess)

crashes = {"n": 0}
def objective(ratios):
    try:
        e, _ = ns["timeObjective"](np.asarray(ratios, float), guess)
    except (ValueError, TypeError):
        # timeObjective's inner scaling() returns a tuple when a throttle leaves (0.1, 1); scipy
        # rejects that. Score it as the original's own 1e10 penalty.
        crashes["n"] += 1
        e = 1e10
    return e

out = {"penalty_fix": not a.as_written_penalty, "script": a.script, "distance_m": a.distance, "target_s": a.target, "terrain": a.terrain,
       "start_guess": guess, "runs": []}
for n in a.sections:
    set_sections(n)
    calls["n"] = 0; crashes["n"] = 0; t0 = time.time()
    res = minimize(objective, np.ones(n), method="Nelder-Mead", options={"xatol": 1e-2, "fatol": 1000})
    try:
        e, thr = ns["timeObjective"](res.x, guess)
    except (ValueError, TypeError):
        e, thr = 1e10, None
    row = {"n_sections": n, "energy_J": e, "feasible": thr is not None,
           "throttles": None if thr is None else [float(x) for x in np.ravel(thr)],
           "time_s": None, "sim_calls": calls["n"], "penalty_crashes": crashes["n"],
           "runtime_s": time.time() - t0, "message": str(res.message), "outer_evals": int(res.nfev)}
    if thr is not None:
        set_sections(n)
        row["time_s"] = ns["simulate"](np.asarray(thr))[1]
    out["runs"].append(row)
    print(json.dumps({k: row[k] for k in ("n_sections", "energy_J", "time_s", "sim_calls", "runtime_s")}), flush=True)
    json.dump(out, open(a.out, "w"), indent=1)
