# Hyperelastic fits: tension only vs tension + compression

Made by `scripts/fit_material_models.py` from `ansys/uniaxial_tension_edge.csv` and `ansys/uniaxial_compression.csv` (C1, one fast run). RMS errors are in MPa.

| Fitted to | Model | Parameters (MPa; Ogden alphas dimensionless) | E0 (MPa) | RMS tension | RMS compression |
|---|---|---|---|---|---|
| tension | Neo-Hookean | C10 3.498 | 20.98 | 0.124 | 0.704 |
| tension | Mooney-Rivlin | C10 3.498, C01 1.398e-06 | 20.98 | 0.124 | 0.704 |
| tension | Yeoh (3rd order) | C10 3.382, C20 4.184, C30 -40.25 | 20.28 | 0.123 | 0.698 |
| tension | Ogden (N=1) | mu1 6.372, alpha1 2.184 | 20.87 | 0.124 | 0.721 |
| tension | Ogden (N=2) | mu1 6.376, alpha1 2.183, mu2 0.02537, alpha2 -0.1575 | 20.87 | 0.124 | 0.721 |
| tension+compression | Neo-Hookean | C10 3.814 | 22.88 | 0.193 | 0.549 |
| tension+compression | Mooney-Rivlin | C10 1e-09, C01 4.011 | 24.06 | 0.145 | 0.277 |
| tension+compression | Yeoh (3rd order) | C10 3.408, C20 16.6, C30 -177.3 | 20.44 | 0.193 | 0.531 |
| tension+compression | Ogden (N=1) | mu1 157.4, alpha1 0.1 | 23.60 | 0.168 | 0.408 |
| tension+compression | Ogden (N=2) | mu1 157.4, alpha1 0.1, mu2 4.312e-08, alpha2 -0.1 | 23.60 | 0.168 | 0.408 |
