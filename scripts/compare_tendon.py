"""Tendon + phalanx FEA against rig step 2 and against the old lever formula.

    python3 scripts/compare_tendon.py

Reads TYPE B/analysis/results/PIP_tendon/<module>_W<load>.json (fea_tendon.py) and the rig
workbook (step 1 for W = 0, step 2 for W > 0). The "lever formula" is what the experimental
report used before: T = (M_spring(30) + W * 44.8 cos 30) / r, with M_spring from the free-flexion
FEA and r the nominal lever. Writes results/rig_tests/tendon_fea.{json,md,png}.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import openpyxl  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
RES = REPO / "TYPE B/analysis/results/PIP_tendon"
OUT = REPO / "results/rig_tests"
WB = REPO / "results/rig_tests/rig_tests_typeB_version_1.xlsx"
#: module key: (rig copies, nominal lever mm, free-flexion run for the lever formula)
MODS = {"A": (["A1-P", "A2-P"], 3.40, "A"), "B1": (["B1-P"], 1.93, "B1"), "B2": (["B2-P"], 1.93, "B2"),
        "H": (["H1-P", "H2-P"], 2.75, "H_pinned"), "K2": (["K2-P"], 2.60, "K2_pinned"), "C": (["C-P"], 2.35, "C")}
COL = {"A": "#1f5fa8", "B1": "#d9822b", "B2": "#e8ad6b", "H": "#c23b3b", "K2": "#3aa6b5", "C": "#2e9e5b"}


def find(ws, text):
    for r in range(1, ws.max_row + 1):
        v = ws.cell(r, 1).value
        if isinstance(v, str) and v.startswith(text):
            return r
    return None


def rig_T30(ws):
    out = {}
    r = find(ws, "Measured tendon pull to 30")
    if r and isinstance(ws.cell(r, 5).value, (int, float)):
        out[0.0] = ws.cell(r, 5).value
    r = find(ws, "Fingertip weights added (g)")
    if r:
        r += 1
        while isinstance(ws.cell(r, 1).value, (int, float)):
            W, T = ws.cell(r, 2).value, ws.cell(r, 6).value
            note = str(ws.cell(r, 9).value or "")
            if isinstance(W, (int, float)) and isinstance(T, (int, float)):
                out[round(W, 2)] = (T, note)
            r += 1
    return out


def moment_at(curve, a):
    for p, q in zip(curve, curve[1:]):
        if p["angle"] <= a <= q["angle"]:
            k = (a - p["angle"]) / (q["angle"] - p["angle"])
            return p["moment"] + k * (q["moment"] - p["moment"])
    return None


def main():
    wb = openpyxl.load_workbook(WB, data_only=True)
    rows, curves = [], {}
    for m, (copies, lever, free) in MODS.items():
        fp = REPO / f"TYPE B/analysis/results/PIP_calibrated/{free}.json"
        M30 = moment_at(json.loads(fp.read_text())["curve"], 30.0) if fp.exists() else None
        rig = {c: rig_T30(wb[c]) for c in copies}
        for f in sorted(RES.glob(f"{m}_W*.json")):
            d = json.loads(f.read_text())
            W = round(d["W_N"], 2)
            curves[(m, W)] = d
            lever_formula = None if M30 is None else (M30 + W * 44.8 * math.cos(math.radians(30))) / lever
            meas = []
            for c in copies:
                v = rig[c].get(W) if W else rig[c].get(0.0)
                if isinstance(v, tuple):
                    meas.append((c, v[0], v[1]))
                elif v is not None:
                    meas.append((c, v, ""))
            s2c = [q for q in d["curve"] if q["step"] == 2]
            peak = max(s2c, key=lambda q: q["T"]) if s2c else None
            gave_way = d["T30"] is None and d["completed_fraction"] < 0.999 and peak is not None
            lift = next((q for q in s2c if q.get("block_force", 0) < 0.02 * W), None) if W else None
            rows.append(dict(module=m, W_N=W, gave_way_T=peak["T"] if gave_way else None,
                             gave_way_angle=peak["angle"] if gave_way else None,
                             T_liftoff=lift["T"] if lift else None,
                             T30_fea=d["T30"], T60_fea=d["T60"], T30_lever_formula=lever_formula,
                             rig=[dict(copy=c, T30=t, note=n) for c, t, n in meas],
                             rig_over_fea=[None if not d["T30"] else round(t / d["T30"], 2) for _, t, _ in meas],
                             angle_after_load=d["angle_after_load"], max_angle=d["max_angle"],
                             completed=d["completed_fraction"],
                             strain30=next((fr["strain_max"] for fr in d["frames"] if fr["angle"] and fr["angle"] >= 30), None),
                             strain60=next((fr["strain_max"] for fr in d["frames"] if fr["angle"] and fr["angle"] >= 60), None)))
    (OUT / "tendon_fea.json").write_text(json.dumps(rows, indent=1))
    L = ["# Joint + phalanges + tendon FEA against the rig (PIP, step 1 and step 2)", "",
         "Made by `scripts/compare_tendon.py` from `TYPE B/analysis/results/PIP_tendon/` (`fea_tendon.py`: "
         "rigid phalanges, tendon cable between the channel points, fingertip load at 44.8 mm, calibrated material, "
         "measured strip sizes). Lever formula = the old (M_spring + W·44.8 cos 30°)/r. Rig: tendon pull at 30°.", "",
         "| Module | Fingertip W (N) | T to 30°: FEA (N) | Lever formula (N) | Rig (N) | Rig ÷ FEA | T to 60°: FEA (N) | Peak strain at 30° / 60° |",
         "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        rig = "; ".join(f"{x['copy']} {x['T30']:.2f}" + (f" ({x['note']})" if x["note"] else "") for x in r["rig"]) or "–"
        rof = ", ".join("–" if v is None else f"{v:.2f}" for v in r["rig_over_fea"]) or "–"
        f2 = lambda v: "–" if v is None else f"{v:.2f}"  # noqa: E731
        s = lambda v: "–" if v is None else f"{100 * v:.1f} %"  # noqa: E731
        t30 = (f"stopped converging at T = {r['gave_way_T']:.1f} N ({r['gave_way_angle']:.0f}°)" if r["gave_way_T"]
               else f"**{f2(r['T30_fea'])}**")
        L.append(f"| {r['module']} | {r['W_N']:.2f} | {t30} | {f2(r['T30_lever_formula'])} | {rig} | {rof} | "
                 f"{f2(r['T60_fea'])} | {s(r['strain30'])} / {s(r['strain60'])} |")
    (OUT / "tendon_fea.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    # figure: T vs angle per module, one line per W
    mods = [m for m in MODS if any(k[0] == m for k in curves)]
    fig, axs = plt.subplots(1, len(mods), figsize=(3.0 * len(mods), 3.3), squeeze=False)
    for ax, m in zip(axs[0], mods):
        for (mm, W), d in sorted(curves.items()):
            if mm != m:
                continue
            c2 = [q for q in d["curve"] if q["step"] == 2]
            ax.plot([q["angle"] for q in c2], [q["T"] for q in c2], color=COL[m], alpha=0.35 + 0.65 * min(1, W / 2.0),
                    label=f"W {W:g} N")
        for r in rows:
            if r["module"] == m:
                for x in r["rig"]:
                    ax.plot(30, x["T30"], "kx" if r["W_N"] else "k+", ms=6)
        ax.axvline(30, color="#bbb", lw=0.8)
        ax.set_title(m, fontsize=10)
        ax.set_xlabel("joint angle (°)")
        ax.set_xlim(-10, 80)
        ax.grid(alpha=0.25)
        ax.legend(fontsize=6.5, frameon=False)
    axs[0][0].set_ylabel("tendon tension (N)")
    fig.tight_layout()
    fig.savefig(OUT / "tendon_fea.png", dpi=170)


if __name__ == "__main__":
    main()
