# Decisions

Everything the brief left open, what I chose, and why.

## Model

1. **Tyre radius and circumference.** Radius = 0.6208 / 2 = 0.3104 m; circumference = π × 0.6208 m. The brief gives the diameter and says "tyre radius" and "tyre circumference", so these follow directly.
2. **Rounding to the nearest 100 rpm.** `floor(rpm / 100 + 0.5) × 100`, so an exact half (e.g. 1050) rounds up. Python's `round` would send exact halves to the even hundred; rounding half up is the usual reading of "nearest" and only matters at exact halves.
3. **Torque/power interpolation.** Plain linear interpolation on the 100 rpm grid, holding the end values outside 1000-6500 rpm. Written by hand for speed; a test checks it equals `numpy.interp`.
4. **Grade cells.** `ceil(route length / 10)` cells, so the last part-cell of the mile is covered. On the mixed course a cell takes the grade of the stretch its start lies in (cells starting at 2500-4990 m are +0.083, 5000-7490 m are -0.083).
5. **Negative positions.** The model can move the car backwards (see README). `floor(x / 10)` and `floor(x / section length)` are clamped to 0 when x < 0, and to the last cell/section at the top end. Without the lower clamp Python would silently read the *last* cell or section.
6. **Speed for the engine rpm.** Steps 2-4 use the speed at the start of the step; steps 6-7 use the new speed, exactly as listed.
7. **Upshift energy increment.** "This step's energy increment" is `drive force × Δx` from step 7, including when it is negative.
8. **Loop end.** The loop runs `while position < route length`; the time is the clock after the last step (no interpolation), as the brief says.
9. **Cut-off for journeys that never finish.** A stalled car (e.g. throttle 0.5 on the 3% uphill) never reaches the end, so every simulation has a `max_time`. The optimiser uses 10 × the target time; `simulate` on its own defaults to 3600 s. A run that hits the cut-off reports `finished = False` and its time is the cut-off, so the inner objective sees a large error and the run can never count as a hit. 10 × target is far beyond any time that could be close to the target, so it doesn't change any answer.
10. **Time tolerance.** "More than 0.1 s from the target" is tested as `|t − T| > 0.1 + 1e-9`. The clock is built by adding 0.1 again and again, as the brief describes, which leaves float error of ~1e-10 s; without the slack, a journey exactly 0.1 s off would sometimes pass and sometimes fail at random (demo 5 in `results/fragility.txt`).

## Optimiser

11. **Nelder-Mead settings.** scipy's `minimize(method="Nelder-Mead")` with only the tolerances the brief gives; everything else is scipy's default (initial simplex 5% steps, `maxiter = maxfev = 200 × dimensions`, no bounds). scipy 1.18.1.
12. **Using the inner search's best scale.** I use `res.x` and look up the simulation already run at that exact scale (Nelder-Mead always returns a vertex it evaluated), rather than simulating again. This gives the same numbers and keeps the simulation count to real objective calls. If the lookup ever missed it would simulate again (and count it).
13. **Using the outer search's result.** I keep the best (lowest score) ratio vector seen during the outer search, with its throttles and simulation, instead of re-running the inner search at `res.x`. Same answer, no extra simulations.
14. **Baseline N = 1.** The inner search alone with ratio [1]; no outer Nelder-Mead, since with one section the outer ratio is just absorbed by the scale factor.
15. **What counts as "can't hit the target from there".** The default starting throttle fails if the N = 1 baseline misses. With N > 1 the outer search starts at all-ones, which gives exactly the same throttles, so this is the same test. When it fails I still run and report every N at g = 0.5, then run every N again with the fallback g.
16. **Fallback g scan.** Constant throttles 0.300, 0.305, …, 0.990 (139 simulations, counted separately from the optimiser's count); the closest finished time to the target wins, ties to the lower throttle.
17. **Savings when the baseline misses.** The brief's saving is `1 − E_N / E_1`, which has no value when E_1 missed the target. I report it as "-" then. As a supplementary check only (not part of the method), every run also scans constant throttles across (0.1, 1) in steps of 0.0005 and records which finish within 0.1 s of the target; where some do, a second "saving vs scan" column compares with the cheapest of them. This scan is not counted in the simulation counts.
18. **Simulation counts.** Every call to `simulate` made by the optimiser is counted, per N. Scale factors with an illegal throttle score 1e10 without a simulation and are not counted. The fallback scan, the supplementary scan and the re-simulation for the plots are reported or excluded separately.
19. **Best result for plots.** The hit with the least energy across both blocks (default g and fallback g). It is re-simulated once with tracing on for the plots.

## Runs

20. **Run E target: 1100 s.** On the mixed course the constant-throttle time jumps about with throttle, so a 0.1 s window is only reachable from a few isolated throttles. 1000 s (the first round number I tried) can't be met by any constant throttle at 0.0005 resolution, so the brief's baseline can't exist there. 1100 s is reachable by a constant throttle and the N = 1 baseline hits it from g = 0.5, so savings are well defined. I kept 1000 s as a supplementary run, `E_1000`, to show how much the outcome hangs on the exact target.
21. **Run names.** Run C's three targets and run D's two courses are separate runs: `C_130`, `C_160`, `C_200`, `D_uphill`, `D_downhill`.
22. **Parallel runs.** `run.py --jobs 2` runs whole runs in two processes. Each run is independent and deterministic, so this doesn't change results.

## Extra switches (never the default)

23. `upshift_units="w"` (`--upshift-units w`) compares the upshift power in W rather than kW.
24. `no_reverse=True` (`--no-reverse`) stops a step moving the car backwards.
25. `v0` (starting speed) exists only so a test can start a car moving; every run starts from rest.
