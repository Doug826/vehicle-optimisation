# Vehicle energy optimisation: my original code vs Claude's rebuilds

My final-year physics project at Nottingham was *Vehicle Energy Optimisation over Undulating Terrain*. The aim was to find the throttle profile that gets a car over a fixed route in a fixed time using the least energy, and to compare it with just holding a constant throttle.

This repo has my original university code and two rebuilds by Claude, and compares them.

| Folder | What it is |
| --- | --- |
| [`original/`](original/) | My university code as I found it, untouched, plus a small runner and its results. See [original/README.md](original/README.md). |
| [`briefs/`](briefs/) | [The build brief](briefs/original-method-brief.md) I extracted from my final script: the car, the time step, the gear logic and the optimiser, with no code and no results. |
| [`rebuild-v1/`](rebuild-v1/) | Built by a separate Claude Code session from that brief alone, without access to my code or anything else in this repo (9 Dec 2026). |
| [`rebuild-v2/`](rebuild-v2/) | An earlier rebuild, made from my memory of the project before I found the code, with upgrades Claude suggested (1 Dec 2026). It uses a different car. It will be redone from the brief next. |
| [`comparison/`](comparison/) | Scripts, tables and figures for this page. |

The first rebuild I made from memory (25 Nov 2026) has been replaced by the brief-built v1. It's still in the git history at commit `b848726`.

## 1. Does Claude's build match my code?

**The car model matches exactly.** I put 144 random throttle profiles through both (flat and downhill; 1 km, 1 mile and 2 km; 1 to 8 sections). Energy and journey time agree to about one part in 10¹⁵, which is floating-point rounding ([`check_same_physics.py`](comparison/check_same_physics.py)).

**The optimiser lands on the same answers most of the time.** Over 38 optimiser runs, both give the same energy (or both miss the target) in 24. Where they differ, neither is consistently better. The full list is in [`original_vs_v1.md`](comparison/original_vs_v1.md).

![original vs v1](comparison/original_vs_v1.png)

Flat mile, saving against the constant throttle that takes the same time:

| Target | Version | N = 2 | N = 4 | N = 8 | N = 16 |
| --- | --- | --- | --- | --- | --- |
| 130 s | Original | 25.1% | 29.0% | 11.4% | 5.6% |
| | Rebuild v1 | 25.3% | 29.1% | 11.5% | 6.1% |
| 160 s | Original | 26.5% | 17.3% | 13.6% | 2.1% |
| | Rebuild v1 | 26.6% | 17.4% | 7.3% | 1.6% |
| 200 s | Original | 6.6% | 9.1% | 5.6% | 2.8% |
| | Rebuild v1 | 6.7% | 6.6% | 5.7% | 3.0% |

Both start the search from the constant throttle closest to the target (section 3 explains why).

Three things explain the differences:

* **The one-section baseline.** My script runs the full outer search even with one section, so it tries throttles other than the starting one. v1 reads the brief as "just match the time with one throttle". So from the default start of 0.5, my code finds a baseline where v1 misses, and the baselines differ slightly elsewhere (760.4 against 761.8 kJ at 130 s). The brief didn't say which, so that's a gap in the brief, not a mistake in the build.
* **Rounding.** Nelder-Mead compares energies that are almost equal. Differences of one part in 10¹⁵ (from adding the same numbers in a different order) can send the two searches down different paths, which is the likely cause of the odd mismatches at N = 8 and 16.
* **The penalty bug in my code.** As written, my inner search returns a tuple instead of a number when a throttle goes out of range, and scipy crashes. The brief describes what I meant (return 1e10), so v1 does that. My results above use the same fix. With the code exactly as written, the best savings drop to 16.9%, 20.6% and 9.1% ([original/README.md](original/README.md)).

## 2. What the independent build found

v1 was told to report anything that looked wrong or fragile. Its findings, all of which my code shares:

* **The gear change compares kW against joules,** so it changes up almost every time. The car ends up lugging in 6th at about 600 rpm, which is why even full throttle takes about 122 s for a flat mile. At throttle 0.9 it takes 135 s; with the units fixed the same run takes 53 s, but then the engine over-revs to 7,300 rpm because nothing limits it.
* **Journey time jumps around as the throttle changes,** because of gear changes. A 0.1 s window can only be hit from a few isolated throttles, so starting from 0.5 usually fails.
* **Several runs in the brief can't be done at all.** The car can't cover 1 km in 75 s (its best is about 95 s), climb the 3% mile in 160 s (best about 264 s), or go slowly enough down the 3% mile (about 134 s at the lowest throttle). So the saved 1 km / 75 s plots in my folder probably came from an earlier version of the model.
* **The search stops early.** Savings peak at 2 to 4 sections and then fall, even though more sections could always copy the coarser answer.
* **When the car stalls on a hill it creeps backwards,** and the energy count goes negative. My code also has no time limit, so it loops forever once the car stalls on the uphill mile.
* **Hills never act in my code** (the gradient is read at the start position every step). v1 builds hills properly and has a switch to copy my behaviour.

The details and short demonstrations are in [rebuild-v1/README.md](rebuild-v1/README.md), [rebuild-v1/DECISIONS.md](rebuild-v1/DECISIONS.md) and `rebuild-v1/results/fragility.txt`.

## 3. Why the search starts from the closest constant throttle

My code always starts at throttle 0.5. Because journey time jumps around with throttle, the time match usually gets stuck from there. Both my code and v1 miss most targets from 0.5 (the `start 0.5` rows in [`original_vs_v1.md`](comparison/original_vs_v1.md)). Starting from the constant throttle closest to the target fixes that for the flat mile, and it's what the brief asks for as a fallback.

## 4. Rebuild v2 (made from memory)

v2 uses a different car: a Fiesta 1.25 82 PS with throttle × torque and engine shaft energy, so its numbers aren't directly comparable. It gets 33.2% on the flat mile in 120 s and 24.4% on a rolling mile. Its own write-up is [rebuild-v2/COMPARISON.md](rebuild-v2/COMPARISON.md). The only target both cars can reach is 130 s:

![same target](comparison/same_target_130s.png)

All the savings are in [`comparison/savings.md`](comparison/savings.md) and [`comparison/savings.csv`](comparison/savings.csv).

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

# rebuild v1: tests, then every run in the brief (about 25 minutes)
cd rebuild-v1
python -m pytest tests
python run.py --jobs 2
cd ..

# the comparison
python comparison/check_same_physics.py
python comparison/make_comparison.py
```
