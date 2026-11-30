# Joint + phalanges + tendon FEA against the rig (PIP, step 1 and step 2)

Made by `scripts/compare_tendon.py` from `TYPE B/analysis/results/PIP_tendon/` (`fea_tendon.py`: rigid phalanges, tendon cable between the channel points, fingertip load at 44.8 mm, calibrated material, measured strip sizes). Lever formula = the old (M_spring + W·44.8 cos 30°)/r. Rig: tendon pull at 30°.

| Module | Fingertip W (N) | T to 30°: FEA (N) | Lever formula (N) | Rig (N) | Rig ÷ FEA | T to 60°: FEA (N) | Peak strain at 30° / 60° |
|---|---|---|---|---|---|---|---|
| A | 0.49 | **7.49** | 7.82 | A1-P 5.26 (with rest block); A2-P 4.13 (with rest block) | 0.70, 0.55 | 7.57 | 6.8 % / 16.9 % |
| A | 0.98 | **12.70** | 13.41 | A1-P 10.38 (with rest block); A2-P 10.85 (with rest block) | 0.82, 0.85 | 10.66 | 8.9 % / 18.1 % |
| A | 0.00 | **2.14** | 2.23 | A1-P 2.35; A2-P 2.11 | 1.10, 0.99 | 4.38 | 8.6 % / 16.5 % |
| A | 1.96 | **22.66** | 24.59 | A1-P 10.57 (with rest block (worked once, buckles sideways for this fingertip weight thereafter)) | 0.47 | 16.57 | 14.6 % / 20.2 % |
| B1 | 0.49 | **9.39** | 11.18 | B1-P 8.13 (with rest block) | 0.87 | 6.87 | 9.2 % / 16.0 % |
| B1 | 0.98 | stopped converging at T = 22.5 N (0°) | 21.03 | – | – | – | – / – |
| B1 | 0.00 | **1.20** | 1.33 | B1-P 1.49 | 1.24 | 2.32 | 4.9 % / 11.2 % |
| B2 | 0.49 | **9.20** | 11.07 | – | – | 6.65 | 10.8 % / 16.7 % |
| B2 | 0.00 | **1.11** | 1.22 | B2-P 1.28 | 1.15 | 2.14 | 5.1 % / 11.6 % |
| H | 0.49 | **5.89** | 7.71 | H1-P 7.42 (withoutrest block); H2-P 5.82 (without rest block) | 1.26, 0.99 | 4.17 | 9.7 % / 11.1 % |
| H | 0.98 | **11.16** | 14.62 | H1-P 14.89 (with rest block); H2-P 11.93 (with rest block) | 1.33, 1.07 | 6.81 | 9.7 % / 11.1 % |
| H | 0.00 | **0.60** | 0.79 | H1-P 1.13; H2-P 1.41 | 1.88, 2.35 | 1.53 | 9.7 % / 11.1 % |
| H | 1.96 | **21.72** | 28.44 | – | – | 12.08 | 9.7 % / 11.1 % |
| K2 | 0.49 | **6.21** | 8.24 | – | – | 3.90 | 14.1 % / 18.4 % |
| K2 | 0.00 | **0.69** | 0.93 | K2-P 1.39 | 2.00 | 1.16 | 14.1 % / 18.4 % |
| C | 0.49 | **5.42** | 9.22 | C-P 3.99 (with rest block) | 0.74 | – | 15.3 % / – |
| C | 0.98 | **10.65** | 17.31 | C-P 11.13 (with rest block) | 1.05 | – | 16.9 % / – |
| C | 0.00 | **0.65** | 1.13 | C-P 1.03 | 1.58 | 3.73 | 17.5 % / 46.3 % |
| C | 1.96 | stopped converging at T = 15.3 N (0°) | 33.49 | C-P 24.70 (with rest block) | – | – | – / – |
| C | 2.94 | stopped converging at T = 15.3 N (0°) | 49.67 | C-P 25.64 (with rest block) | – | – | – / – |
