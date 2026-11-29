# Measured strip geometry vs design (rig workbook version 1)

Predictions so far use the design (nominal) geometry at E = 21 MPa. This corrects the step-1
prediction (tendon pull to reach 30°) for the measured sizes by the bending-stiffness scaling
k ∝ w·t³ (the tendon lever is unchanged). It is a first-order correction, not a new FEA run.

| Module | Design t × w (mm) | Entered t × w | Swap? | Used t × w | Stiffness factor | Predicted T30 design → corrected (N) | Measured (N) | Ratio design → corrected |
|---|---|---|---|---|---|---|---|---|
| H1-P | 1.50 × 1.95 | 2.10 × 1.37 | **likely swapped** | 1.37 × 2.10 | 0.81 | 1.00 → 0.81 | 1.13 | 1.13 → 1.38 |
| H2-P | 1.50 × 1.95 | 2.10 × 1.37 | **likely swapped** | 1.37 × 2.10 | 0.81 | 1.00 → 0.81 | 1.41 | 1.41 → 1.73 |
| K2-P | 1.75 × 0.90 | 1.73 × 1.00 | no | 1.73 × 1.00 | 1.08 | 0.86 → 0.93 | 1.39 | 1.62 → 1.50 |
| A1-P | 2.00 × 1.95 | 1.97 × 1.97 | can't tell (equal) | 1.97 × 1.97 | 0.96 | 2.31 → 2.22 | 2.35 | 1.02 → 1.06 |
| A2-P | 2.00 × 1.95 | 1.97 × 1.97 (same numbers as A1) | can't tell | 1.97 × 1.97 | 0.96 | 2.31 → 2.22 | 2.11 | 0.91 → 0.95 |
| B1-P | 1.50 × 1.95 | 1.33 × 2.23 | no | 1.33 × 2.23 | 0.80 | 1.68 → 1.35 | 1.49 | 0.89 → 1.11 |
| B2-P | 1.50 × 1.95 | 1.40 × 1.77 | no | 1.40 × 1.77 | 0.74 | 1.68 → 1.24 | 1.28 | 0.76 → 1.03 |
| G-P | 1.50 × 3.00 | 1.83 × 3.43 | no | 1.83 × 3.43 | 2.09 | 1.40 → 2.93 | 1.41 | 1.01 → 0.48 |
| C-P | strap 1.0 | 0.93 × 1.87 | – | | 0.81 | 0.35 → 0.28 | 1.03 | friction-dominated |
| E-P | leaf 0.75 | 0.97 × 2.03 | – | | 2.14 | 0.04 → 0.09 | 0.38 | friction-dominated |
| F-P | leaf 0.75 | 0.90 × 2.40 (0.7-1.1) | – | | 1.73 | 0.07 → 0.12 | 0.33 | friction-dominated |

Findings
* **H1/H2: thickness and width are almost certainly swapped.** As entered (t 2.1, w 1.37) the
  strips would be 40 % thicker and 30 % narrower than designed; swapped (t 1.37, w 2.1) they
  match B1's print (1.33 × 2.23), which uses the same strips. H also has the pins and plates, so
  plate rub adds to its measured pull.
* **B1, B2: the correction brings both onto the prediction** (0.89 → 1.11, 0.76 → 1.03): the low
  readings were the thinner print.
* **A1, A2 match within ±6 %.** A2's measurements are identical to A1's: check they were measured
  separately.
* **G: re-measure.** 1.83 mm is 22 % over the design 1.5; with the stiffness factor 2.1 the
  prediction would be twice what was measured. Either the thickness was read somewhere thicker
  (near the root or a seam) or the print really is thick and something else is off.
* **C, E, F:** their predicted pulls are tiny and the measurements are mostly friction, so the
  geometry correction does not decide anything there.
* Range: thinner B strips (1.33-1.4) give lower strain, consistent with B reaching 80° against
  77.8° predicted.
