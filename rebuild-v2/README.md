# Vehicle energy optimisation: clean-room rebuild

> **Rebuild v2 (9 Dec 2026).** Built by a separate Claude Code session from [the challenge brief](../briefs/v2-challenge-brief.md) alone, with no access to my original code, rebuild v1 or the rest of this repo. Its job was to beat my original optimiser on the same car model. How it compares is on the [main page](../README.md). The earlier v2, built from my memory of the project, is in the git history (commit `934d43d`).

This is a rebuild, from the written brief alone, of a final-year project that looks for the throttle profile that drives a car over a route in a set time using the least energy. It has two parts:

* `vehopt/model.py` is the fixed reference car simulator from the brief, quirks included. It's the referee: every number below comes from it.
* `vehopt/optimise.py` is a new optimiser that replaces the original nested Nelder-Mead search.

Every choice I had to make is written down in `DECISIONS.md`.

## Running it

You need Python 3 with numpy, scipy, matplotlib and pytest. There's nothing to install. From this folder:

```
python run.py                      # every run in the brief (about 11 minutes on 2 cores)
python run.py --runs C200,U        # just some of them
python run.py --route 1609.344 --target 200 --course flat --n 8   # any single case
python -m pytest -q                # tests
python compare_nested_nm.py B C200 # re-created nested Nelder-Mead, for comparison
```

`run.py` writes to `results/`:

* one JSON file per run (`B.json`, `C130.json` and so on) with the settings, the baseline and, for each N, the energy, journey time, step count, the throttles at full precision, whether it met the target (checked by re-simulating), simulation count and wall time;
* `summary.md`, the table below;
* `timing.json`, wall times;
* `plots/<run>_best.png` (throttle against position and speed against time for the run's best result, with the baseline for comparison) and `plots/saving_vs_N.png`.

For a single case, `--n 8` solves N = 1, 2, 4 and then 8, because each N is warm-started from a coarser one.

## Layout

```
run.py                 one command for everything, or a single case
compare_nested_nm.py   my re-creation of the original method, for comparison
vehopt/car.py          car data, torque and power curves, efficiency
vehopt/terrain.py      the four courses
vehopt/model.py        the reference simulation, written step by step as in the brief
vehopt/batch.py        the same simulation for many profiles at once (bit-for-bit equal)
vehopt/problem.py      one optimisation case: feasibility rules, simulation counting
vehopt/optimise.py     baseline scan, CMA-ES search, projection onto the time window
vehopt/runs.py         the six runs from the brief
vehopt/report.py       checking, JSON, tables, plots
tests/                 model, optimiser and results tests
results/               output of run.py
```

## Results

Energy in kJ, saving against the baseline in %. Every result was put back through the plain reference model and meets the target (|time - target| <= 0.1 s) with every throttle strictly between 0.1 and 1.

**Baselines** (best constant throttle, found by a 20,000-point scan and then zooming in; see `DECISIONS.md` item 18):

| Run | Route | Target | Course | Throttle | Energy (kJ) | Time (s) |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| B | 2000 m | 200 s | flat | 0.723389 | 557.391 | 200.1 |
| C130 | 1609.344 m | 130 s | flat | 0.930656 | 759.872 | 130.1 |
| C160 | 1609.344 m | 160 s | flat | 0.778677 | 496.034 | 160.1 |
| C200 | 1609.344 m | 200 s | flat | 0.646273 | 351.360 | 200.1 |
| E | 10 km | 1100 s | mixed | 0.408607 | 4958.469 | 1100.0 |
| U | 1609.344 m | 300 s | uphill | 0.943616 | 819.087 | 300.1 |

**Energy (kJ) and saving (%) against N:**

| N | B | C130 | C160 | C200 | E | U |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 557.391 (0) | 759.872 (0) | 496.034 (0) | 351.360 (0) | 4958.469 (0) | 819.087 (0) |
| 2 | 412.775 (25.95) | 568.484 (25.19) | 339.474 (31.56) | 299.242 (14.83) | 3585.210 (27.70) | 808.665 (1.27) |
| 4 | 402.694 (27.75) | 503.209 (33.78) | 338.289 (31.80) | 292.785 (16.67) | 3542.373 (28.56) | 808.162 (1.33) |
| 8 | 402.694 (27.75) | 493.267 (35.09) | 337.928 (31.87) | 291.923 (16.92) | 3540.186 (28.60) | 804.104 (1.83) |
| 16 | 402.694 (27.75) | 492.134 (35.23) | 337.911 (31.88) | 291.918 (16.92) | 3540.054 (28.61) | |
| 32 | 402.694 (27.75) | 492.134 (35.23) | 337.911 (31.88) | 291.915 (16.92) | | |

Simulations and wall time per N (each run's own process; the two processes ran side by side):

| N | B | C130 | C160 | C200 | E | U |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 32,001 / 2.5 s | 32,001 / 1.4 s | 32,001 / 1.8 s | 32,001 / 2.0 s | 32,001 / 13.0 s | 32,001 / 3.2 s |
| 2 | 38,018 / 15.3 s | 38,018 / 9.7 s | 38,450 / 12.3 s | 38,162 / 16.1 s | 36,866 / 84.6 s | 38,162 / 25.0 s |
| 4 | 45,794 / 17.8 s | 45,650 / 10.8 s | 45,794 / 14.2 s | 45,938 / 19.2 s | 45,650 / 107.3 s | 47,090 / 31.8 s |
| 8 | 63,362 / 23.3 s | 63,218 / 15.4 s | 63,074 / 18.5 s | 63,650 / 26.1 s | 63,650 / 148.3 s | 64,802 / 43.7 s |
| 16 | 100,226 / 38.3 s | 98,642 / 23.6 s | 99,074 / 29.8 s | 99,650 / 40.6 s | 99,362 / 229.7 s | |
| 32 | 170,786 / 62.4 s | 170,642 / 41.6 s | 170,930 / 50.9 s | 171,938 / 69.7 s | | |

**Total wall time for the full set: 668 s (11.1 minutes)** on this 2-core machine, against a limit of 30 minutes. Run E on its own took 584 s. The other five runs shared the second process.

### How repeatable is it?

The search is random, so I ran the whole set again with a different seed (`--seed 1`). Energies in kJ, seed 0 / seed 1:

| N | B | C130 | C160 | C200 | E | U |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 412.775 / 412.775 | 568.484 / 568.509 | 339.474 / 339.474 | 299.242 / 299.238 | 3585.210 / 3585.228 | 808.665 / 808.633 |
| 4 | 402.694 / 402.696 | 503.209 / 503.358 | 338.289 / 338.294 | 292.785 / 292.785 | 3542.373 / 3541.207 | 808.162 / 808.131 |
| 8 | 402.694 / 402.696 | 493.267 / 492.662 | 337.928 / 338.045 | 291.923 / 291.863 | 3540.186 / 3541.207 | 804.104 / 803.909 |
| 16 | 402.694 / 402.696 | 492.134 / 492.137 | 337.911 / 338.000 | 291.918 / 291.863 | 3540.054 / 3541.207 | |
| 32 | 402.694 / 402.696 | 492.134 / 492.137 | 337.911 / 338.000 | 291.915 / 291.863 | | |

The two seeds agree to within about 0.1% everywhere (0.12% at worst, C130 at N = 8). Neither seed wins everywhere, so neither set of numbers is the true optimum. They're close to it, but the last 0.1% or so comes down to luck.

### Against the nested Nelder-Mead

`compare_nested_nm.py` re-creates the method described in brief section 5 (my reading of the description, not the original code) and runs it on the same model. "fail" means it ended without a profile that meets the target.

| Run | N | Nested NM (kJ) | Sims | Wall (s) | This build (kJ) | Sims | Wall (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B | 1 | 558.085 | 363 | 6.1 | 557.391 | 32,001 | 2.5 |
| B | 2 | fail | 363 | 6.1 | 412.775 | 38,018 | 15.3 |
| B | 4 | fail | 533 | 9.0 | 402.694 | 45,794 | 17.8 |
| B | 8 | fail | 1,002 | 16.5 | 402.694 | 63,362 | 23.3 |
| B | 16 | fail | 1,724 | 28.1 | 402.694 | 100,226 | 38.3 |
| B | 32 | fail | 3,327 | 54.6 | 402.694 | 170,786 | 62.4 |
| C130 | 1 | 760.350 | 268 | 3.4 | 759.872 | 32,001 | 1.4 |
| C130 | 2 | 780.634 | 738 | 8.3 | 568.484 | 38,018 | 9.7 |
| C130 | 4 | 767.241 | 1,029 | 12.9 | 503.209 | 45,650 | 10.8 |
| C130 | 8 | fail | 941 | 13.9 | 493.267 | 63,218 | 15.4 |
| C130 | 16 | fail | 1,697 | 25.2 | 492.134 | 98,642 | 23.6 |
| C130 | 32 | fail | 3,228 | 48.0 | 492.134 | 170,642 | 41.6 |
| C160 | 1 | 497.253 | 268 | 3.3 | 496.034 | 32,001 | 1.8 |
| C160 | 2 | 509.329 | 790 | 8.9 | 339.474 | 38,450 | 12.3 |
| C160 | 4 | fail | 586 | 8.2 | 338.289 | 45,794 | 14.2 |
| C160 | 8 | fail | 941 | 13.6 | 337.928 | 63,074 | 18.5 |
| C160 | 16 | fail | 1,697 | 25.2 | 337.911 | 99,074 | 29.8 |
| C160 | 32 | fail | 3,228 | 47.9 | 337.911 | 170,930 | 50.9 |
| C200 | 1 | 351.481 | 264 | 3.7 | 351.360 | 32,001 | 2.0 |
| C200 | 2 | 357.631 | 520 | 6.7 | 299.242 | 38,162 | 16.1 |
| C200 | 4 | 352.676 | 825 | 11.7 | 292.785 | 45,938 | 19.2 |
| C200 | 8 | fail | 941 | 13.5 | 291.923 | 63,650 | 26.1 |
| C200 | 16 | fail | 1,697 | 25.0 | 291.918 | 99,650 | 40.6 |
| C200 | 32 | fail | 3,228 | 47.7 | 291.915 | 171,938 | 69.7 |
| U | 1 | fail | 255 | 5.6 | 819.087 | 32,001 | 3.2 |
| U | 2 | fail | 443 | 9.5 | 808.665 | 38,162 | 25.0 |
| U | 4 | fail | 773 | 15.8 | 808.162 | 47,090 | 31.8 |
| U | 8 | fail | 1,453 | 29.3 | 804.104 | 64,802 | 43.7 |
| E | 1 | 5328.901 | 799 | 51.5 | 4958.469 | 32,001 | 13.0 |
| E | 2 | stopped after 15 min | | | 3585.210 | 36,866 | 84.6 |

The nested search ran one simulation at a time with the scalar model, as the original would. Its N = 1 answers are slightly worse than the scanned baselines, and on U it never met the target. From N = 8 up (N = 2 up for B, N = 4 up for C160) it failed every time: in my re-creation that seems to be because the inner search can't hit the window from the all-ones start, so every vertex of the outer simplex scores 1e10 and the simplex just shrinks until it stops. On run E, N = 2 was still running after 15 minutes, so I stopped it (`results/nested_nm/E_partial.log`).

## How the optimiser works

**What the problem looks like.** Running the model shows three things that shape everything else:

1. Journey time is not a smooth or even monotonic function of throttle. The upshift rule (kW x dt against J) shifts up as soon as the next gear can still accelerate the car, and on hills the car hunts between gears. On the 8.3% climb in run E the speed saws between about 3 and 6 m/s, and on the 3% hill in run U it acts like a speed limiter at about 6.1 m/s. A small throttle change can move the arrival time by several seconds either way. More throttle can even mean a later arrival.
2. The time is counted in whole steps of 0.1 s, and only two step counts meet each target (for 200 s, 2000 and 2001 steps; 1999 steps gives 199.8999... s, just outside). So the feasible set is a thin shell, about 0.2 s of arrival time wide.
3. Energy is the drive force times the distance moved, so it's essentially work done at the wheels. Arriving early wastes energy, and so does arriving fast. The best profiles push hard early, then ease off and let the car run down to the line. The baseline car is still accelerating when it crosses the line.

**The method.**

* **N = 1 (the baseline).** A scan of 20,000 constant throttles, then three rounds of zooming in on the 20 best. Because time isn't monotonic in throttle, bisection on the time error (or a 1-D Nelder-Mead from 0.5) can't be trusted.
* **Fast simulation.** `vehopt/batch.py` runs a whole batch of profiles in lock-step with numpy. It's bit-for-bit identical to the scalar reference (tested), and 150 profiles cost about the same as 10. Run E, for example, takes about 0.35 s per batch of 144. This is what makes the rest affordable.
* **Warm starts up the chain.** N = 2 starts from the N = 1 answer with each throttle repeated twice, N = 4 from N = 2, and so on. The repeated profile reproduces the coarser simulation exactly (checked at run time). Only a strictly better, exactly feasible profile can replace it, so a finer N is never worse than a coarser one.
* **Search.** Six CMA-ES instances run side by side, and their samples are simulated together in one batch. Four restart from the best profile so far at step sizes from 0.01 to 0.2. Two restart from random profiles, so the search doesn't only look near the warm start. CMA-ES ranks samples instead of using gradients, so the jumps from gear changes and rpm rounding don't break it. It also learns which combinations of throttles trade time against energy.
* **Objective.** Inside the search each profile is scored with an augmented Lagrangian on the continuous arrival time: energy + mu x (time early or late) + a quadratic term. Here mu is the measured energy cost of one second of journey time, re-estimated as the search goes. This rewards a profile that arrives early by the energy it could still save, and turns the thin feasible shell into a smooth valley.
* **Projection.** Every 25 batches, and whenever an instance restarts, each instance's centre is slid along a "slow down / speed up" direction to the latest arrival that still meets the target. This takes one batch for a coarse scan and two for zooming in. Only profiles that meet the target exactly, by step count, can ever be reported.
* **Checks.** Every reported profile is re-simulated with the plain scalar model before it's written. `tests/test_results.py` does it again from the JSON files.

## Why it beats a nested Nelder-Mead

* **It can't fail to meet the target.** The nested search tries to steer the time onto a 0.2 s window with a 1-D Nelder-Mead over a scale factor. Because time jumps about with throttle, that inner search often lands outside the window and the whole outer step is wasted. In my re-creation it often ends with no valid profile at all (table above). Here the starting point is always a feasible profile, and only feasible profiles are ever reported.
* **It can't get worse as N rises.** The nested search starts every N from all-ones ratios and stops early. This search starts each N from the coarser answer, which it reproduces exactly.
* **It searches properly.** A Nelder-Mead simplex in 16 or 32 dimensions with `fatol = 1000 J` stops long before it's converged. Here each N gets about 40,000-170,000 simulations from several CMA-ES instances, some local and some global, plus projections.
* **It takes about the same wall time on the flat runs, and far less on the hilly ones, while doing 30-100 times as many simulations,** because the simulations are batched. Per N on the flat runs the two are within a factor of about two either way (B N = 32: 62 s here against 55 s). On E the nested search took 52 s for N = 1 and more than 15 minutes for N = 2, against 13 s and 85 s here.
* **It's tested.** 53 tests cover the model (curves, rounding, forces, the first step worked by hand, the kW-against-J upshift, time accumulation, energy balance, rolling back), exact agreement between the batch and scalar simulators, the optimiser on small cases checked against brute-force grids, and every reported result.

## Limits, and what I'm not sure of

* **These are best-found answers, not proven optima.** The model is rough at fine scale. Gear changes and the rounding of rpm to 100 make energy and arrival time jump in steps of tens to hundreds of joules and hundredths of a second. On the flat runs a finer N can only gain a few tens of joules over N = 8, and that's smaller than the roughness, so the curves flatten out. B found nothing better than its N = 4 answer at N = 8, 16 or 32, and C130 and C160 found nothing better at N = 32 than at N = 16. That isn't proof that nothing better exists. A second seed differs by up to about 0.1%.
* **Runs E and U are close to chaotic.** Because the car hunts gears on hills, a feasible profile there is partly a matter of luck. More search would probably find slightly lower energies. The U savings are small (under 2%) because most of the energy goes into lifting the car up the hill, and the gear hunting caps the speed whatever the throttle.
* **Many more simulations than the original.** The original used hundreds to a few thousand per run. This uses tens of thousands per N. It's only quicker because the simulations are batched. If simulations were expensive one by one, this method would be the wrong choice.
* **Quirks kept on purpose.** The upshift compares kW with J, a car held at zero speed creeps backwards, and energy can go negative while it does. I've kept these because the brief says the model is fixed. A profile that ever rolls back below 0 m is treated as infeasible, because the brief doesn't say which section or terrain cell applies at a negative position. None of the reported results come near that.
* **Rounding halves.** I round the rpm with numpy's round-half-to-even. If the original rounds halves up, results could only differ where an rpm lands exactly on an odd multiple of 50. I checked all 108,424 steps of the reported results and none does, so the reported numbers aren't affected.
* **The nested Nelder-Mead comparison is my own re-creation** from the brief's description, not the original code. The original may do better than my version in places, for example in how it scores a failed inner search.
* **Timing** was measured on this machine with nothing else running. Another machine will differ.
