# Run C_130

Route 1609.34 m, target 130 s, course flat, terrain lookup position.

**Default starting throttle** (starting throttle g = 0.500)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | no | - | 221.8 | - | - | 20 | 0.0 |
| 2 | yes | 780.63 | 130.1 | - | -2.46 | 724 | 1.1 |
| 4 | yes | 767.24 | 130.1 | - | -0.70 | 1017 | 1.7 |
| 8 | no | - | 221.8 | - | - | 941 | 1.8 |
| 16 | no | - | 221.8 | - | - | 1697 | 3.3 |

The inner search missed the target from g = 0.5. The constant throttle closest to the target is 0.930 (130.2 s, 139 scan simulations).

**Fallback starting throttle** (starting throttle g = 0.930)

| N | Hit target | Energy (kJ) | Time (s) | Saving (%) | Saving vs scan (%) | Simulations | Runtime (s) |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | yes | 761.77 | 130.0 | 0.00 | 0.02 | 16 | 0.0 |
| 2 | yes | 569.34 | 130.1 | 25.26 | 25.27 | 767 | 0.7 |
| 4 | yes | 540.21 | 130.1 | 29.09 | 29.10 | 1617 | 1.5 |
| 8 | yes | 673.87 | 130.1 | 11.54 | 11.55 | 2004 | 1.9 |
| 16 | yes | 715.01 | 130.1 | 6.14 | 6.15 | 5639 | 5.5 |

Supplementary check (not the brief's method): a fine scan of constant throttles (step 0.0005) found 3 that finish within 0.1 s of the target; the cheapest is 0.9310 at 761.90 kJ. The 'Saving vs scan (%)' column compares against that.

Best result: N = 4 from the fallback block (plots: best_throttle_vs_position.png, best_speed_vs_time.png).
