"""Builds the comparison tables and figures from saved results.

Run from the repository root:  python comparison/make_comparison.py
Reads:  original/results/flat_*.json and original/results/brief-runs/*.json
        rebuild-v1/results/<run>/results.json
        rebuild-v2/results/compare/full/ladders.csv
        comparison/same-target-130s/rebuild_v2_flat_130.json
Writes: comparison/original_vs_v1.md, comparison/savings.csv, comparison/savings.md,
        comparison/original_vs_v1.png, comparison/same_target_130s.png
"""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "comparison"
NS = [2, 4, 8, 16, 32]
GOLD, BLUE, GREEN_L, GREEN = "#c9a227", "#4a7fb5", "#6aa36f", "#2e7d32"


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


# ---- 1. original vs rebuild v1, run by run (same car, same method, same starting throttle)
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
        oe = kj(o[n]["energy_J"])
        ve = kj(v[n]["energy_J"], v[n]["hit_target"])
        total += 1
        same += oe == ve
        lines.append(f"| {label} | {n} | {oe} | {ve} | {o[n]['sim_calls']:,} | {v[n]['simulations']:,} |")
lines += ["", f"Same energy to 0.1 kJ (or both missing the target) in {same} of {total} cases."]
(OUT / "original_vs_v1.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---- 2. savings: original and v1 at 130/160/200 s, v2 at 120 s on its own car
rows = []  # series, course, n, saving, sims
for t in (130, 160, 200):
    o = original_runs(ROOT / f"original/results/flat_{t}.json")
    v = v1_block(f"C_{t}", "fallback")
    for n in [2, 4, 8, 16]:
        rows.append((f"Original ({t} s)", "flat", n, 100 * (1 - o[n]["energy_J"] / o[1]["energy_J"]), o[n]["sim_calls"]))
        rows.append((f"Rebuild v1 ({t} s)", "flat", n, v[n]["saving_pct"], v[n]["simulations"]))
with open(ROOT / "rebuild-v2/results/compare/full/ladders.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["method"] in ("A", "D") and r["n_sections"] != "1" and r["seed"] == "2024":
            name = "Rebuild v2, original rules (A) (120 s)" if r["method"] == "A" else "Rebuild v2, upgraded (D) (120 s)"
            rows.append((name, r["route"], int(r["n_sections"]), float(r["saving_percent"]), int(r["cumulative_sims"])))

d = load(OUT / "same-target-130s/rebuild_v2_flat_130.json")
for m, name in (("A", "Rebuild v2, original rules (A) (130 s)"), ("D", "Rebuild v2, upgraded (D) (130 s)")):
    rows += [(name, "flat", r["n_sections"], r["saving_percent"], r["cumulative_sims"])
             for r in d["methods"][m]["records"] if r["n_sections"] > 1]

with open(OUT / "savings.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["series", "course", "n_sections", "saving_percent", "simulations"])
    for r in rows:
        w.writerow([r[0], r[1], r[2], f"{r[3]:.2f}", r[4]])

md = []
for course in ("flat", "rolling"):
    md += [f"### {course.capitalize()} mile", "",
           "| Version | " + " | ".join(f"N = {n}" for n in NS) + " | Best |",
           "| --- | " + " | ".join("---" for _ in NS) + " | --- |"]
    for s in dict.fromkeys(r[0] for r in rows):
        got = {r[2]: r for r in rows if r[0] == s and r[1] == course}
        if got:
            best = max(got.values(), key=lambda r: r[3])
            md.append(f"| {s} | " + " | ".join(f"{got[n][3]:.1f}%" if n in got else "-" for n in NS)
                      + f" | {best[3]:.1f}% (N = {best[2]}) |")
    md.append("")
(OUT / "savings.md").write_text("\n".join(md), encoding="utf-8")


# ---- figure 1: original vs v1 at the three targets
fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
for ax, t in zip(axes, (130, 160, 200)):
    for s, c, ls, mk in ((f"Original ({t} s)", GOLD, "-", "o"), (f"Rebuild v1 ({t} s)", BLUE, "--", "s")):
        pts = sorted((r[2], r[3]) for r in rows if r[0] == s)
        ax.plot([p[0] for p in pts], [p[1] for p in pts], ls, color=c, marker=mk, ms=5,
                label=s.split(" (")[0], alpha=0.9)
    ax.set_xscale("log", base=2); ax.set_xticks([2, 4, 8, 16]); ax.set_xticklabels([2, 4, 8, 16])
    ax.set_title(f"Flat mile in {t} s", fontsize=10)
    ax.set_xlabel("Throttle sections (N)"); ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("Energy saving vs constant throttle (%)")
axes[0].set_ylim(0, 35)
axes[2].legend(fontsize=9, frameon=False, loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "original_vs_v1.png", dpi=150)
plt.close(fig)

# ---- figure 2: all three on the same target, 130 s (v2 is a different car)
fig, ax = plt.subplots(figsize=(6.5, 4.2))
for s, label, c, ls in (("Original (130 s)", "Original", GOLD, "-"), ("Rebuild v1 (130 s)", "Rebuild v1", BLUE, "--"),
                        ("Rebuild v2, original rules (A) (130 s)", "Rebuild v2, original rules (A)", GREEN_L, "--"),
                        ("Rebuild v2, upgraded (D) (130 s)", "Rebuild v2, upgraded (D)", GREEN, "-")):
    pts = sorted((r[2], r[3]) for r in rows if r[0] == s)
    ax.plot([p[0] for p in pts], [p[1] for p in pts], ls, color=c, marker="o", ms=4, label=label)
ax.axhline(0, color="black", lw=0.6)
ax.set_xscale("log", base=2); ax.set_xticks(NS); ax.set_xticklabels(NS)
ax.set_xlabel("Throttle sections (N)"); ax.set_ylabel("Energy saving vs constant throttle (%)")
ax.set_title("Flat mile in 130 s (v2 uses a different car)", fontsize=11)
ax.grid(alpha=0.3); ax.spines[["top", "right"]].set_visible(False)
ax.legend(fontsize=8, frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.33))
fig.tight_layout()
fig.savefig(OUT / "same_target_130s.png", dpi=150)
plt.close(fig)

print((OUT / "original_vs_v1.md").read_text(encoding="utf-8"))
print((OUT / "savings.md").read_text(encoding="utf-8"))
