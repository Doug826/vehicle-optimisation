"""Short demonstrations of the parts of the method that look wrong or fragile.

    python demos/fragility.py > results/fragility.txt

Nothing here changes the default model; the fixes shown are behind switches.
"""

import os
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from carsim import make_course, simulate  # noqa: E402
from carsim import vehicle as V  # noqa: E402
from carsim.optimise import Optimiser  # noqa: E402

MILE = 1609.344


def h(title):
    print()
    print("=" * 72)
    print(title)
    print("=" * 72)


h("1. On the 3% uphill the car cannot pull away below throttle ~0.52, and rolls backwards")
gr = make_course("uphill", MILE)
f0 = V.torque(0) * V.efficiency(0) * V.GEAR_RATIOS[0] * V.FINAL_DRIVE / V.TYRE_RADIUS
print(f"1st-gear force at rest per unit throttle: {f0:.1f} N; uphill resistance at rest: "
      f"{0.013 * V.MASS * V.G * np.cos(np.arctan(0.03)) + V.MASS * V.G * np.sin(np.arctan(0.03)):.1f} N")
r = simulate([0.5], MILE, gr, max_time=60.0, record=True)
print(f"throttle 0.5 for 60 s: speed stays {max(r.trace['v']):.1f} m/s, position {r.trace['x'][-1]:.3f} m, "
      f"energy {r.energy:.1f} J (negative: the 'drive force x dx' sum counts rolling back)")
r2 = simulate([0.5], MILE, gr, max_time=60.0, record=True, no_reverse=True)
print(f"with the no_reverse fix switch: position {r2.trace['x'][-1]:.3f} m, energy {r2.energy:.1f} J")
print("Speed is clamped at 0, but dx = v dt + a dt^2/2 is still negative when a < 0, so the car "
      "creeps backwards. Without index clamping, floor(x/10) = -1 would read the LAST terrain "
      "cell in Python (and the section index likewise); this build clamps both to 0.")

h("2. Position update uses the NEW speed plus a dt^2/2")
v0, a, dt = 10.0, 1.0, 0.1
dx_brief = (v0 + a * dt) * dt + 0.5 * a * dt * dt
dx_exact = v0 * dt + 0.5 * a * dt * dt
print(f"v0=10, a=1: brief dx = {dx_brief:.4f} m, exact constant-acceleration dx = {dx_exact:.4f} m "
      f"(extra a dt^2 = {dx_brief - dx_exact:.4f} m per step)")
gr = make_course("flat", MILE)
r = simulate([0.9], MILE, gr, record=True)
v = np.array(r.trace["v"])
x_trap = np.sum(0.5 * (v[1:] + v[:-1]) * 0.1)
print(f"flat mile at 0.9: simulated distance {r.trace['x'][-1]:.1f} m vs trapezoid of the speed "
      f"trace {x_trap:.1f} m")

h("3. Upshift power check compares kW x dt with J, so it almost never blocks a shift")
for units in ("kw", "w"):
    r = simulate([0.9], MILE, gr, record=True, upshift_units=units)
    c = Counter(r.trace["gear"])
    print(f"units={units}: flat mile at 0.9 takes {r.time:.1f} s, top speed {max(r.trace['v']):.1f} m/s, "
          f"max rpm {max(r.trace['rpm']):.0f}, steps per gear {dict(sorted(c.items()))}")
r = simulate([0.9], MILE, gr, record=True)
print("With kW the car is in 6th gear at about 8 m/s and ~600 rpm, where torque is held at its "
      "1000 rpm value; it lugs, which is why the brief's targets are slow.")

h("4. Journey time is a jagged, non-monotonic function of throttle")
for course, L in (("flat", 2000.0), ("mixed", 10000.0)):
    gr = make_course(course, L)
    gs = np.round(np.arange(0.50, 0.701, 0.01), 3)
    ts = [simulate([g], L, gr).time for g in gs]
    print(f"{course} {L:g} m: " + " ".join(f"{g:.2f}:{t:.1f}" for g, t in zip(gs, ts)))
gr = make_course("mixed", 10000.0)
for g in (0.5, 0.5005, 0.501):
    print(f"mixed 10 km at throttle {g}: {simulate([g], 10000.0, gr).time:.1f} s")
print("So the inner Nelder-Mead often stops in a local dip, and a 0.1 s window is hit by only "
      "a few isolated throttles (see constant_reference in each results.json).")

h("5. Adding 0.1 s thousands of times drifts; a strict |t - T| <= 0.1 test would reject exact hits")
t, n, bad, worst = 0.0, 0, 0, 0.0
for target in range(1, 2001):
    # run the clock to one step past an integer target time
    while n < 10 * target + 1:
        t += 0.1
        n += 1
    worst = max(worst, abs(t - n * 0.1))
    if abs(t - target) > 0.1:
        bad += 1
print(f"clock drift after 20001 steps: {worst:.1e} s. For {bad} of the integer targets 1..2000 s, "
      f"a journey that ends exactly one step (0.1 s) late fails a strict |t - T| <= 0.1 test "
      f"because of float error. This build allows 1e-9 s of slack.")

h("6. The outer search is over-parameterised and stops early")
L, gr = MILE, make_course("downhill", MILE)
o = Optimiser(L, gr, simulate([0.5], MILE, gr).time, g=0.5)
s1, thr1, _ = o.inner(np.ones(4))
s2, thr2, _ = o.inner(2 * np.ones(4))
print(f"ratios all 1 vs all 2 give the same throttles after scaling ({thr1[0]:.4f} vs {thr2[0]:.4f}) "
      f"and energies {s1:.0f} vs {s2:.0f} J: one direction of the N-dim search does nothing.")
print("fatol = 1000 J is under 0.3% of these energies, but Nelder-Mead in 8-16 dimensions over a "
      "jagged objective still stops in poor points: see results, where N = 8 or 16 can be worse "
      "than N = 4 although it could copy the N = 4 answer.")

h("7. start-only terrain lookup turns every course into its first cell's grade")
gr_m = make_course("mixed", 10000.0)
a = simulate([0.9], 10000.0, gr_m)
b = simulate([0.9], 10000.0, gr_m, terrain_lookup="start-only")
c = simulate([0.9], 10000.0, make_course("flat", 10000.0))
print(f"mixed 10 km at 0.9: by position {a.time:.1f} s / {a.energy / 1e3:.0f} kJ; start-only "
      f"{b.time:.1f} s / {b.energy / 1e3:.0f} kJ; flat {c.time:.1f} s / {c.energy / 1e3:.0f} kJ")
