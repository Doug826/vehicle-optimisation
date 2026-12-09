"""Run everything in section 7 of the brief.

    python run.py                      # all runs, default settings
    python run.py --runs B C_160       # just some runs
    python run.py --jobs 2             # two runs at a time
    python run.py --terrain-lookup start-only --out results_start_only

Each run writes results/<run>/results.json, summary.md, summary.csv and plots,
and results/summary.md collects the tables.
"""

import argparse
import csv
import json
import os
import sys
import time
from multiprocessing import Pool

from carsim import make_course, simulate
from carsim.optimise import Optimiser, closest_constant_throttle, constant_reference
from carsim import plots

MILE = 1609.344
E_TARGET = 1100.0  # s, chosen for run E; see DECISIONS.md

RUNS = {
    "A": dict(route_length=1000.0, target=75.0, course="flat", Ns=[1, 2]),
    "B": dict(route_length=2000.0, target=200.0, course="flat", Ns=[1, 2, 4, 8]),
    "C_130": dict(route_length=MILE, target=130.0, course="flat", Ns=[1, 2, 4, 8, 16]),
    "C_160": dict(route_length=MILE, target=160.0, course="flat", Ns=[1, 2, 4, 8, 16]),
    "C_200": dict(route_length=MILE, target=200.0, course="flat", Ns=[1, 2, 4, 8, 16]),
    "D_uphill": dict(route_length=MILE, target=160.0, course="uphill", Ns=[1, 2, 4, 8]),
    "D_downhill": dict(route_length=MILE, target=160.0, course="downhill", Ns=[1, 2, 4, 8]),
    "E": dict(route_length=10000.0, target=E_TARGET, course="mixed", Ns=[1, 2, 4, 8]),
    # supplementary: the first target tried for E, kept to show how much the
    # outcome depends on the exact target on this course
    "E_1000": dict(route_length=10000.0, target=1000.0, course="mixed", Ns=[1, 2, 4, 8]),
}

# heaviest first, so two workers finish at about the same time
ORDER = ["E_1000", "E", "C_200", "C_160", "C_130", "B", "D_uphill", "D_downhill", "A"]


def run_block(cfg, grades, g, opts, log):
    opt = Optimiser(cfg["route_length"], grades, cfg["target"], g=g,
                    terrain_lookup=opts["terrain_lookup"], sim_kwargs=opts["sim_kwargs"])
    rows = []
    for n in cfg["Ns"]:
        row = opt.optimise(n)
        rows.append(row)
        log(f"  g={g:.3f} N={n:2d} hit={row['hit_target']} "
            f"E={row['energy_J']} t={row['journey_time_s']} sims={row['simulations']} "
            f"{row['runtime_s']:.1f}s")
    base = rows[0]["energy_J"] if rows[0]["hit_target"] else None
    for row in rows:
        if base is not None and row["hit_target"]:
            row["saving_pct"] = 100.0 * (1.0 - row["energy_J"] / base)
        else:
            row["saving_pct"] = None
    return {"g": g, "total_simulations": opt.sim_count, "results": rows}


def table_lines(block, label):
    out = [f"**{label}** (starting throttle g = {block['g']:.3f})", "",
           "| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |",
           "| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for r in block["results"]:
        e = f"{r['energy_J'] / 1000:.2f}" if r["energy_J"] is not None else "-"
        t = f"{r['journey_time_s']:.1f}" if r["journey_time_s"] is not None else "-"
        s = f"{r['saving_pct']:.2f}" if r["saving_pct"] is not None else "-"
        sr = r.get("saving_vs_reference_pct")
        sr = f"{sr:.2f}" if sr is not None else "-"
        out.append(f"| {r['N']} | {'yes' if r['hit_target'] else 'no'} | {e} | {t} | {s} | {sr} | "
                   f"{r['simulations']} | {r['runtime_s']:.1f} |")
    out.append("")
    return out


def do_run(args):
    name, opts = args
    cfg = RUNS[name]
    outdir = os.path.join(opts["out"], name)
    os.makedirs(outdir, exist_ok=True)
    lines = []

    def log(msg):
        lines.append(msg)
        print(f"[{name}] {msg}", flush=True)

    t0 = time.perf_counter()
    grades = make_course(cfg["course"], cfg["route_length"])
    settings = {
        "run": name, "route_length_m": cfg["route_length"], "target_s": cfg["target"],
        "course": cfg["course"], "Ns": cfg["Ns"], "dt_s": 0.1,
        "terrain_lookup": opts["terrain_lookup"], "default_g": opts["g"],
        "max_time_s": 10.0 * cfg["target"], **opts["sim_kwargs"],
    }
    out = {"settings": settings}
    log(f"start: {cfg}")
    out["default"] = run_block(cfg, grades, opts["g"], opts, log)
    out["default_hit_baseline"] = out["default"]["results"][0]["hit_target"]

    if not out["default_hit_baseline"]:
        log("inner search missed the target from the default g; scanning for a fallback g")
        g2, t2, nscan = closest_constant_throttle(
            cfg["route_length"], grades, cfg["target"],
            terrain_lookup=opts["terrain_lookup"], sim_kwargs=opts["sim_kwargs"])
        out["fallback_scan"] = {"range": [0.30, 0.99], "step": 0.005, "simulations": nscan,
                                "best_g": g2, "best_g_time_s": t2}
        if g2 is None:
            log("no constant throttle in the scan finished the route; no fallback run")
        else:
            log(f"fallback g = {g2} (constant-throttle time {t2:.1f} s)")
            out["fallback"] = run_block(cfg, grades, g2, opts, log)

    # best result across both blocks: the hit with the least energy
    ref = constant_reference(cfg["route_length"], grades, cfg["target"],
                             terrain_lookup=opts["terrain_lookup"], sim_kwargs=opts["sim_kwargs"])
    out["constant_reference"] = ref
    for key in ("default", "fallback"):
        if key in out:
            for r in out[key]["results"]:
                r["saving_vs_reference_pct"] = (
                    100.0 * (1.0 - r["energy_J"] / ref["energy_J"])
                    if (r["hit_target"] and ref["hits"]) else None)
    log(f"constant reference: {ref['hits']} hits"
        + (f", best {ref['best_throttle']} at {ref['energy_J']:.0f} J" if ref["hits"] else ""))

    best = None
    for key in ("default", "fallback"):
        if key in out:
            for r in out[key]["results"]:
                if r["hit_target"] and (best is None or r["energy_J"] < best[1]["energy_J"]):
                    best = (key, r)
    md = [f"# Run {name}", "",
          f"Route {cfg['route_length']:g} m, target {cfg['target']:g} s, course {cfg['course']}, "
          f"terrain lookup {opts['terrain_lookup']}.", ""]
    md += table_lines(out["default"], "Default starting throttle")
    if "fallback_scan" in out:
        fs = out["fallback_scan"]
        if fs["best_g"] is None:
            md += ["The inner search missed the target from g = 0.5, and no constant throttle "
                   "in 0.30-0.99 finished the route, so there is no fallback run.", ""]
        else:
            md += [f"The inner search missed the target from g = {opts['g']}. The constant "
                   f"throttle closest to the target is {fs['best_g']:.3f} "
                   f"({fs['best_g_time_s']:.1f} s, {fs['simulations']} scan simulations).", ""]
    if "fallback" in out:
        md += table_lines(out["fallback"], "Fallback starting throttle")
    if ref["hits"]:
        md += [f"Supplementary check (not the brief's method): a fine scan of constant throttles "
               f"(step {ref['step']}) found {ref['hits']} that finish within 0.1 s of the target; "
               f"the cheapest is {ref['best_throttle']:.4f} at {ref['energy_J'] / 1000:.2f} kJ. "
               f"The 'Saving vs scan (%)' column compares against that.", ""]
    else:
        md += [f"Supplementary check (not the brief's method): a fine scan of constant throttles "
               f"(step {ref['step']}) found none that finish within 0.1 s of the target.", ""]

    if best is not None:
        key, r = best
        out["best"] = {"block": key, "N": r["N"]}
        res = simulate(r["throttles"], cfg["route_length"], grades,
                       terrain_lookup=opts["terrain_lookup"], max_time=10.0 * cfg["target"],
                       record=True, **opts["sim_kwargs"])
        title = (f"Run {name}: N={r['N']} ({key} g), E={r['energy_J'] / 1000:.1f} kJ, "
                 f"t={res.time:.1f} s")
        plots.plot_throttle(os.path.join(outdir, "best_throttle_vs_position.png"),
                            r["throttles"], cfg["route_length"], grades, title)
        plots.plot_speed(os.path.join(outdir, "best_speed_vs_time.png"), res.trace, title)
        plots.plot_savings(os.path.join(outdir, "saving_vs_N.png"),
                           out[key]["results"], f"Run {name}: saving against N ({key} g)")
        md += [f"Best result: N = {r['N']} from the {key} block "
               f"(plots: best_throttle_vs_position.png, best_speed_vs_time.png).", ""]
    else:
        out["best"] = None
        md += ["No setting hit the target, so there is no best result to plot.", ""]

    out["total_runtime_s"] = round(time.perf_counter() - t0, 2)
    with open(os.path.join(outdir, "results.json"), "w") as f:
        json.dump(out, f, indent=2)
    with open(os.path.join(outdir, "summary.md"), "w") as f:
        f.write("\n".join(md))
    with open(os.path.join(outdir, "summary.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["block", "g", "N", "hit_target", "energy_J", "journey_time_s",
                    "saving_pct", "saving_vs_reference_pct", "simulations", "runtime_s"])
        for key in ("default", "fallback"):
            if key in out:
                for r in out[key]["results"]:
                    w.writerow([key, out[key]["g"], r["N"], r["hit_target"], r["energy_J"],
                                r["journey_time_s"], r["saving_pct"],
                                r.get("saving_vs_reference_pct"), r["simulations"],
                                r["runtime_s"]])
    with open(os.path.join(outdir, "log.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    return name, md


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--runs", nargs="*", default=None, help=f"subset of {list(RUNS)}")
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--g", type=float, default=0.5, help="starting throttle (default 0.5)")
    p.add_argument("--terrain-lookup", choices=["position", "start-only"], default="position")
    p.add_argument("--upshift-units", choices=["kw", "w"], default="kw",
                   help="fix switch: 'w' compares the upshift power in W, not kW")
    p.add_argument("--no-reverse", action="store_true",
                   help="fix switch: never let a step move the car backwards")
    p.add_argument("--out", default="results")
    a = p.parse_args(argv)

    names = a.runs or list(RUNS)
    for n in names:
        if n not in RUNS:
            sys.exit(f"unknown run {n}; choose from {list(RUNS)}")
    names = sorted(names, key=lambda n: ORDER.index(n))
    sim_kwargs = {}
    if a.upshift_units != "kw":
        sim_kwargs["upshift_units"] = a.upshift_units
    if a.no_reverse:
        sim_kwargs["no_reverse"] = True
    opts = {"g": a.g, "terrain_lookup": a.terrain_lookup, "out": a.out, "sim_kwargs": sim_kwargs}
    os.makedirs(a.out, exist_ok=True)

    jobs = [(n, opts) for n in names]
    if a.jobs > 1:
        with Pool(a.jobs) as pool:
            done = dict(pool.map(do_run, jobs, chunksize=1))
    else:
        done = dict(do_run(j) for j in jobs)

    order = [n for n in RUNS if n in done]
    with open(os.path.join(a.out, "summary.md"), "w") as f:
        f.write("# All runs\n\n")
        for n in order:
            f.write("\n".join(done[n]).replace(f"# Run {n}", f"## Run {n}") + "\n")


if __name__ == "__main__":
    main()
