"""Time matching by bounded bracketing and bisection (v2, improvement 1).

For a fixed throttle shape q (normalised so max(q) = 1) the inner problem is to find a
scale k in [k_lo, k_hi] such that   r(k) = arrival_time(k * q) - target   lies inside the
time window. The caller sets the interval from the throttle limits, so every applied
throttle stays inside them.

The solver works through any object `ev` that has `run(throttle) -> SimResult` (which
counts the simulation), a running `sims` count and the `case`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .config import SimResult


# ------------------------------------------------------------------ results
@dataclass
class Point:
    k: float
    label: str
    status: str
    residual: float          # +inf for an unfinished run (never arrives => late)
    shifts: int
    result: SimResult


@dataclass
class InnerResult:
    run: SimResult | None    # time-feasible run, or None ("no feasible scale found")
    k: float | None
    best_residual: float     # smallest |r| observed among finished runs
    sims: int                # whole-route simulations charged to this solve (cache misses)
    evaluations: int         # including cache hits
    message: str
    log: list = field(default_factory=list)
    points: list = field(default_factory=list)

    @property
    def found(self) -> bool:
        return self.run is not None


def _evaluate(ev, shape, k, label, pts, log):
    r = ev.run(k * shape)
    res = (r.time_s - ev.case.target) if r.finished else math.inf
    p = Point(float(k), label, r.status_name, res, r.shifts, r)
    pts.append(p)
    log.append(f"{label}: k={k:.6f} {r.status_name} r={res:+.4f}s shifts={r.shifts}")
    return p


def _hit(ev, p: Point, accept_tol: float | None = None) -> bool:
    """Accept only on the actual simulated result. accept_tol (optional, <= window) asks
    for a tighter residual than the feasibility window, to reduce scoring noise."""
    if not (p.result.finished and ev.case.feasible(p.result)):   # timing only
        return False
    return accept_tol is None or abs(p.residual) <= accept_tol


# ------------------------------------------------------------------ bracketing + bisection
def solve_bisection(ev, shape, opt: dict, nominal: float | None = None,
                    k_lo: float = 0.0, k_hi: float = 1.0) -> InnerResult:
    """Bounded bracketing and bisection on r(k), k in [k_lo, k_hi].

    1. Labelled probes: the nominal (previously successful) scale, then steps outward in
       the direction its residual indicates (late -> larger k), doubling the step, until the
       residual changes sign or the admissible bound is reached.
    2. Unfinished runs are kept as failures; for bracketing they count as late (r = +inf),
       because a car that never arrives is later than any finite arrival.
    3. Every adjacent pair with opposite signs is a candidate bracket; brackets are tried
       in order of their midpoint's distance from the nominal scale (logged).
    4. Within a bracket, split at the midpoint (or, if opt['split'] == 'interpolate', at a
       safeguarded secant point). The actual simulated residual decides acceptance.
       If the bracket shrinks below opt['k_jump_width'] without a hit, r(k) jumps over the
       window there (typically a gear-policy change): the bracket is recorded as a jump and
       the next bracket is tried.
    5. If no usable bracket remains, sample midpoints of the intervals next to the point
       with the smallest |r| (same-sign endpoints can hide an interior crossing), up to
       opt['max_subdivisions'] times or until the per-solve budget is spent. Then return
       "no feasible scale found" with the best |r|.
    6. opt['accept'] = "first" (default) returns the first run inside the window.
       "closest" keeps bisecting until the bracket is narrower than opt['k_resolution'] and
       returns the in-window run closest to the target.
    """
    s0 = ev.sims
    budget = opt["bisect_max_sims"]
    pts: list[Point] = []
    log: list[str] = []
    tol = ev.case.tol
    acc = opt.get("accept_tol_s")       # None = accept anywhere in the window
    # accept = "closest": keep narrowing the bracket to k_resolution and return the in-window
    # run closest to the target, as the original inner search does (it minimises |r|)
    closest = opt.get("accept", "first") == "closest"
    if closest:
        acc = -1.0                      # no early acceptance
    subdivisions = 0
    jumps: list[tuple[float, float]] = []

    def done(p, msg):
        return InnerResult(p.result, p.k, abs(p.residual), ev.sims - s0, len(pts), msg, log, pts)

    def fail(msg):
        ok = [p for p in pts if _hit(ev, p)]
        if ok:  # tighter accept_tol not reached, but an in-window run exists
            return done(min(ok, key=lambda p: abs(p.residual)), f"in window, tighter target not reached ({msg})")
        fin = [p for p in pts if math.isfinite(p.residual)]
        br = min((abs(p.residual) for p in fin), default=math.inf)
        return InnerResult(None, None, br, ev.sims - s0, len(pts), f"no feasible scale found: {msg}", log, pts)

    def spent():
        return ev.sims - s0 >= budget

    def probe(k, label):
        k = float(min(max(k, k_lo), k_hi))
        for p in pts:
            if abs(p.k - k) < 1e-12:
                return p
        return _evaluate(ev, shape, k, label, pts, log)

    k_nom = float(min(max(nominal if nominal else opt["k_nominal"], k_lo), k_hi))
    p = probe(k_nom, "nominal")
    if _hit(ev, p, acc):
        return done(p, "hit at nominal scale")

    # 1. directional expansion until the residual changes sign or a bound is reached
    step = opt["probe_step"]
    while not spent():
        if any(q.residual > 0 for q in pts) and any(q.residual < 0 for q in pts):
            break
        if p.residual > 0:
            if p.k >= k_hi:
                break
            p = probe(min(p.k * (1 + step), k_hi), f"probe up {step:.0%}")
        else:
            if p.k <= k_lo:
                break
            p = probe(max(p.k * (1 - step), k_lo), f"probe down {step:.0%}")
        if _hit(ev, p, acc):
            return done(p, "hit while bracketing")
        step = min(step * 2, 0.9)

    def brackets():
        srt = sorted(pts, key=lambda q: q.k)
        out = []
        for a, b in zip(srt, srt[1:]):
            if (a.residual > 0) != (b.residual > 0) and b.k - a.k > opt["k_jump_width"]:
                out.append((a, b))
        out.sort(key=lambda ab: (abs(0.5 * (ab[0].k + ab[1].k) - k_nom), ab[0].k))
        return out

    while not spent():
        cands = brackets()
        if cands:
            # 3./4. bisect the bracket closest to the nominal scale
            a, b = cands[0]
            log.append(f"bracket chosen [{a.k:.6f}, {b.k:.6f}] (closest to nominal of {len(cands)})")
            while not spent():
                if (opt.get("split") == "interpolate" and math.isfinite(a.residual)
                        and math.isfinite(b.residual)):
                    km = a.k + (b.k - a.k) * a.residual / (a.residual - b.residual)
                    km = min(max(km, a.k + 0.1 * (b.k - a.k)), b.k - 0.1 * (b.k - a.k))
                    label = "interpolate"
                else:
                    km, label = 0.5 * (a.k + b.k), "bisect"
                m = probe(km, label)
                if _hit(ev, m, acc):
                    return done(m, f"hit by {label}")
                if (m.residual > 0) == (a.residual > 0):
                    a = m
                else:
                    b = m
                if closest and b.k - a.k <= opt["k_resolution"]:
                    ok = [q for q in pts if _hit(ev, q)]
                    if ok:
                        return done(min(ok, key=lambda q: abs(q.residual)), "closest in-window run")
                    acc = None          # nothing in the window at this resolution: take the first hit
                if b.k - a.k <= opt["k_jump_width"]:
                    jumps.append((a.k, b.k))
                    log.append(f"jump: r goes {a.residual:+.3f} -> {b.residual:+.3f} s within "
                               f"dk={b.k - a.k:.2e} (shifts {a.shifts}->{b.shifts}); window skipped")
                    break
            continue
        # 5. no usable bracket: subdivide next to the most promising finished point
        fin = sorted([q for q in pts if math.isfinite(q.residual)], key=lambda q: abs(q.residual))
        if not fin:
            m = probe(min(k_hi, max(q.k for q in pts) * 1.5), "explore (nothing finished yet)")
            if m.k >= k_hi and not math.isfinite(m.residual):
                return fail("no finished run even at the upper bound")
        else:
            srt = sorted(pts, key=lambda q: q.k)
            c = fin[0]
            i = srt.index(c)
            gaps = [srt[j] for j in (i - 1, i + 1) if 0 <= j < len(srt)
                    and abs(srt[j].k - c.k) > 2 * opt["k_jump_width"]]
            if not gaps or subdivisions >= opt.get("max_subdivisions", 10**9):
                break
            subdivisions += 1
            n = max(gaps, key=lambda q: abs(q.k - c.k))
            m = probe(0.5 * (c.k + n.k), "subdivide")
        if _hit(ev, m, acc):
            return done(m, "hit by subdivision")
    if jumps and not spent():
        return fail(f"r(k) jumps over the window at {len(jumps)} place(s)")
    return fail("budget spent" if spent() else "no bracket and nothing left to subdivide")
