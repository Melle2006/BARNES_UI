"""Hyperelastic fits of the SUNLU TPU 90A data: tension only vs tension + compression.

    python3 scripts/fit_material_models.py

Bending puts half of each strip's section in compression, so a model fitted to tension
alone is extrapolating on the compressed side. This fits Neo-Hookean, Mooney-Rivlin, Yeoh
(3rd order) and Ogden (N = 1, 2) to (a) the edge tension data and (b) edge tension + the C1
compression run together, and reports each fit's error on tension and on compression
separately. Writes results/material_tests/model_fits.{json,md,png}.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import sys
REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from barnes_ui.core.material.models import HyperelasticModel, MaterialModelKind as K  # noqa: E402

A = REPO / "results/material_tests/ansys"
OUT = REPO / "results/material_tests"
KINDS = [K.NEO_HOOKEAN, K.MOONEY_RIVLIN, K.YEOH, K.OGDEN_1, K.OGDEN_2]


def load(name):
    e, s = [], []
    for row in csv.reader(open(A / name)):
        try:
            e.append(float(row[0])), s.append(float(row[1]))
        except ValueError:
            continue
    return np.array(e), np.array(s)


def rms(m, e, s):
    return float(np.sqrt(np.mean((m.uniaxial_engineering_stress(1 + e) - s) ** 2)))


def main():
    et, st = load("uniaxial_tension_edge.csv")
    ec, sc = load("uniaxial_compression.csv")
    ec, sc = -np.abs(ec), -np.abs(sc)
    keep = ec < 0
    ec, sc = ec[keep], sc[keep]
    rows, models = [], {}
    for basis, (e, s) in (("tension", (et, st)), ("tension+compression", (np.r_[et, ec], np.r_[st, sc]))):
        for k in KINDS:
            m = HyperelasticModel.fit_uniaxial(e, s, kind=k, name=f"SUNLU TPU 90A, {k.label}, {basis}")
            models[(basis, k)] = m
            rows.append(dict(basis=basis, model=k.label, parameters=dict(zip(k.parameter_names, m.parameters)),
                             mu0_MPa=m.initial_shear_modulus, E0_MPa=m.initial_youngs_modulus,
                             rms_tension_MPa=rms(m, et, st), rms_compression_MPa=rms(m, ec, sc),
                             strain_range=list(m.calibration_strain_range)))
    (OUT / "model_fits.json").write_text(json.dumps(rows, indent=1))
    # plot
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    lam = 1 + np.linspace(-0.13, 0.2, 200)
    cols = dict(zip(KINDS, ["#111111", "#7a7a7a", "#1f5fa8", "#d9822b", "#2e9e5b"]))
    for a, basis in zip(ax, ("tension", "tension+compression")):
        a.plot(100 * et, st, "o", ms=3.5, color="#5b8fd1", label="edge tension E1-1 + E2-1")
        a.plot(100 * ec, sc, "s", ms=3.5, color="#b5487a", label="compression C1")
        for k in KINDS:
            a.plot(100 * (lam - 1), models[(basis, k)].uniaxial_engineering_stress(lam), color=cols[k], lw=1.2,
                   label=k.label)
        a.axvspan(14.5, 20, color="#f3c623", alpha=0.15, lw=0)
        a.axhline(0, color="#999", lw=0.6)
        a.axvline(0, color="#999", lw=0.6)
        a.set_title(f"Fitted to {basis}", fontsize=10)
        a.set_xlabel("engineering strain (%)")
        a.grid(alpha=0.25)
    ax[0].set_ylabel("engineering stress (MPa)")
    ax[1].legend(fontsize=7, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "model_fits.png", dpi=170)
    L = ["# Hyperelastic fits: tension only vs tension + compression", "",
         "Made by `scripts/fit_material_models.py` from `ansys/uniaxial_tension_edge.csv` and "
         "`ansys/uniaxial_compression.csv` (C1, one fast run). RMS errors are in MPa.", "",
         "| Fitted to | Model | Parameters (MPa; Ogden alphas dimensionless) | E0 (MPa) | RMS tension | RMS compression |",
         "|---|---|---|---|---|---|"]
    for r in rows:
        ps = ", ".join(f"{k} {v:.4g}" for k, v in r["parameters"].items())
        L.append(f"| {r['basis']} | {r['model']} | {ps} | {r['E0_MPa']:.2f} | {r['rms_tension_MPa']:.3f} | "
                 f"{r['rms_compression_MPa']:.3f} |")
    (OUT / "model_fits.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
