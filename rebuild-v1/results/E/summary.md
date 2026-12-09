# Run E

Route 10000 m, target 1100 s, course mixed, terrain lookup position.

**Default starting throttle** (starting throttle g = 0.500)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | yes | 5875.11 | 1100.0 | 0.00 | -17.91 | 67 | 0.6 |
| 2 | yes | 5673.78 | 1100.0 | 3.43 | -13.87 | 11831 | 106.9 |
| 4 | yes | 5419.79 | 1100.0 | 7.75 | -8.77 | 25768 | 232.0 |
| 8 | yes | 5166.40 | 1100.1 | 12.06 | -3.68 | 93409 | 924.8 |

Supplementary check (not the brief's method): a fine scan of constant throttles (step 0.0005) found 1 that finish within 0.1 s of the target; the cheapest is 0.4090 at 4982.88 kJ. The 'Saving vs scan (%)' column compares against that.

Best result: N = 8 from the default block (plots: best_throttle_vs_position.png, best_speed_vs_time.png).
