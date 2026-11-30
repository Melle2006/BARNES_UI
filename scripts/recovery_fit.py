"""First look at recovery: Prony-type fits to the rig's step-4 spring-back data.

    python3 scripts/recovery_fit.py

Step 4 holds each joint at 60 deg for 60 s, releases it, and reads the angle 1 s, 10 s,
60 s and 10 min later. This fits each recovery curve with a short Prony-type series

    theta(t) - theta_rest = a_inf + sum_i a_i * exp(-t / tau_i),   tau = 0.3, 3, 30, 300 s

(non-negative a_i, fixed log-spaced tau, as a Prony series is fitted), giving how much of the
bend comes back fast (seconds), slowly (minutes) and not within 10 min (a_inf: set).
This is a structural, joint-level fit; it is NOT a material Prony series: that needs stress-
relaxation or creep data on strips (see docs/13). Writes results/rig_tests/recovery_fit.{json,md}.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import nnls

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import openpyxl  # noqa: E402

TAU = np.array([0.3, 3.0, 30.0, 300.0])
TS = np.array([1.0, 10.0, 60.0, 600.0])
WB = REPO / "results/rig_tests/rig_tests_typeB_version_1.xlsx"


def find(ws, text):
    for r in range(1, ws.max_row + 1):
        v = ws.cell(r, 1).value
        if isinstance(v, str) and v.startswith(text):
            return r
    return None


def fit(theta):
    """theta: angles above rest at TS, plus 60 - rest at t=0 (held). Returns a_inf, a_i, residual."""
    t = np.r_[0.0, TS]
    A = np.c_[np.ones_like(t), np.exp(-t[:, None] / TAU[None, :])]
    a, res = nnls(A, theta)
    return a, res


def main():
    wb = openpyxl.load_workbook(WB, data_only=True)
    out = []
    for n in wb.sheetnames:
        if not n.endswith("-P"):
            continue
        ws = wb[n]
        r = find(ws, "resting angle, empty")
        rest = ws.cell(r, 5).value if r else None
        rows = [find(ws, k) for k in ("held before release", "1 s after", "10 s after", "60 s after", "10 min after")]
        if None in rows or rest is None:
            continue
        for col, label in ((2, "first"), (3, "after 1,000 cycles")):
            vals = [ws.cell(rr, col).value for rr in rows]
            if any(not isinstance(v, (int, float)) for v in vals):
                continue
            theta = np.array(vals, dtype=float) - rest
            a, res = fit(theta)
            tot = theta[0]
            out.append(dict(copy=n, when=label, rest_deg=rest, held_deg=vals[0], angles=vals,
                            set_deg=float(a[0]), fast_le3s_pct=float(100 * (a[1] + a[2]) / tot),
                            slow_30_300s_pct=float(100 * (a[3] + a[4]) / tot), set_pct=float(100 * a[0] / tot),
                            a=[float(x) for x in a], tau_s=TAU.tolist(), residual_deg=float(res)))
    (REPO / "results/rig_tests/recovery_fit.json").write_text(json.dumps(out, indent=1))
    L = ["# Recovery after a 60 s hold at 60° (rig step 4): Prony-type fit", "",
         "theta(t) − rest = a_inf + Σ a_i exp(−t/τ_i), τ = 0.3, 3, 30, 300 s, a ≥ 0. Shares of the 60° bend "
         "recovered within seconds (τ ≤ 3 s), over minutes (τ 30-300 s), and left after 10 min (a_inf). "
         "Joint-level fit, not a material model. Made by `scripts/recovery_fit.py`.", "",
         "| Copy | When | Fast, ≤3 s (%) | Slow, 30-300 s (%) | Left (set) (%) | Set (°) | Fit residual (°) |",
         "|---|---|---|---|---|---|---|"]
    for o in out:
        L.append(f"| {o['copy']} | {o['when']} | {o['fast_le3s_pct']:.0f} | {o['slow_30_300s_pct']:.0f} | "
                 f"{o['set_pct']:.0f} | {o['set_deg']:.1f} | {o['residual_deg']:.2f} |")
    (REPO / "results/rig_tests/recovery_fit.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
