# v2 comparison (full)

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

Constant-throttle baseline, flat: throttle 0.3527, 683.9 kJ, 120.000 s, finish 20.27 m/s (1/2 m v^2 = 216.8 kJ), 84 simulations to find.

## Saving and cost by resolution

Saving in percent; simulations are cumulative (C and D include every coarser solve).

| course | N | A saving % | B saving % | C saving % | D saving % | A sims | B sims | C sims | D sims |
|---|---|---|---|---|---|---|---|---|---|
| rolling | 1 | 0.00 | 0.19 | 0.19 | 0.19 | 1223 | 163 | 163 | 29 |
| rolling | 2 | 22.94 | 23.01 | 23.01 | 22.94 | 6668 | 1053 | 1215 | 347 |
| rolling | 4 | 22.68 | 22.62 | 23.01 | 22.94 | 15486 | 4080 | 4290 | 1430 |
| rolling | 8 | 21.63 | 21.19 | 23.09 | 23.05 | 51051 | 8775 | 14275 | 3629 |
| rolling | 16 | 20.31 | 19.95 | 23.85 | 23.88 | 34700 | 93275 | 44528 | 6362 |
| rolling | 32 | - | - | 24.62 | 24.40 | - | - | 62200 | 12905 |
| flat | 1 | 0.00 | 0.00 | 0.00 | 0.00 | 2039 | 165 | 165 | 29 |
| flat | 2 | 29.81 | 29.83 | 29.83 | 29.82 | 5618 | 1288 | 1450 | 344 |
| flat | 4 | 32.22 | 30.02 | 32.30 | 31.86 | 20127 | 4548 | 6051 | 1434 |
| flat | 8 | 31.48 | 28.83 | 32.57 | 32.34 | 34573 | 12300 | 17148 | 3758 |
| flat | 16 | 29.74 | 32.21 | 33.02 | 33.13 | 36147 | 9626 | 29942 | 6229 |
| flat | 32 | - | - | 33.05 | 33.16 | - | - | 43320 | 9346 |

## Full results, rolling mile

| method | N | energy kJ | saving % | time error s | finish m/s | 1/2mv^2 kJ | shifts | sims | sims (cum.) | first in-window run at | shapes scored | sims per shape | wall s | stopped on a limit | best run seen, saving % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 1 | 665.44 | 0.00 | -0.05 | 19.85 | 207.78 | 8 | 1223 | 1223 | 16 | 23 | 53.17 | 4.40 | no | 0.15 |
| B | 1 | 664.16 | 0.19 | 0.03 | 19.84 | 207.59 | 8 | 163 | 163 | 7 | 23 | 7.09 | 0.92 | no | 0.19 |
| C | 1 | 664.16 | 0.19 | 0.03 | 19.84 | 207.59 | 8 | 163 | 163 | 7 | 23 | 7.09 | 0.91 | no | 0.19 |
| D | 1 | 664.16 | 0.19 | 0.03 | 19.84 | 207.59 | 8 | 29 | 29 | 7 | 23 | 1.26 | 0.48 | no | 0.19 |
| A | 2 | 512.77 | 22.94 | -0.03 | 12.59 | 83.59 | 8 | 6668 | 6668 | 16 | 94 | 70.94 | 26.29 | no | 22.94 |
| B | 2 | 512.33 | 23.01 | -0.04 | 12.59 | 83.57 | 8 | 1053 | 1053 | 7 | 200 | 5.26 | 3.50 | yes | 23.03 |
| C | 2 | 512.33 | 23.01 | -0.04 | 12.59 | 83.57 | 8 | 1052 | 1215 | 164 | 200 | 5.26 | 3.53 | yes | 23.03 |
| D | 2 | 512.78 | 22.94 | 0.10 | 12.60 | 83.78 | 8 | 318 | 347 | 30 | 200 | 1.59 | 1.06 | yes | 22.94 |
| A | 4 | 514.53 | 22.68 | 0.09 | 12.76 | 85.89 | 8 | 15486 | 15486 | 16 | 300 | 51.62 | 69.11 | no | 22.69 |
| B | 4 | 514.95 | 22.62 | 0.09 | 12.77 | 86.07 | 8 | 4080 | 4080 | 7 | 600 | 6.80 | 13.76 | yes | 22.62 |
| C | 4 | 512.33 | 23.01 | -0.04 | 12.59 | 83.57 | 8 | 3075 | 4290 | 1216 | 600 | 5.12 | 10.46 | yes | 23.01 |
| D | 4 | 512.78 | 22.94 | 0.10 | 12.60 | 83.78 | 8 | 1083 | 1430 | 348 | 600 | 1.80 | 3.54 | yes | 22.94 |
| A | 8 | 521.49 | 21.63 | -0.04 | 13.43 | 95.11 | 8 | 51051 | 51051 | 16 | 916 | 55.73 | 179.60 | yes | 21.63 |
| B | 8 | 524.46 | 21.19 | 0.09 | 13.51 | 96.33 | 8 | 8775 | 8775 | 7 | 1270 | 6.91 | 41.62 | yes | 21.21 |
| C | 8 | 511.80 | 23.09 | 0.06 | 12.56 | 83.20 | 8 | 9985 | 14275 | 4291 | 2000 | 4.99 | 47.26 | yes | 23.09 |
| D | 8 | 512.04 | 23.05 | -0.01 | 12.57 | 83.35 | 8 | 2199 | 3629 | 1431 | 2000 | 1.10 | 7.39 | yes | 23.05 |
| A | 16 | 530.28 | 20.31 | 0.05 | 13.98 | 103.08 | 8 | 34700 | 34700 | 16 | 874 | 39.70 | 105.54 | yes | 20.32 |
| B | 16 | 532.67 | 19.95 | 0.10 | 14.10 | 104.81 | 8 | 93275 | 93275 | 7 | 5000 | 18.66 | 317.53 | yes | 19.95 |
| C | 16 | 506.76 | 23.85 | 0.09 | 12.46 | 81.86 | 8 | 30253 | 44528 | 14276 | 5000 | 6.05 | 123.60 | yes | 23.85 |
| D | 16 | 506.53 | 23.88 | 0.09 | 12.50 | 82.41 | 8 | 2733 | 6362 | 3630 | 1826 | 1.50 | 10.67 | yes | 23.88 |
| C | 32 | 501.58 | 24.62 | 0.04 | 12.30 | 79.82 | 8 | 17672 | 62200 | 44529 | 2262 | 7.81 | 59.26 | yes | 24.65 |
| D | 32 | 503.08 | 24.40 | 0.09 | 12.41 | 81.26 | 8 | 6543 | 12905 | 6363 | 5000 | 1.31 | 31.87 | yes | 24.40 |

## Full results, flat mile

| method | N | energy kJ | saving % | time error s | finish m/s | 1/2mv^2 kJ | shifts | sims | sims (cum.) | first in-window run at | shapes scored | sims per shape | wall s | stopped on a limit | best run seen, saving % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 1 | 683.87 | 0.00 | 0.00 | 20.27 | 216.79 | 3 | 2039 | 2039 | 58 | 23 | 88.65 | 7.50 | no | 0.15 |
| B | 1 | 683.85 | 0.00 | 0.00 | 20.27 | 216.78 | 3 | 165 | 165 | 7 | 23 | 7.17 | 1.02 | no | 0.00 |
| C | 1 | 683.85 | 0.00 | 0.00 | 20.27 | 216.78 | 3 | 165 | 165 | 7 | 23 | 7.17 | 1.04 | no | 0.00 |
| D | 1 | 683.85 | 0.00 | 0.00 | 20.27 | 216.78 | 3 | 29 | 29 | 7 | 23 | 1.26 | 0.50 | no | 0.00 |
| A | 2 | 480.04 | 29.81 | 0.00 | 10.87 | 62.33 | 5 | 5618 | 5618 | 58 | 98 | 57.33 | 22.01 | no | 29.84 |
| B | 2 | 479.84 | 29.83 | 0.07 | 10.87 | 62.35 | 5 | 1288 | 1288 | 7 | 200 | 6.44 | 4.11 | yes | 29.85 |
| C | 2 | 479.84 | 29.83 | 0.07 | 10.87 | 62.35 | 5 | 1285 | 1450 | 166 | 200 | 6.42 | 4.18 | yes | 29.85 |
| D | 2 | 479.93 | 29.82 | 0.06 | 10.88 | 62.40 | 5 | 315 | 344 | 30 | 200 | 1.57 | 1.03 | yes | 29.82 |
| A | 4 | 463.51 | 32.22 | 0.08 | 10.09 | 53.71 | 5 | 20127 | 20127 | 58 | 383 | 52.55 | 87.88 | no | 32.24 |
| B | 4 | 478.58 | 30.02 | 0.05 | 11.23 | 66.52 | 5 | 4548 | 4548 | 7 | 600 | 7.58 | 16.02 | yes | 30.05 |
| C | 4 | 462.99 | 32.30 | 0.10 | 9.65 | 49.16 | 5 | 4601 | 6051 | 1451 | 600 | 7.67 | 16.64 | yes | 32.30 |
| D | 4 | 466.01 | 31.86 | 0.09 | 10.01 | 52.82 | 5 | 1090 | 1434 | 345 | 600 | 1.82 | 3.55 | yes | 31.86 |
| A | 8 | 468.56 | 31.48 | 0.02 | 10.35 | 56.55 | 5 | 34573 | 34573 | 58 | 907 | 38.12 | 124.00 | yes | 31.53 |
| B | 8 | 486.69 | 28.83 | 0.10 | 11.38 | 68.29 | 5 | 12300 | 12300 | 7 | 2000 | 6.15 | 57.17 | yes | 28.85 |
| C | 8 | 461.17 | 32.57 | 0.10 | 9.53 | 47.89 | 5 | 11097 | 17148 | 6052 | 1434 | 7.74 | 51.77 | yes | 32.57 |
| D | 8 | 462.73 | 32.34 | 0.10 | 9.74 | 50.07 | 5 | 2324 | 3758 | 1435 | 2000 | 1.16 | 7.57 | yes | 32.34 |
| A | 16 | 480.51 | 29.74 | 0.06 | 11.70 | 72.20 | 4 | 36147 | 36147 | 58 | 883 | 40.94 | 111.03 | yes | 29.78 |
| B | 16 | 463.60 | 32.21 | 0.09 | 10.60 | 59.22 | 5 | 9626 | 9626 | 7 | 1523 | 6.32 | 38.76 | yes | 32.22 |
| C | 16 | 458.07 | 33.02 | 0.09 | 9.60 | 48.64 | 5 | 12794 | 29942 | 17149 | 1827 | 7.00 | 52.55 | yes | 33.02 |
| D | 16 | 457.31 | 33.13 | 0.10 | 9.59 | 48.48 | 5 | 2471 | 6229 | 3759 | 1604 | 1.54 | 9.62 | yes | 33.13 |
| C | 32 | 457.84 | 33.05 | 0.08 | 9.65 | 49.17 | 5 | 13378 | 43320 | 29943 | 2195 | 6.09 | 53.02 | yes | 33.07 |
| D | 32 | 457.08 | 33.16 | 0.10 | 9.65 | 49.17 | 5 | 3117 | 9346 | 6230 | 2350 | 1.33 | 15.88 | yes | 33.16 |

![overlay](figures/1_overlay_flat.png)

![progress](figures/2_energy_vs_calls_flat.png)

"Stopped on a limit" means the outer search hit its iteration or evaluation cap before converging. "Best run seen" is the lowest-energy in-window run met anywhere in the search; the reported run follows the original rule (the converged ratios through the time match).

## Time-match solvers on identical shapes

![scans](figures/3_inner_scans.png)

![cost](figures/4_inner_cost.png)

| solver | shapes | matched | median sims | mean sims | max sims |
|---|---|---|---|---|---|
| A: Nelder-Mead, one start | 43 | 29 | 44.0 | 34.2 | 59 |
| A: Nelder-Mead with retries | 43 | 42 | 48.0 | 51.8 | 228 |
| B: bisection, closest to target | 43 | 42 | 11.0 | 11.7 | 16 |
| D: bisection, first in window | 43 | 42 | 10.0 | 9.9 | 16 |

| shape | solver | matched | sims | time error s | energy kJ | outcome |
|---|---|---|---|---|---|---|
| flat (constant shape) | A: Nelder-Mead, one start | yes | 50 | -0.05 | 665.44 | Optimization terminated successfully. x1 |
| flat (constant shape) | A: Nelder-Mead with retries | yes | 50 | -0.05 | 665.44 | Optimization terminated successfully. x1 |
| flat (constant shape) | B: bisection, closest to target | yes | 9 | 0.03 | 664.16 | closest in-window run x1 |
| flat (constant shape) | D: bisection, first in window | yes | 7 | 0.03 | 664.16 | hit by bisect x1 |
| hill profile 1 (A, N=8) | A: Nelder-Mead, one start | no | 0 | - | - | Optimization terminated successfully. x1 |
| hill profile 1 (A, N=8) | A: Nelder-Mead with retries | yes | 54 | -0.04 | 521.49 | Optimization terminated successfully. x4 |
| hill profile 1 (A, N=8) | B: bisection, closest to target | yes | 7 | -0.04 | 522.66 | closest in-window run x1 |
| hill profile 1 (A, N=8) | D: bisection, first in window | yes | 6 | -0.07 | 523.31 | hit by bisect x1 |
| hill profile 2 (A, N=16) | A: Nelder-Mead, one start | no | 0 | - | - | Optimization terminated successfully. x1 |
| hill profile 2 (A, N=16) | A: Nelder-Mead with retries | yes | 34 | 0.05 | 530.28 | Optimization terminated successfully. x4 |
| hill profile 2 (A, N=16) | B: bisection, closest to target | yes | 7 | 0.04 | 531.38 | hit by bisect x1 |
| hill profile 2 (A, N=16) | D: bisection, first in window | yes | 7 | 0.04 | 531.38 | hit by bisect x1 |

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
| rolling | 2 | A | 512.771 | -0.029 | 512.771 | -0.029 | 3 | 3 |
| rolling | 2 | B | 512.333 | -0.038 | 512.333 | -0.038 | 1 | 1 |
| rolling | 2 | C | 512.333 | -0.038 | 512.333 | -0.038 | 2 | 2 |
| rolling | 2 | D | 512.781 | 0.095 | 514.612 | 0.030 | 4 | 4 |
| rolling | 4 | A | 514.535 | 0.085 | 515.793 | -0.050 | 3 | 3 |
| rolling | 4 | B | 514.948 | 0.095 | 516.178 | -0.073 | 4 | 4 |
| rolling | 4 | C | 512.333 | -0.038 | 512.333 | -0.038 | 1 | 1 |
| rolling | 4 | D | 512.781 | 0.095 | 514.612 | 0.030 | 2 | 2 |
| rolling | 8 | A | 521.488 | -0.038 | 521.488 | -0.038 | 3 | 3 |
| rolling | 8 | B | 524.459 | 0.089 | 525.208 | 0.032 | 4 | 4 |
| rolling | 8 | C | 511.798 | 0.057 | 511.798 | 0.057 | 1 | 1 |
| rolling | 8 | D | 512.041 | -0.008 | 512.025 | -0.006 | 2 | 2 |
| rolling | 16 | A | 530.281 | 0.052 | 531.491 | 0.030 | 3 | 3 |
| rolling | 16 | B | 532.673 | 0.100 | 532.673 | 0.100 | 4 | 4 |
| rolling | 16 | C | 506.765 | 0.094 | 507.810 | -0.051 | 2 | 2 |
| rolling | 16 | D | 506.527 | 0.091 | 507.747 | -0.079 | 1 | 1 |
| rolling | 32 | C | 501.582 | 0.040 | 502.238 | 0.000 | 1 | 1 |
| rolling | 32 | D | 503.079 | 0.090 | 505.456 | -0.010 | 2 | 2 |
| flat | 1 | A | 683.875 | 0.000 | 683.875 | 0.000 | 4 | 1 |
| flat | 1 | B | 683.854 | 0.003 | 683.884 | -0.001 | 1 | 2 |
| flat | 1 | C | 683.854 | 0.003 | 683.884 | -0.001 | 2 | 3 |
| flat | 1 | D | 683.854 | 0.003 | 683.884 | -0.001 | 3 | 4 |
| flat | 2 | A | 480.039 | 0.001 | 480.039 | 0.001 | 4 | 1 |
| flat | 2 | B | 479.844 | 0.071 | 480.196 | -0.001 | 1 | 2 |
| flat | 2 | C | 479.844 | 0.071 | 480.196 | -0.001 | 2 | 3 |
| flat | 2 | D | 479.931 | 0.056 | 480.221 | 0.001 | 3 | 4 |
| flat | 4 | A | 463.512 | 0.082 | 463.913 | -0.017 | 2 | 2 |
| flat | 4 | B | 478.580 | 0.048 | 478.748 | -0.001 | 4 | 4 |
| flat | 4 | C | 462.991 | 0.097 | 463.417 | 0.000 | 1 | 1 |
| flat | 4 | D | 466.008 | 0.094 | 466.421 | 0.001 | 3 | 3 |
| flat | 8 | A | 468.565 | 0.024 | 468.619 | 0.012 | 3 | 3 |
| flat | 8 | B | 486.689 | 0.099 | 487.096 | -0.001 | 4 | 4 |
| flat | 8 | C | 461.166 | 0.099 | 461.596 | 0.001 | 1 | 1 |
| flat | 8 | D | 462.729 | 0.099 | 463.436 | 0.001 | 2 | 2 |
| flat | 16 | A | 480.508 | 0.064 | 480.983 | -0.045 | 4 | 4 |
| flat | 16 | B | 463.598 | 0.095 | 464.020 | 0.000 | 3 | 3 |
| flat | 16 | C | 458.066 | 0.093 | 458.476 | 0.000 | 2 | 2 |
| flat | 16 | D | 457.310 | 0.098 | 457.724 | 0.000 | 1 | 1 |
| flat | 32 | C | 457.838 | 0.080 | 458.187 | -0.001 | 2 | 2 |
| flat | 32 | D | 457.082 | 0.099 | 457.514 | 0.000 | 1 | 1 |

## Other starting simplexes (rolling, N = 8)

![ms](figures/6_multistart.png)

| method | seed | energy kJ | saving % | time error s | sims | stopped on a limit |
|---|---|---|---|---|---|---|
| A | 2024 | 521.49 | 21.63 | -0.04 | 51051 | yes |
| A | 1 | 501.40 | 24.65 | 0.07 | 43651 | yes |
| A | 2 | 498.73 | 25.05 | 0.03 | 27476 | no |
| A | 3 | 502.66 | 24.46 | 0.00 | 38544 | yes |
| A | 4 | 530.30 | 20.31 | 0.00 | 41056 | no |
| A | 5 | 500.47 | 24.79 | 0.10 | 29824 | no |
| B | 2024 | 524.46 | 21.19 | 0.09 | 8775 | yes |
| B | 1 | 500.70 | 24.76 | 0.00 | 10008 | yes |
| B | 2 | 501.42 | 24.65 | 0.09 | 9645 | yes |
| B | 3 | 506.78 | 23.84 | 0.04 | 12604 | yes |
| B | 4 | 532.47 | 19.98 | 0.06 | 14132 | yes |
| B | 5 | 501.10 | 24.70 | 0.09 | 10685 | yes |
| C | 2024 | 511.80 | 23.09 | 0.06 | 9985 | yes |
| C | 1 | 499.99 | 24.86 | 0.10 | 10008 | yes |
| C | 2 | 501.86 | 24.58 | 0.04 | 15838 | yes |
| C | 3 | 512.33 | 23.01 | -0.04 | 10049 | yes |
| C | 4 | 499.91 | 24.88 | 0.09 | 6945 | yes |
| C | 5 | 512.33 | 23.01 | -0.04 | 9990 | yes |
| D | 2024 | 512.04 | 23.05 | -0.01 | 2199 | yes |
| D | 1 | 501.03 | 24.71 | 0.05 | 2416 | yes |
| D | 2 | 499.14 | 24.99 | 0.09 | 3003 | yes |
| D | 3 | 512.66 | 22.96 | 0.09 | 1986 | yes |
| D | 4 | 495.07 | 25.60 | 0.04 | 2780 | yes |
| D | 5 | 512.01 | 23.06 | 0.05 | 1817 | yes |

## Matched finishing speed (rolling, within 0.2 m/s of the constant car)

| N | baseline kJ | baseline finish m/s | energy kJ | finish m/s | time error s | saving % | kept the baseline | sims |
|---|---|---|---|---|---|---|---|---|
| 4 | 665.44 | 19.85 | 659.03 | 19.65 | -0.07 | 0.96 | no | 4257 |
| 8 | 665.44 | 19.85 | 656.87 | 19.65 | 0.07 | 1.29 | no | 14175 |
| 16 | 665.44 | 19.85 | 657.20 | 19.65 | 0.09 | 1.24 | no | 11573 |

## Rule changes (not like for like)

These runs change a rule of the problem, so they are not comparable with A to D above.

### D with the 0.1 throttle floor removed (any throttle above zero)

| course | N | saving % | method D under the rules, saving % | finish m/s | lowest throttle used | sims (cum.) |
|---|---|---|---|---|---|---|
| rolling | 1 | 0.193 | 0.193 | 19.838 | 0.436 | 29 |
| rolling | 2 | 26.946 | 22.941 | 10.213 | 0.000 | 422 |
| rolling | 4 | 27.028 | 22.941 | 10.229 | 0.000 | 1517 |
| rolling | 8 | 27.210 | 23.052 | 10.239 | 0.000 | 4112 |
| rolling | 16 | 29.603 | 23.881 | 10.271 | 0.000 | 10438 |
| rolling | 32 | 29.608 | 24.399 | 10.270 | 0.000 | 16628 |
| flat | 1 | 0.003 | 0.003 | 20.272 | 0.353 | 29 |
| flat | 2 | 32.741 | 29.822 | 8.305 | 0.001 | 343 |
| flat | 4 | 34.589 | 31.858 | 7.952 | 0.000 | 1395 |
| flat | 8 | 34.964 | 32.337 | 7.916 | 0.000 | 4082 |
| flat | 16 | 35.276 | 33.130 | 8.001 | 0.000 | 10194 |
| flat | 32 | 35.300 | 33.163 | 8.054 | 0.000 | 13782 |

## Time-step sensitivity (controller 0.1 s, forecast 1.0 s fixed)

![dt](figures/7_time_step.png)

| profile | step s | time error s | in window | energy kJ | shifts | same shift sequence | largest shift move m | re-timed energy kJ | re-timed time error s |
|---|---|---|---|---|---|---|---|---|---|
| rolling: constant | 0.100 | -0.049 | yes | 665.441 | 8 | yes | 0.000 | - | - |
| rolling: constant | 0.050 | -0.076 | yes | 665.556 | 8 | yes | 1.317 | - | - |
| rolling: constant | 0.025 | -0.065 | yes | 665.805 | 8 | yes | 1.312 | - | - |
| rolling: A best (A, N=2) | 0.100 | -0.029 | yes | 512.771 | 8 | yes | 0.000 | - | - |
| rolling: A best (A, N=2) | 0.050 | 0.123 | no | 513.578 | 8 | yes | 1.659 | 513.869 | -0.000 |
| rolling: A best (A, N=2) | 0.025 | 0.225 | no | 513.337 | 8 | yes | 1.785 | 514.396 | 0.005 |
| rolling: v2 best (C, N=32) | 0.100 | 0.040 | yes | 501.582 | 8 | yes | 0.000 | - | - |
| rolling: v2 best (C, N=32) | 0.050 | 0.467 | no | 501.599 | 8 | yes | 2.801 | 503.403 | -0.036 |
| rolling: v2 best (C, N=32) | 0.025 | 0.414 | no | 502.107 | 8 | yes | 2.265 | 503.946 | 0.006 |
| flat: constant | 0.100 | 0.000 | yes | 683.875 | 3 | yes | 0.000 | - | - |
| flat: constant | 0.050 | -0.034 | yes | 684.370 | 3 | yes | 0.058 | - | - |
| flat: constant | 0.025 | -0.051 | yes | 684.617 | 3 | yes | 0.087 | - | - |
| flat: A best (A, N=4) | 0.100 | 0.082 | yes | 463.512 | 5 | yes | 0.000 | - | - |
| flat: A best (A, N=4) | 0.050 | 0.216 | no | 463.438 | 5 | yes | 2.309 | 464.383 | 0.001 |
| flat: A best (A, N=4) | 0.025 | 0.222 | no | 463.615 | 5 | yes | 3.467 | 464.641 | -0.000 |
| flat: v2 best (D, N=32) | 0.100 | 0.099 | yes | 457.082 | 5 | yes | 0.000 | - | - |
| flat: v2 best (D, N=32) | 0.050 | -0.055 | yes | 458.269 | 5 | yes | 1.385 | - | - |
| flat: v2 best (D, N=32) | 0.025 | -0.031 | yes | 458.395 | 5 | yes | 1.329 | - | - |

## Gear hunting

![hunting](figures/8_gear_hunting.png)

| upshift margin | shifts on the climb | rapid reversals | time s | energy kJ |
|---|---|---|---|---|
| enabled | 1 | 0 | 119.35 | 1584.92 |
| disabled | 377 | 362 | 154.34 | 1352.09 |

## Provenance

* Saved reference case replays with the current simulator: yes (`reference_replay.csv`).
* Method A against the throttle vectors published in `results/full`: largest difference 0.00e+00 over 10 runs.
* Settings: `config/substitute.json` (car, routes, rules) and `config/experiment.json` (methods).
* Software: python 3.14.7, platform Windows-11-10.0.26200-SP0, numpy 2.5.2, scipy 1.18.1, matplotlib 3.11.2, numba 0.68.1.
* Total wall time 769 s.
