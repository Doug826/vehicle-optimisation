# My v2 plan

I planned to compare the original optimiser with two changes: bisection for the inner time match and inheritance of the previous resolution's throttle profile. The question was whether cheaper time matching could support finer throttle control and reduce shaft energy. I also wanted to measure how much saving survived when finishing speeds were matched.

## Shared experiment

Every method uses the same simulator, Ford Fiesta substitute inputs, rolling and flat mile routes, gear controller and time-matched constant-throttle baseline. The journey starts from rest in first gear and must finish in 120.0 +/-0.1 s. The default physics step is 0.1 s. Shaft energy includes only the committed drive, with a fractional final step applying equally to time and work. Forecasts contribute no trip energy.

The original outer Nelder-Mead varies each section's throttle as a ratio to the first section. All ratios start at 1. Each simplex vertex perturbs one ratio by a random amount in [-1, 1], clipped to [0, 2]. The reconstruction seeds that draw. The stopping settings are xatol 0.01, fatol 0.01 and 500 iterations. The inner Nelder-Mead starts the first section's throttle at 0.5, with xatol 0.001, and retries other starts if a gear-change jump prevents a time match. Each applied throttle stays strictly between 0.1 and 1. An invalid throttle or a missed time window receives the flat 1e10 penalty. The reported answer re-matches the converged ratios. These settings retain the distinctions between supplied project details and reconstruction assumptions recorded in PROVENANCE.md.

## Bisection and inherited profiles

For a fixed shape q, the inner residual is arrival_time(k * q) minus 120 s. The throttle limits set the admissible scale interval. I planned to bracket a crossing, then bisect it while checking completed simulations against the time window. A narrow bracket or a sign change is insufficient when a gear change jumps over the band. Further sampled intervals and bounded fallback searches must count towards simulation cost; an exhausted search reports its best residual and that no feasible scale was found.

Methods B and C select the in-window run closest to 120 s once the bracket is narrower than 0.001 in scale. Method D accepts the first in-window run. I planned identical-shape checks on a flat profile and two hills before changing the outer search, with time against scale, failed runs and shift counts plotted.

For inherited starts, doubling equal-length sections copies each coarse throttle into both children. The inherited vector is replayed before improvement and must preserve the drive. The outer simplex then uses the original perturbation rule. The sweep goes through 1, 2, 4, 8 and 16 sections, with 32 sections under a declared evaluation cap. Terrain resolution remains fixed. The best in-window run seen is retained if a search hits its limit.

## Methods

| Method | Inner time solver | Outer starting profile |
|---|---|---|
| A | Scalar Nelder-Mead, unchanged | Flat at each resolution |
| B | Bisection, closest in-window run | The same flat starts and simplex as A |
| C | The same solver as B | The previous resolution's profile |
| D | Bisection, first in-window run | The previous resolution's profile |

No method caches simulations. All bracketing and retries count, and C and D pay for their coarse solves. I planned to record cost to first feasible run and best feasible energy against cumulative calls, with runtime, shapes scored, shifts and arrival residual. Several random-simplex seeds on the rolling route would show variation between starts. Close finalists would be re-timed towards 120 s to check whether the ranking depended on opposite ends of the time window.

## Checks and outputs

The matched-finish-speed experiment requires the optimised car to finish within 0.2 m/s of the constant-throttle car, while retaining the original time window and throttle limits. It starts from the feasible baseline and keeps that run if no better feasible profile is found. Shaft work remains the objective. The finish-speed tolerance is a new experimental choice.

Time-step checks replay the stored profiles at 0.1, 0.05 and 0.025 s while holding the controller period and forecast duration fixed. They show time drift and energy before re-timing, then label any finer-step re-timed comparison separately. The gear-hunting check counts rapid reversals within a stated window on the steep section, with the upshift margin enabled and disabled.

Regression checks cover unreachable timing, unfinished trips, a gear-switch jump that skips the time band, replay parity, a hand-calculated shaft-work integral and splitting a throttle section in two. No method may simulate a throttle outside its limits. Removing the 0.1 throttle floor is a separately labelled change to the problem.

The planned outputs are A-D result tables and CSVs, exact quick/full/test commands, reusable inputs and plots. One plot follows terrain, throttle, gear, speed and cumulative energy against distance. Another shows best in-window energy against cumulative simulation calls. The report measures the cost of bisection, the gain beyond 16 sections and the saving retained after matching finish speed. The existing inputs stay unchanged; the recorded results in COMPARISON.md describe what the runs found.
