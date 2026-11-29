# Calibrated re-solve of the printed designs (PIP)

Material: SUNLU TPU 90A, Neo-Hookean fitted to edge tension E1-1 + E2-1 (C10 = 3.498 MPa, mu0 = 6.996 MPa, E0 = 20.98 MPa; valid 0-14.5 % strain; 29 °C; one copy per specimen). Geometry: measured strip sizes. Made by `scripts/compare_calibrated.py`.

**Rescaled values (design geometry, 12 MPa x 21/12) are superseded by the calibrated column.**

| Module | Copy | t x w design -> measured (mm) | Pull to 30° rescaled -> calibrated (N) | change | Rig (N) | rig ÷ rescaled -> rig ÷ calibrated | Range rescaled -> calibrated (°) | Strain at 60° (%) | Calibration |
|---|---|---|---|---|---|---|---|---|---|
| A  B5 t2.0 deep | A1-P | 2.00 x 1.95 -> 1.97 x 1.97 | 2.304 -> **2.228** | -3.3 % | 2.348 | 1.02 -> **1.05** | 59.1 -> 57.9 (20 % strain) | 20.3 -> 20.9 | BEYOND 20 % (extrapolated); peak 20.0 % (EXTRAPOLATED 14.5-20 %) |
| A  B5 t2.0 deep | A2-P | 2.00 x 1.95 -> 1.97 x 1.97 | 2.304 -> **2.228** | -3.3 % | 2.113 | 0.92 -> **0.95** | 59.1 -> 57.9 (20 % strain) | 20.3 -> 20.9 | BEYOND 20 % (extrapolated); peak 20.0 % (EXTRAPOLATED 14.5-20 %) |
| B1 B5 t1.5 as built | B1-P | 1.50 x 1.95 -> 1.33 x 2.23 | 1.674 -> **1.327** | -20.7 % | 1.493 | 0.89 -> **1.13** | 77.8 -> 77.9 (collar contact) | 14.7 -> 12.9 | within calibration; peak 17.4 % (EXTRAPOLATED 14.5-20 %) |
| B2 B5 t1.5 as built | B2-P | 1.50 x 1.95 -> 1.40 x 1.77 | 1.674 -> **1.223** | -27.0 % | 1.277 | 0.76 -> **1.04** | 77.8 -> 78.0 (collar contact) | 14.7 -> 14.0 | within calibration; peak 19.0 % (EXTRAPOLATED 14.5-20 %) |
| H  pinned, plates outside | H1-P | 1.50 x 1.95 -> 1.37 x 2.10 (t/w swapped back) | 1.0 -> **0.792** | -20.8 % | 1.127 | 1.13 -> **1.42** | 74.1 -> 74.1 (collar contact) | 12.2 -> 10.9 | within calibration; peak 15.7 % (EXTRAPOLATED 14.5-20 %) |
| H  pinned, plates outside | H2-P | 1.50 x 1.95 -> 1.37 x 2.10 (t/w swapped back) | 1.0 -> **0.792** | -20.8 % | 1.409 | 1.41 -> **1.78** | 74.1 -> 74.1 (collar contact) | 12.2 -> 10.9 | within calibration; peak 15.7 % (EXTRAPOLATED 14.5-20 %) |
| K2 pinned, inset | K2-P | 1.75 x 0.90 -> 1.73 x 1.00 | 0.864 -> **0.931** | 7.8 % | 1.39 | 1.61 -> **1.49** | 76.0 -> 76.0 (collar contact) | 18.0 -> 18.4 | EXTRAPOLATED 14.5-20 %; peak 18.5 % (EXTRAPOLATED 14.5-20 %) |
| C  B4 rolling contact deep | C-P | strap 1.00 x 1.95 -> strap 0.93 x 1.87 | 0.35 -> **1.132** | 223.5 % | 1.029 | 2.94 -> **0.91** | None -> 27.3 (20 % strain) | None -> 47.8 | BEYOND 20 % (extrapolated); peak 20.0 % (EXTRAPOLATED 14.5-20 %) |

Material change alone (same measured geometry, provisional Neo-Hookean at 21 MPa -> calibrated fit): A1-P -0.1 %, A2-P -0.1 %, B1-P -0.1 %, B2-P -0.1 %, H1-P -0.1 %, H2-P -0.1 %, K2-P -0.1 %.
