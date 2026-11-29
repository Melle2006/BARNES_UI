"""FEA at the measured print geometry vs the design geometry vs the rig (PIP, E = 21 MPa).

    python3 scripts/compare_measured_geometry.py

Reads TYPE B/analysis/results/PIP_measured/*.json (run at BARNES_E_MPA=21, measured strip
thickness and width) and the design-geometry runs (run at 12 MPa: moments x 21/12), works out
the tendon pull to reach 30 and 60 deg (moment / tendon lever about the joint's centre), the
usable range (collar contact or 20 % peak strain) and the peak strain at 60 deg, and compares
the pull to 30 deg with the rig (results/rig_tests/rig_tests_typeB_version_1.xlsx, step 1).
Writes results/rig_tests/fea_measured_geometry.md and .csv.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RES = REPO / "TYPE B" / "analysis" / "results"
OUT = REPO / "results" / "rig_tests"
SCALE_12 = 21.0 / 12.0

#: module: (measured run, design run, tendon lever about the centre of rotation (mm),
#:          measured t x w, design t x w, rig step-1 pull to 30 deg (N) per copy)
CASES = {
    "A (B5 t2.0 deep)": ("A", "PIP/B5_t200_a45", 3.40, "1.97 x 1.97", "2.00 x 1.95", {"A1-P": 2.348, "A2-P": 2.113}),
    "B1 (B5 t1.5 as built)": ("B1", "PIP/B5_t150_a45", 1.93, "1.33 x 2.23", "1.50 x 1.95", {"B1-P": 1.493}),
    "B2 (B5 t1.5 as built)": ("B2", "PIP/B5_t150_a45", 1.93, "1.40 x 1.77", "1.50 x 1.95", {"B2-P": 1.277}),
    "H (pinned, plates outside)": ("H_pinned", "PIP_pinned/B5_t150_a45_dy-0.65", 2.75, "1.37 x 2.10 (swapped)", "1.50 x 1.95",
                                   {"H1-P": 1.127, "H2-P": 1.409}),
    "K2 (pinned, inset)": ("K2_pinned", "PIP_pinned/B5i_t175_a45_dy-0.8", 2.60, "1.73 x 1.00", "1.75 x 0.90", {"K2-P": 1.390}),
    "G (B3 t1.5 w3.0 as built)": ("G", "PIP/B3_t150_w30", 1.93, "1.83 x 3.43 (re-measure)", "1.50 x 3.00", {"G-P": 1.409}),
}


def interp(curve, a, key="moment"):
    for p, q in zip(curve, curve[1:]):
        if p["angle"] <= a <= q["angle"]:
            f = (a - p["angle"]) / (q["angle"] - p["angle"])
            return p[key] + f * (q[key] - p[key])
    return None


def summarise(d, scale):
    cur = [dict(angle=c["angle"], moment=c["moment"] * scale) for c in d["curve"]]
    fr = d["frames"]
    a20 = next((f["angle"] for f in fr if f["strain_max"] >= 0.20), None)
    col = (d.get("collision") or {}).get("angle")
    rng = min(x for x in (a20, col, cur[-1]["angle"]) if x is not None)
    s60 = interp([dict(angle=f["angle"], moment=f["strain_max"]) for f in fr], 60.0)
    return dict(M30=interp(cur, 30.0), M60=interp(cur, 60.0), range=rng,
                limit="20 % strain" if rng == a20 else ("collar contact" if rng == col else "end of run"),
                strain60=s60)


def main():
    rows = []
    for name, (mrun, drun, lever, mtw, dtw, rig) in CASES.items():
        mp = RES / "PIP_measured" / f"{mrun}.json"
        dp = RES / f"{drun}.json"
        if not mp.exists():
            print("missing", mp)
            continue
        m = summarise(json.loads(mp.read_text()), 1.0)
        dd = summarise(json.loads(dp.read_text()), SCALE_12)
        T30m, T30d = m["M30"] / lever, dd["M30"] / lever
        for copy, meas in rig.items():
            rows.append(dict(module=name, copy=copy, design_t_x_w=dtw, measured_t_x_w=mtw, lever_mm=lever,
                             T30_design_N=round(T30d, 2), T30_measured_geom_N=round(T30m, 2), T30_rig_N=meas,
                             rig_over_design=round(meas / T30d, 2), rig_over_measured_geom=round(meas / T30m, 2),
                             T60_measured_geom_N=round(m["M60"] / lever, 2) if m["M60"] else None,
                             range_design_deg=round(dd["range"], 1), range_measured_geom_deg=round(m["range"], 1),
                             range_limit=m["limit"],
                             strain60_design=None if dd["strain60"] is None else round(dd["strain60"] * 100, 1),
                             strain60_measured_geom=None if m["strain60"] is None else round(m["strain60"] * 100, 1)))
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "fea_measured_geometry.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    md = ["# FEA at the measured print geometry (PIP, E = 21 MPa)", "",
          "Made by `scripts/compare_measured_geometry.py`. Measured-geometry runs: "
          "`TYPE B/analysis/results/PIP_measured/` (variants `M_*` in `TYPE B/build_flexure_families.py`). "
          "Pull to 30° = FEA moment ÷ tendon lever about the joint's centre (the pin for H and K). Strain is peak "
          "max principal (engineering), %.", "",
          "| Module | Copy | t × w design → measured (mm) | Pull to 30° design / measured geometry / rig (N) | "
          "Rig ÷ design → rig ÷ measured geometry | Range design → measured (°), limit | Strain at 60° design → measured (%) |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['module']} | {r['copy']} | {r['design_t_x_w']} → {r['measured_t_x_w']} | "
                  f"{r['T30_design_N']} / {r['T30_measured_geom_N']} / {r['T30_rig_N']} | "
                  f"{r['rig_over_design']} → **{r['rig_over_measured_geom']}** | "
                  f"{r['range_design_deg']} → {r['range_measured_geom_deg']}, {r['range_limit']} | "
                  f"{r['strain60_design']} → {r['strain60_measured_geom']} |")
    (OUT / "fea_measured_geometry.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
