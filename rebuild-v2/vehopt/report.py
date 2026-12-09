"""Running a spec, checking the answers, and writing JSON, tables and plots."""
import json
import os
import time

import numpy as np

from . import optimise
from .model import simulate
from .problem import Problem, WINDOW

BASELINE_METHOD = (
    f"Best of {optimise.SCAN_POINTS} evenly spaced constant throttles in (0.1, 1), "
    f"then {optimise.ZOOM_LEVELS} rounds of zooming in on the {optimise.ZOOM_KEEP} best "
    f"candidates (ranked by energy plus a penalty for missing the window) with "
    f"{optimise.ZOOM_POINTS} points each. Every candidate is simulated exactly."
)


def verify(route_length, target, course, throttles, energy=None):
    """Re-simulate with the plain scalar reference model and check everything."""
    u = np.asarray(throttles, dtype=float)
    r = simulate(u, route_length, course)
    out = {
        "finished": bool(r.finished),
        "met_target": bool(r.finished and abs(r.time - target) <= WINDOW),
        "within_limits": bool(np.all((u > 0.1) & (u < 1.0))),
        "no_rollback": bool(r.min_position >= 0.0),
        "reference_energy_J": float(r.energy),
        "reference_time_s": float(r.time),
    }
    if energy is not None:
        out["energy_rel_diff"] = float(abs(r.energy - energy) / abs(r.energy))
    out["ok"] = bool(out["met_target"] and out["within_limits"] and out["no_rollback"]
                 and out.get("energy_rel_diff", 0.0) <= 1e-12)
    return out


def run_spec(spec, seed=0, log=print):
    """Optimise every N of one run and return a JSON-ready dict."""
    t0 = time.time()
    log(f"[{spec.name}] {spec.route_length} m, target {spec.target} s, {spec.course}, N={list(spec.ns)}")
    results = optimise.solve_chain(spec.route_length, spec.target, spec.course, spec.ns,
                                   seed=seed, log=lambda s: log(f"[{spec.name}]{s}"))
    wall = time.time() - t0
    p = Problem(spec.route_length, spec.target, spec.course, 1)
    base = results[0]
    rows = []
    for res in results:
        row = {"N": res.n, "energy_J": res.energy, "time_s": res.time, "steps": res.steps,
               "throttles": None if res.throttles is None else [float(v) for v in res.throttles],
               "simulations": res.n_sims, "wall_s": res.wall}
        if res.throttles is not None:
            v = verify(spec.route_length, spec.target, spec.course, res.throttles, res.energy)
            row.update({"met_target": v["met_target"], "within_limits": v["within_limits"],
                        "no_rollback": v["no_rollback"], "verified": v["ok"],
                        "reference_energy_J": v["reference_energy_J"]})
            row["saving"] = 1.0 - res.energy / base.energy if np.isfinite(base.energy) else None
        else:
            row.update({"met_target": False, "within_limits": None, "verified": False, "saving": None})
        rows.append(row)
    return {
        "run": spec.name,
        "settings": {
            "route_length_m": spec.route_length, "target_s": spec.target, "course": spec.course,
            "N": list(spec.ns), "window_s": WINDOW,
            "allowed_step_counts": [int(k) for k in p.feasible_steps],
            "seed": seed, "optimiser": optimiser_settings(),
        },
        "baseline": {"throttle": rows[0]["throttles"][0] if rows[0]["throttles"] else None,
                     "energy_J": base.energy, "time_s": base.time, "method": BASELINE_METHOD},
        "results": rows,
        "wall_s": wall,
    }


def optimiser_settings():
    names = ["SCAN_POINTS", "ZOOM_LEVELS", "ZOOM_KEEP", "ZOOM_POINTS", "PENALTY_PER_SECOND",
             "POP", "SIGMAS", "GLOBAL_SIGMAS", "STALE_GENS", "ROUNDS_BASE", "ROUNDS_PER_DIM",
             "TAU_SCALE", "TAU_AIM_GAP", "MU_MIN", "MU_MAX", "PROJECT_EVERY", "PROJ_WIDTH",
             "PROJ_POINTS", "PROJ_LEVELS"]
    from . import problem
    d = {k: getattr(optimise, k) for k in names}
    d.update({"LO": problem.LO, "HI": problem.HI, "STEP_MARGIN": problem.STEP_MARGIN})
    return d


def write_json(data, folder):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{data['run']}.json")
    with open(path, "w") as fh:
        json.dump(data, fh, indent=1)
    return path


def summary_table(all_data, total_wall=None):
    lines = []
    for d in all_data:
        b = d["baseline"]
        lines.append(f"### Run {d['run']} ({d['settings']['route_length_m']} m, "
                     f"{d['settings']['target_s']} s, {d['settings']['course']})")
        lines.append("")
        lines.append(f"Baseline: constant throttle {b['throttle']:.6f}, "
                     f"energy {b['energy_J'] / 1000:.3f} kJ, time {b['time_s']:.1f} s")
        lines.append("")
        lines.append("| N | Energy (kJ) | Saving (%) | Time (s) | Met target | Simulations | Wall (s) |")
        lines.append("| ---: | ---: | ---: | ---: | :---: | ---: | ---: |")
        for r in d["results"]:
            sav = "" if r["saving"] is None else f"{100 * r['saving']:.2f}"
            lines.append(f"| {r['N']} | {r['energy_J'] / 1000:.3f} | {sav} | {r['time_s']:.1f} | "
                         f"{'yes' if r['verified'] else 'NO'} | {r['simulations']:,} | {r['wall_s']:.1f} |")
        lines.append(f"\nRun wall time {d['wall_s']:.1f} s\n")
    if total_wall is not None:
        lines.append(f"**Total wall time for the full set: {total_wall:.1f} s "
                     f"({total_wall / 60:.1f} min)**")
    return "\n".join(lines)


def plots(all_data, folder):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    os.makedirs(folder, exist_ok=True)
    paths = []
    for d in all_data:
        s = d["settings"]
        ok = [r for r in d["results"] if r["verified"]]
        if not ok:
            continue
        best = min(ok, key=lambda r: (r["energy_J"], r["N"]))
        u = np.array(best["throttles"])
        tr = simulate(u, s["route_length_m"], s["course"], trace=True).trace
        L = s["route_length_m"]
        edges = np.linspace(0, L, len(u) + 1)
        base_u = d["baseline"]["throttle"]
        base_tr = simulate([base_u], L, s["course"], trace=True).trace

        fig, ax = plt.subplots(2, 1, figsize=(8, 7))
        ax[0].stairs(u, edges, baseline=None, color="C0", lw=2, label=f"best (N = {best['N']})")
        ax[0].hlines(base_u, 0, L, color="C1", ls="--", label="baseline (N = 1)")
        ax[0].set_xlabel("position (m)")
        ax[0].set_ylabel("throttle")
        ax[0].set_ylim(0, 1.05)
        ax[0].legend(loc="upper right")
        ax[0].set_title(f"Run {d['run']}: {best['energy_J'] / 1000:.1f} kJ vs baseline "
                        f"{d['baseline']['energy_J'] / 1000:.1f} kJ ({100 * best['saving']:.1f}% saving)")
        ax[1].plot(tr["t"], tr["v"], color="C0", label=f"best (N = {best['N']})")
        ax[1].plot(base_tr["t"], base_tr["v"], color="C1", ls="--", label="baseline")
        ax[1].set_xlabel("time (s)")
        ax[1].set_ylabel("speed (m/s)")
        ax[1].legend(loc="upper right")
        fig.tight_layout()
        p = os.path.join(folder, f"{d['run']}_best.png")
        fig.savefig(p, dpi=110)
        plt.close(fig)
        paths.append(p)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    for d in all_data:
        rs = [r for r in d["results"] if r["saving"] is not None]
        ax.plot([r["N"] for r in rs], [100 * r["saving"] for r in rs], marker="o", label=d["run"])
    ax.set_xscale("log", base=2)
    ax.set_xlabel("number of sections N")
    ax.set_ylabel("saving against baseline (%)")
    ax.set_title("Energy saving against N")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    p = os.path.join(folder, "saving_vs_N.png")
    fig.savefig(p, dpi=110)
    plt.close(fig)
    paths.append(p)
    return paths
