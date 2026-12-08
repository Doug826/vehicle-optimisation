"""Builds the three-way comparison table and figure from saved results.

Run from the repository root:  python comparison/make_comparison.py
Reads:  original/results/flat_*.json, rebuild-v1/results/full/summary.csv,
        rebuild-v2/results/compare/full/ladders.csv
        comparison/same-target-130s/*.json
Writes: comparison/savings.csv, comparison/savings.md, comparison/savings_vs_sections.png,
        comparison/same_target_130s.png
"""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "comparison"
NS = [2, 4, 8, 16, 32]
rows = []  # (series, course, n, saving, sims)

for t in (130, 160, 200):
    d = json.loads((ROOT / f"original/results/flat_{t}.json").read_text(encoding="utf-8"))
    e0 = d["runs"][0]["energy_J"]
    for r in d["runs"][1:]:
        rows.append((f"Original ({t} s)", "flat", r["n_sections"], 100 * (1 - r["energy_J"] / e0), r["sim_calls"]))

with open(ROOT / "rebuild-v1/results/full/summary.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["n_sections"] not in ("constant", "1"):
            rows.append(("Rebuild v1", r["route"], int(r["n_sections"]), float(r["saving_percent"]), int(r["sim_calls"])))

with open(ROOT / "rebuild-v2/results/compare/full/ladders.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["method"] in ("A", "D") and r["n_sections"] != "1" and r["seed"] == "2024":
            name = "Rebuild v2, original rules (A)" if r["method"] == "A" else "Rebuild v2, upgraded (D)"
            rows.append((name, r["route"], int(r["n_sections"]), float(r["saving_percent"]), int(r["cumulative_sims"])))

with open(OUT / "savings.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["series", "course", "n_sections", "saving_percent", "simulations"])
    for r in rows:
        w.writerow([r[0], r[1], r[2], f"{r[3]:.2f}", r[4]])

series = list(dict.fromkeys(r[0] for r in rows))
lines = []
for course in ("flat", "rolling"):
    lines += [f"### {course.capitalize()} mile", "",
              "| Version | " + " | ".join(f"N = {n}" for n in NS) + " | Best |",
              "| --- | " + " | ".join("---" for _ in NS) + " | --- |"]
    for s in series:
        got = {r[2]: r for r in rows if r[0] == s and r[1] == course}
        if not got:
            continue
        best = max(got.values(), key=lambda r: r[3])
        cells = [f"{got[n][3]:.1f}%" if n in got else "-" for n in NS]
        lines.append(f"| {s} | " + " | ".join(cells) + f" | {best[3]:.1f}% (N = {best[2]}) |")
    lines.append("")
(OUT / "savings.md").write_text("\n".join(lines), encoding="utf-8")

style = {"Original (130 s)": ("#c9a227", ":"), "Original (160 s)": ("#c9a227", "-"),
         "Original (200 s)": ("#c9a227", "--"), "Rebuild v1": ("#4a7fb5", "-"),
         "Rebuild v2, original rules (A)": ("#6aa36f", "--"), "Rebuild v2, upgraded (D)": ("#2e7d32", "-")}
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
for ax, course in zip(axes, ("flat", "rolling")):
    for s in series:
        pts = sorted((r[2], r[3]) for r in rows if r[0] == s and r[1] == course)
        if pts:
            c, ls = style[s]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], ls, color=c, marker="o", ms=4, label=s)
    ax.axhline(34, color="grey", lw=0.8, ls=":")
    ax.text(2.05, 34.6, "34% (uni write-up)", fontsize=8, color="grey")
    ax.set_xscale("log", base=2); ax.set_xticks(NS); ax.set_xticklabels(NS)
    ax.set_title(f"{course.capitalize()} mile" + (" (original: flat only)" if course == "rolling" else ""))
    ax.set_xlabel("Throttle sections (N)"); ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("Energy saving vs constant throttle (%)")
axes[0].set_ylim(0, 38)
h, l = axes[0].get_legend_handles_labels()
axes[1].legend(h, l, fontsize=8, frameon=False, loc="lower right")
fig.suptitle("1-mile route. Rebuilds: 120 s target. Original: 130 / 160 / 200 s (it cannot finish a mile in 120 s)", fontsize=9, color="#444")
fig.tight_layout()
fig.savefig(OUT / "savings_vs_sections.png", dpi=150)
# ---- all three on the same target: flat mile, 130 s
same = []
d = json.loads((ROOT / "original/results/flat_130.json").read_text(encoding="utf-8"))
e0 = d["runs"][0]["energy_J"]
same += [("Original", r["n_sections"], 100 * (1 - r["energy_J"] / e0), r["sim_calls"]) for r in d["runs"][1:]]
d = json.loads((OUT / "same-target-130s/rebuild_v1_flat_130.json").read_text(encoding="utf-8"))
same += [("Rebuild v1", r["n"], r["saving_percent"], r["sims"]) for r in d["runs"] if r["n"] > 1 and r["saving_percent"] is not None]
d = json.loads((OUT / "same-target-130s/rebuild_v2_flat_130.json").read_text(encoding="utf-8"))
for m, name in (("A", "Rebuild v2, original rules (A)"), ("D", "Rebuild v2, upgraded (D)")):
    same += [(name, r["n_sections"], r["saving_percent"], r["cumulative_sims"]) for r in d["methods"][m]["records"] if r["n_sections"] > 1]
lines = ["### Same target for all three: flat mile, 130 s", "",
         "| Version | " + " | ".join(f"N = {n}" for n in NS) + " | Best |",
         "| --- | " + " | ".join("---" for _ in NS) + " | --- |"]
for s_ in dict.fromkeys(r[0] for r in same):
    got = {r[1]: r for r in same if r[0] == s_}
    best = max(got.values(), key=lambda r: r[2])
    lines.append(f"| {s_} | " + " | ".join(f"{got[n][2]:.1f}%" if n in got else "-" for n in NS) + f" | {best[2]:.1f}% (N = {best[1]}) |")
(OUT / "savings.md").write_text((OUT / "savings.md").read_text(encoding="utf-8") + "\n" + "\n".join(lines) + "\n", encoding="utf-8")
with open(OUT / "savings.csv", "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    for r in same:
        if r[0] == "Original":
            continue  # already written above as "Original (130 s)"
        w.writerow([r[0] + " (130 s)", "flat", r[1], f"{r[2]:.2f}", r[3]])
fig, ax = plt.subplots(figsize=(6.5, 4.2))
sty = {"Original": ("#c9a227", "-"), "Rebuild v1": ("#4a7fb5", "-"),
       "Rebuild v2, original rules (A)": ("#6aa36f", "--"), "Rebuild v2, upgraded (D)": ("#2e7d32", "-")}
for s_ in dict.fromkeys(r[0] for r in same):
    pts = sorted((r[1], r[2]) for r in same if r[0] == s_)
    ax.plot([p[0] for p in pts], [p[1] for p in pts], sty[s_][1], color=sty[s_][0], marker="o", ms=4, label=s_)
ax.axhline(0, color="black", lw=0.6)
ax.set_xscale("log", base=2); ax.set_xticks(NS); ax.set_xticklabels(NS)
ax.set_xlabel("Throttle sections (N)"); ax.set_ylabel("Energy saving vs constant throttle (%)")
ax.set_title("Same target for all three: flat mile in 130 s", fontsize=11)
ax.grid(alpha=0.3); ax.spines[["top", "right"]].set_visible(False)
ax.legend(fontsize=8, frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.33))
fig.tight_layout(); fig.savefig(OUT / "same_target_130s.png", dpi=150)

print((OUT / "savings.md").read_text(encoding="utf-8"))
