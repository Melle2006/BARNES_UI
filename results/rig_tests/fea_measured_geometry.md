# FEA at the measured print geometry (PIP, E = 21 MPa)

Made by `scripts/compare_measured_geometry.py`. Measured-geometry runs: `TYPE B/analysis/results/PIP_measured/` (variants `M_*` in `TYPE B/build_flexure_families.py`). Pull to 30° = FEA moment ÷ tendon lever about the joint's centre (the pin for H and K). Strain is peak max principal (engineering), %.

| Module | Copy | t × w design → measured (mm) | Pull to 30° design / measured geometry / rig (N) | Rig ÷ design → rig ÷ measured geometry | Range design → measured (°), limit | Strain at 60° design → measured (%) |
|---|---|---|---|---|---|---|
| A (B5 t2.0 deep) | A1-P | 2.00 x 1.95 → 1.97 x 1.97 | 2.3 / 2.23 / 2.348 | 1.02 → **1.05** | 62.3 → 58.4, 20 % strain | 20.3 → 20.9 |
| A (B5 t2.0 deep) | A2-P | 2.00 x 1.95 → 1.97 x 1.97 | 2.3 / 2.23 / 2.113 | 0.92 → **0.95** | 62.3 → 58.4, 20 % strain | 20.3 → 20.9 |
| B1 (B5 t1.5 as built) | B1-P | 1.50 x 1.95 → 1.33 x 2.23 | 1.67 / 1.33 / 1.493 | 0.89 → **1.12** | 77.9 → 77.9, collar contact | 14.7 → 12.9 |
| B2 (B5 t1.5 as built) | B2-P | 1.50 x 1.95 → 1.40 x 1.77 | 1.67 / 1.22 / 1.277 | 0.76 → **1.04** | 77.9 → 78.0, collar contact | 14.7 → 14.0 |
| H (pinned, plates outside) | H1-P | 1.50 x 1.95 → 1.37 x 2.10 (swapped) | 1.0 / 0.79 / 1.127 | 1.13 → **1.42** | 74.1 → 74.1, collar contact | 12.2 → 10.9 |
| H (pinned, plates outside) | H2-P | 1.50 x 1.95 → 1.37 x 2.10 (swapped) | 1.0 / 0.79 / 1.409 | 1.41 → **1.78** | 74.1 → 74.1, collar contact | 12.2 → 10.9 |
| K2 (pinned, inset) | K2-P | 1.75 x 0.90 → 1.73 x 1.00 | 0.86 / 0.93 / 1.39 | 1.61 → **1.49** | 76.0 → 76.0, collar contact | 18.0 → 18.4 |
| G (B3 t1.5 w3.0 as built) | G-P | 1.50 x 3.00 → 1.83 x 3.43 (re-measure) | 1.39 / 2.95 / 1.409 | 1.01 → **0.48** | 76.6 → 76.7, collar contact | 13.5 → 15.8 |
