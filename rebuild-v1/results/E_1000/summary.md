# Run E_1000

Route 10000 m, target 1000 s, course mixed, terrain lookup position.

**Default starting throttle** (starting throttle g = 0.500)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 1057.4 | - | - | 125 | 1.1 |
| 2 | no | - | 1057.4 | - | - | 2036 | 17.5 |
| 4 | no | - | 1057.4 | - | - | 2411 | 21.1 |
| 8 | no | - | 1057.4 | - | - | 3712 | 32.6 |

The inner search missed the target from g = 0.5. The constant throttle closest to the target is 0.700 (995.0 s, 139 scan simulations).

**Fallback starting throttle** (starting throttle g = 0.700)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 1000.4 | - | - | 19 | 0.1 |
| 2 | yes | 6194.99 | 1000.0 | - | - | 7176 | 55.1 |
| 4 | yes | 6511.33 | 999.9 | - | - | 29529 | 228.7 |
| 8 | yes | 6399.21 | 1000.0 | - | - | 81601 | 628.0 |

Supplementary check (not the brief's method): a fine scan of constant throttles (step 0.0005) found none that finish within 0.1 s of the target.

Best result: N = 2 from the fallback block (plots: best_throttle_vs_position.png, best_speed_vs_time.png).
