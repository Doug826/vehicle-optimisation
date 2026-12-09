# Run C_200

Route 1609.34 m, target 200 s, course flat, terrain lookup position.

**Default starting throttle** (starting throttle g = 0.500)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 221.8 | - | - | 20 | 0.0 |
| 2 | yes | 357.63 | 200.0 | - | -1.71 | 508 | 0.9 |
| 4 | yes | 352.68 | 200.0 | - | -0.30 | 819 | 1.5 |
| 8 | no | - | 221.8 | - | - | 941 | 1.8 |
| 16 | no | - | 221.8 | - | - | 1697 | 3.2 |

The inner search missed the target from g = 0.5. The constant throttle closest to the target is 0.645 (200.6 s, 139 scan simulations).

**Fallback starting throttle** (starting throttle g = 0.645)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | yes | 351.65 | 200.0 | 0.00 | -0.01 | 18 | 0.0 |
| 2 | yes | 328.08 | 200.0 | 6.70 | 6.69 | 440 | 0.6 |
| 4 | yes | 328.45 | 200.1 | 6.60 | 6.59 | 1208 | 1.8 |
| 8 | yes | 331.66 | 200.0 | 5.68 | 5.67 | 1992 | 2.9 |
| 16 | yes | 341.09 | 200.1 | 3.00 | 2.99 | 4051 | 6.1 |

Supplementary check (not the brief's method): a fine scan of constant throttles (step 0.0005) found 1 that finish within 0.1 s of the target; the cheapest is 0.6465 at 351.61 kJ. The 'Saving vs scan (%)' column compares against that.

Best result: N = 2 from the fallback block (plots: best_throttle_vs_position.png, best_speed_vs_time.png).
