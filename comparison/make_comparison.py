"""Builds the comparison tables and figures from saved results.

Run from the repository root:  python comparison/make_comparison.py
Reads:  original/results/flat_*.json and original/results/brief-runs/*.json
        rebuild-v1/results/<run>/results.json
        rebuild-v2/results/<run>.json
Writes: comparison/original_vs_v1.md, comparison/original_vs_v1.png,
        comparison/savings.md, comparison/savings.csv, comparison/energy_vs_sections.png
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "comparison"
GOLD, BLUE, GREEN = "#c9a227", "#4a7fb5", "#2e7d32"


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def original_runs(path):
    """{N: run} from one original-runner JSON file."""
    return {r["n_sections"]: r for r in load(path)["runs"]}


def v1_block(run, block):
    """{N: result} for one starting-throttle block ('default' or 'fallback') of a v1 run."""
    d = load(ROOT / f"rebuild-v1/results/{run}/results.json")
    return {r["N"]: r for r in d[block]["results"]} if d.get(block) else {}


def kj(e, hit=True):
    return f"{e / 1e3:.1f}" if hit and e is not None and e < 1e9 else "miss"


def style(ax, xs):
    ax.set_xscale("log", base=2); ax.set_xticks(xs); ax.set_xticklabels(xs)
    ax.set_xlabel("Throttle sections (N)"); ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)


# ---- 1. original vs rebuild v1, run by run (same method, same starting throttle)
cases = [  # label, original file, v1 run, v1 block, Ns
    ("1 mile, 130 s, flat", "original/results/flat_130.json", "C_130", "fallback", [1, 2, 4, 8, 16]),
    ("1 mile, 160 s, flat", "original/results/flat_160.json", "C_160", "fallback", [1, 2, 4, 8, 16]),
    ("1 mile, 200 s, flat", "original/results/flat_200.json", "C_200", "fallback", [1, 2, 4, 8, 16]),
    ("2 km, 200 s, flat", "original/results/brief-runs/B_2000m_200s_flat_gscan.json", "B", "fallback", [1, 2, 4, 8]),
    ("1 mile, 130 s, flat, start 0.5", "original/results/brief-runs/C_mile_130s_flat_g0.5.json", "C_130", "default", [1, 2, 4, 8, 16]),
    ("1 mile, 160 s, flat, start 0.5", "original/results/brief-runs/C_mile_160s_flat_g0.5.json", "C_160", "default", [1, 2, 4, 8, 16]),
    ("1 mile, 200 s, flat, start 0.5", "original/results/brief-runs/C_mile_200s_flat_g0.5.json", "C_200", "default", [1, 2, 4, 8, 16]),
    ("2 km, 200 s, flat, start 0.5", "original/results/brief-runs/B_2000m_200s_flat_g0.5.json", "B", "default", [1, 2, 4, 8]),
]
lines = ["| Run | N | Original energy (kJ) | v1 energy (kJ) | Original sims | v1 sims |",
         "| --- | --- | --- | --- | --- | --- |"]
same = total = 0
for label, ofile, run, block, ns_ in cases:
    o, v = original_runs(ROOT / ofile), v1_block(run, block)
    for n in ns_:
        oe, ve = kj(o[n]["energy_J"]), kj(v[n]["energy_J"], v[n]["hit_target"])
        total += 1
        same += oe == ve
        lines.append(f"| {label} | {n} | {oe} | {ve} | {o[n]['sim_calls']:,} | {v[n]['simulations']:,} |")
lines += ["", f"Same energy to 0.1 kJ (or both missing the target) in {same} of {total} cases."]
(OUT / "original_vs_v1.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
for ax, t in zip(axes, (130, 160, 200)):
    o = original_runs(ROOT / f"original/results/flat_{t}.json")
    v = v1_block(f"C_{t}", "fallback")
    xs = [2, 4, 8, 16]
    ax.plot(xs, [100 * (1 - o[n]["energy_J"] / o[1]["energy_J"]) for n in xs], "-", color=GOLD, marker="o", ms=5, label="Original")
    ax.plot(xs, [v[n]["saving_pct"] for n in xs], "--", color=BLUE, marker="s", ms=5, label="Rebuild v1")
    ax.set_title(f"Flat mile in {t} s", fontsize=10)
    style(ax, xs)
axes[0].set_ylabel("Energy saving vs constant throttle (%)")
axes[0].set_ylim(0, 35)
axes[2].legend(fontsize=9, frameon=False, loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "original_vs_v1.png", dpi=150)
plt.close(fig)


# ---- 2. all three on the same runs, scored by energy against one common baseline
RUNS = [  # label, v2 run, original file, v1 run
    ("2 km, 200 s, flat", "B", "original/results/brief-runs/B_2000m_200s_flat_gscan.json", "B"),
    ("1 mile, 130 s, flat", "C130", "original/results/flat_130.json", "C_130"),
    ("1 mile, 160 s, flat", "C160", "original/results/flat_160.json", "C_160"),
    ("1 mile, 200 s, flat", "C200", "original/results/flat_200.json", "C_200"),
]
ALL_N = [1, 2, 4, 8, 16, 32]
rows = []  # run, version, n, energy_J, simulations
base = {}
for label, v2run, ofile, v1run in RUNS:
    v2 = load(ROOT / f"rebuild-v2/results/{v2run}.json")
    base[label] = v2["baseline"]["energy_J"]  # cheapest constant throttle found by v2's fine scan
    for n, r in original_runs(ROOT / ofile).items():
        if r["energy_J"] < 1e9:
            rows.append((label, "Original", n, r["energy_J"], r["sim_calls"]))
    for n, r in v1_block(v1run, "fallback").items():
        if r["hit_target"]:
            rows.append((label, "Rebuild v1", n, r["energy_J"], r["simulations"]))
    for r in v2["results"]:
        if r["met_target"]:
            rows.append((label, "Rebuild v2", r["N"], r["energy_J"], r["simulations"]))

with open(OUT / "savings.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["run", "version", "n_sections", "energy_kJ", "saving_vs_common_baseline_percent", "simulations"])
    for r in rows:
        w.writerow([r[0], r[1], r[2], f"{r[3] / 1e3:.3f}", f"{100 * (1 - r[3] / base[r[0]]):.2f}", r[4]])


def cell(r, label):
    return f"{r[3] / 1e3:.1f} ({100 * (1 - r[3] / base[label]):.1f}%)"


md = ["Energy in kJ, with the saving against the cheapest constant throttle found in brackets. Lower energy is better.", ""]
for label, *_ in RUNS:
    md += [f"### {label} (cheapest constant throttle: {base[label] / 1e3:.1f} kJ)", "",
           "| Version | " + " | ".join(f"N = {n}" for n in ALL_N) + " | Best |",
           "| --- | " + " | ".join("---" for _ in ALL_N) + " | --- |"]
    for ver in ("Original", "Rebuild v1", "Rebuild v2"):
        got = {r[2]: r for r in rows if r[0] == label and r[1] == ver}
        best = min(got.values(), key=lambda r: r[3])
        md.append(f"| {ver} | " + " | ".join(cell(got[n], label) if n in got else "-" for n in ALL_N)
                  + f" | {cell(best, label)} |")
    md.append("")
(OUT / "savings.md").write_text("\n".join(md), encoding="utf-8")

fig, axes = plt.subplots(1, 4, figsize=(15, 3.9))
for ax, (label, *_) in zip(axes, RUNS):
    for ver, c, ls, mk in (("Original", GOLD, "-", "o"), ("Rebuild v1", BLUE, "--", "s"), ("Rebuild v2", GREEN, "-", "D")):
        pts = sorted((r[2], r[3] / 1e3) for r in rows if r[0] == label and r[1] == ver)
        ax.plot([p[0] for p in pts], [p[1] for p in pts], ls, color=c, marker=mk, ms=4, label=ver)
    ax.axhline(base[label] / 1e3, color="grey", lw=0.8, ls=":")
    ax.set_title(label, fontsize=10)
    style(ax, ALL_N)
axes[0].set_ylabel("Energy (kJ), lower is better")
axes[-1].legend(fontsize=8, frameon=False, loc="center right")
fig.text(0.995, 0.01, "dotted line: cheapest constant throttle", ha="right", fontsize=7, color="grey")
fig.tight_layout()
fig.savefig(OUT / "energy_vs_sections.png", dpi=150)
plt.close(fig)

print((OUT / "savings.md").read_text(encoding="utf-8"))
