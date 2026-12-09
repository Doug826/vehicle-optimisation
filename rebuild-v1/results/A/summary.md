# Run A

Route 1000 m, target 75 s, course flat, terrain lookup position.

**Default starting throttle** (starting throttle g = 0.500)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 95.3 | - | - | 21 | 0.0 |
| 2 | no | - | 95.3 | - | - | 323 | 0.3 |

The inner search missed the target from g = 0.5. The constant throttle closest to the target is 0.990 (96.1 s, 139 scan simulations).

**Fallback starting throttle** (starting throttle g = 0.990)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 95.2 | - | - | 15 | 0.0 |
| 2 | no | - | 95.2 | - | - | 205 | 0.2 |

Supplementary check (not the brief's method): a fine scan of constant throttles (step 0.0005) found none that finish within 0.1 s of the target.

No setting hit the target, so there is no best result to plot.
