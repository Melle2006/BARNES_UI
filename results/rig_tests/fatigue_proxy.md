# Fatigue proxy: strain and strain-energy amplitude per 0-60° cycle vs the rig

Made by `scripts/fatigue_proxy.py`. Amplitudes from the joint + tendon FEA (`fea_tendon.py`) at the cycling load. SED: peak Neo-Hookean strain energy density (MPa = mJ/mm³). Life: cycles until the tendon pull to 30° moved 20 % (rig step 5).

| Copy | Cycled with W (N) | Peak strain amplitude | Peak SED amplitude (mJ/mm³) | Cycles to ±20 % | End change | Rest drift (°) | No-load strain amp. | Set after 1,000 no-load cycles (°) |
|---|---|---|---|---|---|---|---|---|
| C-P | 1.47 | 43.3 % | 1.648 | >10,000 (run-out) | +7 % | 0 | 43.3 % | 1.0 |
| H1-P | 0.49 | 11.1 % | 0.156 | >10,000 (run-out; touched ±20 % at 3,000) | -15 % | 0 | 11.1 % | 3.0 |
| H2-P | – | – | – | – | – | – | 11.1 % | – |
| A1-P | 0.98 | 17.2 % | 0.639 | 1,000 | -24 % | 17 | 16.3 % | 1.0 |
| A2-P | – | – | – | – | – | – | 16.3 % | 2.0 |
| B1-P | 0.25 | 13.2 % | 0.304 | 7,000 | -16 % | 5 | 11.0 % | 6.0 |
| B2-P | – | – | – | – | – | – | 11.3 % | 5.0 |
| K2-P | – | – | – | – | – | – | 18.4 % | – |

First life fit (the flexures that failed: ended past ±20 % or moved 5°): N = N0 (ε/ε0)^−7.4; N ≈ 54,396 at 10 %, 2,751 at 15 %, 331 at 20 % strain amplitude.
