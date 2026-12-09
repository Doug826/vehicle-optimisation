# Run C_160

Route 1609.34 m, target 160 s, course flat, terrain lookup position.

**Default starting throttle** (starting throttle g = 0.500)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 221.8 | - | - | 20 | 0.0 |
| 2 | yes | 509.33 | 160.1 | - | -2.47 | 772 | 1.2 |
| 4 | no | - | 221.8 | - | - | 586 | 1.1 |
| 8 | no | - | 221.8 | - | - | 941 | 1.8 |
| 16 | no | - | 221.8 | - | - | 1697 | 3.2 |

The inner search missed the target from g = 0.5. The constant throttle closest to the target is 0.780 (159.9 s, 139 scan simulations).

**Fallback starting throttle** (starting throttle g = 0.780)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | yes | 496.73 | 160.1 | 0.00 | 0.07 | 12 | 0.0 |
| 2 | yes | 364.56 | 160.1 | 26.61 | 26.66 | 814 | 0.9 |
| 4 | yes | 410.31 | 160.1 | 17.40 | 17.45 | 1335 | 1.6 |
| 8 | yes | 460.70 | 160.1 | 7.25 | 7.32 | 2092 | 2.4 |
| 16 | yes | 488.97 | 160.1 | 1.56 | 1.63 | 1669 | 1.9 |

Supplementary check (not the brief's method): a fine scan of constant throttles (step 0.0005) found 3 that finish within 0.1 s of the target; the cheapest is 0.7790 at 497.07 kJ. The 'Saving vs scan (%)' column compares against that.

Best result: N = 2 from the fallback block (plots: best_throttle_vs_position.png, best_speed_vs_time.png).
