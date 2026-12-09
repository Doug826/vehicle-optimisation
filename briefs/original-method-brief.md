# Build brief: car energy optimisation (from my original university code)

This brief describes the model and method in my final-year project, *Vehicle Energy Optimisation over Undulating Terrain*, as my final script actually implements them. Build it from this document alone. Don't look at any other folder in this repository (`original/`, `rebuild-v1/`, `rebuild-v2/`, `comparison/`) until the build is finished, because the point is to compare your build with mine.

Where this brief leaves something open, choose, and write the choice and the reason in `DECISIONS.md`. Don't guess quietly.

## 1. The question

A car drives a fixed route, starting from rest, and must reach the end in a fixed target time. The route is split into N equal-length sections, and the throttle is held constant within each section. Find the section throttles that reach the end in the target time using the least energy, and compare that with a single constant throttle that also takes the target time.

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

   If both hold, go up one gear. Implement the units exactly as written, kW against J. That's what my code does, even though it looks like a mistake, and it means the second check almost always passes.
10. **Time.** Time += dt.

The journey time is the time after the last step. It isn't interpolated, so it's always a multiple of 0.1 s.

## 5. The optimiser

The optimiser is a search inside a search, using scipy's Nelder-Mead throughout.

**Inner search: hit the target time.** Given a vector of N section ratios r and a starting throttle g (default 0.5):

* Search over one scale factor s, starting at s = 1.0, using Nelder-Mead with `xatol = 0.01` and `fatol = 0.01`. The objective is |journey time - target time| for throttles = r × s × g.
* If any throttle is ≥ 1 or ≤ 0.1, that scale scores 1e10.
* After the search, use the best scale. If any throttle is outside (0.1, 1), or the journey time is more than 0.1 s from the target, the ratio vector scores 1e10. Otherwise its score is the energy, and the final throttles are r × s × g.

**Outer search: least energy.** Nelder-Mead over the N ratios, starting from all ones, with `xatol = 0.01` and `fatol = 1000` (J). Its objective is the inner search's score.

**Baseline.** N = 1 (one constant throttle, scaled to hit the target) is the constant-throttle baseline. Saving at N sections = 1 - E_N / E_1.

Count every call to the simulation and report the count.

## 6. Switches

Make each of these a setting, with the default first:

* **Starting throttle g:** 0.5 (default), or a given value.
* **Terrain lookup:** by current position (default, as in section 3), or `start-only`, which reads the grade of cell 0 on every step. My code did the second by accident.

## 7. Runs to do

| Run | Route | Target | Course | N |
| --- | --- | --- | --- | --- |
| A | 1000 m | 75 s | flat | 1, 2 |
| B | 2000 m | 200 s | flat | 1, 2, 4, 8 |
| C | 1609.344 m (1 mile) | 130 s, 160 s, 200 s | flat | 1, 2, 4, 8, 16 |
| D | 1 mile | 160 s | constant uphill, constant downhill | 1, 2, 4, 8 |
| E | 10 km | your choice, stated | mixed | 1, 2, 4, 8 |

Do each run first with the default starting throttle of 0.5. If the inner search can't hit the target from there, say so, then run it again with g set to the constant throttle whose journey time is closest to the target (scan 0.30-0.99 in steps of 0.005), and report both.

## 8. What to hand back

* A small Python package (numpy, scipy, matplotlib only), with a `run.py` that runs everything in section 7.
* For each run, a JSON file with: the settings, and for each N, the energy, journey time, final throttles, simulation count, runtime and whether it hit the target.
* For each run, a summary table of saving against N.
* For the best result of each run, plots of throttle against position and of speed (m/s) against time.
* Tests for: the resistance forces on flat ground and on a slope; that zero throttle on the flat brings a moving car to rest; that the efficiency curve and the interpolation match hand-worked values at two or three rpm; the inner search on a case with a known answer; and that the time is a multiple of 0.1 s.
* `DECISIONS.md` (every choice this brief left open) and a `README.md` (how to run it, results, anything surprising).

Also report any part of the method that seems wrong or fragile, with a short demonstration, but build it as written. Fixes can go behind an extra switch, never the default.
