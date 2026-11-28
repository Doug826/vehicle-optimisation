# v2 comparison (quick)

Reconstruction on substitute inputs (calibrated Fiesta 1.25 82 PS). Every method obeys the original optimiser's rules: throttle ratios to the first section, every throttle strictly between 0.1 and 1.0, a flat penalty for a missed time window, 120 +/- 0.1 s, free finishing speed unless stated. Savings are against the time-matched constant throttle.

| Method | Time match | Start at each resolution |
|---|---|---|
| A | 1-D Nelder-Mead (the original, unchanged) | flat profile |
| B | bisection, in-window run closest to the target | flat profile |
| C | as B | the coarser resolution's profile |
| D | bisection, first run inside the window | the coarser resolution's profile |

![overlay](figures/1_overlay_rolling.png)

![progress](figures/2_energy_vs_calls_rolling.png)

Constant-throttle baseline, rolling: throttle 0.4371, 665.4 kJ, 119.951 s, finish 19.85 m/s (1/2 m v^2 = 207.8 kJ), 50 simulations to find.

## Saving and cost by resolution

Saving in percent; simulations are cumulative (C and D include every coarser solve).

| course | N | A saving % | B saving % | C saving % | D saving % | A sims | B sims | C sims | D sims |
|---|---|---|---|---|---|---|---|---|---|
| rolling | 1 | 0.00 | 0.19 | 0.19 | 0.19 | 815 | 107 | 107 | 21 |
| rolling | 2 | 22.94 | 22.90 | 22.90 | 22.94 | 3321 | 245 | 351 | 179 |
| rolling | 4 | 22.63 | 22.56 | 23.13 | 22.94 | 5789 | 445 | 781 | 542 |

## Full results, rolling mile

| method | N | energy kJ | saving % | time error s | finish m/s | 1/2mv^2 kJ | shifts | sims | sims (cum.) | first in-window run at | shapes scored | sims per shape | wall s | stopped on a limit | best run seen, saving % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 1 | 665.44 | 0.00 | -0.05 | 19.85 | 207.78 | 8 | 815 | 815 | 16 | 15 | 54.33 | 2.46 | yes | 0.15 |
| B | 1 | 664.16 | 0.19 | 0.03 | 19.84 | 207.59 | 8 | 107 | 107 | 7 | 15 | 7.13 | 0.62 | yes | 0.19 |
| C | 1 | 664.16 | 0.19 | 0.03 | 19.84 | 207.59 | 8 | 107 | 107 | 7 | 15 | 7.13 | 0.63 | yes | 0.19 |
| D | 1 | 664.16 | 0.19 | 0.03 | 19.84 | 207.59 | 8 | 21 | 21 | 7 | 15 | 1.40 | 0.35 | yes | 0.19 |
| A | 2 | 512.82 | 22.94 | -0.03 | 12.59 | 83.63 | 8 | 3321 | 3321 | 16 | 40 | 83.03 | 8.98 | yes | 22.94 |
| B | 2 | 513.08 | 22.90 | 0.06 | 12.60 | 83.78 | 8 | 245 | 245 | 7 | 40 | 6.12 | 0.65 | yes | 22.90 |
| C | 2 | 513.08 | 22.90 | 0.06 | 12.60 | 83.78 | 8 | 244 | 351 | 108 | 40 | 6.10 | 0.71 | yes | 22.90 |
| D | 2 | 512.78 | 22.94 | 0.10 | 12.60 | 83.78 | 8 | 158 | 179 | 22 | 40 | 3.95 | 0.43 | yes | 22.94 |
| A | 4 | 514.87 | 22.63 | 0.09 | 12.76 | 85.92 | 8 | 5789 | 5789 | 16 | 80 | 72.36 | 14.57 | yes | 22.64 |
| B | 4 | 515.30 | 22.56 | 0.09 | 12.76 | 85.82 | 8 | 445 | 445 | 7 | 80 | 5.56 | 1.24 | yes | 22.56 |
| C | 4 | 511.51 | 23.13 | 0.07 | 12.47 | 82.08 | 8 | 430 | 781 | 352 | 80 | 5.38 | 1.21 | yes | 23.13 |
| D | 4 | 512.78 | 22.94 | 0.10 | 12.60 | 83.78 | 8 | 363 | 542 | 180 | 80 | 4.54 | 1.02 | yes | 22.94 |

"Stopped on a limit" means the outer search hit its iteration or evaluation cap before converging. "Best run seen" is the lowest-energy in-window run met anywhere in the search; the reported run follows the original rule (the converged ratios through the time match).

## Time-match solvers on identical shapes

![scans](figures/3_inner_scans.png)

![cost](figures/4_inner_cost.png)

| solver | shapes | matched | median sims | mean sims | max sims |
|---|---|---|---|---|---|
| A: Nelder-Mead, one start | 9 | 5 | 38.0 | 27.1 | 56 |
| A: Nelder-Mead with retries | 9 | 9 | 48.0 | 45.1 | 56 |
| B: bisection, closest to target | 9 | 9 | 11.0 | 10.9 | 14 |
| D: bisection, first in window | 9 | 9 | 8.0 | 9.2 | 13 |

| shape | solver | matched | sims | time error s | energy kJ | outcome |
|---|---|---|---|---|---|---|
| flat (constant shape) | A: Nelder-Mead, one start | yes | 50 | -0.05 | 665.44 | Optimization terminated successfully. x1 |
| flat (constant shape) | A: Nelder-Mead with retries | yes | 50 | -0.05 | 665.44 | Optimization terminated successfully. x1 |
| flat (constant shape) | B: bisection, closest to target | yes | 9 | 0.03 | 664.16 | closest in-window run x1 |
| flat (constant shape) | D: bisection, first in window | yes | 7 | 0.03 | 664.16 | hit by bisect x1 |
| hill profile 1 (A, N=4) | A: Nelder-Mead, one start | no | 0 | - | - | Optimization terminated successfully. x1 |
| hill profile 1 (A, N=4) | A: Nelder-Mead with retries | yes | 50 | 0.09 | 514.87 | Optimization terminated successfully. x4 |
| hill profile 1 (A, N=4) | B: bisection, closest to target | yes | 8 | -0.08 | 516.58 | hit by bisect x1 |
| hill profile 1 (A, N=4) | D: bisection, first in window | yes | 8 | -0.08 | 516.58 | hit by bisect x1 |
| hill profile 2 (A, N=2) | A: Nelder-Mead, one start | no | 0 | - | - | Optimization terminated successfully. x1 |
| hill profile 2 (A, N=2) | A: Nelder-Mead with retries | yes | 44 | -0.03 | 512.82 | Optimization terminated successfully. x4 |
| hill profile 2 (A, N=2) | B: bisection, closest to target | yes | 7 | -0.06 | 512.50 | closest in-window run x1 |
| hill profile 2 (A, N=2) | D: bisection, first in window | yes | 7 | -0.06 | 512.50 | hit by bisect x1 |

## Resolution

![resolution](figures/5_resolution.png)

### Finalists re-timed

Each reported profile keeps its shape and is re-timed to the in-window run closest to 120 s, so methods that finish at different ends of the window can be ranked fairly.

| course | N | method | energy kJ | time error s | re-timed energy kJ | re-timed time error s | rank | rank re-timed |
|---|---|---|---|---|---|---|---|---|
| rolling | 1 | A | 665.441 | -0.049 | 664.676 | 0.024 | 4 | 4 |
| rolling | 1 | B | 664.158 | 0.032 | 664.671 | 0.025 | 1 | 1 |
| rolling | 1 | C | 664.158 | 0.032 | 664.671 | 0.025 | 2 | 2 |
| rolling | 1 | D | 664.158 | 0.032 | 664.671 | 0.025 | 3 | 3 |
| rolling | 2 | A | 512.818 | -0.035 | 512.818 | -0.035 | 2 | 1 |
| rolling | 2 | B | 513.081 | 0.064 | 513.806 | -0.033 | 3 | 2 |
| rolling | 2 | C | 513.081 | 0.064 | 513.806 | -0.033 | 4 | 3 |
| rolling | 2 | D | 512.781 | 0.095 | 514.612 | 0.030 | 1 | 4 |
| rolling | 4 | A | 514.869 | 0.087 | 516.083 | -0.041 | 3 | 3 |
| rolling | 4 | B | 515.301 | 0.092 | 516.494 | 0.070 | 4 | 4 |
| rolling | 4 | C | 511.511 | 0.075 | 512.215 | 0.053 | 1 | 1 |
| rolling | 4 | D | 512.781 | 0.095 | 514.612 | 0.030 | 2 | 2 |

## Time-step sensitivity (controller 0.1 s, forecast 1.0 s fixed)

![dt](figures/7_time_step.png)

| profile | step s | time error s | in window | energy kJ | shifts | same shift sequence | largest shift move m | re-timed energy kJ | re-timed time error s |
|---|---|---|---|---|---|---|---|---|---|
| rolling: constant | 0.100 | -0.049 | yes | 665.441 | 8 | yes | 0.000 | - | - |
| rolling: constant | 0.050 | -0.076 | yes | 665.556 | 8 | yes | 1.317 | - | - |
| rolling: constant | 0.025 | -0.065 | yes | 665.805 | 8 | yes | 1.312 | - | - |
| rolling: A best (A, N=2) | 0.100 | -0.035 | yes | 512.818 | 8 | yes | 0.000 | - | - |
| rolling: A best (A, N=2) | 0.050 | 0.117 | no | 513.626 | 8 | yes | 1.659 | 513.986 | 0.000 |
| rolling: A best (A, N=2) | 0.025 | 0.219 | no | 513.384 | 8 | yes | 1.786 | 514.444 | -0.001 |
| rolling: v2 best (C, N=4) | 0.100 | 0.075 | yes | 511.511 | 8 | yes | 0.000 | - | - |
| rolling: v2 best (C, N=4) | 0.050 | 0.492 | no | 511.285 | 8 | yes | 2.581 | 513.283 | 0.001 |
| rolling: v2 best (C, N=4) | 0.025 | 0.590 | no | 511.163 | 8 | yes | 3.099 | 513.463 | -0.012 |

## Gear hunting

![hunting](figures/8_gear_hunting.png)

| upshift margin | shifts on the climb | rapid reversals | time s | energy kJ |
|---|---|---|---|---|
| enabled | 1 | 0 | 119.35 | 1584.92 |
| disabled | 377 | 362 | 154.34 | 1352.09 |

## Provenance

* Saved reference case replays with the current simulator: yes (`reference_replay.csv`).
* Settings: `config/substitute.json` (car, routes, rules) and `config/experiment.json` (methods).
* Software: python 3.14.7, platform Windows-11-10.0.26200-SP0, numpy 2.5.2, scipy 1.18.1, matplotlib 3.11.2, numba 0.68.1.
* Total wall time 33 s.
