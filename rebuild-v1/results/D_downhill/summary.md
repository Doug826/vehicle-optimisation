# Run D_downhill

Route 1609.34 m, target 160 s, course downhill, terrain lookup position.

**Default starting throttle** (starting throttle g = 0.500)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 134.8 | - | - | 29 | 0.0 |
| 2 | no | - | 134.8 | - | - | 362 | 0.3 |
| 4 | no | - | 134.8 | - | - | 564 | 0.5 |
| 8 | no | - | 134.8 | - | - | 987 | 0.9 |

The inner search missed the target from g = 0.5. The constant throttle closest to the target is 0.300 (113.0 s, 139 scan simulations).

**Fallback starting throttle** (starting throttle g = 0.300)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 134.8 | - | - | 22 | 0.0 |
| 2 | no | - | 134.8 | - | - | 309 | 0.3 |
| 4 | no | - | 134.8 | - | - | 458 | 0.5 |
| 8 | no | - | 134.8 | - | - | 806 | 0.8 |

Supplementary check (not the brief's method): a fine scan of constant throttles (step 0.0005) found none that finish within 0.1 s of the target.

No setting hit the target, so there is no best result to plot.
