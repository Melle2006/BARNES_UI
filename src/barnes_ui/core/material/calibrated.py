"""The calibrated TPU: SUNLU TPU 90A, fitted to the project's own tensile tests.

    from barnes_ui.core.material.calibrated import calibrated_tpu
    model, provenance = calibrated_tpu()

A Neo-Hookean model fitted with :meth:`HyperelasticModel.fit_uniaxial` to the edge-printed
tension strips E1-1 (1.0 mm) and E2-1 (2.0 mm): the orientation the joint strips are printed
in. The fit records its strain range (0 to 14.5 %), so any analysis that strains the material
further is extrapolating and is flagged.

Why Neo-Hookean: with one uniaxial curve to 14.5 %, a one-constant model fits as well as
Mooney-Rivlin or Yeoh (RMS 0.124 MPa for all of them) without extra constants the data cannot
fix (see docs/report and results/material_tests/ansys/README.md).

What the data is, and isn't: one printed copy of each specimen, tested once at 29 °C, loaded
with hanging weights and the gauge length read with calipers. It is provisional until the
repeat copies are tested; treat the modulus as 21 ± 2.9 MPa (the spread between specimens).
"""

from __future__ import annotations

import csv
from pathlib import Path

from .models import HyperelasticModel, MaterialModelKind

REPO = Path(__file__).resolve().parents[4]
EDGE_CSV = REPO / "results" / "material_tests" / "ansys" / "uniaxial_tension_edge.csv"
POISSON = 0.4995          # same near-incompressible ratio the Type B FEA has always used

PROVENANCE = {
    "material": "SUNLU TPU 90A, 1.75 mm, printed on edge (as the joint strips)",
    "source_file": "results/material_tests/ansys/uniaxial_tension_edge.csv",
    "source_specimens": ["E1-1: tension strip 1.0 mm, printed on edge",
                         "E2-1: tension strip 2.0 mm, printed on edge"],
    "copies": "one copy per specimen (E1-1, E2-1), each tested once",
    "test_temperature_C": 29.0,
    "test_method": "hanging weights; gauge length by calipers (docs/12, Part 1, tests A/B)",
    "model": "Neo-Hookean, fitted by HyperelasticModel.fit_uniaxial (least squares, engineering stress)",
    "poisson_ratio": POISSON,
    "status": "provisional: one copy per specimen; specimen-to-specimen spread +/- 2.9 MPa on E",
}


def load_edge_data(path: Path = EDGE_CSV):
    strain, stress = [], []
    with open(path, newline="") as f:
        for row in csv.reader(f):
            try:
                e, s = float(row[0]), float(row[1])
            except (ValueError, IndexError):
                continue                                  # header
            strain.append(e)
            stress.append(s)
    return strain, stress


def calibrated_tpu(path: Path = EDGE_CSV):
    """(model, provenance dict). The provenance dict is meant to be stored with every result."""
    strain, stress = load_edge_data(path)
    model = HyperelasticModel.fit_uniaxial(strain, stress, kind=MaterialModelKind.NEO_HOOKEAN,
                                           name="SUNLU TPU 90A (calibrated, edge tension)",
                                           poisson_ratio=POISSON)
    lo, hi = model.calibration_strain_range
    prov = dict(PROVENANCE)
    prov.update({
        "C10_MPa": model.parameters[0],
        "mu0_MPa": model.initial_shear_modulus,
        "E0_MPa": model.initial_youngs_modulus,
        "fit_points": len(strain),
        "calibration_strain_range": [lo, hi],
        "fit_notes": list(model.notes),
        "provenance_tag": model.provenance.name,
    })
    return model, prov


def calibration_flag(peak_strain: float, valid_max: float, limit: float = 0.20) -> str:
    """'within calibration' / 'extrapolated (valid_max to limit)' / 'beyond the strain limit'."""
    if peak_strain <= valid_max:
        return "within calibration"
    if peak_strain <= limit:
        return f"extrapolated ({100 * valid_max:.1f}-{100 * limit:.0f} %)"
    return f"beyond the {100 * limit:.0f} % limit (extrapolated)"
