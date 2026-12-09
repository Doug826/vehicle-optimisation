# All runs

## Run A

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

## Run B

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

## Run C_130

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

## Run C_160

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

## Run C_200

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

## Run D_uphill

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

## Run D_downhill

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

## Run E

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

## Run E_1000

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

