# Build brief v2: beat my original code at its own task

My final-year project, *Vehicle Energy Optimisation over Undulating Terrain*, has a car simulator and an optimiser that searches for the throttle profile that uses least energy. This brief gives you the simulator exactly. Your job is to build something that's **better at the optimisation task** than my code: lower energy, more reliable, faster, easier to read and use, better tested, and better in any other way you think matters.

Build it from this document alone. Don't look at any other folder in this repository (`original/`, `rebuild-v1/`, `rebuild-v2/`, `comparison/`, other briefs) until the build is finished. Write every choice you make, and why, in `DECISIONS.md`.

## 1. The task

A car starts from rest and drives a fixed route. It must reach the end within **0.1 s** of a target time (|time - target| <= 0.1 s, with the time from section 4). The route is split into N equal-length sections, with one throttle per section, and every throttle must be strictly between 0.1 and 1. Find the section throttles that meet the target with the **least energy**, for N = 1, 2, 4, 8, 16 and 32.

**The model in sections 2-4 is fixed.** It's the referee: every energy and time you report must come from it exactly. Implement it faithfully, including its quirks. My code will be checked against yours by putting your final throttles through my simulator, and the energies must agree to within 1e-9 relative. Any extra physics you think is better can go behind a switch, but it doesn't count for the results.

## 2. The car

| Quantity | Value |
| --- | --- |
| Mass | 1144 kg |
| Drag coefficient | 0.321 |
| Frontal area | 1.9 m² |
| Air density | 1.225 kg/m³ |
| Rolling resistance coefficient | 0.013 |
| g | 9.81 m/s² |
| Wheel | 16 in rim (0.4064 m) + 2 × 0.1072 m sidewall, so tyre diameter 0.6208 m |
| Gear ratios, 1st to 6th | 3.417, 1.958, 1.276, 0.943, 0.757, 0.634 |
| Final drive | 3.941 |

Engine curves, at 1000 to 6500 rpm in steps of 100 rpm (56 points each):

Torque (N m):
```
119, 135.2, 148.8, 160.2, 170, 170, 170, 170, 170, 170, 170, 170, 170,
170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 170,
170, 170, 170, 170, 170, 170, 170, 170, 170, 170, 169.9, 169.6,
169.1, 168.3, 167.4, 166.2, 164.9, 163.3, 161.5, 159.5, 156.9,
154.1, 151.5, 148.9, 146.4, 143.4, 139.4, 134.4, 128.5, 121.6
```

Power (kW):
```
12.5, 15.6, 18.7, 21.8, 24.9, 26.7, 28.5, 30.3, 32, 33.8, 35.6, 37.4,
39.2, 40.9, 42.7, 44.5, 46.3, 48.1, 49.8, 51.6, 53.4, 55.2, 57,
58.7, 60.5, 62.3, 64.1, 65.9, 67.7, 69.4, 71.2, 73, 74.8, 76.6,
78.3, 80.1, 81.8, 83.5, 85, 86.4, 87.7, 88.8, 89.8, 90.6, 91.3,
91.9, 92, 92, 92, 92, 92, 91.6, 90.5, 88.7, 86.1, 82.8
```

Both curves are read by linear interpolation. Outside 1000-6500 rpm they hold their end values (so below 1000 rpm the torque is 119 N m).

Efficiency curve: `eff(rpm) = max(-2.2e-8 × rpm² + 2.3e-4 × rpm + 0.18, 0)`, evaluated at the engine rpm rounded to the nearest 100.

## 3. Terrain

The terrain is an array of grades (rise over run), one per 10 m of road. There are four courses:

1. Flat: grade 0 everywhere.
2. Constant downhill: grade -0.03 everywhere.
3. Constant uphill: grade +0.03 everywhere.
4. Mixed: flat, then +0.083 from 2,500 m to 5,000 m, then -0.083 from 5,000 m to 7,500 m, then flat.

At position x, use the grade of cell `floor(x / 10)`. The slope angle is `atan(grade)`.

## 4. One simulation

Input: the section throttles. Output: the energy used and the journey time.

Start at rest, in 1st gear, at position 0 and time 0. Step forward with a fixed step of dt = 0.1 s until the position reaches the route length. Each step does the following, in this order:

1. **Section and throttle.** The section is `floor(position / section length)`, capped at the last section. The throttle is that section's value.
2. **Engine speed.** Wheel rpm = speed × 60 / tyre circumference. Engine rpm = wheel rpm × current gear ratio × final drive.
3. **Drive force at the wheel.** Torque(engine rpm) × eff(engine rpm rounded to 100) × throttle × gear ratio × final drive / tyre radius. Call the product eff × throttle the step's *efficiency*, because the gear logic reuses it.
4. **Resistance.** Aerodynamic drag ½ρ C_d A v², plus rolling resistance (coefficient × normal force, where normal force = m g cos θ), plus the slope component m g sin θ (it resists uphill and helps downhill).
5. **Speed.** a = (drive force - resistance) / m. Speed += a × dt; if the speed drops below 0, set it to 0.
6. **Position.** Δx = (new speed) × dt + ½ a dt². Position += Δx.
7. **Energy.** Energy += drive force × Δx.
8. **Downshift.** If the gear is above 1st and the engine rpm from step 2 is below 700, drop one gear.
9. **Upshift.** If the gear is below 6th, check the next gear up (one above the gear after step 8), using the wheel rpm from step 2:
   * the next gear's drive force (torque at the next gear's engine rpm × this step's efficiency × next ratio × final drive / tyre radius), minus this step's resistance, must be positive (so the car would still accelerate); and
   * the next gear's full-load power **in kW** (from the power curve at its engine rpm) × dt must be less than this step's energy increment **in J**.

   If both hold, go up one gear. Keep the units exactly as written, kW against J. It looks like a mistake, but it's part of the reference car, so it stays.
10. **Time.** Time += dt.

The journey time is the time after the last step. It isn't interpolated, so it's always a multiple of 0.1 s.

## 5. What my code does now (the thing to beat)

My optimiser is a search inside a search, both scipy Nelder-Mead:

* **Inner search:** for a vector of section ratios r, it finds a scale s so that throttles r × s × 0.5 hit the target time. It minimises |time - target| over s from 1.0 (`xatol = fatol = 0.01`), scoring 1e10 if any throttle leaves (0.1, 1) or the final time is more than 0.1 s out.
* **Outer search:** Nelder-Mead over the ratios from all ones (`xatol = 0.01`, `fatol = 1000 J`), minimising the inner search's energy.

Known weaknesses: journey time jumps about as throttle changes (gear shifts), so the inner search often can't hit the target from 0.5. The outer search stops early, so results get worse as N rises, even though a finer profile can always copy a coarser one. It also takes a few hundred to a few thousand simulations per run and has no tests.

You don't have to keep any part of this method. Use whatever works best: different search methods, different starting points, structure in the problem (for example, coarse solutions as starts for finer ones), or exploiting what the model does. Stay within numpy and scipy (plus matplotlib for plots and pytest for tests). You may speed up the simulator in any way that gives the same numbers.

## 6. Runs

| Run | Route | Target | Course | N |
| --- | --- | --- | --- | --- |
| B | 2000 m | 200 s | flat | 1, 2, 4, 8, 16, 32 |
| C130 | 1609.344 m | 130 s | flat | 1, 2, 4, 8, 16, 32 |
| C160 | 1609.344 m | 160 s | flat | 1, 2, 4, 8, 16, 32 |
| C200 | 1609.344 m | 200 s | flat | 1, 2, 4, 8, 16, 32 |
| E | 10 km | 1100 s | mixed (grade read at the car's position) | 1, 2, 4, 8, 16 |
| U | 1609.344 m | 300 s | constant uphill | 1, 2, 4, 8 |

The **baseline** for each run is the single constant throttle (N = 1) that meets the target with the least energy. Saving at N = 1 - E_N / E_baseline. Report the baseline throttle, energy and how you found it.

Everything must run with one command and no hand-tuning per run: the same settings for every run (route, target, course and N are the only inputs). The full set must finish in under 30 minutes on this machine, which has 2 CPU cores.

## 7. What to hand back

* A Python package with a `run.py` that does every run in section 6, and a way to run a single route, target, course and N.
* For each run, a JSON file with the settings, and for each N: energy (J), journey time, the final throttles (full precision), whether it met the target, simulation count and wall time. Plus the baseline.
* A summary table of energy and saving against N for every run, and the total wall time.
* Plots, for each run's best result, of throttle against position and speed against time, and one plot of saving against N for all runs.
* Tests: the reference model (forces, efficiency curve, interpolation, a few full simulations with hand-checked properties), the optimiser on small cases with known answers, and a check that every reported result meets the target and the throttle limits.
* `README.md`: how to run it, the results, how your method works and why it beats a nested Nelder-Mead, and its limits. Plus `DECISIONS.md`.

Be honest in the write-up. If something didn't work, or a result might not be the true optimum, say so.
