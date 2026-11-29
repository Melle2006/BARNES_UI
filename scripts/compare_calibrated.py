"""Calibrated-material re-solve of the printed designs vs the rescaled numbers vs the rig.

    python3 scripts/compare_calibrated.py

Three FEA sets for each printed PIP module, all reported at the moment / angle level:

* RESCALED (superseded): design geometry, solved with provisional_tpu(12) and multiplied by
  21/12 (what the print-decision report used). For C there was no flexion FEA: the hand
  estimate 0.35 N.
* MEASURED-GEOMETRY, E = 21: measured strip sizes, provisional Neo-Hookean at 21 MPa
  (results/PIP_measured): isolates the material change from the geometry change.
* CALIBRATED: measured strip sizes, the calibrated SUNLU fit (results/PIP_calibrated): the
  new values.

Pull to reach 30 / 60 deg = FEA moment / tendon lever about the joint's centre. Rig: step 1 of
results/rig_tests/rig_tests_typeB_version_1.xlsx. Writes results/rig_tests/calibrated_resolve.md,
.csv and .json.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RES = REPO / "TYPE B" / "analysis" / "results"
OUT = REPO / "results" / "rig_tests"

#: name: (calibrated / measured run, rescaled design run or None, lever mm, design t x w,
#:        measured t x w, rig pull to 30 deg per copy, hand estimate if no design run)
CASES = {
    "A  B5 t2.0 deep": ("A", "PIP/B5_t200_a45", 3.40, "2.00 x 1.95", "1.97 x 1.97", {"A1-P": 2.348, "A2-P": 2.113}, None),
    "B1 B5 t1.5 as built": ("B1", "PIP/B5_t150_a45", 1.93, "1.50 x 1.95", "1.33 x 2.23", {"B1-P": 1.493}, None),
    "B2 B5 t1.5 as built": ("B2", "PIP/B5_t150_a45", 1.93, "1.50 x 1.95", "1.40 x 1.77", {"B2-P": 1.277}, None),
    "H  pinned, plates outside": ("H_pinned", "PIP_pinned/B5_t150_a45_dy-0.65", 2.75, "1.50 x 1.95", "1.37 x 2.10 (t/w swapped back)",
                                  {"H1-P": 1.127, "H2-P": 1.409}, None),
    "K2 pinned, inset": ("K2_pinned", "PIP_pinned/B5i_t175_a45_dy-0.8", 2.60, "1.75 x 0.90", "1.73 x 1.00", {"K2-P": 1.390}, None),
    "C  B4 rolling contact deep": ("C", None, 2.35, "strap 1.00 x 1.95", "strap 0.93 x 1.87", {"C-P": 1.029}, 0.35),
}
SCALE_12_TO_21 = 21.0 / 12.0
VALID = 0.145


def at(seq, a, key):
    for p, q in zip(seq, seq[1:]):
        if p["angle"] <= a <= q["angle"]:
            f = (a - p["angle"]) / (q["angle"] - p["angle"])
            return p[key] + f * (q[key] - p[key])
    return None


def crossing(fr, level):
    prev = None
    for f in fr:
        if f["strain_max"] >= level:
            if prev is None or f["strain_max"] == prev["strain_max"]:
                return f["angle"]
            k = (level - prev["strain_max"]) / (f["strain_max"] - prev["strain_max"])
            return prev["angle"] + k * (f["angle"] - prev["angle"])
        prev = f
    return None


def summary(d, scale=1.0):
    """Moments, usable range and strains; the 20 % and 14.5 % crossings are interpolated."""
    cur = [dict(angle=c["angle"], moment=c["moment"] * scale) for c in d["curve"]]
    fr = d["frames"]
    lim = crossing(fr, 0.20)
    col = (d.get("collision") or {}).get("angle")
    rng = min(x for x in (lim, col, cur[-1]["angle"]) if x is not None)
    peak = max([at(fr, rng, "strain_max") or 0.0] + [f["strain_max"] for f in fr if f["angle"] <= rng])
    return dict(M30=at(cur, 30, "moment"), M60=at(cur, 60, "moment"), range=rng,
                limit="20 % strain" if rng == lim else "collar contact",
                s30=at(fr, 30, "strain_max"), s60=at(fr, 60, "strain_max"),
                peak=peak, exceed=crossing(fr, VALID),
                contact=max((f.get("self_contact_pairs", 0) for f in fr if f["angle"] <= rng + 1e-6), default=0))


def flag(s):
    if s is None:
        return ""
    return "within calibration" if s <= VALID else ("EXTRAPOLATED 14.5-20 %" if s <= 0.20 + 1e-9 else "BEYOND 20 % (extrapolated)")


def pct(new, old):
    return None if (new is None or not old) else round(100 * (new - old) / old, 1)


def main():
    rows = []
    for name, (run, drun, lever, dtw, mtw, rig, hand) in CASES.items():
        cal = json.loads((RES / "PIP_calibrated" / f"{run}.json").read_text())
        c = summary(cal)
        mp = RES / "PIP_measured" / f"{run}.json"
        m = summary(json.loads(mp.read_text())) if mp.exists() else None
        d = summary(json.loads((RES / f"{drun}.json").read_text()), SCALE_12_TO_21) if drun else None
        T30c = c["M30"] / lever
        T30d = d["M30"] / lever if d else hand
        T30m = m["M30"] / lever if m else None
        for copy, meas in rig.items():
            rows.append(dict(
                module=name, copy=copy, design_t_x_w=dtw, measured_t_x_w=mtw, lever_mm=lever,
                T30_rescaled_N=round(T30d, 3), T30_measuredgeom_E21_N=None if T30m is None else round(T30m, 3),
                T30_calibrated_N=round(T30c, 3), T30_rig_N=meas,
                change_T30_vs_rescaled_pct=pct(T30c, T30d),
                change_T30_material_only_pct=pct(T30c, T30m),
                rig_over_rescaled=round(meas / T30d, 2), rig_over_calibrated=round(meas / T30c, 2),
                T60_calibrated_N=None if c["M60"] is None else round(c["M60"] / lever, 3),
                range_rescaled_deg=None if not d else round(d["range"], 1), range_calibrated_deg=round(c["range"], 1),
                range_limit=c["limit"],
                strain30_calibrated_pct=None if c["s30"] is None else round(100 * c["s30"], 1),
                strain60_rescaled_pct=None if not d or d["s60"] is None else round(100 * d["s60"], 1),
                strain60_calibrated_pct=None if c["s60"] is None else round(100 * c["s60"], 1),
                peak_strain_in_range_pct=round(100 * c["peak"], 1),
                calibration_exceeded_at_deg=None if c["exceed"] is None else round(c["exceed"], 1),
                flag_at_30deg=flag(c["s30"]), flag_at_60deg=flag(c["s60"]), flag_peak_in_range=flag(c["peak"]),
                bearing_contact_pairs=c["contact"],
                material=cal.get("material", {}).get("model"), calibration=cal.get("calibration", {}).get("flag")))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "calibrated_resolve.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / "calibrated_resolve.json").write_text(json.dumps(rows, indent=1))
    L = ["# Calibrated re-solve of the printed designs (PIP)", "",
         "Material: SUNLU TPU 90A, Neo-Hookean fitted to edge tension E1-1 + E2-1 (C10 = 3.498 MPa, "
         "mu0 = 6.996 MPa, E0 = 20.98 MPa; valid 0-14.5 % strain; 29 °C; one copy per specimen). "
         "Geometry: measured strip sizes. Made by `scripts/compare_calibrated.py`.", "",
         "**Rescaled values (design geometry, 12 MPa x 21/12) are superseded by the calibrated column.**", "",
         "| Module | Copy | t x w design -> measured (mm) | Pull to 30° rescaled -> calibrated (N) | change | "
         "Rig (N) | rig ÷ rescaled -> rig ÷ calibrated | Range rescaled -> calibrated (°) | Strain at 60° (%) | Calibration |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['module']} | {r['copy']} | {r['design_t_x_w']} -> {r['measured_t_x_w']} | "
                 f"{r['T30_rescaled_N']} -> **{r['T30_calibrated_N']}** | {r['change_T30_vs_rescaled_pct']} % | "
                 f"{r['T30_rig_N']} | {r['rig_over_rescaled']} -> **{r['rig_over_calibrated']}** | "
                 f"{r['range_rescaled_deg']} -> {r['range_calibrated_deg']} ({r['range_limit']}) | "
                 f"{r['strain60_rescaled_pct']} -> {r['strain60_calibrated_pct']} | {r['flag_at_60deg']}; peak "
                 f"{r['peak_strain_in_range_pct']} % ({r['flag_peak_in_range']}) |")
    L += ["", "Material change alone (same measured geometry, provisional Neo-Hookean at 21 MPa -> calibrated fit): "
          + ", ".join(f"{r['copy']} {r['change_T30_material_only_pct']} %" for r in rows if r['change_T30_material_only_pct'] is not None) + "."]
    (OUT / "calibrated_resolve.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
