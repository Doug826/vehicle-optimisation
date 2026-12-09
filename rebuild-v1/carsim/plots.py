"""Plots for the best result of a run: throttle against position, speed against time."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from .terrain import CELL, elevation  # noqa: E402

INK = "#2b2b2b"
MUTED = "#8a8a8a"
SERIES = "#2a6fdb"
TERRAIN = "#9a8f80"


def _style(ax):
    ax.grid(True, color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=INK, labelsize=9)


def plot_throttle(path, throttles, route_length, grades, title):
    """Section throttles as steps against position, with the course height below
    on its own axis (no second y-scale on the same panel)."""
    thr = np.asarray(throttles, dtype=float)
    n = len(thr)
    edges = np.linspace(0.0, route_length, n + 1)
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(8, 5), sharex=True,
                                  gridspec_kw={"height_ratios": [3, 1]})
    ax.stairs(thr, edges, color=SERIES, linewidth=2, baseline=None)
    ax.set_ylabel("Throttle", color=INK)
    lo, hi = float(thr.min()), float(thr.max())
    pad = max(0.05, 0.1 * (hi - lo))
    ax.set_ylim(max(0.0, lo - pad), min(1.05, hi + pad))
    ax.set_title(title, color=INK, fontsize=11, loc="left")
    _style(ax)

    h = elevation(grades)
    xs = np.arange(len(h)) * CELL
    keep = xs <= route_length + CELL
    ax2.plot(xs[keep], h[keep], color=TERRAIN, linewidth=2)
    ax2.set_ylabel("Height (m)", color=INK)
    ax2.set_xlabel("Position (m)", color=INK)
    _style(ax2)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def plot_speed(path, trace, title):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(trace["t"], trace["v"], color=SERIES, linewidth=2)
    ax.set_xlabel("Time (s)", color=INK)
    ax.set_ylabel("Speed (m/s)", color=INK)
    ax.set_ylim(bottom=0)
    ax.set_title(title, color=INK, fontsize=11, loc="left")
    _style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def plot_savings(path, rows, title):
    """Saving (%) against N for one run (only Ns that hit the target)."""
    pts = [(r["N"], r["saving_pct"]) for r in rows if r.get("saving_pct") is not None]
    if not pts:
        return False
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ns, sv = zip(*pts)
    ax.plot(ns, sv, color=SERIES, linewidth=2, marker="o", markersize=7)
    ax.set_xscale("log", base=2)
    ax.set_xticks(ns)
    ax.set_xticklabels([str(n) for n in ns])
    ax.set_xlabel("Sections N", color=INK)
    ax.set_ylabel("Saving vs constant throttle (%)", color=INK)
    ax.set_title(title, color=INK, fontsize=11, loc="left")
    _style(ax)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return True
