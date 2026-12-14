# ANSYS: buckling of a bent PIP joint under the tendon's squeeze

How to set up, in ANSYS Mechanical (Workbench), the analysis the rig says matters most:
a Type B joint held **bent** (0, 30 or 60°) while the tendon **squeezes** it, and the load at which
it buckles, above all **sideways** (out of the finger's plane) or by **twisting**. Every
parameter is listed, with the value used in this project's CalculiX analyses next to it.

Why this analysis: on the rig almost every free flexure (A, B, E, F, G) failed by folding
sideways or twisting under the fingertip load, at 10-25 N of tendon (experimental report,
sections 6-7). All the CalculiX analyses so far kept the joint in its own plane (sideways
translation and twist held), so none of them could show it. **The one essential difference in
the ANSYS model is that the distal phalanx must be free in all six degrees of freedom.**

## 0. Summary of the procedure

1. Import the measured flex zone (STEP below); units mm, N, MPa, t, s.
2. Material: Neo-Hookean, µ = 6.996 MPa, D1 = 2.86e-4 MPa⁻¹ (mixed u-P elements).
3. Mesh: 10-node tets (SOLID187), at least 3 elements through the strip thickness.
4. Proximal collar fixed; distal collar to a **rigid remote point, free in all 6 DOF** (H and K:
   a revolute joint at the pin).
5. Static Structural, large deflection on: step 1 bend to the angle, step 2 hang the fingertip
   load, step 3 a small reference tendon force.
6. Linked Eigenvalue Buckling with the bent, loaded state as pre-stress and the tendon force as
   the multiplied load: **critical tendon force = load multiplier × reference force**; check the
   mode shape (sideways, twist or in-plane).
7. Confirm with a nonlinear post-buckling run: the first mode as a small imperfection, tendon
   pulled under displacement control (or arc-length), until the force peaks.
8. Compare with the rig (section 10) and the hand estimates (section 9).

There is no stress you must apply to start buckling. Buckling is found as a load
multiplier (step 6) or as a peak in the force (step 7). You only apply the bend and a
reference tendon force. The expected magnitudes are in sections 9-10: about **5-25 N of tendon**, which is
only **about 0.5-1 MPa of axial compressive stress** in the strips. These joints buckle because
they are slender, not because they are weak.

## 1. Units and coordinates

| Item | Value |
|---|---|
| Unit system | mm, t (tonne), s, N, MPa (Workbench: "Metric (mm, t, N, s, mV, mA)") |
| Origin | centre of the proximal collar's end face |
| z | along the finger, proximal → distal (proximal face z = 0, distal face z = 9.15 mm) |
| y | palmar is **−y** (the tendon side); dorsal +y |
| x | sideways (across the finger): the buckling direction |
| Flexion | positive rotation about +x moves the fingertip towards −y (palmar) |
| Joint centre (free joints) | (0, 0, 4.575): mid flex zone |

## 2. Geometry

STEP files of the flex zone (proximal collar + strips/leaves/lobes + distal collar) at the
**measured** strip sizes, exactly as solved in CalculiX:
[`results/ansys_buckling/geometry/`](../results/ansys_buckling/geometry/) (index with all
dimensions: `geometry_index.json`). Made with `fea_typeb.flex_zone()`.

| File (prefix) | Module | Strip / leaf t × w (mm), measured | Notes |
|---|---|---|---|
| `A_…` | A: B5 crossed strip t2.0, deep tendon | 1.97 × 1.97 | 4 strips (2 lanes, mirrored), ±22.5° |
| `B1_…` | B1: B5 crossed strip t1.5, as built | 1.33 × 2.23 | |
| `B2_…` | B2: same, second copy | 1.40 × 1.77 | |
| `H_…` | H: pinned B5 (strips only; plates are PLA) | 1.37 × 2.10 | t and w as swapped back |
| `K2_…` | K2: inset pinned B5 | 1.73 × 1.00 | narrower module, 9.2 mm wide |
| `C_…` | C: B4 rolling contact, deep | strap 0.93 × 1.87, gap 0.5 | lobes roll on each other: contact needed |
| `G_…` | G: B3 dual leaf, as built | 1.83 × 3.43 | re-measure before trusting |

Fixed dimensions (PIP, all modules):

| Dimension | Value (mm) |
|---|---|
| Joint cross-section (collar outline) | 14 × 12 (K: 9.2 wide) |
| Collar length (each end) | 0.8: proximal z 0-0.8, distal z 8.35-9.15 |
| Flex-zone length F | 7.55: z 0.8-8.35 |
| Strip length (B5, 45° crossing) | 8.17 (F / cos 22.5°) |
| Tendon offset, palmar of the centre line | 3.40 deep (A, C, E, H, K); 1.93 as built (B, F, G) |
| Tendon exit from the proximal phalanx (fixed point) | (0, −d, 0.8) |
| Tendon entry into the distal phalanx (moves with it) | (0, −d, 8.35) |
| Fingertip hole (load point) | (0, 0, 4.575 + 44.8) = (0, 0, 49.375) |
| Hinge pin axis (H, K) | along x through (·, −0.65, 4.575) for H, (·, −0.80, 4.575) for K, Ø2 |
| C lobe clearance | 0.5 measured (design 0.3) |

The phalanges do not need to be meshed. They are PLA, about 100 times stiffer than the TPU, so
the analyses treat them as rigid bodies, represented by the fixed support and the remote point
below. If you do model them as bodies, give them PLA properties (E ≈ 3,500 MPa, ν = 0.36) or set
them to Rigid.

## 3. Material

| Parameter | Value | Where it comes from |
|---|---|---|
| Model | **Neo-Hookean** | calibrated fit, `src/barnes_ui/core/material/calibrated.py` |
| Initial shear modulus µ | **6.996 MPa** (C10 = µ/2 = 3.498 MPa) | edge tension E1-1 + E2-1, 27 points |
| Initial Young's modulus E0 | 20.98 MPa | = 2µ(1 + ν) |
| Poisson's ratio | 0.4995 | near-incompressible |
| Incompressibility D1 | **2.86e-4 MPa⁻¹** (D1 = 2/K, K = 6,993 MPa) | from ν = 0.4995 |
| Valid strain range | 0 to 14.5 % (tension); flag anything beyond | calibration range |
| Test temperature | 29 °C, one copy per specimen | provisional |
| Density (transient runs only) | 1.21e-9 t/mm³ (1,210 kg/m³; check the spool) | TPU 90A typical |

Workbench: Engineering Data → Hyperelastic → Neo-Hookean → Initial Shear Modulus Mu = 6.996 MPa,
Incompressibility Parameter D1 = 0.000286 MPa⁻¹. Or paste
`results/material_tests/ansys/uniaxial_tension_edge.csv` as Uniaxial Test Data and curve-fit
(this gives the same µ). Note: `results/material_tests/ansys/summary.csv` lists D1 = 0.00573 for
ν = 0.49. That works too, but use 2.86e-4 to match the CalculiX runs.

**Sensitivity case:** compression read 35 % stiffer than tension. As an upper bound, run the
Mooney-Rivlin fit to tension and compression together: C10 = 1e-9 (use 0), C01 = 4.011 MPa,
E0 = 24.1 MPa. It stiffened the bending moment by 13-14 % in CalculiX. Do not use the Yeoh fit
(unstable) or the Ogden fit to both (degenerate); see `results/material_tests/model_fits.md`.
Buckling loads scale with stiffness, so expect about +15 % with this model.

## 4. Mesh

| Setting | Value | CalculiX runs |
|---|---|---|
| Element | SOLID187, 10-node quadratic tetrahedron | C3D10 (same) |
| Formulation | **mixed u-P** (KEYOPT(6) = 1); Mechanical sets it for near-incompressible hyperelastic, so confirm it in the solver output | C3D10 with D1 > 0 |
| Size in the strips | **thickness / 3 or finer** (A 0.65, B1 0.44, B2 0.47, H 0.45, K2 0.33, C 0.31 mm); buckling needs bending through the thickness resolved | t/2: A 0.985, B1 0.665, B2 0.70, H 0.685, K2 0.50, C 0.465 (graded at the lobes) |
| Collars | may be coarser (0.8-1.0 mm) | same as strips |
| Check | repeat one case at t/4: the load multiplier should change by less than 3 % | 2 through the thickness was used for moments and strains; buckling has not been mesh-checked |

Hex (SOLID186, mixed u-P) also works on the strips if you sweep them; quadratic, never linear
elements (linear tets lock with near-incompressible material).

## 5. Supports, connections and the tendon

| Item | ANSYS | CalculiX runs (for reference) |
|---|---|---|
| Proximal phalanx | **Fixed Support** on the proximal collar (end face z = 0 and its side faces up to z = 0.8) | all nodes at z ≤ 0.8 fixed |
| Distal phalanx | **Remote Point**, behaviour **Rigid**, scoped to the distal collar faces (z 8.35-9.15), at (0, 0, 9.15). **Free in all 6 DOF** | rigid body, but x-translation and rotations about y and z held (in plane only) |
| H, K: hinge pin | **Joint: Revolute, Body-Ground**, axis x, at (0, −0.65, 4.575) (H) or (0, −0.80, 4.575) (K), on the distal remote point. Second case: a Cylindrical joint, or a bushing with 0.1-0.2 mm of sideways play, which is the real fit of a Ø1.9 pin in its hole | pinned: rigid body turning about the pin, translations held |
| Tendon | **LINK180, tension-only** (KEYOPT(3) = 1), area 0.385 mm² (Ø0.7 braid), E chosen so that EA/L ≈ 2,000 N/mm over the 7.55 mm span (E ≈ 39,000 MPa), from a fixed node at (0, −d, 0.8) to a node on the distal remote point at (0, −d, 8.35). Workbench: a Commands object, or a Spring connection (Body-Ground, longitudinal, 2,000 N/mm, compression-only off) | SPRINGA, 2,000 N/mm, pulled by shortening its free length (temperature-shifted law) |
| Pulling the tendon | displacement of the fixed end along −z (displacement control: follows the limit point and beyond) | shortening up to r·θ + 0.6 mm |
| Fingertip load W | Remote Force, +y (towards the back of the finger, as gravity on the palm-up rig), at (0, 0, 49.375), on the distal remote point | CLOAD at the fingertip node, +y |
| Rest block (only for cases that lift off from 0°) | Compression Only Support, or a one-way spring of 500 N/mm under (0, 0, 49.375) | GAPUNI, 500 N/mm |
| Lobe contact (C) and knuckle/cup (E, F) | Frictionless (or frictional, µ ≈ 0.3) contact on the lobe faces; Augmented Lagrange; Normal Stiffness Factor 0.1-1 (soft material); update stiffness each iteration; interface treatment "Add Offset, No Ramping" with offset 0 (keep the **0.5 mm** gap open); pinball 1 mm; Detection Method: Nodal-Normal to Target | surface-to-surface penalty, linear, stiffness = 1 × E/h (tendon runs) or 10 × E/h (A8 study) |

The 6-DOF freedom of the distal remote point is what allows sideways and twisting buckling.
Without any perturbation, a perfectly symmetric model can still ride through a bifurcation, so
use one of the two perturbations in section 7.

## 6. Analysis settings (Static Structural, the pre-stress for buckling)

| Setting | Value |
|---|---|
| Large Deflection | **On** |
| Solver | Program controlled (Sparse direct) |
| Newton-Raphson | Full; Line Search On |
| Auto time stepping | On: initial substeps 50, minimum 20, maximum 2,000 (step 1); 50 / 20 / 5,000 (later steps) |
| Convergence | Force, default 0.5 % (do not loosen); Displacement on |
| Stabilization | **Off** first. Only if a step will not converge: Energy, dissipation ratio 1e-4, and check that the stabilization energy stays under 1 % of the strain energy (it can hide a buckle) |
| Output | all substeps (needed to find the limit point) |

Load steps:

| Step | What | How |
|---|---|---|
| 1. Bend | rotate the distal remote point to θ = 0, 30 or 60° about x | Remote Displacement, ROTX = θ ramped, all other DOF **free** |
| 2. Fingertip load | W = 0, 0.49, 0.98, 1.96 N (rig values) | Remote Force +y, ramped; ROTX now held at θ by the step-1 remote displacement |
| 3. Reference tendon force | 1 N, along the tendon line | via the LINK180 (a small pull of its fixed end), so the force always acts along the current line from the entry point (0, −d, 8.35, moving with the distal body) to the exit point (0, −d, 0.8). A fixed-direction Remote Force is acceptable only for a single angle, pointed from the deformed entry point to the exit point |

The rotation held at θ is the rig's step-3 condition (stop above the adapter at 30°): the stop
supplies whatever moment keeps the angle. Our round-2 CalculiX runs used exactly this: pose,
then ramp the tendon force along its line.

## 7. Buckling

### 7a. Linear (eigenvalue) buckling on the bent, loaded state: quick and first

1. Drag **Eigenvalue Buckling** onto the Static Structural Solution (linked).
2. Pre-Stress: from the last substep of step 3; **Keep Pre-Stress Load-Pattern: Yes**. This keeps
   the bend and the fingertip load constant and multiplies only the loads in the buckling
   environment.
3. In the Eigenvalue Buckling environment, apply the **perturbation load: a 1 N tendon force**
   (the same Remote Force or link force as step 3).
4. Max modes to find: **6**, with range "Include negative load multiplier": No.
5. Result: load multiplier λ₁… for each mode. **Critical tendon force T_cr = λ₁ × 1 N** (plus the
   1 N already applied). Plot each mode's total deformation and its x-component:
   * **sideways (x) sway of the distal collar:** the rig's "buckled sideways" (A, B, E, F, G);
   * **twist about z:** the rig's "twist" (A2, F);
   * **in-plane (y-z) collapse:** squash (B2); the CalculiX tendon model found B1 at its
     in-plane limit at about 22 N.
6. Repeat for θ = 0, 30, 60° and each fingertip load.

APDL: Workbench writes the linear-perturbation buckling commands for you (`ANTYPE,STATIC,RESTART,,,PERTURB`,
`PERTURB,BUCKLE,…`, `BUCOPT,LANB,6`); read them in the buckling system's `ds.dat` / `solve.out` rather
than writing them by hand, and check there that the base loads are kept constant.

### 7b. Nonlinear post-buckling: confirms 7a and gives the real limit load

Eigenvalue buckling on a hyperelastic, already-bent body is an estimate. The physical answer is
the peak of the tendon force in a large-deflection run:

1. Copy the static system. Add the first sideways or twist mode as a geometric
   **imperfection**, scaled to **1-5 % of the strip thickness** (0.02-0.1 mm). Workbench: a
   Commands object (Pre-processing) in the new static run,
   `UPGEOM,0.05,1,1,'file','rst','<path to the buckling system's solver files>'` (load step 1,
   substep 1 = mode 1; scale 0.05 when the mode is normalised to 1 mm, Mechanical's default). Alternative, as in our round-2 runs: a constant **sideways force of 1 %
   of the tendon force** at the distal remote point (x direction).
2. Keep steps 1-2 (bend, fingertip load). In step 3 **pull the tendon by displacement** (the LINK180's
   fixed end moved along −z by up to 2 mm), so the solver can pass the peak. With a force-
   controlled tendon, use arc-length instead: Commands `ARCLEN,ON,25,0.0001`.
3. Substeps: initial 200, minimum 100, maximum 10,000. Stop at 2 mm of tendon travel (our
   DU_STOP) or when the force has clearly peaked.
4. Plot tendon force (link force or reaction) against tendon travel, and against the distal
   collar's x-displacement and z-rotation. **The peak tendon force is the buckling load.** A sudden
   jump in x or a twist at the peak is buckling; a smooth peak with growing in-plane
   shortening is a squash.
5. Report the peak strain at the peak (max principal, ignoring the 0.4 mm next to each collar,
   as our runs do) against the 14.5 % calibration and 20 % design limits.

## 8. Load cases (matrix)

| Module | θ (°) | Fingertip W (N) | Tendon offset d (mm) | Rig result to compare |
|---|---|---|---|---|
| A | 0, 30, 60 | 0, 0.98, 1.96 | 3.40 | A2 twisted at 9.9 N at 30° (step 3); A1 2 N once, then sideways |
| B1, B2 | 0, 30 | 0, 0.49, 0.98 | 1.93 | B2 squashed at 11.7 N at 30°; both buckled sideways at 0.49-0.98 N |
| H | 30, 60 | 0.49, 0.98, 1.96 | 3.40, pin −0.65 | no failure up to 45 N |
| K2 | 30 | 0.49 | 3.40, pin −0.80 | PLA pin broke; the TPU was not the limit |
| C | 0, 30, 60 | 0.98, 1.96, 2.94 | 3.40, contact, gap 0.5 | no failure up to 47 N; held 2.94 N |
| G | 0, 30 | 0, 0.49 | 1.93 | buckled sideways at the first 0.49 N |

Start with **A at 30°, W = 0.98 N** (rig: twist at 9.9 N) and **B2 at 30°, W = 0** (squash at
11.7 N). Those two calibrate the model before the rest are run.

## 9. Expected magnitudes (hand estimates, straight strips)

Euler load of the strips in compression, P = π² E I / (K L)², E = 20.98 MPa, L = strip length,
times the number of strips and their cosine to the finger axis. "Sway" (K = 1): the distal end
free to move sideways but not to rotate, which is the bent joint's real condition. "No sway"
(K = 0.5): both ends held. The bent state and the combined bending lower these further.

| Module | Strips | Sideways: sway / no-sway (N of axial squeeze) | In plane: sway / no-sway (N) | Axial stress in the strips at sideways sway |
|---|---|---|---|---|
| A (1.97 × 1.97) | 4 × 8.17 mm | **14.4** / 57.5 | 14.4 / 57.5 | ≈ 0.9 MPa |
| B1 (1.33 × 2.23) | 4 | **14.1** / 56.3 | 5.0 / 20.0 | ≈ 1.2 MPa |
| B2 (1.40 × 1.77) | 4 | **7.4** / 29.7 | 4.6 / 18.6 | ≈ 0.8 MPa |
| H strips (1.37 × 2.10) | 4 | 12.1 / 48.5 (pin carries the squeeze) | 5.2 / 20.6 | |
| K2 strips (1.73 × 1.00) | 4 | 1.7 / 6.6 (pin carries it) | 4.9 / 19.8 | |
| G (1.83 × 3.43) | 2 × 7.55 mm | 44.7 / 179 | **12.7** / 50.9 | |
| C strap (0.93 × 1.87) | 4 × 8.72 mm | 4.8 / 19.1 (then the lobes take it) | 1.2 / 4.7 | |

The crossed strips' in-plane numbers overstate the risk: crossed at ±22.5° they act as a truss
in plane. The tendon force on the joint is roughly the axial squeeze. So the rig's sideways and
twist failures at **10-25 N** sit between the sway and no-sway values, as expected for a bent,
partly restrained joint. The eigenvalue run should land in that band. If it gives hundreds of N,
the distal remote point is still restrained sideways.

The axial stress at buckling is only about 1 MPa against a bending surface stress of about
2-4 MPa at 30-60°, so buckling here is governed by stiffness. Thicker strips help
in-plane only; for sideways, the **width** counts as w³. Guidance (pins, lobes, side walls)
helps most.

## 10. Rig targets (experimental report, sections 6-7)

| Copy | Condition | Failure | Tendon force |
|---|---|---|---|
| A2 | held at 30°, 100 g steadying weight | twist | 9.9 N |
| A1 | 30°, 1.96 N at the fingertip | held once, then buckled sideways | 10.6 N |
| B2 | held at 30° | squash (gradual) | 11.7 N |
| B1 | 0.98 N at the fingertip | buckled sideways | not reached |
| F | held at 30° | twist (left 35° bent) | 24.4 N |
| H2 | held at 30° | none | > 45 N |
| C | held at 30° | none | > 47 N |
| E, G | 0.49 N at the fingertip | buckled sideways | not recorded (before reaching 60°; G at the first load) |

## 11. Parameters used in this project's CalculiX analyses (for comparison)

| Parameter | Value | File |
|---|---|---|
| Solver | CalculiX 2.21, nonlinear static (NLGEOM) | `TYPE B/analysis/fea_typeb.py`, `fea_tendon.py`, `TYPE B/round2/fea_round2.py` |
| Elements | C3D10, 2 through thickness (lattice 1.5), graded at bearings | |
| Material | Neo-Hookean C10 = 3.498 MPa, D1 from ν = 0.4995 (calibrated); earlier runs provisional 12 MPa × 21/12 | `calibrated.py` |
| Proximal end | all nodes z ≤ 0.8 fixed | |
| Distal end | rigid body (REF at (0, 0, 9.15)); **x translation and rotations about y and z held** | |
| Flexion runs | rotation control about x to 100° target; increments 0.01 initial, 0.025 max (of the step) | `flexion_deck` |
| Usable range | first of: 20 % peak strain, collar contact, end of run; strain ignores 0.4 mm at the roots | `ROOT_EXCLUSION` |
| Round-2 squeeze runs | pose to 0/30/60°, then tendon force ramped to T_MAX = 150 N (at 12 MPa) along the tendon line, **1 % sideways push** (SIDE_PUSH); bearings displacement-driven 1.5 mm (S_MAX), stop at 2 mm (DU_STOP) | `fea_round2.py` |
| Capacity criteria (round 2) | solver loses equilibrium; axial tangent stiffness below 10 % of initial; or 20 % strain | `postprocess` |
| Contact | surface-to-surface, linear penalty 10 × E/h (A8), 1 × E/h (bearings, tendon runs); face search tolerance 0.06 mm; **measured gap 0.5 mm for C** (fixed 30 Nov) | |
| Tendon model | SPRINGA 2,000 N/mm between (0, −d, 0.8) and (0, −d, 8.35); temperature-shifted free length; fingertip load +y at 44.8 mm; rest block GAPUNI 500 N/mm | `fea_tendon.py` |
| Tendon offsets | deep 3.40, as built 1.93; pins at −0.65 (H), −0.80 (K) | |
| Fingertip loads | 0, 0.49, 0.98, 1.96, 2.94 N | |
| Strain measure | max principal, engineering, from the Green-Lagrange tensor | |

**What these did not allow, and the ANSYS run must:** sideways translation and twist of the
distal phalanx, and an eigenvalue (bifurcation) search. That is the difference this analysis is
for.

## 12. Known uncertainties to carry into the ANSYS results

* **Tendon lever.** The rig's lift-off readings imply an effective tendon lever of 4.2-5.5 mm
  against the design 2.75-3.4 mm. Measure the tendon's distance from the joint centre on the
  assembled finger and use it for d.
* **Material.** One copy per specimen, 29 °C, compression 35 % stiffer than tension (one fast
  run). Run the Mooney-Rivlin case as a bound.
* **G** sizes need re-measuring. **C** contact runs did not converge above about 15 N of tendon in
  CalculiX, so ANSYS's augmented Lagrange contact may get further.
* Hand estimates are for straight strips: use them for orders of magnitude only.
