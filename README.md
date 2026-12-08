# Vehicle energy optimisation: original vs rebuilds

My final-year physics project at Nottingham was *Vehicle Energy Optimisation over Undulating Terrain*. The aim was to find the throttle profile that gets a Ford Fiesta over a fixed route in a fixed time using the least energy, and to compare it with just holding a constant throttle.

I couldn't find the original code at first, so I rebuilt the project with Claude Code from my description (v1). I then had Claude suggest and implement upgrades (v2). After that I found the original files, so this repo now has all three side by side, and this page compares them.

| Folder | What it is |
| --- | --- |
| [`original/`](original/) | My university code as I found it, untouched, plus a small runner and its results. See [original/README.md](original/README.md). |
| [`rebuild-v1/`](rebuild-v1/) | Claude's first rebuild (25 Nov 2026), from my description alone. |
| [`rebuild-v2/`](rebuild-v2/) | The second version (1 Dec 2026). It uses the optimiser rules recovered from my original code and notes, and adds two upgrades: bisection for the time match, and starting each resolution from the coarser solution. Its own write-up is [rebuild-v2/COMPARISON.md](rebuild-v2/COMPARISON.md). |
| [`comparison/`](comparison/) | The script, tables and figures for this page. |

## Results

Saving is the energy saved against a constant throttle that finishes in the same time on the same route. N is the number of throttle sections the route is split into.

### 1. All three on the same target: flat mile in 130 s

130 s is the only target I tried that both cars can hit (see [below](#why-the-cars-cant-share-120-s)).

![same target](comparison/same_target_130s.png)

| Version | N = 2 | N = 4 | N = 8 | N = 16 | N = 32 | Best | Simulations for best |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 16.9% | 2.4% | 2.5% | 1.0% | - | 16.9% (N = 2) | 1,010 |
| Rebuild v1 | -5.3% | 37.5% | 37.5% | 31.0% | - | 37.5% (N = 8) | 40,511 |
| Rebuild v2, original rules (A) | 35.2% | 29.7% | 30.7% | 31.7% | - | 35.2% (N = 2) | 6,611 |
| Rebuild v2, upgraded (D) | 6.5% | 25.2% | 33.0% | 36.4% | 36.8% | 36.8% (N = 32) | 11,896 |

D's count includes the coarser solves it built on.

### 2. Each version on its own settings

The rebuilds use 1 mile in 120 s, as in my account of the project. The original can't do that, so it's shown at 130, 160 and 200 s. The original can't run the rolling mile at all (see below).

![savings](comparison/savings_vs_sections.png)

**Flat mile**

| Version | N = 2 | N = 4 | N = 8 | N = 16 | N = 32 | Best |
| --- | --- | --- | --- | --- | --- | --- |
| Original, 130 s | 16.9% | 2.4% | 2.5% | 1.0% | - | 16.9% (N = 2) |
| Original, 160 s | 20.6% | 15.0% | 9.9% | 2.1% | - | 20.6% (N = 2) |
| Original, 200 s | 6.6% | 9.1% | 5.6% | 2.8% | - | 9.1% (N = 4) |
| Rebuild v1, 120 s | 24.2% | 29.4% | 19.8% | 33.4% | - | 33.4% (N = 16) |
| Rebuild v2, original rules (A), 120 s | 29.8% | 32.2% | 31.5% | 29.7% | - | 32.2% (N = 4) |
| Rebuild v2, upgraded (D), 120 s | 29.8% | 31.9% | 32.3% | 33.1% | 33.2% | 33.2% (N = 32) |

**Rolling mile, 120 s**

| Version | N = 2 | N = 4 | N = 8 | N = 16 | N = 32 | Best |
| --- | --- | --- | --- | --- | --- | --- |
| Rebuild v1 | 26.9% | 27.1% | 28.6% | 28.5% | - | 28.6% (N = 8) |
| Rebuild v2, original rules (A) | 22.9% | 22.7% | 21.6% | 20.3% | - | 22.9% (N = 2) |
| Rebuild v2, upgraded (D) | 22.9% | 22.9% | 23.1% | 23.9% | 24.4% | 24.4% (N = 32) |

Every number, with the simulations each run used, is in [`comparison/savings.csv`](comparison/savings.csv).

## What this shows

* **The original code doesn't reproduce the 34% from my write-up.** Its best is 20.6%, and more sections make it worse, not better. A finer profile can always copy a coarser one, so that means the search is stopping early. The outer Nelder-Mead stops once an iteration improves by less than 1 kJ, and the inner time match gets stuck on the jumps that gear changes cause in the time curve. Each run uses only 500 to 4,000 simulations.
* **Both rebuilds reach the mid-30s.** On the shared 130 s target, v1 gets 37.5% and v2 36.8%. At 120 s they get 33.4% and 33.2% on the flat mile, close to the 34% I remember.
* **v2's upgrades make the search reliable and cheap.** With bisection and inherited starts (D), the saving goes up with almost every extra section, which is how it should behave. It also needs far fewer simulations: about 6,000 at 16 sections on the flat mile, against 155,000 for v1. v1 and the original rules (A) jump about from one N to the next.
* **Low N on the rebuilt car is tricky at 130 s.** Several different constant throttles finish the flat mile in 130 s because of gear changes, and they use very different amounts of energy. The baseline is the one the time match finds (0.237, 674 kJ). At N = 2, v1 and D settle on worse runs than that, which is why they show negative or small savings there.
* **On the rolling mile v1 scores higher than v2** (28.6% against 24.4%). v1 used optimiser rules Claude made up (normalised shapes and repeated restarts), which search more widely than the rules from my original code that v2 uses. The car model is essentially the same in both, so the gap comes from the search.

## Why the numbers aren't strictly like for like

All three use a 1-mile route and a time-matched constant-throttle baseline, but the models differ:

| | Original | Rebuild v1 | Rebuild v2 |
| --- | --- | --- | --- |
| Car | 1144 kg, 6-speed, 92 kW / 170 N m engine | Fiesta 1.25 82 PS, 1055 kg, 5-speed (checked against Ford's 2012 press pack) | same as v1 |
| Throttle | torque × efficiency curve(rpm) × throttle, so full throttle gives only 18-78% of the torque | torque × throttle | same as v1 |
| Time range for a mile | 122 s at full throttle and slower | about 142 s at the lowest throttles and faster | same as v1 |
| Energy measured | wheel force × distance | engine shaft energy (torque × angular speed × time) | same as v1 |
| Hills | read at the start position only, so they never act | flat and rolling mile | same as v1 |
| Gear changes | shift up if the next gear still accelerates and uses less energy; down below 700 rpm | 1 s forecast of each gear, with a margin to stop hunting | same as v1 |
| Optimiser | outer Nelder-Mead on section ratios, inner Nelder-Mead on one scale | Nelder-Mead on normalised shapes, with restarts | A: the original rules; D: bisection time match and inherited starts |

### Why the cars can't share 120 s

The original car can't finish a mile faster than 122 s, and the rebuilt car can't go slower than about 142 s. 130 s is inside both ranges, so section 1 uses that. The percentages are the fairest common measure, but they still come from different cars and different energy definitions.

### Why the original can't do the rolling mile

It looks up the gradient with `contUpdate(p_initial)`, but `p_initial` stays at 0 while the car moves (the position is kept in `distance`). So every step reads the first terrain cell, and a course with hills behaves exactly like the flat one. Its mixed course also puts the hill at 2.5-7.5 km, past the end of a 1-mile route.

## How to run (Windows, PowerShell)

```powershell
cd vehicle-optimisation
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r rebuild-v2/requirements.txt

# the original (about 1-2 minutes per target)
cd original
python run_original.py "uni-code/Optimisation/Code/3. Minimise Energy/New folder/power curve/investigation 2a.py" results/flat_130.json --target 130
cd ..

# the rebuilds at 130 s on the flat mile (about 5-15 minutes each)
python comparison/same-target-130s/run_rebuild_v1.py rebuild-v1 comparison/same-target-130s/rebuild_v1_flat_130.json 130 flat
python comparison/same-target-130s/run_rebuild_v2.py rebuild-v2 comparison/same-target-130s/rebuild_v2_flat_130.json 130 flat A D

# the rebuilds on their own settings: see rebuild-v1/README.md and rebuild-v2/README.md

# this page's tables and figures, from the saved results
python comparison/make_comparison.py
```

A fresh v1 run at 130 s writes v1's own constant-throttle search as its baseline, and that search misses the time window (its best is 123.9 s). The saved file uses v2's 130 s constant throttle instead, which the v1 model reproduces exactly; it's explained in the file's `baseline.note`.
