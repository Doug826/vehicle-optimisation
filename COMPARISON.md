# v2 against the original optimiser

I compared [the v2 plan](docs/v2-plan.md) with the original optimiser under the original's rules. The two changes were bisection for the time match and the coarser resolution's profile as the next starting point. Every method uses the same car, routes, gear controller, 120 +/- 0.1 s window, constant-throttle baseline, throttle limits (strictly between 0.1 and 1), flat 1e10 penalty, random starting simplex and outer stopping rules.

Full tables and all figures are in [`results/compare/full/REPORT.md`](results/compare/full/REPORT.md). Regenerate with `python run.py compare` (about 13 minutes on 12 cores).

| Method | Time match | Start at each resolution |
| --- | --- | --- |
| A | 1-D Nelder-Mead (the original, unchanged) | flat profile |
| B | bisection, scoring the in-window run closest to 120 s | flat profile |
| C | as B | the coarser resolution's profile |
| D | bisection, accepting the first run inside the window | the coarser resolution's profile |

Method A, run through the comparison code, reproduces all ten throttle vectors published in `results/full` exactly.

## Result

Saving against the time-matched constant throttle. Simulations are cumulative: C and D are charged for every coarser solve they built on.

| Course | N | A | B | C | D | A sims | B sims | C sims | D sims |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rolling | 2 | 22.94% | 23.01% | 23.01% | 22.94% | 6,668 | 1,053 | 1,215 | 347 |
| rolling | 4 | 22.68% | 22.62% | 23.01% | 22.94% | 15,486 | 4,080 | 4,290 | 1,430 |
| rolling | 8 | 21.63% | 21.19% | 23.09% | 23.05% | 51,051 | 8,775 | 14,275 | 3,629 |
| rolling | 16 | 20.31% | 19.95% | 23.85% | 23.88% | 34,700 | 93,275 | 44,528 | 6,362 |
| rolling | 32 | - | - | 24.62% | 24.40% | - | - | 62,200 | 12,905 |
| flat | 2 | 29.81% | 29.83% | 29.83% | 29.82% | 5,618 | 1,288 | 1,450 | 344 |
| flat | 4 | 32.22% | 30.02% | 32.30% | 31.86% | 20,127 | 4,548 | 6,051 | 1,434 |
| flat | 8 | 31.48% | 28.83% | 32.57% | 32.34% | 34,573 | 12,300 | 17,148 | 3,758 |
| flat | 16 | 29.74% | 32.21% | 33.02% | 33.13% | 36,147 | 9,626 | 29,942 | 6,229 |
| flat | 32 | - | - | 33.05% | 33.16% | - | - | 43,320 | 9,346 |

| | Original (A), best | v2, best | Gain |
| --- | --- | --- | --- |
| Rolling mile | 22.94% (N = 2) | 24.62% (C, N = 32); 23.88% at N = 16 (D) | +1.7 points |
| Flat mile | 32.22% (N = 4) | 33.16% (D, N = 32); 33.13% at N = 16 (D) | +0.9 points |

![progress](results/compare/full/figures/2_energy_vs_calls_rolling.png)

## What each improvement bought

1. Bisection makes the time match about five times cheaper, and no better.
* On 43 identical shapes, bisection needs a median of 11 simulations per shape and matches 42. The original's Nelder-Mead needs a median of 48 with its retries and matches 42; from a single start it matches only 29.
* Inside a search, where bisection starts from the last successful throttle, B and C use 5 to 8 simulations per shape and D uses 1 to 2. A uses 40 to 90.
* With the same flat start, B finds much the same savings as A, sometimes a little better and sometimes worse (flat, N = 4: 30.0% against 32.2%). The differences come from the random starting simplex, not from the time match.
* B is not always cheaper. At 16 sections on the rolling mile its search wandered into shapes that cannot meet the time window and spent 93,275 simulations.

2. Starting from the coarser profile is what improves the answer.
* The original gets worse as sections are added: 22.9% at 2 sections falls to 20.3% at 16 on the rolling mile, because 16 ratios started from a flat profile do not converge in 500 iterations.
* C and D can only improve on the profile they inherit, so their saving rises with every doubling. Each inherited profile replayed as an identical drive.
* D reaches its 16-section result in 6,362 simulations in total on the rolling mile. A's five searches up to 16 sections use 109,128.

3. Going past 16 sections bought little. From 16 to 32 sections the rolling mile gains 0.5 to 0.8 points and the flat mile 0.03 points.

4. Accepting the first run inside the window (D) is cheap but arrives late. D's runs tend to finish near 120.1 s, the late edge of the window, which is worth about 1 kJ. When every finalist is re-timed to the run closest to 120 s, the ranking of the methods does not change at any resolution above 2 sections.

## How much is luck

The original draws its starting simplex at random. Repeating the 8-section rolling search with six seeds:

| Method | Lowest | Highest |
| --- | --- | --- |
| A | 20.3% | 25.1% |
| B | 20.0% | 24.8% |
| C | 23.0% | 24.9% |
| D | 23.0% | 25.6% |

![multistart](results/compare/full/figures/6_multistart.png)

The seed moves the result by more than the method does. With seed 2 the original reaches 25.1% at 8 sections, above its published 22.9%. So the published figures for A are one draw, not the method's limit. What C and D change is the worst case: they never fall below the 4-section result they start from.

## What the saving means

* Finishing speed. The baseline crosses the line at 19.8 m/s and the best profiles at about 12.3 m/s (rolling) and 9.6 m/s (flat). Requiring the optimised car to finish within 0.2 m/s of the baseline leaves a saving of 1.0 to 1.3% on the rolling mile.
* Time step. Replayed at 0.05 s and 0.025 s physics steps, the optimised profiles on the rolling mile drift out of the window by up to 0.47 s. Re-timed at the finer step, the best v2 profile uses 503.4 to 503.9 kJ (still about 24.3% below the baseline) and the original's best 513.9 to 514.4 kJ.
* Gear hunting. On the +7% climb at 0.70 throttle the controller makes 1 shift with the upshift margin and 377 without it, 362 of them reversed within 2 s.

## Rule changes (not like for like)

| | Rolling | Flat |
| --- | --- | --- |
| Original optimiser, original rules (A, best) | 22.9% | 32.2% |
| v2, original rules (best of C, D) | 24.6% | 33.2% |
| Method D with the 0.1 throttle floor removed | 29.6% | 35.3% |
| First reconstruction, v1.0.0 (coasting at zero throttle allowed) | 28.65% | 33.4% |

The 0.1 throttle floor costs about 5 points on the rolling mile and 2 on the flat mile. That is a change to the problem, so those rows are not improvements of the method.

## How the v2 plan changed

The first version of v2 ([the v2 plan](docs/v2-plan.md)) was written against the first reconstruction. Under the original's rules:

* The admissible throttle interval for a shape comes from the limits 0.1 and 1, not from zero and one.
* B and C score the in-window run closest to 120 s, because the original's time match minimises the time error. The initial reconstruction's own acceptance rule (first run inside the window) is method D.
* An earlier variant that scored only runs within 0.02 s of the target was dropped. Arrival time jumps by about 0.05 s as throttle changes, so that target often cannot be met.
* Each search stops by the original's rules (500 iterations and the per-N evaluation cap), not on a simulation budget. No method caches simulations.
