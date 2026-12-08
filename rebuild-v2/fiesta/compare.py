"""v2 on the original optimiser's rules: methods A to D and the supporting experiments.

Every method uses the ratio method's rules from optimise.py unchanged:

* the outer Nelder-Mead varies each section's throttle as a ratio to the first section;
* the starting simplex is one seeded random perturbation per section, clipped to ratio_clip;
* the stopping rules are outer_xatol, outer_fatol_J, outer_maxiter and the evaluation cap;
* every throttle must lie strictly inside (throttle_min, throttle_max);
* an out-of-range throttle or a missed time window scores a flat PENALTY;
* the reported run is the converged ratios put through the time match.

What differs between methods (config/experiment.json):

  A  the original, exactly as optimise.py runs it;
  B  the time match is solved by bounded bisection instead of 1-D Nelder-Mead, to the
     original's inner tolerance, using the in-window run closest to the target;
  C  B, and each resolution starts from the coarser resolution's profile;
  D  C, but the time match stops at the first run inside the window (v2 as written).

Parallel work is started from functions in this module (Windows needs them importable).
"""
from __future__ import annotations

import json
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import minimize

from .config import ROOT, Case, SimResult
from .optimise import PENALTY, RatioSearch, constant_baseline
from .timematch import solve_bisection

EXPERIMENT = ROOT / "config" / "experiment.json"


def load_experiment(path=None) -> dict:
    return json.loads((path or EXPERIMENT).read_text(encoding="utf-8"))


def refine(v, factor: int = 2) -> np.ndarray:
    """Finer resolution: each equal-length section splits into identical children."""
    return np.repeat(np.asarray(v, float), factor)


def k_bounds(shape, lo: float, hi: float, margin: float):
    """Admissible scale interval for a max-normalised shape, or None if there is none.
    Every k * shape entry must lie strictly inside (lo, hi)."""
    smin = float(np.min(shape))
    if not np.isfinite(smin) or smin <= 0.0:
        return None
    k_lo, k_hi = lo / smin * (1 + margin) + margin, hi * (1 - margin)
    return (k_lo, k_hi) if k_lo < k_hi else None


def inner_options(exp: dict, mdef: dict) -> dict:
    opt = {k: v for k, v in exp["inner"].items() if not k.startswith("_")}
    for key in ("split", "accept_tol_s", "accept", "k_resolution"):
        if key in mdef:
            opt[key] = mdef[key]
    return opt


# ------------------------------------------------------------------ search
class Search(RatioSearch):
    """The ratio search with full accounting and a selectable time match.

    inner = "nelder-mead" leaves every decision to RatioSearch (method A).
    inner = "bisection" replaces `matched` and scores the matched run directly.
    """

    def __init__(self, case: Case, opt: dict, inner: str = "nelder-mead", inner_opt: dict | None = None,
                 feasible_fn=None, score=None, offset: int = 0):
        super().__init__(case, opt)
        self.inner_name, self.inner_opt = inner, inner_opt or {}
        self.feasible_fn, self.score = feasible_fn, score
        self.offset = offset                 # simulations already charged (inherited starts)
        self.best_seen: SimResult | None = None      # lowest-energy acceptable run seen anywhere
        self.first_feasible_at: int | None = None
        self.history: list = []              # (cumulative sims, best acceptable energy J)
        self.nominal: float | None = None    # last successful scale (bisection warm start)
        self.last_run: SimResult | None = None
        self.best_scored: tuple | None = None        # (objective, run) of the best scored shape

    # every whole-route simulation of the search goes through here
    def run(self, th) -> SimResult:
        self.sims += 1
        r = self.case.run(th)
        if self.case.feasible(r):
            self.feasible_runs += 1
        if self.feasible_fn(r) if self.feasible_fn else self.case.feasible(r):
            if self.first_feasible_at is None:
                self.first_feasible_at = self.offset + self.sims
            if self.best_seen is None or r.energy_J < self.best_seen.energy_J:
                self.best_seen = r
                self.history.append((self.offset + self.sims, r.energy_J))
        return r

    def simulate(self, th):
        r = self.run(th)
        return r.energy_J, (r.time_s if r.finished else self.case.cfg["simulation"]["max_time_s"])

    def _count(self, msg: str, unmatched: bool = False):
        self.inner["messages"][msg] = self.inner["messages"].get(msg, 0) + 1
        if unmatched:
            self.inner["unmatched"] += 1

    def matched(self, ratios, retry: bool):
        if self.inner_name != "bisection":
            return super().matched(ratios, retry)
        self.inner["calls"] += 1
        self.last_run = None
        ratios = np.asarray(ratios, float)
        if not np.all(np.isfinite(ratios)) or ratios[0] <= 0.0:
            self._count("no admissible throttle", True)
            return None, None
        adjusted = ratios / ratios[0]
        shape = adjusted / adjusted.max()
        kb = k_bounds(shape, self.lo, self.hi, self.inner_opt["bound_margin"])
        if kb is None:
            self._count("no admissible throttle", True)
            return None, None
        res = solve_bisection(self, shape, self.inner_opt, self.nominal, kb[0], kb[1])
        self.inner["nfev"] += res.sims
        self._count(res.message.split(":")[0].split(" (")[0], not res.found)
        if not res.found:
            return None, None
        self.nominal, self.last_run = res.k, res.run
        return res.run.throttle, res.k

    def energy_objective(self, ratios):
        if self.inner_name != "bisection":
            return super().energy_objective(ratios)
        th, _ = self.matched(ratios, False)
        if th is None:
            return PENALTY
        f = self.score(self.last_run) if self.score else self.last_run.energy_J
        if self.best_scored is None or f < self.best_scored[0]:
            self.best_scored = (f, self.last_run)
        return f


def start_simplex(x0: np.ndarray, rng, p: float, rlo: float, rhi: float) -> np.ndarray:
    """The original rule: the start plus, per section, one vertex with that section's ratio
    moved by a random amount in [-p, p] and clipped to [rlo, rhi]. For the flat start this
    is the simplex optimise.py builds."""
    simplex = [x0.copy()]
    for i in range(len(x0)):
        u = rng.uniform(-p, p)
        v = x0.copy()
        v[i] = min(max(v[i] + u, rlo), rhi)
        if abs(v[i] - x0[i]) < 1e-9:           # clipped back onto the start (inherited ratio at a limit)
            v[i] = min(max(x0[i] - abs(u), rlo), rhi) if x0[i] > rlo else x0[i] + abs(u)
        simplex.append(v)
    return np.array(simplex)


def run_search(case: Case, n: int, opt: dict, mdef: dict, inner_opt: dict, max_outer_evals: int,
               base_E: float | None = None, start: SimResult | None = None, seed: int | None = None,
               feasible_fn=None, score=None, offset: int = 0, nominal: float | None = None):
    """One outer search at n sections. Returns (record, reported run or None)."""
    s = Search(case, opt, mdef["inner"], inner_opt, feasible_fn, score, offset)
    s.nominal = nominal
    t0 = time.perf_counter()
    replay_ok = None
    if start is not None:                      # replay the inherited profile before improving it
        inherited = refine(start.throttle, n // len(start.throttle))
        r = s.run(inherited)
        replay_ok = bool(r.energy_J == start.energy_J and r.time_s == start.time_s and r.shifts == start.shifts)
        x0 = inherited / inherited[0]
        s.nominal = float(inherited.max())
    else:
        x0 = np.ones(n)
    seed = int(opt["simplex_seed"] if seed is None else seed)
    rlo, rhi = opt["ratio_clip"]
    simplex = start_simplex(x0, np.random.default_rng(seed + n), float(opt["outer_perturbation"]), rlo, rhi)
    res = minimize(s.energy_objective, x0, method="Nelder-Mead",
                   options={"initial_simplex": simplex, "xatol": opt["outer_xatol"],
                            "fatol": opt["outer_fatol_J"], "maxiter": opt["outer_maxiter"],
                            "maxfev": max_outer_evals})
    # The reported run is the converged ratios put through the time match.
    if s.inner_name == "bisection":
        # the best vertex's own time-matched run (the match is not repeated, so no extra calls)
        run = s.best_scored[1] if (res.fun < PENALTY and s.best_scored) else None
    else:
        th = s.matched(res.x, bool(opt.get("retry_inner_in_search", False)))[0] if res.fun < PENALTY else None
        run = case.run(th) if th is not None else None
    ok = run is not None and (feasible_fn(run) if feasible_fn else case.feasible(run))
    msg = str(res.message)
    b = s.best_seen
    rec = {
        "route": case.route, "n_sections": n, "seed": seed, "feasible": bool(ok),
        "energy_kJ": run.energy_J / 1e3 if ok else None,
        "saving_percent": 100 * (base_E - run.energy_J) / base_E if (ok and base_E) else None,
        "time_s": run.time_s if ok else None,
        "residual_s": run.time_s - case.target if ok else None,
        "finish_speed_m_s": run.finish_speed_m_s if ok else None,
        "shifts": run.shifts if ok else None,
        "sims": s.sims, "cumulative_sims": offset + s.sims,
        "first_feasible_at": s.first_feasible_at, "feasible_runs": s.feasible_runs,
        "shapes_scored": int(res.nfev), "outer_iterations": int(res.nit),
        "sims_per_shape": s.sims / max(int(res.nfev), 1),
        "inner_unmatched": s.inner["unmatched"], "inner_messages": s.inner["messages"],
        "outer_message": msg, "budget_limited": "Maximum" in msg,
        "wall_s": time.perf_counter() - t0, "inherited_replay_identical": replay_ok,
        "throttle": run.throttle.tolist() if ok else None,
        "ratios": np.asarray(res.x, float).tolist(),
        "best_seen_kJ": b.energy_J / 1e3 if b else None,
        "best_seen_saving_percent": 100 * (base_E - b.energy_J) / base_E if (b and base_E) else None,
        "history": s.history,
    }
    return rec, (run if ok else None)


def run_ladder(cfg: dict, exp: dict, method: str, route: str, counts: list[int], mode: str = "full",
               base_E: float | None = None, seed: int | None = None, opt_overrides: dict | None = None) -> list[dict]:
    """One method through the given resolutions on one route."""
    mdef = exp["methods"][method]
    opt = {**cfg["optimiser"], **(opt_overrides or {})}
    caps = {**opt["budgets"][mode], **exp.get("extra_outer_max_evals", {})}
    case = Case(cfg, route)
    inherit = mdef["start"] == "inherit"
    out, prev, charged = [], None, 0
    for n in counts:
        rec, run = run_search(case, n, opt, mdef, inner_options(exp, mdef), int(caps[str(n)]), base_E,
                              start=prev if inherit else None, seed=seed, offset=charged if inherit else 0)
        rec["method"] = method
        out.append(rec)
        if run is not None:
            prev = run
        charged += rec["sims"]
    return out


def baseline(cfg: dict, route: str) -> dict:
    """The time-matched constant throttle, from the original inner search (shared by all methods)."""
    case = Case(cfg, route)
    b = constant_baseline(case, cfg["optimiser"])
    if not b["feasible"]:
        raise RuntimeError(f"no in-window constant throttle on {route}")
    r = b["result"]
    return {"route": route, "throttle": float(r.throttle[0]), "energy_J": r.energy_J, "time_s": r.time_s,
            "finish_speed_m_s": r.finish_speed_m_s, "shifts": r.shifts, "sims": b["sim_calls"]}


# ------------------------------------------------------------------ parallel jobs
def _ladder_job(a):
    cfg, exp, method, route, counts, mode, base_E, over = a
    t0 = time.perf_counter()
    recs = run_ladder(cfg, exp, method, route, counts, mode, base_E, opt_overrides=over)
    return method, route, recs, time.perf_counter() - t0


def ladders(cfg, exp, bases, quick=False, workers=8) -> dict:
    """{route: {method: {"records": [...], "wall_s": s}}} for every method and route."""
    routes = ["rolling"] if quick else exp["routes"]
    counts = [1, 2, 4] if quick else exp["section_counts"]
    extra = [] if quick else exp["extra_section_counts_inherit"]
    mode = "quick" if quick else "full"
    jobs = [(cfg, exp, m, rt, counts + (extra if d["start"] == "inherit" else []), mode, bases[rt]["energy_J"], None)
            for rt in routes for m, d in exp["methods"].items()]
    out = {rt: {} for rt in routes}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for m, rt, recs, w in ex.map(_ladder_job, jobs):
            out[rt][m] = {"records": recs, "wall_s": w}
    return out


def rule_changes(cfg, exp, bases, workers=4) -> dict:
    """The same search with one rule changed. Not a like-for-like comparison with A to D."""
    names = list(exp["rule_changes"])
    jobs = []
    for name in names:
        d = exp["rule_changes"][name]
        counts = exp["section_counts"] + exp["extra_section_counts_inherit"]
        jobs += [(cfg, exp, d["method"], rt, counts, "full", bases[rt]["energy_J"], d["optimiser"])
                 for rt in exp["routes"]]
    out = {name: {} for name in names}
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(_ladder_job, jobs))
    i = 0
    for name in names:
        for rt in exp["routes"]:
            out[name][rt] = res[i][2]
            i += 1
    return out


def _multistart_job(a):
    cfg, exp, method, seed, n, route, inherited, base_E = a
    mdef = exp["methods"][method]
    case = Case(cfg, route)
    opt = cfg["optimiser"]
    start = case.run(inherited) if (mdef["start"] == "inherit" and inherited is not None) else None
    rec, _ = run_search(case, n, opt, mdef, inner_options(exp, mdef), int(opt["budgets"]["full"][str(n)]),
                        base_E, start=start, seed=seed)
    rec["method"] = method
    return {k: v for k, v in rec.items() if k != "history"}


def multistart(cfg, exp, lad, bases, workers=12) -> list:
    ms = exp["multistart"]
    n, route = ms["n_sections"], ms["route"]
    jobs = []
    for m, d in exp["methods"].items():
        inh = None
        if d["start"] == "inherit":
            prev = [r for r in lad[route][m]["records"] if r["n_sections"] == n // 2 and r["feasible"]]
            inh = prev[0]["throttle"] if prev else None
        jobs += [(cfg, exp, m, s, n, route, inh, bases[route]["energy_J"]) for s in ms["seeds"]]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(_multistart_job, jobs))


# ------------------------------------------------------------------ re-time finalists
def retime(case: Case, opt: dict, exp: dict, throttle) -> dict:
    """Re-time a profile's shape, inside the throttle limits, to the in-window run closest
    to the target at a fine scale resolution. Labelled re-timed wherever it is reported."""
    th = np.asarray(throttle, float)
    shape = th / th.max()
    io = inner_options(exp, {"accept": "closest", "k_resolution": exp["retime_k_resolution"]})
    io["bisect_max_sims"] = 200
    s = Search(case, opt, "bisection", io)
    kb = k_bounds(shape, s.lo, s.hi, io["bound_margin"])
    if kb is None:
        return {"found": False, "energy_kJ": None, "residual_s": None, "sims": 0, "message": "no admissible throttle"}
    r = solve_bisection(s, shape, io, float(th.max()), kb[0], kb[1])
    return {"found": r.found, "energy_kJ": r.run.energy_J / 1e3 if r.found else None,
            "residual_s": r.run.time_s - case.target if r.found else None, "sims": s.sims,
            "throttle": r.run.throttle.tolist() if r.found else None, "message": r.message}


def retime_finalists(cfg, exp, lad) -> list:
    rows = []
    for route, by_method in lad.items():
        case = Case(cfg, route)
        counts = sorted({r["n_sections"] for m in by_method for r in by_method[m]["records"]})
        for n in counts:
            sub = []
            for m in by_method:
                r = next((r for r in by_method[m]["records"] if r["n_sections"] == n and r["feasible"]), None)
                if r is None:
                    continue
                rt = retime(case, cfg["optimiser"], exp, r["throttle"])
                sub.append({"route": route, "n_sections": n, "method": m, "energy_kJ": r["energy_kJ"],
                            "residual_s": r["residual_s"], "retimed_energy_kJ": rt["energy_kJ"],
                            "retimed_residual_s": rt["residual_s"], "retime_message": rt["message"]})
            orig = [x["method"] for x in sorted(sub, key=lambda x: x["energy_kJ"])]
            ret = [x["method"] for x in sorted(sub, key=lambda x: (x["retimed_energy_kJ"] is None,
                                                                    x["retimed_energy_kJ"] or 0))]
            for x in sub:
                x["rank_original"] = orig.index(x["method"]) + 1
                x["rank_retimed"] = ret.index(x["method"]) + 1
            rows += sub
    return rows


# ------------------------------------------------------------------ matched finishing speed
def _finish_job(a):
    cfg, exp, n, base = a
    fs = exp["finish_speed"]
    case = Case(cfg, fs["route"])
    opt = cfg["optimiser"]
    vb, tol = base["finish_speed_m_s"], fs["tolerance_m_s"]

    def ok(r):
        return case.feasible(r) and abs(r.finish_speed_m_s - vb) <= tol + 1e-12

    def score(r):
        return r.energy_J + fs["penalty_J_per_m_s"] * max(0.0, abs(r.finish_speed_m_s - vb) - tol)

    mdef = {"inner": "bisection", "start": "flat", "accept": "closest"}
    rec, run = run_search(case, n, opt, mdef, inner_options(exp, mdef), int(opt["budgets"]["full"][str(n)]),
                          base["energy_J"], feasible_fn=ok, score=score, nominal=base["throttle"])
    kept = run is None or run.energy_J >= base["energy_J"]       # retain the baseline if nothing better
    return {"n_sections": n, "baseline_kJ": base["energy_J"] / 1e3, "baseline_finish_m_s": vb,
            "energy_kJ": base["energy_J"] / 1e3 if kept else run.energy_J / 1e3,
            "finish_m_s": vb if kept else run.finish_speed_m_s,
            "residual_s": base["time_s"] - case.target if kept else run.time_s - case.target,
            "saving_percent": 0.0 if kept else 100 * (base["energy_J"] - run.energy_J) / base["energy_J"],
            "kept_baseline": bool(kept), "best_seen_saving_percent": rec["best_seen_saving_percent"],
            "sims": rec["sims"], "outer_message": rec["outer_message"],
            "throttle": [base["throttle"]] * n if kept else run.throttle.tolist()}


def finish_speed(cfg, exp, bases, workers=4) -> list:
    fs = exp["finish_speed"]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(_finish_job, [(cfg, exp, n, bases[fs["route"]]) for n in fs["n_sections"]]))


# ------------------------------------------------------------------ inner solvers on identical shapes
def scan_scale(case: Case, shape, lo: float, n: int) -> list:
    """Arrival time against k over the whole admissible interval of a shape."""
    rows = []
    for k in np.linspace(lo / float(np.min(shape)) * 1.001, 0.999, n):
        r = case.run(k * shape)
        rows.append({"k": float(k), "status": r.status_name,
                     "time_s": r.time_s if r.finished else float("nan"),
                     "shifts": r.shifts, "energy_kJ": r.energy_J / 1e3})
    return rows


def inner_comparison(cfg, exp, named: dict) -> dict:
    """Each time-match solver on the same shapes, from a cold start, counting every simulation.
    `named` maps a label to a throttle vector; random admissible shapes are added."""
    ic = exp["inner_comparison"]
    case = Case(cfg, ic["route"])
    opt = cfg["optimiser"]
    shapes = {k: np.asarray(v, float) / np.max(v) for k, v in named.items()}
    rng = np.random.default_rng(ic["seed"])
    a, b = ic["random_shape_range"]
    for i in range(ic["random_shapes"]):
        n = int(rng.choice([4, 8, 16]))
        q = rng.uniform(a, b, n)
        shapes[f"random {i + 1:02d} (N={n})"] = q / q.max()
    solvers = {
        "A: Nelder-Mead, one start": ("nelder-mead", None, False),
        "A: Nelder-Mead with retries": ("nelder-mead", None, True),
        "B: bisection, closest to target": ("bisection", inner_options(exp, exp["methods"]["B"]), False),
        "D: bisection, first in window": ("bisection", inner_options(exp, exp["methods"]["D"]), False),
    }
    rows = []
    for name, shape in shapes.items():
        for sname, (inner, io, retry) in solvers.items():
            s = Search(case, opt, inner, io)
            t0 = time.perf_counter()
            th, _ = s.matched(shape / shape[0], retry)
            r = case.run(th) if th is not None else None
            rows.append({"shape": name, "solver": sname, "found": th is not None, "sims": s.sims,
                         "residual_s": r.time_s - case.target if r else None,
                         "energy_kJ": r.energy_J / 1e3 if r else None,
                         "k": float(np.max(th)) if th is not None else None,
                         "wall_ms": 1e3 * (time.perf_counter() - t0),
                         "outcome": "; ".join(f"{k} x{v}" for k, v in s.inner["messages"].items()),
                         "named": name in named})
    scans = {name: scan_scale(case, shapes[name], opt["throttle_min"], ic["scan_points"]) for name in named}
    return {"rows": rows, "scans": scans}


# ------------------------------------------------------------------ time-step sensitivity
def gear_change_locations(d: dict) -> list:
    g = d["gear"]
    idx = np.nonzero(np.diff(g) != 0)[0] + 1
    return [(float(d["x_m"][i]), int(g[i - 1]), int(g[i])) for i in idx]


def time_step(cfg, exp, profiles: dict) -> list:
    """Replay stored profiles at finer physics steps; controller period and forecast fixed in seconds."""
    ts = exp["time_step"]
    rows = []
    for name, (route, vec) in profiles.items():
        ref_shifts = None
        for dt in ts["dt_s"]:
            case = Case(cfg, route, {"simulation.dt_s": dt, "controller.update_period_s": ts["update_period_s"],
                                     "controller.horizon_s": ts["horizon_s"]})
            r = case.run(vec, record=True)
            shifts = gear_change_locations(r.trace_dict())
            if ref_shifts is None:
                ref_shifts = shifts
            row = {"profile": name, "route": route, "dt_s": dt, "status": r.status_name, "time_s": r.time_s,
                   "time_error_s": r.time_s - case.target, "in_window": case.feasible(r),
                   "energy_kJ": r.energy_J / 1e3, "finish_speed_m_s": r.finish_speed_m_s, "shifts": r.shifts,
                   "shift_x_m": [round(s[0], 1) for s in shifts],
                   "max_shift_move_m": (max(abs(a[0] - b[0]) for a, b in zip(shifts, ref_shifts))
                                        if len(shifts) == len(ref_shifts) and shifts else None),
                   "same_shift_sequence": [s[1:] for s in shifts] == [s[1:] for s in ref_shifts]}
            if not case.feasible(r):
                rt = retime(case, cfg["optimiser"], exp, vec)
                row.update(retimed_found=rt["found"], retimed_energy_kJ=rt["energy_kJ"],
                           retimed_residual_s=rt["residual_s"], retimed_sims=rt["sims"])
            rows.append(row)
    return rows


# ------------------------------------------------------------------ gear hunting
def rapid_reversals(gears: np.ndarray, t: np.ndarray, window_s: float) -> int:
    """Count shifts that are undone (opposite direction) within window_s."""
    idx = np.nonzero(np.diff(gears) != 0)[0] + 1
    n = 0
    for a, b in zip(idx, idx[1:]):
        if np.sign(gears[a] - gears[a - 1]) != np.sign(gears[b] - gears[b - 1]) and t[b] - t[a] <= window_s:
            n += 1
    return n


def hunting(cfg, exp) -> dict:
    h = exp["hunting"]
    out = {}
    for on in (True, False):
        case = Case(cfg, h["route"], {"controller.upshift_check_enabled": on})
        r = case.run([h["throttle"]], record=True)
        d = r.trace_dict()
        climb = d["grade_percent"] > 0
        out["enabled" if on else "disabled"] = {
            "trace": {k: d[k] for k in ("t_s", "gear", "v_m_s", "grade_percent", "fc_up_dv_m_s")},
            "shifts": r.shifts,
            "rapid_reversals": rapid_reversals(d["gear"][climb], d["t_s"][climb], h["reversal_window_s"]),
            "shifts_on_climb": int(np.sum(np.diff(d["gear"][climb]) != 0)),
            "time_s": r.time_s, "energy_kJ": r.energy_J / 1e3}
    return out
