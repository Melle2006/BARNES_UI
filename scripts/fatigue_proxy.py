"""Fatigue proxy: peak strain and strain-energy-density amplitude per cycle, against the
rig's cycling results.

    python3 scripts/fatigue_proxy.py

No TPU fatigue data exists and ANSYS's fatigue tools assume metals, so designs are ranked by
the amplitude of the peak max principal strain (and of the peak Neo-Hookean strain energy
density) over one 0-60 deg cycle, taken from the joint + tendon FEA at the load the joint was
cycled under (step 5: half the step-2 fingertip load; step 4's 1,000 cycles: none). The rig's
four 10,000-cycle runs then give a first joint-level life against strain fit,
N = N0 (eps / eps0)^-b, with "life" = cycles until the tendon pull to 30 deg moved 20 %.
Writes results/rig_tests/fatigue_proxy.{json,md,png}.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
RES = REPO / "TYPE B/analysis/results/PIP_tendon"
OUT = REPO / "results/rig_tests"
SUMM = {r["copy"]: r for r in json.loads((REPO / "results/rig_tests/rig_steps_summary.json").read_text())}
#: rig copy -> FEA module key
CLAMPED = {}
KEY = {"C-P": "C", "H1-P": "H", "H2-P": "H", "A1-P": "A", "A2-P": "A", "B1-P": "B1", "B2-P": "B2", "K2-P": "K2"}


def at_angle(frames, a, key):
    fr = [f for f in frames if f["angle"] is not None]
    for p, q in zip(fr, fr[1:]):
        if p["angle"] <= a <= q["angle"]:
            k = (a - p["angle"]) / (q["angle"] - p["angle"])
            return p[key] + k * (q[key] - p[key])
    return None


def amp(module, W, key):
    """Value at 60 deg minus value at 0 deg, at fingertip load W (linear between the runs)."""
    runs = []
    for f in RES.glob(f"{module}_W*.json"):
        d = json.loads(f.read_text())
        hi, lo = at_angle(d["frames"], 60.0, key), at_angle(d["frames"], 0.5, key)
        if hi is None:
            continue
        runs.append((d["W_N"], hi - (lo or 0.0) if key == "sed_max" else hi))
    if not runs:
        return None
    runs.sort()
    Ws, vs = zip(*runs)
    if W > Ws[-1] + 1e-9:
        CLAMPED[module] = Ws[-1]          # heavier runs did not reach 60 deg: lower bound
    if len(runs) == 1:
        return vs[0]
    return float(np.interp(W, Ws, vs))


def main():
    rows = []
    for copy, k in KEY.items():
        s = SUMM.get(copy)
        if not s:
            continue
        held = s["step2"]["held_at_30_N"]
        s5 = s.get("step5")
        W5 = held / 2 if s5 else None
        r = dict(copy=copy, module=k,
                 strain_amp_noload=amp(k, 0.0, "strain_max"), sed_amp_noload=amp(k, 0.0, "sed_max"),
                 set_after_1000_noload=s["step4"].get("set_after1000_deg"))
        if s5:
            r.update(W_cycling_N=W5, strain_amp_cycling=amp(k, W5, "strain_max"), sed_amp_cycling=amp(k, W5, "sed_max"),
                     cycles_to_20pct=s5["stop_rule_20pct_at"] or 10000,
                     # failed = ended past +/-20 % or its resting angle moved 5 deg or more; a joint that touched
                     # -20 % and then levelled with no set (H1) is counted as a run-out
                     runout=not (abs(s5["end_change_pct"]) >= 20 or s5["rest_drift_deg"] >= 5),
                     end_change_pct=s5["end_change_pct"], rest_drift_deg=s5["rest_drift_deg"])
        rows.append(r)
    # life fit on the cycled flexures with a failure (not run-outs)
    pts = [(r["strain_amp_cycling"], r["cycles_to_20pct"]) for r in rows
           if r.get("strain_amp_cycling") and not r.get("runout")]
    fit = None
    if len(pts) >= 2:
        x, y = np.log([p[0] for p in pts]), np.log([p[1] for p in pts])
        b, a = np.polyfit(x, y, 1)
        fit = dict(b=float(-b), N_at_10pct=float(math.exp(a + b * math.log(0.10))),
                   N_at_15pct=float(math.exp(a + b * math.log(0.15))), N_at_20pct=float(math.exp(a + b * math.log(0.20))),
                   points=[dict(strain=p[0], N=p[1]) for p in pts])
    for r in rows:
        if r["module"] in CLAMPED:
            r["fea_W_used_N"] = CLAMPED[r["module"]]
    (OUT / "fatigue_proxy.json").write_text(json.dumps(dict(rows=rows, fit=fit, clamped=CLAMPED), indent=1))
    f = lambda v, n=1, pct=False: "–" if v is None else (f"{100 * v:.{n}f} %" if pct else f"{v:.{n}f}")  # noqa: E731
    L = ["# Fatigue proxy: strain and strain-energy amplitude per 0-60° cycle vs the rig", "",
         "Made by `scripts/fatigue_proxy.py`. Amplitudes from the joint + tendon FEA (`fea_tendon.py`) at the "
         "cycling load. SED: peak Neo-Hookean strain energy density (MPa = mJ/mm³). Life: cycles until the tendon "
         "pull to 30° moved 20 % (rig step 5).", "",
         "| Copy | Cycled with W (N) | Peak strain amplitude | Peak SED amplitude (mJ/mm³) | Cycles to ±20 % | End change | Rest drift (°) | No-load strain amp. | Set after 1,000 no-load cycles (°) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if "cycles_to_20pct" in r:
            life = (f">10,000 (run-out; touched ±20 % at {r['cycles_to_20pct']:,})" if r["runout"] and r["cycles_to_20pct"] < 10000
                    else ">10,000 (run-out)" if r["runout"] else f"{r['cycles_to_20pct']:,}")
            end = f"{r['end_change_pct']:+.0f} %"
        else:
            life = end = "–"
        L.append(f"| {r['copy']} | {f(r.get('W_cycling_N'), 2)} | {f(r.get('strain_amp_cycling'), 1, True)} | "
                 f"{f(r.get('sed_amp_cycling'), 3)} | {life} | {end} | {f(r.get('rest_drift_deg'), 0)} | "
                 f"{f(r.get('strain_amp_noload'), 1, True)} | {f(r.get('set_after_1000_noload'), 1)} |")
    if fit:
        L += ["", f"First life fit (the flexures that failed: ended past ±20 % or moved 5°): N = N0 (ε/ε0)^−{fit['b']:.1f}; "
              f"N ≈ {fit['N_at_10pct']:,.0f} at 10 %, {fit['N_at_15pct']:,.0f} at 15 %, {fit['N_at_20pct']:,.0f} at 20 % strain amplitude."]
    (OUT / "fatigue_proxy.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    # figure
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    col = {"C": "#2e9e5b", "H": "#c23b3b", "A": "#1f5fa8", "B1": "#d9822b"}
    for r in rows:
        if r.get("strain_amp_cycling") is None:
            continue
        mk = ">" if r["runout"] else "o"
        ax.scatter(100 * r["strain_amp_cycling"], r["cycles_to_20pct"], s=60, marker=mk, color=col.get(r["module"], "k"),
                   zorder=3)
        ax.annotate(r["copy"] + (" (run-out)" if r["runout"] else ""), (100 * r["strain_amp_cycling"], r["cycles_to_20pct"]),
                    textcoords="offset points", xytext=(6, 4), fontsize=8)
    if fit:
        e = np.linspace(8, 25, 50) / 100
        N0 = fit["N_at_15pct"] * (e / 0.15) ** (-fit["b"])
        ax.plot(100 * e, N0, "k--", lw=1, label=f"N ∝ ε^−{fit['b']:.1f} (fit to the failures)")
        ax.legend(fontsize=8, frameon=False)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("peak strain amplitude per cycle, FEA (%)")
    ax.set_ylabel("cycles until the pull moved 20 %")
    ax.grid(alpha=0.25, which="both")
    fig.tight_layout()
    fig.savefig(OUT / "fatigue_proxy.png", dpi=170)


if __name__ == "__main__":
    main()
