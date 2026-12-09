# Vehicle energy optimisation: my original code vs Claude's rebuilds

My final-year physics project at Nottingham was *Vehicle Energy Optimisation over Undulating Terrain*. The aim was to find the throttle profile that gets a car over a fixed route in a fixed time using the least energy, and to compare it with just holding a constant throttle.

This repo has my original university code and two rebuilds, each made by a separate Claude Code session from a written brief, with no access to my code or the rest of the repo.

| Folder | What it is |
| --- | --- |
| [`original/`](original/) | My university code as I found it, untouched, plus a small runner and its results. See [original/README.md](original/README.md). |
| [`briefs/`](briefs/) | The two briefs, extracted from my final script. |
| [`rebuild-v1/`](rebuild-v1/) | **Copy my method.** Built from [the first brief](briefs/original-method-brief.md): the same car and the same optimiser, quirks and all. |
| [`rebuild-v2/`](rebuild-v2/) | **Beat my method.** Built from [the challenge brief](briefs/v2-challenge-brief.md): the same car, but a free hand on the optimiser, with my code as the target. |
| [`comparison/`](comparison/) | Scripts, tables and figures for this page. |

Earlier rebuilds made from my memory of the project, before I found the code, are in the git history (commits `b848726` and `934d43d`).

## Results

All three use exactly the same car model, so the energies compare directly. Lower is better. N is the number of equal sections the route is split into, with one throttle per section.

![energy vs sections](comparison/energy_vs_sections.png)

Best energy each version found:

| Run | Constant throttle | Original | Rebuild v1 | Rebuild v2 | v2 against my best |
| --- | --- | --- | --- | --- | --- |
| 2 km in 200 s | 557.4 kJ | 427.7 kJ (N = 4) | 427.7 kJ (N = 4) | 402.7 kJ (N = 4) | 5.8% less energy |
| 1 mile in 130 s | 759.9 kJ | 540.2 kJ (N = 4) | 540.2 kJ (N = 4) | 492.1 kJ (N = 16) | 8.9% less |
| 1 mile in 160 s | 496.0 kJ | 364.6 kJ (N = 2) | 364.6 kJ (N = 2) | 337.9 kJ (N = 8) | 7.3% less |
| 1 mile in 200 s | 351.4 kJ | 319.3 kJ (N = 4) | 328.1 kJ (N = 2) | 291.9 kJ (N = 8) | 8.6% less |

As savings against the cheapest constant throttle, my best are 23.3%, 28.9%, 26.5% and 9.1%. v2's are 27.8%, 35.2%, 31.9% and 16.9%. Every N is in [`comparison/savings.md`](comparison/savings.md).

**I checked v2's numbers with my own code.** I put every one of its final throttle profiles for the flat runs and the uphill mile through my original simulator. Every profile meets its target time and throttle limits, and the energies agree to about one part in 10¹⁵.

## Scorecard: my code vs rebuild v2

| | My code | Rebuild v2 |
| --- | --- | --- |
| **Results** | Best saving 9-29%. Gets worse as N goes up, because the search stops early. | Best saving 17-35%, 6-9% less energy than mine on every run. A finer profile never does worse, because each N starts from the coarser answer. |
| **Reliability** | From its built-in start of 0.5 it misses most targets. I had to hand it a better starting throttle for every run. | Hits every target with the same settings, with no hand-tuning. It also solved the uphill mile, which my code can't run. |
| **Run time** | About 1-2 minutes per run (N = 1-16), using 8,000-10,000 simulations. | About the same wall time per run (1-3 minutes for N = 1-32), but it uses about 450,000 simulations, because it simulates around 150 profiles at once with numpy. The full set of six runs takes 11 minutes on 2 cores. |
| **Code** | One 280-line script with global variables, settings typed in at the bottom, and no tests. | A package of about 1,200 lines plus 53 tests, a decisions file and a README, runnable with one command. |
| **Honesty about limits** | None written down. | States that its answers aren't proven optimal: a second random seed agreed to within 0.12%, and neither seed won everywhere. |

**How v2 does it**, in short:
* It finds the baseline by scanning 20,000 constant throttles, because journey time jumps around with throttle.
* It starts each N from the previous answer with every throttle repeated, so it can only improve.
* It searches with six CMA-ES instances side by side (an evolutionary method that only needs to rank profiles, so the gear-change jumps don't break it), scoring them on a smoothed arrival time so the narrow 0.1 s window becomes a valley it can follow.

Details are in [rebuild-v2/README.md](rebuild-v2/README.md) and [rebuild-v2/DECISIONS.md](rebuild-v2/DECISIONS.md).

## Does v1 match my code?

v1 was built to copy my method, as a check that the brief captured it.

* **The car model matches exactly.** On 144 random throttle profiles, energy and journey time agree to about one part in 10¹⁵ ([`check_same_physics.py`](comparison/check_same_physics.py)).
* **The optimiser mostly matches.** Over 38 optimiser runs, both give the same energy (or both miss the target) in 24. The rest differ because my script runs its full search even with one section, and because tiny rounding differences can send Nelder-Mead down a different path. Neither comes out consistently ahead ([`original_vs_v1.md`](comparison/original_vs_v1.md)).

![original vs v1](comparison/original_vs_v1.png)

## What the rebuilds found in my code

* **The gear change compares kW against joules,** so the car changes up almost at once and lugs along in 6th at about 600 rpm. Even full throttle takes about 122 s for a flat mile.
* **The penalty for an out-of-range throttle crashes scipy,** because it returns a tuple instead of a number. My results above use the obvious one-line fix; as written, the best savings are lower (see [original/README.md](original/README.md)).
* **Hills never act,** because the gradient is read at the start position every step. Both rebuilds read it where the car is.
* **Some targets are impossible for this car,** including the 1 km in 75 s from my saved plots (the best it can do is about 95 s), so those plots probably came from an earlier version of the model.
* **If the car stalls on a hill, my code loops forever.** It has no time limit.

## The 10 km mixed course

v2 also did a 10 km course with a hill (28.6% saving). I haven't put it in the tables, because it can't be checked to the same standard. On the hills the car hunts between gears, and three correct implementations of the same model (v1, v2, and my code with the hill bug fixed) drift apart by up to about 1 s and 0.3% in energy on the same throttles, just from the order floating-point sums are done in. So whether a profile lands inside the 0.1 s window depends on which implementation you ask.

## How to run (Windows, PowerShell)

```powershell
cd vehicle-optimisation
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install numpy scipy matplotlib pytest

# my original code (about 1-2 minutes per target)
cd original
python run_original.py "uni-code/Optimisation/Code/3. Minimise Energy/New folder/power curve/investigation 2a.py" results/flat_130.json --target 130
cd ..

# rebuild v1: tests, then every run in its brief (about 25 minutes)
cd rebuild-v1
python -m pytest tests
python run.py --jobs 2
cd ..

# rebuild v2: tests, then every run in its brief (about 11 minutes)
cd rebuild-v2
python -m pytest -q
python run.py
cd ..

# the comparison
python comparison/check_same_physics.py
python comparison/make_comparison.py
```
