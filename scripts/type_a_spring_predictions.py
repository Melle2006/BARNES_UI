"""Predicted torque-angle curves of the two iteration 3 Type A springs at the measured E.

    python3 scripts/type_a_spring_predictions.py      # needs cadquery, numba

Writes results/iteration3/type_a_predictions.csv: restoring torque (N·mm) every degree from
0 to 100 at E = 21.0 MPa, frictionless. 6S is the planar elastica model of the sweep
(iteration3_a6.py, measured pin position), re-run here; 8S is the saved contact FEA
(run at 19.3 MPa) times 21.0 / 19.3. Used by make_rig_workbook_typeA.py.
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
E = 21.0
OUT = REPO / "results/iteration3/type_a_predictions.csv"


def main():
    import iteration3_a6
    iteration3_a6.configure()
    import a6_rom_check as rom
    import make_a6_designs as a6
    a6.set_section(6.0, 3.2)          # width, thickness: also sets how high the leaf rides
    ei = E * 6.0 * 3.2 ** 3 / 12
    row = rom.evaluate(60.0, 19.0)[0]
    case = json.loads((REPO / "results/iteration3/a8/cases/it3_2T_w1.2_h1.8_s0.75_a5.5.json").read_text())
    deg = np.arange(0, 101)
    s6 = np.interp(deg, row["_angles"], row["_torque"]) * ei
    s6[0] = 0.0                       # the leaf is unstressed at 0 by construction
    c = case["curve"]
    s8 = np.interp(deg, [0.0] + c["angle_deg"], [0.0] + c["torque_n_mm"]) * E / 19.3
    with OUT.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["angle_deg", "6S_torque_Nmm", "8S_torque_Nmm"])
        w.writerows([int(d), f"{a:.3f}", f"{b:.3f}"] for d, a, b in zip(deg, s6, s8))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
