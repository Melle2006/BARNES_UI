"""C as printed, bent with its lobes rolling on each other (contact on).

    python fea_c_rolling.py [--angle 60] [--out results.json]

The free-flexion run (../analysis/fea_typeb.py, M_C_t093_w187) bends the strap with
nothing for it to wrap around: the two lobes never touch, so all the bending goes into
the strap and it reaches 20 % strain at about 27 deg. On the rig C cycled to 60 deg
10,000 times unchanged, so that run is too pessimistic. Here the distal body follows the
rolling path of two equal lobes (fea_round2.bearing_pose: the distal lobe's centre orbits
the proximal one by theta/2 while the body turns theta), and the lobe faces get a
contact pair, so the strap wraps the lobes as in the real joint. Material: the calibrated
fit (R1.MATERIAL). Reports moment, peak strain and the flags at each angle.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import tempfile
import time
from pathlib import Path

import numpy as np

import fea_round2 as F2

R1 = F2.R1
NAME = "M_C_t093_w187"


def run(angle=60.0, workdir=None, threads=4):
    t0 = time.time()
    v = F2.variant(NAME, "deep")
    solid, info, c, F = R1.flex_zone(v, F2.JOINT)
    field, h = F2.size_field(v, info, c, F)
    mesh = F2.graded_mesh(solid.wrapped, field, h)
    z = mesh.nodes[:, 2]
    prox, dist = np.where(z <= c + 1e-4)[0], np.where(z >= c + F - 1e-4)[0]
    theta = math.radians(angle)
    pose_u = F2.bearing_pose(info, c, F, theta)
    s, m = F2.bearing_faces(mesh, info, c, F)
    contact = [("BRG_S", s), ("BRG_M", m)]
    deck = F2.deck(mesh, R1.MATERIAL, prox, dist, (0.0, 0.0, c + F), theta, (0.0, 1.0), contact, h,
                   pose_only=True, pose_u=pose_u)
    deck = deck.replace("*END STEP", "*NODE FILE\nU\n*EL FILE\nE\n*END STEP", 1)
    work = Path(workdir or tempfile.mkdtemp(prefix="c_roll_"))
    work.mkdir(parents=True, exist_ok=True)
    (work / "job.inp").write_text(deck)
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), CCX_NPROC_EQUATION_SOLVER=str(threads))
    import subprocess
    subprocess.run(["ccx", "-i", "job"], cwd=work, env=env, capture_output=True, text=True)
    hist = R1.parse_dat(work / "job.dat") if (work / "job.dat").exists() else {}
    mom = {round(t, 6): f[0] for t, f in hist.get(("forces", "ROT"), [])}
    frames = []
    fr = R1.parse_frd(work / "job.frd", mesh.node_count) if (work / "job.frd").exists() else {}
    flex = np.where((z > c + R1.ROOT_EXCLUSION) & (z < c + F - R1.ROOT_EXCLUSION))[0]
    for t in sorted(fr):
        if "TOSTRAIN" not in fr[t]:
            continue
        E = fr[t]["TOSTRAIN"][flex]
        ok = ~np.isnan(E).any(axis=1)
        lam = R1.principal(E[ok])
        smax = np.sqrt(np.clip(1 + 2 * lam[:, 2], 1e-9, None)) - 1
        frames.append(dict(angle=angle * t, strain_max=float(smax.max()),
                           strain_p99=float(np.percentile(smax, 99.5)), moment=mom.get(round(t, 6))))
    curve = [dict(angle=f["angle"], moment=f["moment"]) for f in frames if f["moment"] is not None]
    res = dict(variant=NAME, model="rolling pose + lobe contact", target_deg=angle,
               material=R1.MATERIAL_PROVENANCE, contact_faces=[len(s), len(m)], element_size=h,
               elements=int(mesh.element_count), completed_fraction=(frames[-1]["angle"] / angle) if frames else 0.0,
               frames=frames, curve=curve, calibration=R1.calibration_block(frames, None),
               wall_s=round(time.time() - t0, 1))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--angle", type=float, default=60.0)
    ap.add_argument("--out", default=str(R1.HERE / "results" / "PIP_calibrated" / "C_rolling_contact.json")
                    if hasattr(R1, "HERE") else "C_rolling_contact.json")
    ap.add_argument("--work")
    a = ap.parse_args()
    r = run(a.angle, a.work)
    Path(a.out).write_text(json.dumps(r, indent=1))
    print(json.dumps({k: r[k] for k in r if k not in ("frames", "curve")}, indent=1))
    for f in r["frames"]:
        print(round(f["angle"], 1), round(100 * f["strain_max"], 1), f["moment"])
