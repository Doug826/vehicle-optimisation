"""Runs every v2 experiment and saves the results (python run.py compare)."""
from __future__ import annotations

import csv
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np

from . import compare as X
from .config import ROOT, Case

RESULTS = ROOT / "results" / "compare"


def versions() -> dict:
    import matplotlib, scipy
    out = {"python": sys.version.split()[0], "platform": platform.platform(), "numpy": np.__version__,
           "scipy": scipy.__version__, "matplotlib": matplotlib.__version__}
    try:
        import numba
        out["numba"] = numba.__version__
    except Exception:
        out["numba"] = None
    return out


def save(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)),
                    encoding="utf-8")


def save_csv(path: Path, rows: list[dict], cols: list[str] | None = None):
    path.parent.mkdir(parents=True, exist_ok=True)
    cols = cols or [k for k in rows[0] if not isinstance(rows[0][k], (list, dict))]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def reference_replay(cfg: dict) -> list:
    """Replay the saved reference case of the original method with the current simulator."""
    ref = ROOT / "results" / "reference-case"
    vec = json.loads((ref / "throttle_vectors.json").read_text(encoding="utf-8"))
    exp = json.loads((ref / "expected_results.json").read_text(encoding="utf-8"))
    rows = []
    for key, e in exp.items():
        route, which = key.split("/")
        vkey = f"{route}/constant" if which == "constant" else f"{route}/N{which.split('_N')[1]}"
        r = Case(cfg, route).run(vec[vkey])
        rows.append({"case": key, "time_s": r.time_s, "d_time_s": r.time_s - e["time_s"],
                     "energy_kJ": r.energy_J / 1e3, "d_energy_J": r.energy_J - e["energy_J"],
                     "d_finish_speed_m_s": r.finish_speed_m_s - e["finish_speed_m_s"],
                     "shifts": r.shifts, "saved_shifts": e["shifts"],
                     "match": bool(abs(r.energy_J - e["energy_J"]) < 1e-3 and abs(r.time_s - e["time_s"]) < 1e-9
                                   and r.shifts == e["shifts"])})
    return rows


def method_a_against_published(lad: dict) -> list:
    """Method A must reproduce the throttle vectors published in results/full."""
    f = ROOT / "results" / "full" / "throttle_vectors.json"
    if not f.exists():
        return []
    pub = json.loads(f.read_text(encoding="utf-8"))
    rows = []
    for route in lad:
        for r in lad[route]["A"]["records"]:
            p = pub.get(f"{route}/N{r['n_sections']}")
            if p is None or r["throttle"] is None:
                continue
            rows.append({"route": route, "n_sections": r["n_sections"],
                         "max_abs_throttle_difference": float(np.max(np.abs(np.array(p) - np.array(r["throttle"]))))})
    return rows


def compute(cfg: dict, mode: str, exp_path=None) -> Path:
    quick = mode == "quick"
    out = RESULTS / mode
    t_all = time.perf_counter()
    exp = X.load_experiment(Path(exp_path) if exp_path else None)
    if quick:
        exp["inner_comparison"].update(random_shapes=6, scan_points=150)
    workers = max(2, (os.cpu_count() or 4) - 1)
    meta = {"mode": mode, "versions": versions(), "experiment": exp,
            "optimiser_rules": {k: v for k, v in cfg["optimiser"].items() if k not in ("budgets", "shape_method")},
            "outer_evaluation_caps": cfg["optimiser"]["budgets"]["quick" if quick else "full"]}

    print("1/9 reference replay and constant-throttle baselines ...", flush=True)
    ref = reference_replay(cfg)
    save_csv(out / "reference_replay.csv", ref)
    meta["reference_parity"] = all(r["match"] for r in ref)
    if not meta["reference_parity"]:
        raise SystemExit("the saved reference case does not replay - resolve before comparing")
    routes = ["rolling"] if quick else exp["routes"]
    bases = {rt: X.baseline(cfg, rt) for rt in routes}
    save(out / "baselines.json", bases)

    print("2/9 methods A to D at every resolution ...", flush=True)
    lad = X.ladders(cfg, exp, bases, quick=quick, workers=workers)
    save(out / "ladders.json", lad)
    rows = [r for rt in lad for m in lad[rt] for r in lad[rt][m]["records"]]
    save_csv(out / "ladders.csv", rows)
    meta["method_A_against_published"] = method_a_against_published(lad) if not quick else []

    print("3/9 time-match solvers on identical shapes ...", flush=True)
    a_recs = {r["n_sections"]: r for r in lad["rolling"]["A"]["records"] if r["feasible"]}
    picks = [n for n in ((4, 2) if quick else (8, 16)) if n in a_recs]
    named = {"flat (constant shape)": np.ones(8)}
    for i, n in enumerate(picks):
        named[f"hill profile {i + 1} (A, N={n})"] = a_recs[n]["throttle"]
    inner = X.inner_comparison(cfg, exp, named)
    save(out / "inner_comparison.json", inner)
    save_csv(out / "inner_comparison.csv", inner["rows"])

    print("4/9 re-time finalists ...", flush=True)
    save_csv(out / "retimed_finalists.csv", X.retime_finalists(cfg, exp, lad))

    if not quick:
        print("5/9 other starting simplexes ...", flush=True)
        ms = X.multistart(cfg, exp, lad, bases, workers=workers)
        save(out / "multistart.json", ms)
        save_csv(out / "multistart.csv", ms)
        print("6/9 matched finishing speed ...", flush=True)
        fs = X.finish_speed(cfg, exp, bases)
        save(out / "finish_speed.json", fs)
        save_csv(out / "finish_speed.csv", fs)
        print("7/9 rule changes ...", flush=True)
        rc = X.rule_changes(cfg, exp, bases)
        save(out / "rule_changes.json", rc)
    print("8/9 time-step sensitivity ...", flush=True)
    profiles = {}
    for rt in routes:
        profiles[f"{rt}: constant"] = (rt, [bases[rt]["throttle"]])
        for label, methods in (("A best", "A"), ("v2 best", "BCD")):
            cand = [r for m in methods for r in lad[rt][m]["records"] if r["feasible"]]
            if cand:
                b = min(cand, key=lambda r: r["energy_kJ"])
                profiles[f"{rt}: {label} ({b['method']}, N={b['n_sections']})"] = (rt, b["throttle"])
    ts = X.time_step(cfg, exp, profiles)
    save(out / "time_step.json", ts)
    save_csv(out / "time_step.csv", ts)
    print("9/9 gear hunting ...", flush=True)
    save(out / "hunting.json", X.hunting(cfg, exp))
    meta["wall_s"] = time.perf_counter() - t_all
    save(out / "meta.json", meta)
    print(f"done in {meta['wall_s']:.0f} s -> {out}")
    return out
