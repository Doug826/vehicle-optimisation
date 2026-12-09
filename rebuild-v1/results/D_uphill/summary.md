# Run D_uphill

Route 1609.34 m, target 160 s, course uphill, terrain lookup position.

**Default starting throttle** (starting throttle g = 0.500)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 328.3 | - | - | 45 | 0.1 |
| 2 | no | - | 328.3 | - | - | 481 | 1.4 |
| 4 | no | - | 328.3 | - | - | 827 | 2.4 |
| 8 | no | - | 328.3 | - | - | 1472 | 4.3 |

The inner search missed the target from g = 0.5. The constant throttle closest to the target is 0.800 (263.5 s, 139 scan simulations).

**Fallback starting throttle** (starting throttle g = 0.800)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 259.5 | - | - | 29 | 0.2 |
| 2 | no | - | 259.5 | - | - | 447 | 1.5 |
| 4 | no | - | 259.5 | - | - | 773 | 3.0 |
| 8 | no | - | 259.5 | - | - | 1201 | 5.2 |

Supplementary check (not the brief's method): a fine scan of constant throttles (step 0.0005) found none that finish within 0.1 s of the target.

No setting hit the target, so there is no best result to plot.
