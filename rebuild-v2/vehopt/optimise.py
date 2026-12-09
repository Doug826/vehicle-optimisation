"""Optimiser: dense scan for N = 1, then side-by-side CMA-ES instances on an
augmented Lagrangian, with exact projection onto the time window, warm
started up the chain N = 1, 2, 4, ... .

See README.md ("How the optimiser works") for the reasoning.
"""
from dataclasses import dataclass
import time

import numpy as np

from .problem import Problem, LO, HI

# ---- settings, identical for every run ----------------------------------
SCAN_POINTS = 20_000          # N = 1 grid
ZOOM_LEVELS = 3
ZOOM_KEEP = 20                # best candidates zoomed at each level
ZOOM_POINTS = 200
PENALTY_PER_SECOND = 20.0     # mu = this x E_ref / target  (J per s outside window)
POP = 24                      # population of each CMA-ES instance
SIGMAS = (0.01, 0.03, 0.08, 0.2)   # local instances: restart from the best profile so far
GLOBAL_SIGMAS = (0.25, 0.25)        # global instances: restart from a random profile
STALE_GENS = 40               # restart an instance after this many generations without progress
ROUNDS_BASE = 150             # batches per N: ROUNDS_BASE + ROUNDS_PER_DIM * N
ROUNDS_PER_DIM = 25
TAU_SCALE = 1.0               # s; rho = mu / TAU_SCALE in the augmented Lagrangian
TAU_AIM_GAP = 0.02            # s; CMA-ES aims this far inside the late edge of the window
MU_MIN, MU_MAX = 0.2, 20.0    # limits on mu, in units of E_incumbent / target
PROJECT_EVERY = 25            # rounds between projections of every instance mean
PROJ_WIDTH = 0.03             # projection scans beta in [-width, width] ...
PROJ_POINTS = 48              # ... at this many points ...
PROJ_LEVELS = 3               # ... then zooms in this many times


@dataclass
class Result:
    n: int
    throttles: np.ndarray
    energy: float
    time: float
    steps: int
    feasible: bool
    n_sims: int
    wall: float


class Tracker:
    """Keeps the best feasible point seen in any evaluation."""

    def __init__(self, x=None, energy=np.inf):
        self.x = None if x is None else np.array(x, dtype=float)
        self.energy = energy

    def update(self, X, ev):
        e = np.where(ev.feasible, ev.energy, np.inf)
        i = int(np.argmin(e))
        if e[i] < self.energy:
            self.energy = float(e[i])
            self.x = np.array(X[i], dtype=float)
            return True
        return False


def penalised(ev, mu):
    """Exact-penalty objective: energy plus mu per second outside the window."""
    return ev.energy + mu * ev.violation


# ---- N = 1 ---------------------------------------------------------------

def baseline(problem, mu=None):
    """Best constant throttle: dense grid, then zoom in on the best candidates."""
    assert problem.n == 1
    u = np.linspace(LO, HI, SCAN_POINTS)
    ev = problem.evaluate(u[:, None])
    best = Tracker()
    best.update(u[:, None], ev)
    if mu is None:
        e_ref = best.energy if np.isfinite(best.energy) else np.nanmedian(ev.energy)
        mu = PENALTY_PER_SECOND * e_ref / problem.target
    spacing = u[1] - u[0]
    pts, fvals = u, penalised(ev, mu)
    for _ in range(ZOOM_LEVELS):
        order = np.argsort(np.nan_to_num(fvals, nan=np.inf))[:ZOOM_KEEP]
        centres = pts[order]
        local = np.concatenate([np.linspace(c - spacing, c + spacing, ZOOM_POINTS) for c in centres])
        local = np.clip(local, LO, HI)
        ev_l = problem.evaluate(local[:, None])
        best.update(local[:, None], ev_l)
        pts = np.concatenate([pts[order], local])
        fvals = np.concatenate([fvals[order], penalised(ev_l, mu)])
        spacing = 2 * spacing / ZOOM_POINTS
    return best, mu


# ---- CMA-ES --------------------------------------------------------------

class CMA:
    """Plain CMA-ES (Hansen's standard settings), ask/tell style.

    Several of these run side by side, and all their samples go through the
    simulator in one batch, because a batch of 200 profiles costs little more
    than a batch of 20.
    """

    def __init__(self, x0, sigma0, lam, rng):
        n = len(x0)
        self.n, self.lam, self.rng = n, lam, rng
        mu = lam // 2
        w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
        self.w = w / w.sum()
        self.mu = mu
        self.mueff = 1.0 / np.sum(self.w ** 2)
        me = self.mueff
        self.cc = (4 + me / n) / (n + 4 + 2 * me / n)
        self.cs = (me + 2) / (n + me + 5)
        self.c1 = 2 / ((n + 1.3) ** 2 + me)
        self.cmu = min(1 - self.c1, 2 * (me - 2 + 1 / me) / ((n + 2) ** 2 + me))
        self.damps = 1 + 2 * max(0.0, np.sqrt((me - 1) / (n + 1)) - 1) + self.cs
        self.chin = np.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
        self.m = np.array(x0, dtype=float)
        self.sigma = sigma0
        self.pc = np.zeros(n)
        self.ps = np.zeros(n)
        self.C = np.eye(n)
        self.B = np.eye(n)
        self.D = np.ones(n)
        self.gen = 0
        self.best_f = np.inf
        self.stale = 0
        self.y = None

    def ask(self):
        z = self.rng.standard_normal((self.lam, self.n))
        self.y = (z * self.D) @ self.B.T
        return self.m + self.sigma * self.y

    def tell(self, f):
        self.gen += 1
        order = np.argsort(f)
        if f[order[0]] < self.best_f - 1e-9 * abs(self.best_f if np.isfinite(self.best_f) else 1.0):
            self.best_f, self.stale = f[order[0]], 0
        else:
            self.stale += 1
        ysel = self.y[order[:self.mu]]
        yw = self.w @ ysel
        self.m = self.m + self.sigma * yw
        cs, cc, me = self.cs, self.cc, self.mueff
        self.ps = (1 - cs) * self.ps + np.sqrt(cs * (2 - cs) * me) * (self.B @ ((self.B.T @ yw) / self.D))
        hsig = (np.linalg.norm(self.ps) / np.sqrt(1 - (1 - cs) ** (2 * self.gen)) / self.chin
                < 1.4 + 2 / (self.n + 1))
        self.pc = (1 - cc) * self.pc + hsig * np.sqrt(cc * (2 - cc) * me) * yw
        self.C = ((1 - self.c1 - self.cmu) * self.C
                  + self.c1 * (np.outer(self.pc, self.pc) + (1 - hsig) * cc * (2 - cc) * self.C)
                  + self.cmu * (ysel.T * self.w) @ ysel)
        self.sigma *= np.exp((cs / self.damps) * (np.linalg.norm(self.ps) / self.chin - 1))
        self.C = np.triu(self.C) + np.triu(self.C, 1).T
        ev, self.B = np.linalg.eigh(self.C)
        self.D = np.sqrt(np.maximum(ev, 1e-20))

    def done(self):
        return self.sigma * self.D.max() < 1e-6 or self.stale > STALE_GENS


def lagrangian(ev, mu, tau_aim, e_scale):
    """Augmented Lagrangian of 'least energy with arrival at tau_aim'.

    E + mu (tau - aim) + (rho/2)(tau - aim)^2, with rho = mu / TAU_SCALE.
    mu is the estimated marginal energy per second of journey time, so a
    profile that arrives a little early is credited with the energy it could
    save by slowing down, and one that arrives late is charged for speeding
    up. This turns the 0.2 s wide feasible shell into a smooth valley.
    Cars that stall or roll back get a large value graded by how far off
    they are, so CMA-ES can still rank them.
    """
    d = ev.tau - tau_aim
    f = ev.energy + mu * d + 0.5 * (mu / TAU_SCALE) * d * d
    bad = ~np.isfinite(f) | (ev.violation >= 1000.0) | ~np.isfinite(ev.tau) | (ev.tau > 1e6)
    big = 100.0 * e_scale + mu * np.minimum(np.nan_to_num(ev.violation, nan=1e9), 1e9)
    return np.where(bad, big, f)


def scale_slack(X, beta):
    """Scale each throttle's distance above the lower limit by (1 + beta).

    Sections at the lower limit stay there, which keeps coasting sections
    intact while the journey time is adjusted."""
    return np.clip(LO + (X - LO) * (1.0 + beta), LO, HI)


def project(problem, tracker, cands, width=PROJ_WIDTH, points=PROJ_POINTS,
            levels=PROJ_LEVELS):
    """Move each candidate along scale_slack until it arrives on time, as
    late as possible. One batch per zoom level for all candidates together.

    Returns an estimate of mu (J per s) from the energy-time pairs seen at the
    first level, or None if there were too few usable points.
    """
    cands = np.atleast_2d(cands)
    C = len(cands)
    lo = np.full(C, -width)
    hi = np.full(C, width)
    mus = []
    for level in range(levels):
        betas = lo[:, None] + (hi - lo)[:, None] * np.linspace(0, 1, points)[None, :]
        X = scale_slack(np.repeat(cands, points, axis=0), betas.reshape(-1, 1))
        ev = problem.evaluate(X)
        tracker.update(X, ev)
        E = ev.energy.reshape(C, points)
        feas = ev.feasible.reshape(C, points)
        viol = ev.violation.reshape(C, points)
        tau = ev.tau.reshape(C, points)
        step = (hi - lo) / (points - 1)
        for c in range(C):
            if level == 0:
                ok = (viol[c] < 1000) & np.isfinite(tau[c]) & (np.abs(tau[c] - problem.tau_hi) < 5.0)
                if ok.sum() >= 5 and np.ptp(tau[c][ok]) > 0.05:
                    slope = np.polyfit(tau[c][ok], E[c][ok], 1)[0]
                    if slope < 0:
                        mus.append(-slope)
            if feas[c].any():
                j = int(np.argmin(np.where(feas[c], E[c], np.inf)))
            else:
                j = int(np.argmin(viol[c]))
            centre = betas[c, j]
            lo[c], hi[c] = centre - step[c], centre + step[c]
    return float(np.median(mus)) if mus else None


def search(problem, tracker, rounds, rng, e_ref):
    """Side-by-side CMA-ES instances on the augmented Lagrangian.

    Local instances restart from the best feasible profile found so far, at
    several step sizes; global instances restart from random profiles. Every
    PROJECT_EVERY rounds, and whenever an instance restarts, the instance
    means are projected onto the time window and exactly re-simulated; only
    exactly feasible profiles ever enter the tracker.
    """
    n = problem.n
    e_scale = e_ref
    mu_ref = e_scale / problem.target
    tau_aim = problem.tau_hi - TAU_AIM_GAP
    mu = project(problem, tracker, tracker.x[None, :]) or 2.0 * mu_ref
    mu = float(np.clip(mu, MU_MIN * mu_ref, MU_MAX * mu_ref))
    specs = [(s, False) for s in SIGMAS] + [(s, True) for s in GLOBAL_SIGMAS]

    def start(spec):
        sigma, is_global = spec
        x0 = rng.uniform(0.2, 0.9, n) if is_global else tracker.x
        return CMA(x0, sigma, POP, rng)

    def update_mu(est):
        nonlocal mu
        if est is not None:
            mu = float(np.clip(0.5 * mu + 0.5 * est, MU_MIN * mu_ref, MU_MAX * mu_ref))

    insts = [start(sp) for sp in specs]
    for r in range(1, rounds + 1):
        X = np.vstack([c.ask() for c in insts])
        Xc = np.clip(X, LO, HI)
        ev = problem.evaluate(Xc)
        tracker.update(Xc, ev)
        f = lagrangian(ev, mu, tau_aim, e_scale) + 10 * e_scale * np.abs(X - Xc).sum(axis=1)
        f = np.nan_to_num(f, nan=1e300, posinf=1e300)
        restart = []
        for k, c in enumerate(insts):
            c.tell(f[k * POP:(k + 1) * POP])
            if c.done():
                restart.append(k)
        if restart or r % PROJECT_EVERY == 0:
            ks = range(len(insts)) if r % PROJECT_EVERY == 0 else restart
            means = np.clip(np.array([insts[k].m for k in ks]), LO, HI)
            update_mu(project(problem, tracker, means))
            for k in restart:
                insts[k] = start(specs[k])
    return mu


def optimise_n(problem, x_start, e_start, seed=0):
    """Optimise one N from a feasible start. Never returns worse than the start.

    If there is no feasible start (no constant throttle met the target), the
    search starts from a mid throttle and reports whatever feasible profile
    it finds, possibly none.
    """
    rng = np.random.default_rng(seed)
    if x_start is None:
        tracker = Tracker()
        probe = problem.evaluate(np.full((1, problem.n), 0.55))
        tracker.x = np.full(problem.n, 0.55)
        e_ref = float(abs(probe.energy[0])) or 1e6
    else:
        tracker = Tracker(x_start, e_start)
        check = problem.evaluate(np.asarray(x_start)[None, :])
        if not (check.feasible[0] and check.energy[0] == e_start):
            raise RuntimeError("warm start does not reproduce the coarser result")
        e_ref = abs(e_start)
    search(problem, tracker, ROUNDS_BASE + ROUNDS_PER_DIM * problem.n, rng, e_ref)
    if np.isfinite(tracker.energy):
        project(problem, tracker, tracker.x[None, :], width=0.002)
    return tracker


def solve_chain(route_length, target, course, ns, seed=0, log=print):
    """Baseline at N = 1, then every other N warm-started from the largest
    smaller N that divides it (for 1, 2, 4, ... that is the previous one).
    Repeating each coarse throttle k times reproduces the coarse result
    exactly, so a finer N can never come out worse than a coarser one."""
    ns = sorted(set(int(n) for n in ns) | {1})
    results = {}
    p1 = Problem(route_length, target, course, 1)
    t0 = time.time()
    tr, _ = baseline(p1)
    results[1] = (_finish(p1, tr, time.time() - t0), tr)
    log(f"  N=1  E={tr.energy:.1f} J  u={tr.x[0] if tr.x is not None else float('nan'):.6f}"
        f"  sims={p1.n_sims}  {time.time()-t0:.1f}s")
    for n in ns[1:]:
        parent = max(m for m in results if n % m == 0)
        prev = results[parent][1]
        p = Problem(route_length, target, course, n)
        x0 = None if prev.x is None or not np.isfinite(prev.energy) else np.repeat(prev.x, n // parent)
        t0 = time.time()
        tr = optimise_n(p, x0, prev.energy, seed=seed + n)
        results[n] = (_finish(p, tr, time.time() - t0), tr)
        log(f"  N={n}  E={tr.energy:.1f} J  sims={p.n_sims}  {time.time()-t0:.1f}s")
    return [results[n][0] for n in ns]


def _finish(problem, tracker, wall):
    if tracker.x is None or not np.isfinite(tracker.energy):
        return Result(problem.n, None, float("nan"), float("nan"), 0, False, problem.n_sims, wall)
    ev = problem.evaluate(tracker.x[None, :])
    return Result(problem.n, tracker.x.copy(), float(ev.energy[0]), float(ev.time[0]),
                  int(ev.steps[0]), bool(ev.feasible[0]), problem.n_sims, wall)
