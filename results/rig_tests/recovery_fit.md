# Recovery after a 60 s hold at 60° (rig step 4): Prony-type fit

theta(t) − rest = a_inf + Σ a_i exp(−t/τ_i), τ = 0.3, 3, 30, 300 s, a ≥ 0. Shares of the 60° bend recovered within seconds (τ ≤ 3 s), over minutes (τ 30-300 s), and left after 10 min (a_inf). Joint-level fit, not a material model. Made by `scripts/recovery_fit.py`.

| Copy | When | Fast, ≤3 s (%) | Slow, 30-300 s (%) | Left (set) (%) | Set (°) | Fit residual (°) |
|---|---|---|---|---|---|---|
| H1-P | first | 91 | 4 | 5 | 2.8 | 0.26 |
| H1-P | after 1,000 cycles | 83 | 14 | 4 | 2.3 | 0.00 |
| H2-P | first | 95 | 3 | 2 | 1.4 | 0.00 |
| A1-P | first | 88 | 12 | 0 | 0.0 | 0.40 |
| A1-P | after 1,000 cycles | 76 | 24 | 0 | 0.0 | 0.39 |
| A2-P | first | 84 | 16 | 0 | 0.0 | 2.31 |
| A2-P | after 1,000 cycles | 79 | 19 | 2 | 1.1 | 0.00 |
| B1-P | first | 87 | 12 | 1 | 0.5 | 0.00 |
| B1-P | after 1,000 cycles | 65 | 27 | 8 | 4.8 | 0.00 |
| B2-P | first | 83 | 9 | 9 | 5.6 | 0.57 |
| B2-P | after 1,000 cycles | 82 | 11 | 7 | 4.6 | 0.71 |
| C-P | first | 89 | 11 | 0 | 0.0 | 1.35 |
| C-P | after 1,000 cycles | 83 | 17 | 0 | 0.0 | 2.46 |
| E-P | first | 74 | 15 | 11 | 9.2 | 0.00 |
| E-P | after 1,000 cycles | 41 | 4 | 55 | 46.8 | 0.59 |
| F-P | first | 58 | 17 | 26 | 19.2 | 0.00 |
| F-P | after 1,000 cycles | 59 | 4 | 37 | 27.8 | 0.27 |
| G-P | first | 67 | 19 | 14 | 8.9 | 0.00 |
| G-P | after 1,000 cycles | 47 | 26 | 27 | 16.9 | 0.73 |
