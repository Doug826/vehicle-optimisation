# My v2 plan

I plan to test whether a different inner solver can meet the journey-time constraint with fewer whole-route simulations, then use the saved computation for finer throttle control. The comparison will use the same car, routes, gear controller, constant-throttle baseline and energy accounting. It will be labelled as a reconstruction on substitute inputs.

The reference experiment is a Ford Fiesta starting from rest and covering a rolling mile (1,609.344 m) in 120.0 +/-0.1 s, using a 0.1 s physics step. I will keep the main experiment's free finishing speed and compare 1, 2, 4, 8 and 16 equal-distance throttle sections. Before comparing methods, I will replay the saved constant and optimised profiles and check arrival time, shaft work, finishing speed and shift locations against the reference results.

## Time matching

For each fixed throttle shape, I will solve arrival time minus 120 s as a function of the overall scale. Bounded bisection will replace the scalar Nelder-Mead search. A trial must complete the journey and meet the actual time window: a solver success flag or a change of sign alone will not establish feasibility. Gear changes can make arrival time jump, so I will sample other intervals when needed and record failed or unfinished runs and the best residual found within the declared budget.

I will compare the inner solvers on identical shapes before changing the outer search. Plots of arrival time against scale on a flat route and two hill profiles will include the time band and gear-change counts. Every bracketing, retry and fallback simulation will count towards cost.

## Inheriting a profile

The outer search will remain Nelder-Mead. When the throttle resolution doubles, I will copy each coarse setting into its two children and replay that profile before improving it. The replay should give the same drive. I will test up to 16 sections, then 32 under a declared budget, recording marginal energy savings and computation. The terrain will stay fixed as throttle resolution changes.

## Controlled comparisons

| Method | Inner solver | Starting profile |
|---|---|---|
| A | Scalar Nelder-Mead | Flat at each resolution |
| B | Bounded bisection | The same flat starts as A |
| C | Bounded bisection | The previous resolution's best feasible profile |

Each method will receive a comparable budget of whole-route simulations. C will be charged for the coarse solves it uses. I will report cost to first feasible solution and the best feasible energy against cumulative simulations, alongside runtime, shifts and arrival residual. Shared caching, if used, will have the same policy for each method and identify simulations by applied throttle vector and full configuration. Multiple starting perturbations will show how much the outer search varies.

## Interpreting the saving

I will show finishing speed and kinetic energy beside shaft work, then repeat the comparison with the optimised finish within 0.2 m/s of the constant-throttle finish. This is a new experimental tolerance. I will replay stored profiles at 0.1, 0.05 and 0.025 s physics steps while holding the controller period and forecast duration fixed, showing timing drift before any re-timing. A steep-hill trace will compare gear hunting with and without the upshift margin.

The checks will cover shaft-work integration, force and power conversions, a bracketed time target, an unreachable target, an unfinished run and a gear-switch jump that skips the time band. Splitting a throttle section into two must preserve its drive. The report will include plots against distance and cumulative simulation cost, CSVs, reusable inputs and Windows commands to run the comparison.
