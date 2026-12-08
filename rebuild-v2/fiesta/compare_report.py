"""Figures and REPORT.md for a saved comparison (python run.py compare-report)."""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np

from .config import Case

# categorical palette in fixed order; grey = constant baseline (not a series slot)
BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"
INK, INK2, MUTED, GRID, SURF, TERRAIN = "#0b0b0b", "#52514e", "#8a8984", "#e6e5e1", "#fcfcfb", "#b9b7ae"
MCOL = {"A": BLUE, "B": ORANGE, "C": AQUA, "D": YELLOW}
SHORT = {"A": "A: original", "B": "B: bisection", "C": "C: B + coarser profile as start",
         "D": "D: C + first run in the window"}
STYLE = {
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
    "axes.spines.right": False, "font.size": 9, "axes.titlesize": 10, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "legend.frameon": False, "lines.linewidth": 1.6,
}


def _load(p: Path, name):
    f = p / name
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def _title(fig, text, sub=None):
    fig.suptitle(text, x=0.01, ha="left", fontsize=12, fontweight="bold")
    if sub:
        fig.text(0.01, 0.935, sub, fontsize=8.5, color=INK2)


def elevation(case, x):
    rise = case.seg_len * np.sin(np.arctan(case.grades / 100))
    z = np.concatenate([[0], np.cumsum(rise)])
    i = np.clip((x // case.seg_len).astype(int), 0, len(case.grades) - 1)
    return z[i] + (x - i * case.seg_len) * np.sin(np.arctan(case.grades[i] / 100))


def _best(recs, methods):
    cand = [r for r in recs if r["method"] in methods and r["feasible"]]
    return min(cand, key=lambda r: r["energy_kJ"]) if cand else None


# ------------------------------------------------------------------ figure 1
def fig_overlay(cfg, route, base, recs, path):
    case = Case(cfg, route)
    a, v2 = _best(recs, "A"), _best(recs, "BCD")
    runs = [("constant throttle (baseline)", "constant", [base["throttle"]], MUTED, 1.3)]
    if a:
        runs.append((f"A, the original (N={a['n_sections']})", "A", a["throttle"], BLUE, 1.3))
    if v2:
        runs.append((f"best of B, C, D: method {v2['method']}, N={v2['n_sections']}", v2["method"],
                     v2["throttle"], MCOL[v2["method"]], 1.8))
    short = [r[1] for r in runs]
    traces = [(lab, case.run(th, record=True), col, lw) for lab, _, th, col, lw in runs]
    fig, axs = plt.subplots(5, 1, figsize=(11, 10.5), sharex=True,
                            gridspec_kw={"height_ratios": [0.7, 0.9, 0.7, 1.1, 1.1], "hspace": 0.15})
    xs = np.linspace(0, case.length, 600)
    k = case.cfg["routes"][route].get("steep_approach_segment_index")
    if k is not None:
        for ax in axs:
            ax.axvspan(k * case.seg_len, (k + 1) * case.seg_len, color="#f3ecdf", lw=0, zorder=0)
    z = elevation(case, xs)
    axs[0].fill_between(xs, z, z.min() - 1, color=TERRAIN, lw=0)
    for i, g in enumerate(case.grades):
        xm = (i + 0.5) * case.seg_len
        axs[0].text(xm, elevation(case, np.array([xm]))[0] + 0.8, f"{g:+.0f}%", ha="center", fontsize=7.5, color=INK2)
    for idx, (lab, r, col, lw) in enumerate(traces):
        d = r.trace_dict()
        x = d["x_m"]
        axs[1].step(x[:-1], d["throttle"][:-1], where="post", color=col, lw=lw)
        axs[2].step(x, d["gear"], where="post", color=col, lw=lw)
        axs[3].plot(x, d["v_m_s"] * 3.6, color=col, lw=lw)
        axs[4].plot(x, d["energy_J"] / 1e3, color=col, lw=lw, label=lab)
        axs[4].annotate(f"{r.energy_J / 1e3:.0f} kJ", (x[-1], d["energy_J"][-1] / 1e3),
                        xytext=(4, [0, 7, -7][idx]), textcoords="offset points", va="center", fontsize=8)
    axs[1].axhline(cfg["optimiser"]["throttle_min"], color=INK2, lw=0.6, ls=":")
    axs[1].text(0, cfg["optimiser"]["throttle_min"] + 0.02, " lowest throttle allowed", fontsize=7.5, color=INK2)
    axs[1].set_ylim(0, 1)
    for ax, lab in zip(axs, ["elevation (m)", "throttle", "gear", "speed (km/h)", "shaft energy (kJ)"]):
        ax.set_ylabel(lab, rotation=0, ha="right", va="center", fontsize=8.5)
    axs[2].set_yticks([1, 2, 3, 4, 5])
    axs[4].set_xlabel("distance (m)")
    axs[4].legend(loc="upper left", fontsize=8.5)
    bE = base["energy_J"]
    sub = "Saving vs constant: " + ", ".join(
        f"{sh} {100 * (bE - r.energy_J) / bE:.1f}%" for sh, (_, r, _, _) in zip(short[1:], traces[1:]))
    _title(fig, f"{route.capitalize()} mile: terrain, throttle, gear, speed and shaft energy against distance",
           sub + (".  Shaded: steep +6% section." if k is not None else "."))
    fig.subplots_adjust(left=0.13, right=0.94, top=0.92, bottom=0.05)
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ------------------------------------------------------------------ figure 2
def fig_progress(by_method, base_E, route, path):
    counts = sorted({r["n_sections"] for m in by_method for r in by_method[m]["records"]})
    counts = [n for n in counts if n > 1]
    cols = min(len(counts), 3)
    rows_ = math.ceil(len(counts) / cols)
    fig, axs = plt.subplots(rows_, cols, figsize=(4.3 * cols, 3.2 * rows_ + 0.9), squeeze=False)
    top = 0.0
    for ax, n in zip(axs.ravel(), counts):
        for m in sorted(by_method):
            rec = next((r for r in by_method[m]["records"] if r["n_sections"] == n), None)
            if rec is None or not rec["history"]:
                continue
            h = np.array(rec["history"])
            xs = np.concatenate([h[:, 0], [rec["cumulative_sims"]]])
            ys = 100 * (base_E - np.concatenate([h[:, 1], [h[-1, 1]]])) / base_E
            top = max(top, ys.max())
            ax.step(xs, ys, where="post", color=MCOL[m], label=m)
            ax.plot(xs[0], ys[0], "o", color=MCOL[m], ms=4)
        ax.set_title(f"N = {n}")
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(matplotlib.ticker.LogFormatterSciNotation(labelOnlyBase=True))
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xlabel("cumulative whole-route simulations")
    for ax in axs.ravel()[:len(counts)]:
        ax.set_ylim(-1.5, top + 2)                 # one shared scale so panels compare honestly
    for ax in axs.ravel()[len(counts):]:
        ax.axis("off")
    for ax in axs[:, 0]:
        ax.set_ylabel("best in-window saving seen (%)")
    h_, l_ = axs[0, 0].get_legend_handles_labels()
    fig.legend(h_, [SHORT[m] for m in l_], loc="lower center", ncol=4, fontsize=8.5, bbox_to_anchor=(0.5, 0.0))
    _title(fig, f"{route.capitalize()} mile: best saving reached against simulations spent",
           "Dot = first run inside the time window. C and D are charged for every coarser solve, so their "
           "curves start to the right. Higher is better.")
    fig.tight_layout(rect=(0, 0.06, 1, 0.92))
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ------------------------------------------------------------------ inner solver figures
def fig_scans(inner, path, target, tol):
    names = list(inner["scans"])
    fig, axs = plt.subplots(2, len(names), figsize=(4.4 * len(names), 6.2), sharex="col", squeeze=False,
                            gridspec_kw={"height_ratios": [2, 1]})
    for j, name in enumerate(names):
        s = inner["scans"][name]
        k = np.array([p["k"] for p in s])
        t = np.array([p["time_s"] if p["time_s"] is not None else np.nan for p in s], float)
        sh = np.array([p["shifts"] for p in s])
        fin = np.isfinite(t)
        ax = axs[0, j]
        ax.axhspan(target - tol, target + tol, color=ORANGE, alpha=0.25, lw=0)
        ax.axhline(target, color=ORANGE, lw=0.8)
        ax.plot(k[fin], t[fin], ".", ms=2.5, color=BLUE)
        ax.plot(k[~fin], np.full((~fin).sum(), 245), "x", ms=4, color=INK2)
        ax.set_ylim(60, 250)
        ax.set_title(name, fontsize=9)
        for i in np.nonzero(np.abs(np.diff(t)) > 2.0)[0]:
            if fin[i] and fin[i + 1]:
                ax.axvline(k[i], color=GRID, lw=0.8)
        axs[1, j].step(k, sh, where="mid", color=AQUA, lw=1.2)
        axs[1, j].yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
        axs[1, j].set_xlabel("largest section throttle k")
        near = fin & (np.abs(t - target) < 6)
        if near.sum() > 3:
            ins = ax.inset_axes([0.55, 0.52, 0.4, 0.4])
            ins.axhspan(target - tol, target + tol, color=ORANGE, alpha=0.25, lw=0)
            ins.plot(k[near], t[near], ".-", ms=3, lw=0.6, color=BLUE)
            ins.tick_params(labelsize=7)
            ins.set_title(f"near {target:.0f} s", fontsize=7, fontweight="normal")
    axs[0, 0].set_ylabel("arrival time (s)")
    axs[1, 0].set_ylabel("gear changes")
    _title(fig, "Time match: arrival time against throttle for three fixed shapes",
           f"Band = {target:.0f} +/- {tol} s. Each shape is scanned over the throttles the limits allow. "
           "Steps in the gear-change count line up with jumps in arrival time. x = never arrives.")
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def fig_inner_cost(inner, path):
    rows = inner["rows"]
    solvers = list(dict.fromkeys(r["solver"] for r in rows))
    cols = [BLUE, MAGENTA, ORANGE, YELLOW]
    fig, ax = plt.subplots(figsize=(9.5, 3.8))
    rng = np.random.default_rng(0)
    xmax = max(r["sims"] for r in rows)
    for i, (s, c) in enumerate(zip(solvers, cols)):
        sub = [r for r in rows if r["solver"] == s]
        sims = np.array([r["sims"] for r in sub])
        ok = np.array([r["found"] for r in sub])
        y = i + rng.uniform(-0.18, 0.18, len(sims))
        ax.scatter(sims[ok], y[ok], s=18, color=c, lw=0, alpha=0.8)
        ax.scatter(sims[~ok], y[~ok], s=30, marker="x", color=INK2)
        ax.text(xmax * 1.5, i, f"median {np.median(sims):.0f} sims, matched {ok.sum()}/{len(ok)}",
                va="center", fontsize=8)
    ax.set_yticks(range(len(solvers)), solvers)
    ax.set_xscale("log")
    ax.set_xlabel("whole-route simulations to time-match one shape (log)")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0.8, xmax * 40)
    ax.set_title("Time-match solvers on identical shapes (x = no match found)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ------------------------------------------------------------------ resolution, multistart, dt, hunting
def fig_resolution(lad, path):
    routes = list(lad)
    fig, axs = plt.subplots(2, len(routes), figsize=(6 * len(routes), 7), squeeze=False)
    for j, rt in enumerate(routes):
        for m in sorted(lad[rt]):
            recs = [r for r in lad[rt][m]["records"] if r["feasible"]]
            n = [r["n_sections"] for r in recs]
            axs[0, j].plot(n, [r["saving_percent"] for r in recs], "o-", color=MCOL[m], ms=5, label=SHORT[m])
            axs[1, j].plot(n, [r["cumulative_sims"] for r in recs], "o-", color=MCOL[m], ms=5)
        for ax in axs[:, j]:
            ax.set_xscale("log", base=2)
            ax.set_xticks([1, 2, 4, 8, 16, 32], ["1", "2", "4", "8", "16", "32"])
            ax.set_xlabel("throttle sections")
        axs[0, j].set_ylim(-1, None)
        axs[1, j].set_yscale("log")
        axs[0, j].set_title(f"{rt.capitalize()} mile: saving by resolution")
        axs[1, j].set_title(f"{rt.capitalize()} mile: simulations (C, D include coarser solves)")
    axs[0, 0].set_ylabel("saving against constant throttle (%)")
    axs[1, 0].set_ylabel("cumulative simulations")
    axs[0, 0].legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def fig_multistart(ms, exp, path):
    methods = sorted({r["method"] for r in ms})
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    for i, m in enumerate(methods):
        s = [r["saving_percent"] for r in ms if r["method"] == m and r["saving_percent"] is not None]
        ax.scatter(s, np.full(len(s), i), s=40, color=MCOL[m], edgecolor=SURF, lw=1.2, zorder=3)
        if s:
            ax.plot([min(s), max(s)], [i, i], color=GRID, lw=3, zorder=1)
            ax.annotate(f"{min(s):.1f} to {max(s):.1f}%", (max(s), i), xytext=(8, 0),
                        textcoords="offset points", va="center", fontsize=8)
    ax.set_yticks(range(len(methods)), [SHORT[m] for m in methods])
    ax.grid(axis="y", visible=False)
    ax.margins(x=0.25)
    mm = exp["multistart"]
    ax.set_xlabel(f"saving (%), {mm['route']} mile, {mm['n_sections']} sections, {len(mm['seeds'])} seeds")
    ax.set_title("How much the result depends on the random starting simplex")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def fig_time_step(ts, tol, path):
    profiles = list(dict.fromkeys(r["profile"] for r in ts))
    routes = list(dict.fromkeys(r["route"] for r in ts))
    fig, axs = plt.subplots(1, len(routes), figsize=(6 * len(routes), 3.8), squeeze=False, sharey=True)
    for ax, rt in zip(axs[0], routes):
        ax.axhspan(-tol, tol, color=ORANGE, alpha=0.2, lw=0)
        for p, c in zip([p for p in profiles if p.startswith(rt + ":")], [MUTED, BLUE, AQUA]):
            sub = [r for r in ts if r["profile"] == p]
            ax.plot([r["dt_s"] for r in sub], [r["time_error_s"] for r in sub], "o-", color=c,
                    label=p.split(": ", 1)[1])
        ax.set_xscale("log")
        ax.set_xticks([0.025, 0.05, 0.1], ["0.025", "0.05", "0.1"])
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xlabel("physics step (s)")
        ax.set_title(f"{rt.capitalize()} mile")
        ax.legend(fontsize=8)
    axs[0, 0].set_ylabel("arrival time error (s)")
    _title(fig, "Replaying stored profiles at finer physics steps",
           f"Band = +/-{tol} s window. Controller update 0.1 s and forecast 1.0 s held fixed.")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def fig_hunting(hu, exp, path):
    fig, axs = plt.subplots(3, 1, figsize=(11, 7), sharex=True)
    w = exp["hunting"]["reversal_window_s"]
    for key, c, lw in (("disabled", ORANGE, 0.8), ("enabled", BLUE, 2.0)):
        d = {k: np.array([np.nan if x is None else x for x in v], float) for k, v in hu[key]["trace"].items()}
        t = d["t_s"]
        axs[0].step(t, d["gear"], where="post", color=c, lw=lw,
                    label=f"upshift margin {key}: {hu[key]['shifts_on_climb']} shifts on the climb, "
                          f"{hu[key]['rapid_reversals']} reversed within {w:g} s")
        axs[1].plot(t, d["fc_up_dv_m_s"], color=c, lw=0.8)
        axs[2].plot(t, d["v_m_s"] * 3.6, color=c, lw=lw)
    axs[1].axhline(0.10, color=INK2, lw=0.8)
    axs[1].text(0, 0.12, " +0.10 m/s upshift reserve", fontsize=7.5, color=INK2)
    axs[0].set_ylabel("gear")
    axs[1].set_ylabel("forecast speed change\nif upshifting (m/s)")
    axs[2].set_ylabel("speed (km/h)")
    axs[2].set_xlabel("time (s)")
    axs[0].legend(fontsize=8, loc="lower left")
    _title(fig, f"Steep climb at constant throttle {exp['hunting']['throttle']:.2f}: 3rd/4th shift decisions")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ------------------------------------------------------------------ report
def _fmt(v, nd=2):
    if v is None or v == "":
        return "-"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, float):
        return "-" if math.isnan(v) else f"{v:.{nd}f}"
    return str(v)


def table(rows, cols, heads=None, nd=2):
    heads = heads or cols
    out = ["| " + " | ".join(heads) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(_fmt(r.get(c), nd) for c in cols) + " |")
    return "\n".join(out)


def headline_rows(lad) -> list:
    rows = []
    for rt in lad:
        counts = sorted({r["n_sections"] for m in lad[rt] for r in lad[rt][m]["records"]})
        for n in counts:
            row = {"route": rt, "n_sections": n}
            for m in sorted(lad[rt]):
                r = next((r for r in lad[rt][m]["records"] if r["n_sections"] == n), None)
                row[f"{m}_saving"] = r["saving_percent"] if r and r["feasible"] else None
                row[f"{m}_sims"] = r["cumulative_sims"] if r else None
            rows.append(row)
    return rows


def build(cfg: dict, path: Path):
    with plt.rc_context(STYLE):
        _build(cfg, path)


def _build(cfg: dict, path: Path):
    fig_dir = path / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    meta, bases, lad = _load(path, "meta.json"), _load(path, "baselines.json"), _load(path, "ladders.json")
    inner, ms, fs = _load(path, "inner_comparison.json"), _load(path, "multistart.json"), _load(path, "finish_speed.json")
    rc, ts, hu = _load(path, "rule_changes.json"), _load(path, "time_step.json"), _load(path, "hunting.json")
    exp = meta["experiment"]
    sim, opt = cfg["simulation"], cfg["optimiser"]
    target, tol = sim["target_time_s"], sim["time_tolerance_s"]
    m_kg = cfg["vehicle"]["mass_kg"]
    routes = list(lad)
    allrecs = {rt: [r for m in lad[rt] for r in lad[rt][m]["records"]] for rt in routes}
    for rt in routes:
        fig_overlay(cfg, rt, bases[rt], allrecs[rt], fig_dir / f"1_overlay_{rt}.png")
        fig_progress(lad[rt], bases[rt]["energy_J"], rt, fig_dir / f"2_energy_vs_calls_{rt}.png")
    fig_scans(inner, fig_dir / "3_inner_scans.png", target, tol)
    fig_inner_cost(inner, fig_dir / "4_inner_cost.png")
    fig_resolution(lad, fig_dir / "5_resolution.png")
    if ms:
        fig_multistart(ms, exp, fig_dir / "6_multistart.png")
    fig_time_step(ts, tol, fig_dir / "7_time_step.png")
    fig_hunting(hu, exp, fig_dir / "8_gear_hunting.png")

    L = [f"# v2 comparison ({path.name})", "",
         "Reconstruction on substitute inputs (calibrated Fiesta 1.25 82 PS). Every method obeys the original "
         f"optimiser's rules: throttle ratios to the first section, every throttle strictly between "
         f"{opt['throttle_min']} and {opt['throttle_max']}, a flat penalty for a missed time window, "
         f"{target:.0f} +/- {tol} s, free finishing speed unless stated. Savings are against the time-matched "
         "constant throttle.", "",
         "| Method | Time match | Start at each resolution |", "|---|---|---|",
         "| A | 1-D Nelder-Mead (the original, unchanged) | flat profile |",
         "| B | bisection, in-window run closest to the target | flat profile |",
         "| C | as B | the coarser resolution's profile |",
         "| D | bisection, first run inside the window | the coarser resolution's profile |", "",
         f"![overlay](figures/1_overlay_{routes[0]}.png)", "",
         f"![progress](figures/2_energy_vs_calls_{routes[0]}.png)", ""]
    for rt in routes:
        b = bases[rt]
        L += [f"Constant-throttle baseline, {rt}: throttle {b['throttle']:.4f}, {b['energy_J'] / 1e3:.1f} kJ, "
              f"{b['time_s']:.3f} s, finish {b['finish_speed_m_s']:.2f} m/s "
              f"(1/2 m v^2 = {0.5 * m_kg * b['finish_speed_m_s'] ** 2 / 1e3:.1f} kJ), "
              f"{b['sims']} simulations to find.", ""]
    methods = sorted(next(iter(lad.values())))
    L += ["## Saving and cost by resolution", "",
          "Saving in percent; simulations are cumulative (C and D include every coarser solve).", "",
          table(headline_rows(lad), ["route", "n_sections"] + [f"{m}_saving" for m in methods]
                + [f"{m}_sims" for m in methods],
                ["course", "N"] + [f"{m} saving %" for m in methods] + [f"{m} sims" for m in methods]), ""]
    for rt in routes:
        for r in allrecs[rt]:
            r["ke_finish_kJ"] = 0.5 * m_kg * r["finish_speed_m_s"] ** 2 / 1e3 if r["feasible"] else None
        rows = sorted(allrecs[rt], key=lambda r: (r["n_sections"], r["method"]))
        L += [f"## Full results, {rt} mile", "",
              table(rows, ["method", "n_sections", "energy_kJ", "saving_percent", "residual_s", "finish_speed_m_s",
                           "ke_finish_kJ", "shifts", "sims", "cumulative_sims", "first_feasible_at",
                           "shapes_scored", "sims_per_shape", "wall_s", "budget_limited", "best_seen_saving_percent"],
                    ["method", "N", "energy kJ", "saving %", "time error s", "finish m/s", "1/2mv^2 kJ", "shifts",
                     "sims", "sims (cum.)", "first in-window run at", "shapes scored", "sims per shape", "wall s",
                     "stopped on a limit", "best run seen, saving %"]), ""]
        if rt != routes[0]:
            L += [f"![overlay](figures/1_overlay_{rt}.png)", "", f"![progress](figures/2_energy_vs_calls_{rt}.png)", ""]
    L += ["\"Stopped on a limit\" means the outer search hit its iteration or evaluation cap before converging. "
          "\"Best run seen\" is the lowest-energy in-window run met anywhere in the search; the reported run "
          "follows the original rule (the converged ratios through the time match).", "",
          "## Time-match solvers on identical shapes", "", "![scans](figures/3_inner_scans.png)", "",
          "![cost](figures/4_inner_cost.png)", ""]
    summ = []
    for s in dict.fromkeys(r["solver"] for r in inner["rows"]):
        sub = [r for r in inner["rows"] if r["solver"] == s]
        summ.append({"solver": s, "shapes": len(sub), "found": sum(r["found"] for r in sub),
                     "median_sims": float(np.median([r["sims"] for r in sub])),
                     "mean_sims": float(np.mean([r["sims"] for r in sub])),
                     "max_sims": max(r["sims"] for r in sub)})
    L += [table(summ, ["solver", "shapes", "found", "median_sims", "mean_sims", "max_sims"],
                ["solver", "shapes", "matched", "median sims", "mean sims", "max sims"], nd=1), "",
          table([r for r in inner["rows"] if r["named"]],
                ["shape", "solver", "found", "sims", "residual_s", "energy_kJ", "outcome"],
                ["shape", "solver", "matched", "sims", "time error s", "energy kJ", "outcome"]), "",
          "## Resolution", "", "![resolution](figures/5_resolution.png)", ""]
    retimed = path / "retimed_finalists.csv"
    if retimed.exists():
        rt_rows = list(csv.DictReader(open(retimed, encoding="utf-8")))
        for r in rt_rows:
            for k in ("energy_kJ", "residual_s", "retimed_energy_kJ", "retimed_residual_s"):
                r[k] = float(r[k]) if r[k] not in ("", "None") else None
        L += ["### Finalists re-timed", "",
              "Each reported profile keeps its shape and is re-timed to the in-window run closest to "
              f"{target:.0f} s, so methods that finish at different ends of the window can be ranked fairly.", "",
              table(rt_rows, ["route", "n_sections", "method", "energy_kJ", "residual_s", "retimed_energy_kJ",
                              "retimed_residual_s", "rank_original", "rank_retimed"],
                    ["course", "N", "method", "energy kJ", "time error s", "re-timed energy kJ",
                     "re-timed time error s", "rank", "rank re-timed"], nd=3), ""]
    if ms:
        L += [f"## Other starting simplexes ({exp['multistart']['route']}, N = {exp['multistart']['n_sections']})", "",
              "![ms](figures/6_multistart.png)", "",
              table(ms, ["method", "seed", "energy_kJ", "saving_percent", "residual_s", "sims", "budget_limited"],
                    ["method", "seed", "energy kJ", "saving %", "time error s", "sims", "stopped on a limit"]), ""]
    if fs:
        f0 = exp["finish_speed"]
        L += [f"## Matched finishing speed ({f0['route']}, within {f0['tolerance_m_s']} m/s of the constant car)", "",
              table(fs, ["n_sections", "baseline_kJ", "baseline_finish_m_s", "energy_kJ", "finish_m_s",
                         "residual_s", "saving_percent", "kept_baseline", "sims"],
                    ["N", "baseline kJ", "baseline finish m/s", "energy kJ", "finish m/s", "time error s",
                     "saving %", "kept the baseline", "sims"]), ""]
    if rc:
        L += ["## Rule changes (not like for like)", "",
              "These runs change a rule of the problem, so they are not comparable with A to D above.", ""]
        for name, by_route in rc.items():
            d = exp["rule_changes"][name]
            rows = []
            for rt, recs in by_route.items():
                for r in recs:
                    same = next((x for x in lad[rt][d["method"]]["records"] if x["n_sections"] == r["n_sections"]), None)
                    rows.append({"route": rt, "n_sections": r["n_sections"], "saving_percent": r["saving_percent"],
                                 "with_rule": same["saving_percent"] if same else None,
                                 "finish_speed_m_s": r["finish_speed_m_s"],
                                 "min_throttle": min(r["throttle"]) if r["throttle"] else None,
                                 "cumulative_sims": r["cumulative_sims"]})
            L += [f"### {d['label']}", "",
                  table(rows, ["route", "n_sections", "saving_percent", "with_rule", "finish_speed_m_s",
                               "min_throttle", "cumulative_sims"],
                        ["course", "N", "saving %", f"method {d['method']} under the rules, saving %",
                         "finish m/s", "lowest throttle used", "sims (cum.)"], nd=3), ""]
    L += ["## Time-step sensitivity (controller 0.1 s, forecast 1.0 s fixed)", "",
          "![dt](figures/7_time_step.png)", "",
          table(ts, ["profile", "dt_s", "time_error_s", "in_window", "energy_kJ", "shifts", "same_shift_sequence",
                     "max_shift_move_m", "retimed_energy_kJ", "retimed_residual_s"],
                ["profile", "step s", "time error s", "in window", "energy kJ", "shifts", "same shift sequence",
                 "largest shift move m", "re-timed energy kJ", "re-timed time error s"], nd=3), "",
          "## Gear hunting", "", "![hunting](figures/8_gear_hunting.png)", "",
          table([{"upshift margin": k, **{kk: v for kk, v in hu[k].items() if kk != "trace"}} for k in hu],
                ["upshift margin", "shifts_on_climb", "rapid_reversals", "time_s", "energy_kJ"],
                ["upshift margin", "shifts on the climb", "rapid reversals", "time s", "energy kJ"]), "",
          "## Provenance", "",
          f"* Saved reference case replays with the current simulator: "
          f"**{'yes' if meta['reference_parity'] else 'NO'}** (`reference_replay.csv`)."]
    pa = meta.get("method_A_against_published") or []
    if pa:
        worst = max(r["max_abs_throttle_difference"] for r in pa)
        L += [f"* Method A against the throttle vectors published in `results/full`: largest difference "
              f"{worst:.2e} over {len(pa)} runs."]
    L += [f"* Settings: `config/substitute.json` (car, routes, rules) and `config/experiment.json` (methods).",
          f"* Software: {', '.join(f'{k} {v}' for k, v in meta['versions'].items())}.",
          f"* Total wall time {meta['wall_s']:.0f} s."]
    (path / "REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"report: {path / 'REPORT.md'}")
