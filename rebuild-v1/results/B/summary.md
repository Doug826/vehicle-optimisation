# Run B

Route 2000 m, target 200 s, course flat, terrain lookup position.

**Default starting throttle** (starting throttle g = 0.500)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 267.1 | - | - | 27 | 0.1 |
| 2 | no | - | 267.1 | - | - | 363 | 0.8 |
| 4 | no | - | 267.1 | - | - | 533 | 1.1 |
| 8 | no | - | 267.1 | - | - | 1002 | 2.1 |

The inner search missed the target from g = 0.5. The constant throttle closest to the target is 0.725 (199.5 s, 139 scan simulations).

**Fallback starting throttle** (starting throttle g = 0.725)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 200.5 | - | - | 10 | 0.0 |
| 2 | yes | 436.15 | 200.0 | - | 21.79 | 660 | 0.9 |
| 4 | yes | 427.72 | 200.0 | - | 23.30 | 1434 | 2.0 |
| 8 | yes | 464.05 | 199.9 | - | 16.78 | 5154 | 6.9 |

Supplementary check (not the brief's method): a fine scan of constant throttles (step 0.0005) found 2 that finish within 0.1 s of the target; the cheapest is 0.7235 at 557.64 kJ. The 'Saving vs scan (%)' column compares against that.

Best result: N = 4 from the fallback block (plots: best_throttle_vs_position.png, best_speed_vs_time.png).
