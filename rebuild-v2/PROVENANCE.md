# Evidence ledger

## What was available

| Source | Status |
| --- | --- |
| My account of the project, with optimiser settings recovered from my original code and notes on 28 November 2026 | Used for the method: nested Nelder-Mead, 1-mile route, 120 s target, 0.1 s step, 1/2/4/8/16 sections, gear forecasting, shaft-energy objective. |
| My CV | Corroborates Python, nested optimisation, "up to 34% less simulated energy". The 34% was used only to interpret the finished results. |
| Ford Fiesta press pack, 28 Nov 2012 (French dossier, English tables) | Downloaded; spec-table pages 10-16 text-extracted: [`docs/sources/ford-fiesta-press-pack-2012-11-spec-tables-p10-16.txt`](docs/sources/ford-fiesta-press-pack-2012-11-spec-tables-p10-16.txt). Source URL: <https://www.fordpers.be/content/old/pdf_2012-11-28_fiesta_dossier_de_presse_fr.pdf> |

The original code and report were not supplied for the first reconstruction, so I could not compare them with that implementation. On 28 November 2026 I supplied more detailed optimiser settings from my original code and notes. Substitutes and assumptions are labelled in `config/substitute.json` (`_source` keys).

## Vehicle data checked against Ford's published tables

| Quantity | Reconstruction substitute | Ford press pack | Used | Page |
| --- | --- | --- | --- | --- |
| Variant | 1.25 Duratec 82 PS, 5-dr, 5-sp manual | listed | same | 10, 11, 15 |
| Gear ratios 1-5 | 3.583 / 1.926 / 1.281 / 0.951 / 0.756 | identical (iB5) | same | 15 |
| Final drive | 4.06 | 4.06 for the 1.25 (4.56 for the 1.0 Ti-VCT, 3.61 for the 1.0 EcoBoost) | 4.06 | 13-15 |
| Peak torque | 114 N m @ 4200 rpm | 114 N m @ 4200 rpm | same | 15 |
| Peak power | 60 kW @ 5800 rpm | 82 PS (60 kW) @ 5800 rpm | same (98.8 N m implied) | 15 |
| Kerb mass | 1055 kg incl. driver | 5-dr 1055 kg; "lightest kerbweight assuming driver at 75 kg, full fluids, 90% fuel" | 1055 kg | 11 |
| Drag coefficient | 0.32 | Cd = 0.328 (3-dr and 5-dr) | 0.328 (corrected) | 12 |
| Overall width / height | - | 1722 mm (without mirrors) / 1495 mm | used only to sanity-check the frontal area | 12 |
| 0-100 km/h | 13.3 s | 13.3 s (column headed "0-100 kph / 0-62 mph") | reference | 10 |
| Top speed | 104 mph | 168 km/h (104 mph) | reference | 10 |
| Tyre size, rolling radius | 0.285 m | not given | 0.285 m (assumption; matches a loaded 175/65 R14, close to 195/50 R15) | - |
| Frontal area | 2.0 m^2 | not given | 2.066 m^2, calibrated to the 168 km/h top speed (0.80 x width x height) | - |
| Rolling resistance | constant 0.012 | not given | 0.010 x (1 + V/160), the standard passenger-tyre fit (about 0.0125 at trip speeds) | - |
| eta, torque-curve shape | given | not given | reconstruction assumptions | - |

Ford's 13.3 s and 168 km/h are manufacturer claims, not an independent road test. I found no published independent instrumented 0-60 mph test for this exact variant. Spec databases quote "0-60 12.9 s", which looks like a conversion instead of a measurement, so it is not used.

## Reconstruction assumptions (all configurable)

* Rotational inertia of the engine (0.10 kg m^2) and wheels (4 x 0.6 kg m^2). In first gear this adds about 30% to the effective mass. It is included by default; without it the 0-100 km/h time is about 1.7 s faster than Ford's figure. `include_rotational_inertia=false` gives the initial reconstruction's literal model.
* Minimum engaged rpm of 1200 for gears above first. A gear is illegal below this, and the car is forced to downshift.
* "Struggling" means the current gear cannot hold the current speed even at full throttle. Under that condition a downshift that can hold speed takes priority.
* Upshift margin "disabled" (hunting demo only) means any legal upshift is admissible on energy grounds, with no speed-reserve check.
* Performance shift policy: full throttle, clutch slip at a 3000 rpm launch, upshift at the 6250 rpm limit (the lower gear gives more wheel force up to the limit). The torque interruption per shift is 0.498 s, calibrated to Ford's 0-100 km/h time of 13.3 s.
* Calibration: `python run.py calibrate` fits frontal area and then shift time, in that order. A test checks that the fit reproduces the stored values. 0-60 mph is reported, not fitted, because Ford publishes no 0-60 time. The initial-reconstruction variant (850 rpm launch, instant shifts, no inertia) is also reported.
* Optimiser: follows the settings I recovered from my original code and notes: ratios to the first section in the outer search, the first section's throttle in the inner search, throttles strictly inside (0.1, 1), flat 1e10 penalties, a random starting simplex, and the converged ratios re-run as the reported answer. Assumed within that: the inner start throttle (0.5), the random seed (the original draw was unseeded), the evaluation budgets, and a retry of the inner search from other starting throttles when it stops at a gear-change jump without matching the time (without it the flat course finds no run at 1, 2 or 4 sections). The first reconstruction's optimiser is kept as `method = "shape"`.
* v2 comparison: methods B, C and D keep every optimiser rule above and change only the time match and the starting profile. Their own settings (bisection probe step, per-shape simulation limit, the 0.001 scale resolution taken from the original's inner tolerance, seeds, the 32-section evaluation cap, the 0.2 m/s finish-speed tolerance and its graded penalty) are assumptions, listed in `config/experiment.json`. The gear controller's update period can now be set separately from the physics step (`controller.update_period_s`); at the default it changes nothing, and the saved reference case replays exactly.
* Baseline policy: the constant throttle is the time-matched run from the same inner Nelder-Mead. No other baseline policy was recovered, so no second one is reproduced.
* Schedule feedback: none. No original evidence specifies a link between running behind schedule and downshifting.
