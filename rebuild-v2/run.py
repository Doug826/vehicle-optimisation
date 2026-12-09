"""Run the whole brief, or a single route.

    python run.py                       # every run in brief section 6 (2 processes)
    python run.py --runs B,C130         # a subset
    python run.py --route 1609.344 --target 200 --course flat --n 8
                                        # one route; N = 1, 2, 4 and 8 are solved
                                        # (a coarser N that divides N warm-starts it)

Results go to results/: one JSON per run, summary.md and plots.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
import sys
import time

from vehopt import report
from vehopt.runs import RUNS, BY_NAME, RunSpec

HERE = os.path.dirname(os.path.abspath(__file__))


def _log(msg):
    print(msg, flush=True)


def _work(args):
    spec, seed = args
    return report.run_spec(spec, seed=seed, log=_log)


def chain_for(n):
    """1, 2, 4, ... below n (those that divide n), then n itself."""
    out, k = [1], 2
    while k < n:
        if n % k == 0:
            out.append(k)
        k *= 2
    if n > 1:
        out.append(n)
    return tuple(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", help="comma-separated run names (default: all)")
    ap.add_argument("--route", type=float, help="route length (m) for a single run")
    ap.add_argument("--target", type=float, help="target time (s) for a single run")
    ap.add_argument("--course", default="flat", choices=["flat", "downhill", "uphill", "mixed"])
    ap.add_argument("--n", type=int, default=1, help="number of sections for a single run")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=os.path.join(HERE, "results"))
    a = ap.parse_args(argv)

    if a.route is not None or a.target is not None:
        if a.route is None or a.target is None:
            ap.error("--route and --target go together")
        specs = [RunSpec(f"single_{a.course}_{a.route:g}m_{a.target:g}s_N{a.n}",
                         a.route, a.target, a.course, chain_for(a.n))]
    elif a.runs:
        specs = [BY_NAME[s.strip()] for s in a.runs.split(",")]
    else:
        specs = list(RUNS)

    # Longest first so the two processes finish at about the same time.
    cost = {"E": 0, "U": 1}
    order = sorted(specs, key=lambda s: cost.get(s.name, 2))
    t0 = time.time()
    if a.workers > 1 and len(order) > 1:
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            done = list(ex.map(_work, [(s, a.seed) for s in order]))
    else:
        done = [_work((s, a.seed)) for s in order]
    total = time.time() - t0

    by_name = {d["run"]: d for d in done}
    data = [by_name[s.name] for s in specs]
    os.makedirs(a.out, exist_ok=True)
    for d in data:
        report.write_json(d, a.out)
    table = report.summary_table(data, total)
    with open(os.path.join(a.out, "summary.md"), "w") as fh:
        fh.write("# Results\n\n" + table + "\n")
    with open(os.path.join(a.out, "timing.json"), "w") as fh:
        json.dump({"total_wall_s": total, "workers": a.workers,
                   "runs": {d["run"]: d["wall_s"] for d in data}}, fh, indent=1)
    report.plots(data, os.path.join(a.out, "plots"))
    print(table)
    bad = [(d["run"], r["N"]) for d in data for r in d["results"] if not r["verified"]]
    if bad:
        print("NOT VERIFIED:", bad)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
