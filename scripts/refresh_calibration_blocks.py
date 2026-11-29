"""Recompute the 'calibration' block of saved calibrated FEA results (no re-solve).

    python3 scripts/refresh_calibration_blocks.py [results dir ...]
"""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "TYPE B" / "analysis"))
sys.path.insert(0, str(REPO / "src"))
import fea_typeb  # noqa: E402

dirs = [Path(a) for a in sys.argv[1:]] or [REPO / "TYPE B" / "analysis" / "results" / "PIP_calibrated"]
for d in dirs:
    for f in sorted(d.glob("*.json")):
        r = json.loads(f.read_text())
        r["calibration"] = fea_typeb.calibration_block(r["frames"], r.get("collision"))
        f.write_text(json.dumps(r, indent=1))
        c = r["calibration"]
        print(f.name, round(c["usable_range_deg"], 1), c["usable_range_limit"], round(100 * c["peak_strain_in_usable_range"], 1), c["flag"])
