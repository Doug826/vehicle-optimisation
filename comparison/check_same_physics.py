"""Checks that rebuild v1 simulates the car exactly as my original script does.

Runs 144 random throttle profiles (flat and downhill; 1000 m, 1 mile and 2000 m; N = 1, 2, 4, 8)
through both, and prints the largest differences in energy and journey time.
Uphill is left out because the original loops forever if the car stalls (it has no time limit).

Run from the repository root:  python comparison/check_same_physics.py
"""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "rebuild-v1"))
from carsim.simulate import simulate as v1_simulate
from carsim.terrain import make_course

script = ROOT / "original/uni-code/Optimisation/Code/3. Minimise Energy/New folder/power curve/investigation 2a.py"
src = script.read_text(encoding="utf-8").replace("\r\n", "\n")
src = src.split("throttle1Guess = 0.5\nratios")[0].replace("print(help(terraChoice))", "")
ns = {"__name__": "original"}
exec(compile(src, str(script), "exec"), ns)

rng = np.random.default_rng(1)
worst_e, worst_t, n = 0.0, 0.0, 0
for course, choice in (("flat", "1"), ("downhill", "2")):
    ns["terrain"], _ = ns["terraChoice"](choice)
    for length in (1000, 1609.344, 2000):
        for sections in (1, 2, 4, 8):
            for _ in range(6):
                th = rng.uniform(0.3, 0.99, sections)
                ns["journeyDistance"], ns["segments"], ns["segmentDistance"] = length, sections, length / sections
                e_orig, t_orig = ns["simulate"](th)
                # the original reads the grade at position 0 on every step
                r = v1_simulate(th, length, make_course(course, length), terrain_lookup="start-only")
                worst_e = max(worst_e, abs(r.energy - e_orig) / abs(e_orig))
                worst_t = max(worst_t, abs(r.time - t_orig))
                n += 1
print(f"{n} profiles: largest relative energy difference {worst_e:.1e}, largest time difference {worst_t:.1e} s")
