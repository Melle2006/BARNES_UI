"""Joint + phalanges + tendon: the tendon force needed to lift a fingertip load (PIP, rig layout).

    python3 fea_tendon.py M_A_t197_w197 --offset deep --W 0.98 --out res.json
    python3 fea_tendon.py M_H_t137_w210 --offset deep --pinned --pin-dy -0.65 --W 0.98
    python3 fea_tendon.py M_C_t093_w187 --offset deep --contact --W 2.94

Nothing is assumed about levers or moment arms. The model is the rig's finger:

* the TPU module's flex zone (as fea_typeb.flex_zone builds it, at the measured strip sizes),
  meshed with second-order tetrahedra, calibrated material;
* the phalanges as rigid bodies (PLA, about 100 x stiffer than the TPU): the proximal one
  fixed (it is clamped on the rig post), the distal one carrying the module's distal collar,
  the tendon's entry point and the fingertip hole. For the pinned designs (H, K) the distal
  body also turns about the hinge pin, as the PLA plates make it;
* the tendon as an axial cable (CalculiX SPRINGA, 2000 N/mm, about a 0.7 mm braided line over
  the flex zone) from where it leaves the proximal phalanx's channel (fixed point) to where it
  enters the distal one (moves with the distal body). Its pull always acts along the current
  line between the two channel points, so the lever, and how it changes as the joint bends and
  shifts, comes out of the solution. The tendon is pulled by shortening the cable's free
  length (a temperature-shifted spring law), i.e. displacement control at the actuator;
* the fingertip load W as a constant vertical force at the adapter's 44.8 mm hole (measured
  from the joint's centre along the finger). The finger lies palm side up as on the rig, so W
  acts towards the back of the finger and the tendon lifts against it.

Step 1 hangs W on (the tendon, already taut, holds the finger near 0 deg); step 2 pulls the
tendon. Output: tendon force against joint angle, peak strain, and the tendon force to reach
30 and 60 deg, for comparison with rig step 2.

What it leaves out: friction (channel, pulley, pin), the tendon touching the module's own
channel walls inside the flex zone (the span is straight between the collar faces), sideways
buckling (the distal body is kept in the finger's plane: no sideways translation or twist),
and lobe contact unless --contact is given (C).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "round2"))
import fea_typeb as R1  # noqa: E402
from barnes_ui.core.fea.meshing import MeshSettings, generate_mesh  # noqa: E402

JOINT = "PIP"
FINGERTIP_L = 44.8          # mm from the joint centre to the fingertip hole
K_TENDON = 2000.0           # N/mm over the flex-zone span
OFFSETS = {"deep": 3.4, "as-built": 1.93}   # palmar tendon offset at the PIP (mm)
#: contact penalty = CONTACT_K x E / h; 1, as the round-2 bearing runs (10 made the lobe contact chatter)
CONTACT_K = float(os.environ.get("TENDON_CONTACT_K", 1.0))


def spring_table(k, smax):
    """Force = k * (elongation + s), s = temperature: linear in both, so two temperature rows
    are exact."""
    rows = []
    for T in (0.0, smax):
        rows.append(f"{k * (-30.0 + T):.4f}, -30., {T:.6f}")
        rows.append(f"{k * (30.0 + T):.4f}, 30., {T:.6f}")
    return rows


def deck(mesh, material, prox, dist, c, F, d, W, smax, pinned, pin_dy, contact=None, h=None, rest_block=True):
    buf, out = R1._lines()
    n = mesh.node_count
    ref, rot, ta, tb, tip, blk = n + 1, n + 2, n + 3, n + 4, n + 5, n + 6
    ctr_z = c + F / 2
    ref_xyz = (0.0, pin_dy, ctr_z) if pinned else (0.0, 0.0, c + F)
    out("** Joint + rigid phalanges + tendon cable + fingertip load (BARNES Type B, rig layout)")
    out("*NODE, NSET=Nall")
    for i, (x, y, z) in enumerate(mesh.nodes, start=1):
        out(f"{i}, {x:.6f}, {y:.6f}, {z:.6f}")
    out(f"{ref}, {ref_xyz[0]:.6f}, {ref_xyz[1]:.6f}, {ref_xyz[2]:.6f}")
    out(f"{rot}, {ref_xyz[0]:.6f}, {ref_xyz[1]:.6f}, {ref_xyz[2]:.6f}")
    out(f"{ta}, 0.0, {-d:.6f}, {c + F:.6f}")        # tendon enters the distal phalanx
    out(f"{tb}, 0.0, {-d:.6f}, {c:.6f}")            # tendon leaves the proximal phalanx
    out(f"{tip}, 0.0, 0.0, {ctr_z + FINGERTIP_L:.6f}")
    out(f"{blk}, 0.0, 0.0, {ctr_z + FINGERTIP_L:.6f}")   # the rest block, fixed, under the adapter
    R1.repo_deck._write_elements(out, mesh)
    out("*ELEMENT, TYPE=SPRINGA, ELSET=TENDON")
    out(f"{mesh.element_count + 1}, {ta}, {tb}")
    if rest_block:
        # one-sided stop: the adapter cannot move with the load (+y, towards the back of the finger)
        # past the block, but lifts off it freely (as on the rig, docs/12 section 8)
        out("*ELEMENT, TYPE=GAPUNI, ELSET=BLOCK")
        out(f"{mesh.element_count + 2}, {blk}, {tip}")
    for name, ids in (("PROX", [int(i) + 1 for i in prox]), ("DIST", [int(i) + 1 for i in dist] + [ta, tip])):
        out(f"*NSET, NSET={name}")
        for k in range(0, len(ids), 12):
            out(", ".join(str(i) for i in ids[k:k + 12]) + ",")
    for name, i in (("REF", ref), ("ROT", rot), ("TA", ta), ("TB", tb), ("TIP", tip), ("BLK", blk)):
        out(f"*NSET, NSET={name}\n{i},")
    out(f"*NSET, NSET=TND\n{ta}, {tb},")
    out(f"*RIGID BODY, NSET=DIST, REF NODE={ref}, ROT NODE={rot}")
    R1.repo_deck._write_material(out, material)
    out("*SOLID SECTION, ELSET=Eall, MATERIAL=TPU")
    if rest_block:
        out("*GAP, ELSET=BLOCK")
        out("0., 0., -1., 0., 0., 500.")   # clearance, direction, (unused), stiffness 500 N/mm (default 1e12 stalls)
    out("*SPRING, ELSET=TENDON, NONLINEAR")
    for r in spring_table(K_TENDON, smax):
        out(r)
    if contact is not None:
        for name, faces in contact:
            out(f"*SURFACE, NAME={name}, TYPE=ELEMENT")
            for el, face in faces:
                out(f"{el + 1}, {face}")
        out("*SURFACE INTERACTION, NAME=BEARING")
        out("*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR")
        out(f"{CONTACT_K * material.initial_youngs_modulus / h:.6g}")
        out("*CONTACT PAIR, INTERACTION=BEARING, TYPE=SURFACE TO SURFACE")
        out(f"{contact[0][0]}, {contact[1][0]}")
    out("*INITIAL CONDITIONS, TYPE=TEMPERATURE")
    out("Nall, 0.")
    out(f"{ta}, 0.\n{tb}, 0.\n{tip}, 0.\n{ref}, 0.\n{rot}, 0.\n{blk}, 0.")

    def bcs():
        out("*BOUNDARY")
        out("PROX, 1, 3, 0.0")
        out("TB, 1, 3, 0.0")
        out("BLK, 1, 3, 0.0")
        if pinned:
            out("REF, 1, 3, 0.0")
        else:
            out("REF, 1, 1, 0.0")
        out("ROT, 2, 3, 0.0")

    ctrl = "*CONTROLS, PARAMETERS=TIME INCREMENTATION\n12, 16, 9, 24, 10, 12"
    # step 1: hang the fingertip load (palm up: it acts dorsally, +y)
    out("*STEP, NLGEOM, INC=500")
    out(ctrl)
    out("*STATIC")
    out("0.1, 1.0, 1e-5, 0.25")
    bcs()
    out("*TEMPERATURE")
    out("Nall, 0.")
    out("*CLOAD")
    out(f"TIP, 2, {W:.6f}")
    out("*NODE PRINT, NSET=ROT, TOTALS=NO\nU")
    out("*NODE PRINT, NSET=TB, TOTALS=NO\nRF")
    out("*NODE PRINT, NSET=REF, TOTALS=NO\nU")
    out("*NODE PRINT, NSET=BLK, TOTALS=NO\nRF")
    out("*END STEP")
    # step 2: pull the tendon (shorten its free length by smax)
    out("*STEP, NLGEOM, INC=4000")
    out(ctrl)
    out("*STATIC")
    out("0.004, 1.0, 1e-6, 0.012")
    out("*TEMPERATURE")
    out("Nall, 0.")
    out(f"TND, {smax:.6f}")
    out("*NODE PRINT, NSET=ROT, TOTALS=NO\nU")
    out("*NODE PRINT, NSET=TB, TOTALS=NO\nRF")
    out("*NODE PRINT, NSET=REF, TOTALS=NO\nU")
    out("*NODE PRINT, NSET=BLK, TOTALS=NO\nRF")
    out(f"*NODE FILE, FREQUENCY={R1.FIELD_EVERY}\nU")
    out(f"*EL FILE, FREQUENCY={R1.FIELD_EVERY}\nE")
    out("*END STEP")
    return "\n".join(buf) + "\n"


def run(name, offset, W, pinned=False, pin_dy=0.0, contact=False, workdir=None, threads=1, smax=None,
        target_deg=75.0, rest_block=True):
    t0 = time.time()
    v = R1.all_variants()[name]
    solid, info, c, F = R1.flex_zone(v, JOINT)
    d = OFFSETS[offset]
    lever_guess = (d + (pin_dy if pinned else 0.0))
    smax = smax or lever_guess * math.radians(target_deg) + 0.6
    contact_pairs, h = None, None
    if contact:
        import fea_round2 as F2
        field, h = F2.size_field(v, info, c, F)
        mesh = F2.graded_mesh(solid.wrapped, field, h)
        s_f, m_f = F2.bearing_faces(mesh, info, c, F)
        contact_pairs = [("BRG_S", s_f), ("BRG_M", m_f)]
    else:
        h = max(0.2, R1.min_feature(v, JOINT, info) / 2)
        mesh = generate_mesh(solid.wrapped, MeshSettings(element_size=h, second_order=True), smallest_dimension=h)
    z = mesh.nodes[:, 2]
    prox, dist = np.where(z <= c + 1e-4)[0], np.where(z >= c + F - 1e-4)[0]
    work = Path(workdir or tempfile.mkdtemp(prefix=f"tendon_{name}_"))
    work.mkdir(parents=True, exist_ok=True)
    (work / "job.inp").write_text(deck(mesh, R1.MATERIAL, prox, dist, c, F, d, W, smax, pinned, pin_dy,
                                       contact_pairs, h, rest_block))
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), CCX_NPROC_EQUATION_SOLVER=str(threads))
    p = subprocess.run(["ccx", "-i", "job"], cwd=work, env=env, capture_output=True, text=True, timeout=6 * 3600)
    (work / "job.log").write_text(p.stdout + p.stderr)
    hist = R1.parse_dat(work / "job.dat") if (work / "job.dat").exists() else {}
    rotu = {round(t, 7): u for t, u in hist.get(("displacements", "ROT"), [])}
    rf = {round(t, 7): f for t, f in hist.get(("forces", "TB"), [])}
    refu = {round(t, 7): u for t, u in hist.get(("displacements", "REF"), [])}
    blkf = {round(t, 7): f for t, f in hist.get(("forces", "BLK"), [])}
    curve = []
    for t in sorted(rotu):
        if t not in rf:
            continue
        f = rf[t]
        curve.append(dict(time=t, step=1 if t <= 1.0 + 1e-9 else 2, angle=math.degrees(rotu[t][0]),
                          T=float(math.sqrt(f[0] ** 2 + f[1] ** 2 + f[2] ** 2)),
                          shortening=max(0.0, t - 1.0) * smax,
                          block_force=abs(blkf.get(t, [0, 0, 0])[1]),
                          ref_uy=refu.get(t, [0, 0, 0])[1], ref_uz=refu.get(t, [0, 0, 0])[2]))
    frames = []
    if (work / "job.frd").exists():
        fr = R1.parse_frd(work / "job.frd", mesh.node_count)
        flex = np.where((z > c + R1.ROOT_EXCLUSION) & (z < c + F - R1.ROOT_EXCLUSION))[0]
        for t in sorted(fr):
            if "TOSTRAIN" not in fr[t]:
                continue
            E = fr[t]["TOSTRAIN"][flex]
            ok = ~np.isnan(E).any(axis=1)
            lam = R1.principal(E[ok])
            smx = np.sqrt(np.clip(1 + 2 * lam[:, 2], 1e-9, None)) - 1
            smn = np.sqrt(np.clip(1 + 2 * lam[:, 0], 1e-9, None)) - 1
            # strain energy density proxy (small-strain, incompressible): W ~ mu * sum(eps_i^2) ... use
            # the Neo-Hookean energy from the principal stretches
            l1 = np.sqrt(np.clip(1 + 2 * lam, 1e-9, None))
            I1 = (l1 ** 2).sum(axis=1)
            J = l1.prod(axis=1)
            sed = (R1.MATERIAL.initial_shear_modulus / 2) * (I1 * J ** (-2 / 3) - 3)
            tt = round(t, 7)
            ang = math.degrees(rotu[tt][0]) if tt in rotu else None
            frames.append(dict(time=t, angle=ang, strain_max=float(smx.max()), strain_min=float(smn.min()),
                               strain_p99=float(np.percentile(smx, 99.5)), sed_max=float(sed.max()),
                               sed_p99=float(np.percentile(sed, 99.5))))
    s2 = [q for q in curve if q["step"] == 2]

    def T_at(a):
        for p_, q in zip(s2, s2[1:]):
            if p_["angle"] <= a <= q["angle"]:
                k = (a - p_["angle"]) / (q["angle"] - p_["angle"])
                return p_["T"] + k * (q["T"] - p_["T"])
        return None

    lift = next((q for q in s2 if q["block_force"] < 1e-3 * max(W, 1e-9) + 1e-6), None) if W > 0 else None
    res = dict(variant=name, model="joint + rigid phalanges + tendon cable + fingertip load", joint=JOINT,
               rest_block=rest_block, T_liftoff=lift["T"] if lift else None,
               offset=offset, tendon_offset_mm=d, W_N=W, pinned=pinned, pin_dy=pin_dy if pinned else None,
               contact=contact, fingertip_L_mm=FINGERTIP_L, k_tendon=K_TENDON, smax_mm=smax,
               material=R1.MATERIAL_PROVENANCE, element_size=h, elements=int(mesh.element_count),
               completed_fraction=(curve[-1]["time"] - 1.0) if curve and curve[-1]["time"] > 1 else 0.0,
               angle_after_load=(next((q["angle"] for q in reversed(curve) if q["step"] == 1), None)),
               max_angle=max((q["angle"] for q in s2), default=None),
               T30=T_at(30.0), T60=T_at(60.0), curve=curve, frames=frames,
               calibration=R1.calibration_block([f for f in frames if f["angle"] is not None and f["angle"] >= 0], None)
               if frames else None,
               ccx_tail=p.stdout[-800:], wall_s=round(time.time() - t0, 1))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("variant")
    ap.add_argument("--offset", choices=list(OFFSETS), default="deep")
    ap.add_argument("--W", type=float, default=0.0, help="fingertip load, N")
    ap.add_argument("--pinned", action="store_true")
    ap.add_argument("--pin-dy", type=float, default=0.0)
    ap.add_argument("--contact", action="store_true")
    ap.add_argument("--smax", type=float)
    ap.add_argument("--no-rest-block", action="store_true")
    ap.add_argument("--work")
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    r = run(a.variant, a.offset, a.W, a.pinned, a.pin_dy, a.contact, a.work, a.threads, a.smax,
            rest_block=not a.no_rest_block)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(r, indent=1))
    print(json.dumps({k: r[k] for k in r if k not in ("curve", "frames", "ccx_tail", "material")}, indent=1))
