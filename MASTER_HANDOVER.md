# MASTER HANDOVER — BARNES prosthetic-finger TPU joints

**Purpose of this file.** This is the project's permanent technical memory: one file, written so a new
Claude session (or a new engineer) can continue the engineering work without having the project
explained again. It records what is being built and why, every design path tried, every number that
matters with its origin, what was found wrong and corrected, what is still unknown, and what to do next.

| Item | Value |
|---|---|
| Repository | `Melle2006/BARNES_UI` (GitHub) |
| Working branch | `claude/modest-cray-kbb75b` (all work is here) |
| Head at time of writing | `358491b` (2026-12-15) + this file |
| Relation to `main` | `main` = `f4b58e3` (merge of PR #1, 2026-11-21). The branch is **55 commits ahead** of `main`; nothing since 2026-11-21 is on `main`. |
| Written | 2026-12-15 |
| Commit trailers used on this branch | `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_019vgzUSPBFKho6TcgkovCJp` |

**How to read the provenance tags used throughout.**

| Tag | Meaning |
|---|---|
| MEASURED | Read off a physical specimen, print or rig by the user (workbooks, calipers, scale, protractor). |
| CALCULATED | Derived by a formula from other numbers (stated in the row). |
| SIMULATED | Output of an FEA or other numerical model (CalculiX unless stated). |
| ASSUMED | Chosen, not measured (design value, convention, placeholder). |
| FITTED | Parameter of a model fitted to measured data. |
| UNVERIFIED | Reported but not checked, or depends on something not yet confirmed. |
| SUPERSEDED | Replaced by a later value; kept only for history. Never quote as current. |

---

## Contents

1. Project overview, objectives and engineering requirements
2. Complete chronological development history
3. Design configurations and geometry details
4. Material characterisation and constitutive models
5. Mathematical models, equations and numerical parameters
6. FEA methodology, boundary conditions and assumptions
7. Experimental rig design and testing procedures
8. Consolidated experimental results and statistics
9. Simulation versus experiment correlation
10. Tendon mechanics and force modelling
11. Fatigue, recovery and viscoelastic behaviour
12. Buckling analysis and ANSYS methodology
13. Current design ranking and engineering conclusions
14. Mistakes, corrections and retracted conclusions
15. Repository structure and important file references
16. Current project status
17. Remaining work and technical dependencies
18. Unresolved questions and missing measurements (self-challenge)
19. Specific questions for the user
20. Prioritised next steps
21. Instructions for the next Claude session

Appendix A: master parameter provenance table. Appendix B: consistency check performed on this file.

---

## 1. Project overview, objectives and engineering requirements

### 1.1 What is being built

A **tendon-driven prosthetic finger** (index finger of a prosthetic hand under development) whose joints are
made, wholly or partly, of **3D-printed TPU** (thermoplastic polyurethane, **SUNLU TPU 90A, 1.75 mm**
filament) so the joints are compliant: they bend when the flexor tendon is pulled and spring the finger
back open when it is released. Phalanges are printed in PLA. A servo pulls a braided line (tendon) that runs
on the palm side of the finger.

Two joint concepts are carried:

| Concept | Principle | Who carries the tendon's compression | Status |
|---|---|---|---|
| **Type A** | A conventional PLA pin joint with a separate TPU **spring** beside it (A3 twin strap, A6 sliding leaf, A8 meander strip) | The pin | Designed and analysed; iteration-3 parts labelled for print; **no rig results for Type A exist in the repository** |
| **Type B** | The TPU **module itself is the joint** (a flexure plugged into PLA phalanges); variants add a pin (H, K) or bearings (C rolling lobes; E, F knuckle in cup) | The TPU (or the added pin/lobes) | Designed, analysed, printed, **rig-tested at the PIP** (this is where most recent work is) |

There is also a **desktop application** (`src/barnes_ui/`, "Barnes UI", PySide/Qt + OpenCASCADE + Gmsh +
CalculiX) built in phases 1–7 (Oct 2026) to import CAD, extract flexure centrelines, run reduced-order and
nonlinear FEA, adapt flexures, simulate kinematics and sweep designs. The recent engineering work (Nov–Dec
2026) was done with **scripts** (`scripts/`, `TYPE B/analysis/`, `TYPE B/round2/`), not through the GUI.

### 1.2 Objectives

1. Choose a joint design that can be printed in TPU, bends the PIP through a useful range under the servo's
   tendon pull, returns the finger open, holds a useful fingertip force without failing, and survives
   cycling.
2. Do it with numbers whose origin is known: the codebase's founding rule is *"a plausible-looking wrong
   answer is worse than no answer"* (README). Every value carries provenance; no invented material
   parameters; convergence is not validity.

### 1.3 Engineering requirements in use (and how firm each is)

| Requirement | Value | Origin | Firmness |
|---|---|---|---|
| Fingertip force the joint must hold at 30° (rig pass criterion) | **≥ 2 N (204 g)** at the 44.8 mm hook | `docs/12` §10 pass criteria | ASSUMED (project choice; no user-stated functional requirement found) |
| Give-way mode | gradual (squash), not sudden (buckle, twist) | `docs/12` §10 | ASSUMED |
| Spring-back | within **5°** of rest 10 min after a 60 s hold at 60° | `docs/12` §10 | ASSUMED |
| Life | survive **1,000 cycles** (pass); rig ran to 10,000 | `docs/12` §10 | ASSUMED |
| Cycling stop rule | tendon pull to 30° changes by **20 %**, or rest angle by **5°**, or crack, or 10,000 cycles | rig workbook step 5 | ASSUMED |
| Peak strain design limit | **20 %** max principal (engineering) | design method used since round 1 | ASSUMED (shown conservative by C, see §11) |
| Material calibration validity | **0–14.5 %** strain | tested range of E1-1/E2-1 | MEASURED range |
| Max tendon tension (servo) | **47 N** ("MG995 at half stall", stroke 31.4 mm) | `results/sunlu_rescale/basis.json`, docs/11 | ASSUMED placeholder; the user now uses an **OT5116M standard servo** — its force not re-derived (see Q-list) |
| PIP flexion target in FEA | 100° (MCP 90°, DIP 80°) | `fea_typeb.TARGET_DEG` | ASSUMED (anatomical) |
| Return gate (round 1) | moment at 20° ≥ finger-weight moment ("return margin ≥ 1") | `TYPE B/analysis/REPORT.md` | ASSUMED |
| Human PIP range used for Type A | 0–105° | A6/A3 studies | ASSUMED |

---

## 2. Complete chronological development history

Dates are commit dates. Short hashes refer to `git log` on `claude/modest-cray-kbb75b`.

### 2.1 Oct 26–29 — the application (phases 1–7) and the A3 benchmark

* `dcbfd34`…`155a169`: application built in seven phases: CAD import (STEP/IGES/BREP/STL/DXF), section and
  centreline extraction, hyperelastic material models with fitting and validity tracking, reduced-order
  curved-beam solver (Castigliano), Gmsh/CalculiX FEA pipeline with verification, assemblies/joints,
  kinematics, contact/friction/stops capability gate (docs/09), sweeps/Pareto/sensitivity, GUI.
* CalculiX installed (docs/08 records 2.23 on the original Windows machine; this container runs **2.21**);
  four solver-deck defects found, incl. a `*RIGID BODY` with an empty set that "converged" with all
  displacements zero.
* **A3 twin strap** (original Type A spring, `reference_parts/A3_PIP_twin_strap_1.0mm.step`):
  FEA stiffness **6.10327 N·mm/rad** at 12 MPa, mesh-converged 0.94 % (17,042 vs 32,965 elements), reduced-order
  model 9–20 % stiffer (criterion 7; an earlier "23.8 %" was a wrong-span comparison — corrected `b8c9e18`).
  GUI reproduced the scripted result to every digit (docs/handover.md, `results/a3_gui_run/`).
* Filament identified as **SUNLU TPU 90A** (not 95A) — `964f38f`.
* `ef20d6a`: Arduino sketch holding five servos at 45° (`firmware/servo_hold_45`).

### 2.2 Oct 29–31 — Type A springs, Type B round 1 and round 2 (all at provisional E = 12 MPa)

* Type B finger generator (`TYPE B/build_finger_type_b.py`), lattice corrected; flexure families B1
  (hourglass), B3 (dual leaf), B5 (crossed strips), B6 (multi-leaf), B7 (taper) — 55 variants, all pass 38
  geometric checks.
* **Round-1 FEA** (`TYPE B/analysis/fea_typeb.py`, `REPORT.md`): whole flex zone, proximal collar fixed,
  distal collar rigid body, pure-rotation flexion sweep + three off-axis cases (twist, sideways bend, axial).
  Winners: B5_t150_a45 (77.8° usable PIP range), B3_t150_w30 (76.6°), B6_n4_t150_taper15 (72.5°),
  B1_t100_notch100 (46.0°, strain-limited), lattice B_T090_X3 (16.2°, struts buckle). Mesh check 2 vs 3
  elements through: <1 % on selection metrics.
* docs/11 tendon routing: Euler estimate said every round-1 leaf buckles at a fraction of servo tension →
  **round 2**: B4 rolling lobes, B8 knuckle-in-cup (central y00 / 2 mm dorsal y20), B9 compression strut,
  plus a **deep tendon** option (PIP offset 1.93 → 3.40 mm). `fea_round2.py`: bend to pose, hold angle,
  ramp force along the tendon line with a 1 % sideways push; capacity = first of no-equilibrium /
  axial stiffness < 10 % / 20 % strain.
* Type A: A8 meander studies (2/3/4 turns, printable index-PIP strips, selected 2-turn 1.2 × 2.4 mm,
  sagitta 2.75 mm; mesh-converged 0.45 %); A6 sliding-end leaf sweeps (R28/1.4/6 and R32/1.8/6 picks);
  A3 sweep: **no variant reaches 105°** (decision: A3 not printed; kept as benchmark).
* Print-decision report (`docs/report/BARNES_print_decision_report.pdf`, built by
  `scripts/build_print_report.py` from `docs/report/narrative.py`) and methods companion
  (`BARNES_math_methods.pdf`).

### 2.3 Nov 13–17 — iteration-3 hand, labels, pinned B5 hybrids

* New Type A reference: iteration-3 hand STEP (`reference_parts/iteration3_hand_assembly.step`).
  A8 re-fitted on the new bones (selected **2 turns, 1.2 × 1.8 mm, lobes 5.5 mm, sagitta 0.75 mm**:
  1.24 N·mm at 90° at 12 MPa, 18.4 % strain; labels 8S-1/8S-2; second option 1.2 × 1.5 mm = 8F).
  A6 turned round (anchor on middle phalanx, guide on proximal), **R60 selected (6S), R45 option (6F)**,
  3.2 × 6 mm leaf, 19 mm travel, printed as three pieces. A3 on iteration 3: all 72 variants fail (best 40°).
  Iteration-3 Type A tendon routing (provisional): 4.3–4.6 N at the fingertip with the MCP relieved to 90°;
  **the MCP socket stops flexion at 39° as drawn** (CAD issue reported, not resolved).
* Every selected part engraved with an ID (`print_ready/LABELS.md`).
* **Pinned B5 hybrid** (`b5_pinned.py`): Ø2 hinge pin at mid flex zone carried by PLA plates; pin-offset
  sweep; selected **B5 t1.5 deep, pin 0.65 mm palmar → H** (plates outside, finger 18.1 mm wide).
  **Inset version** (`b5_inset.py`, family B5i, collars cut to 9.2 mm, finger 14.1 mm): selected
  **B5i t1.75, pin 0.8 mm palmar → K** (76°, collars meet; return margin 1.57).

### 2.4 Nov 19–21 — material tests

* `docs/12` test procedure (Part 1 specimens, Part 2 rig), workbooks
  `results/material_tests/tension_tests_AB.xlsx`, `compression_test_C.xlsx`.
* Tests run 2026-11-21 (one copy of each tension specimen tested; compression read from videos).
  **E = 21.0 MPa on edge** set as the basis (`281e66e`); every analysis re-checked at 21 MPa
  (factor 1.75; bearings 2.38 on the compression E) — `808a401` confirmed exact E-scaling.
* ANSYS-ready tables (`results/material_tests/ansys/`), APDL macro, material test report PDF.

### 2.5 Nov 21–26 — rig parts and printing

* Rig workbook `results/rig_tests/rig_tests_typeB.xlsx` (template), print plates, support-blocker check
  (none needed), PR #1 merged to `main` (`f4b58e3`), branches archived (`docs/branch_archive.md`).
* Pulley for **625ZZ** bearing (5 × 16 × 5), stiffer rig base, pinned-phalanges plate.
* Hinge pins redesigned (head + snap-off grip tab); fit set 1.60/1.75/1.90 → user confirmed **Ø1.90 fits**;
  tab pins Ø1.90 with shanks **14.2 / 12.5 / 10.6 mm** (bug that clipped shanks at 10 mm fixed, `125534c`).
* Tendon migration diagnosed (anchor at mid-depth) → load adapters **ADP-D** (anchor y −2.785) and
  **ADP-S** (y −0.852) (`430ea00`), then **tendon bushings** Ø3.1/2.9 × 3 mm, bore 1.1 mm for the 0.7 mm
  line (`74fc3c2`, `8e1cb5b`).
* K2 inset plate failure diagnosed (root bending at the jog; layer orientation).
* Automated four-bar fatigue rig (user's SolidWorks files, `TYPE B/round2/test_rig/automated/`):
  crank **30.0**, coupler **106.0**, rocker **43.2 mm**; Grashof crank-rocker only if ground link 92.8–119.2 mm.
  Firmware `firmware/fatigue_rig/fatigue_rig.ino` (positional servo; user chose a **standard OT5116M**),
  `fatigue_rig_continuous/` kept. A camera-based automated rig (`tools/auto_rig/`, ArUco angle,
  seven-segment scale OCR, servo winch, HX711 option) was built but **the user did not use it** for tests.
* Parameter-range workbook `results/TPU_joint_parameter_ranges.xlsx`, `docs/typeB_parameter_ranges.md`.

### 2.6 Nov 26–30 — rig testing, calibrated material, reports

* Rig workbook v1 (partial) reviewed; **H thickness/width entered swapped** (1.37 × 2.10 used);
  measured-geometry builder (`MEASURED` variants, `w_override`), FEA at E = 21 (`PIP_measured`).
* **Calibrated Neo-Hookean** made the default (`afecddd`; `src/barnes_ui/core/material/calibrated.py`);
  printed designs A, B1, B2, H, K2, C re-solved directly (`0739907`).
* Full rig results (all steps; final workbook 2026-11-30, `3a5ddce`); media filed
  (`results/rig_tests/media/`).
* Experimental report `docs/report/BARNES_experiments_report.pdf` (`scripts/build_experiments_report.py`),
  reformatted (`380e71e`).
* External review (by another Claude instance, relayed by the user) → **review follow-up** (`bfee10d`,
  `3f4ef17`): Yeoh + tension/compression fits, joint + phalanges + tendon FEA (`fea_tendon.py`),
  contact-face bug fix, fatigue proxy, recovery fit, `docs/13` test procedures, report section 13.

### 2.7 Dec 14–15 — ANSYS procedure, D1 note

* `docs/14-ansys-bent-joint-buckling.md` + measured-geometry STEP files (`4a00132`).
* D1 explanation; `summary.csv` lists both D1 values (`358491b`); shareable note published as a private
  claude.ai artifact: https://claude.ai/artifact/VJgDDbYVDX5oeFAGDnEGZi (not in the repository).

---

## 3. Design configurations and geometry details

### 3.1 Coordinate convention (all Type B FEA and the ANSYS procedure)

z along the finger (proximal → distal); **palmar = −y** (tendon side); x sideways. A flex-zone model runs
from the proximal collar face z = 0 to the distal collar face z = 9.15 mm (PIP). Flexion = positive
rotation about +x (fingertip moves to −y). On the rig the finger lies **palm side up**, so gravity acts
towards +y (dorsal).

### 3.2 Type B finger (common to every variant)

| Quantity | MCP | PIP | DIP | Origin |
|---|---|---|---|---|
| Joint cross-section (mm) | 16 × 14 | 14 × 12 | 12 × 10 (tip 11 × 9) | ASSUMED (design), `build_finger_type_b.py` `CS_*` |
| Flex-zone length F (mm) | 10.25 | **7.55** | 7.3 | ASSUMED (design) |
| Collar length each end (mm) | 0.8 | 0.8 | 0.8 | ASSUMED, `COLLAR_LEN` |
| Tendon offset, as built (mm palmar) | 3.06 | **1.93** | 1.06 | ASSUMED/CALCULATED, README |
| Tendon offset, deep (mm palmar) | 4.4 | **3.40** | 2.3 | CALCULATED, `build_round2.deepest_offsets()` |
| Thickness grading vs PIP (B1/B3/B5/B6) | ×1.273 (0.70/0.55) | ×1.0 | ×0.818 | ASSUMED, `GRADE` |
| B5 strip-lane width (mm) | 2.45 | **1.95** | 1.3–1.45 | CALCULATED (fills available width) |
| Phalanx lengths L1 / L2 / L3 (mm) | 32.86 / 17.76 / 15.98 | | | ASSUMED, `L_PHAL*` |
| Finger length | 95.7 mm | | | ASSUMED |

Other fixed features: 4 mm tabs in sockets with 0.3 mm clearance, two retention pins per tab (designed Ø2;
**printed pins Ø1.90 fit**, MEASURED by fit set), Ø3 tendon channel (bushings with bore 1.1 mm added for the
0.7 mm line), Ø1.5 sensor channel, MCP flange 28 × 14 × 4 mm with M3 holes at ±11 mm, PLA socket walls 1.2 mm.

**P vs M modules are not the same size.** For the same design name the MCP module is scaled: section
16 × 14 vs 14 × 12, flex length 10.25 vs 7.55 (×1.36), strip thickness ×1.27, B5 width 2.45 vs 1.95.
Examples (CALCULATED from the builder): B5 t2.0 → MCP 2.55 × 2.45, PIP 2.00 × 1.95; B5 t1.5 → 1.91 × 2.45 vs
1.50 × 1.95; B4 strap 1.27 × 2.45 (roll r 5.80) vs 1.00 × 1.95 (r 4.05); B8 leaf 0.95 × 2.45 vs 0.75 × 1.95.
Stiffness ∝ w t³/L makes the M module ≈ 1.9× stiffer; strain at a given angle ∝ t/L is about equal
(0.17 vs 0.18). **Only PIP (-P) modules have been rig-tested.**

### 3.3 The printed Type B modules (rig set) and their labels

| Label | Design | Design t × w (mm) | Measured t × w (mm, mean of 3) | Phalanges | Copies |
|---|---|---|---|---|---|
| **A** (A1-P, A2-P) | B5 crossed strip t2.0, 45°, deep tendon | 2.00 × 1.95 | 1.97 × 1.97 (A2 entered identical to A1) | X1, X2 (deep) | 2 |
| **B** (B1-P, B2-P) | B5 crossed strip t1.5, 45°, as built | 1.50 × 1.95 | B1 1.33 × 2.23; B2 1.40 × 1.77 | S1, S2 | 2 |
| **C** (C-P) | B4 rolling contact, strap t1.0, 60°, deep | strap 1.00 × 1.95, gap 0.5 (print version) | strap 0.93 × 1.87; gap 0.5 (MEASURED? see Q) | X1, X2 | 1 |
| **E** (E-P) | B8 knuckle 2 mm dorsal, r1.25, deep | leaf 0.75 | 0.97 × 2.03 | X1, X2 | 1 |
| **F** (F-P) | B8 knuckle central, r1.5, as built | leaf 0.75 | 0.90 × 2.40 (0.7–1.1) | S1, S2 | 1 |
| **G** (G-P) | B3 dual leaf t1.5 × w3.0, as built (control) | 1.50 × 3.00 | 1.83 × 3.43 (**re-measure**) | S1, S2 | 1 |
| **H** (H1-P, H2-P) | Pinned B5 t1.5 deep, PLA plates outside, pin 0.65 mm palmar | 1.50 × 1.95 | entered 2.10 × 1.37 → **1.37 × 2.10** after swap | H1, H2 + 2 Ø2 pins | 2 |
| **K** (K1-P, K2-P) | Inset pinned B5i t1.75, pin 0.8 mm palmar | 1.75 × 0.90 | K2 entered w 1.73, t 1.00 → **1.73 × 1.00** after swap; K1 1.75 × 1.05 (as entered, w/t) | K1, K2 + pins Ø2 × 1.8 | 2 |

Sources: `results/rig_tests/rig_tests_typeB_version_1.xlsx` (rows "strip / leaf width/thickness"),
`results/rig_tests/geometry_crosscheck_v1.md`, `print_ready/LABELS.md`, `TYPE B/round2/print_gap05/`.
The design letters D, M, P are never used for designs (they are joint letters). Module masses entered
0.8–1.1 g (MEASURED, coarse).

The measured geometries are built by `TYPE B/build_flexure_families.py` (`MEASURED`, variants
`M_A_t197_w197`, `M_B1_t133_w223`, `M_B2_t140_w177`, `M_H_t137_w210`, `M_K2_t173_w100`, `M_G_t183_w343`) and
`TYPE B/analysis/fea_typeb.py` (`MEASURED_R2` → `M_C_t093_w187`). STEP files of the flex zones at the measured
sizes: `results/ansys_buckling/geometry/` (index `geometry_index.json`).

### 3.4 Selection history of Type B (what was chosen, at what basis)

Round 1 (12 MPa, design geometry; `TYPE B/analysis/REPORT.md`, `selection_PIP.json`):

| Family | Selected variant | Usable PIP range | Note |
|---|---|---|---|
| B5 crossed strip | B5_t150_a45 | 77.8° | best overall; stiffest in twist |
| B3 dual leaf | B3_t150_w30 | 76.6° | lowest strain; soft in twist |
| B6 multi-leaf | B6_n4_t150_taper15 | 72.5° | no advantage over B3 |
| B1 hourglass | B1_t100_notch100 | 46.0° | strain-limited (MCP 50.5°, DIP 52.7°) |
| Lattice | B_T090_X3 | 16.2° | struts buckle, not viable |

Round 2 tendon-compression capacities (SIMULATED at 12 MPa, rescaled linearly to 21 MPa — the 21 MPa
column is CALCULATED, **SUPERSEDED as an absolute basis** for the printed modules by the calibrated and
tendon-model runs, still the only data for the non-printed round-2 variants):

| Variant | Angle | Capacity at 12 MPa (N) | At 21 MPa (N) | Limited by |
|---|---|---|---|---|
| B5_t200_a45_deep | 0° / 60° | 30.2 / 10.3 | 52.9 / 17.9 | 20 % strain |
| B5_t150_a45 (and _deep) | 0° / 60° | 16.8 / 6.4 | 29.5 / 11.2 | limit point / 20 % strain |
| B3_t200_w30 | 0° / 30° / 60° | 10.0 / 10.1 / 8.6 | 17.5 / 17.7 / 15.0 | axial stiffness <10 % / strain |
| B1_t100_notch100 | 0° / 30° | 9.9 / 5.3 | 17.3 / 9.3 | 20 % strain |
| B1_t200_notch050 | 0° / 15° / 60° | 24.9 / 7.4 / 0 | 43.6 / 13.0 / 0 | strain (68 % already at 60° pose) |
| B9_n150 | 0° / 60° | 12.7 / 0 | 22.2 / 0 | strain (37 % at pose) |
| B4_t100_a60_deep | 0° | ≥ 11.1 | ≥ 19.5 | solver stopped (lower bound) |
| B8_y00_r150 | 0° | ≥ 5.8 | ≥ 10.2 | lower bound (guided) |
| B8_y20_r125 | 0° | ≥ 4.9 | ≥ 8.5 | lower bound (guided) |

Source: `results/sunlu_rescale/headline_values.csv` (column `at_work` = 21 MPa). B4/B8 at 60° were
unresolved (did not converge in contact) — and note the contact-face bug of §14.6 affected **only modules
whose bearing gap differs from 0.3 mm**; the round-2 design runs used 0.3 mm, so they were not affected.

Pinned hybrids (SIMULATED at 12 MPa, `TYPE B/analysis/results/PIP_pinned/summary.json`):

| Variant | Pin (mm palmar) | Range (°), limit | Strain at range | M30 / M60 (N·mm, 12 MPa) | Lever (mm) | Fingertip at 0° / 60° (N, model) |
|---|---|---|---|---|---|---|
| **B5_t150_a45 (H)** | 0.65 | 74.1, collars meet | 16.7 % | 1.57 / 4.52 | 2.75 | 2.57 / 2.47 |
| **B5i_t175_a45 (K)** | 0.80 | 76.0, collars meet | 18.8 % | 1.28 / 2.56 | 2.60 | 2.41 / 2.36 |
| B5_t150_a45 free (for comparison) | — | 77.8, 20 % strain | 20.0 % | 1.85 / 3.75 | 3.40 | 1.28 / 0.48 |
| B5_t200_a45 free | — | 59.1, 20 % strain | 20.0 % | 4.48 / 9.05 | 3.40 | 2.29 / 0.78 |

(Pinned "tendon capacity" was set to the 47 N servo limit — the pin carries it; the fingertip numbers are
the old lever formula and are SUPERSEDED by §10.)

### 3.5 Type A designs (for completeness; not rig-tested)

| Part | Key geometry | Key result | Status |
|---|---|---|---|
| A3 twin strap (original) | 1.0 mm straps, collars at A3 positions | 6.103 N·mm/rad at 12 MPa (10.68 at 21) | Not printed: no variant reaches 105° (old finger 480 variants; it3 72 variants, best ~40°) |
| A6 sliding leaf, old finger | R32/1.8/6 (19.8 % strain) and R28/1.4/6 | worst-case torque at 105°: 2.28 / 0.71 N·mm at 13 MPa | SUPERSEDED by it3 A6 |
| A8 strip, old finger | 2 turns, 1.2 × 2.4, sagitta 2.75 | 3.236 N·mm at 90° at 19.3 MPa; with TPU collars 2.81 N·mm, junction strain 21.5 % | SUPERSEDED by it3 A8 |
| **A8 iteration 3 (8S, selected)** | 2 turns, 1.2 × 1.8 mm, lobes 5.5, sagitta 0.75 | 1.24 N·mm at 90° at 12 MPa (≈ 2.17 at 21, CALCULATED), 18.4 % strain | Labelled for print; **test status unknown** |
| A8 iteration 3 (8F, option) | 1.2 × 1.5 mm | — | Labelled |
| **A6 iteration 3 (6S, selected)** | R60, 3.2 × 6 mm leaf, 19 mm travel, three pieces (leaf body, guide body, lid) | at 13 MPa (SIMULATED, planar elastica): mean torque 5.28 N·mm, 13.3 N·mm at 105°, peak strain 11.8 %, 2 mm travel window, stop ≈ 98° (×21/13 = 1.62 for 21 MPa) | Labelled for print; **test status unknown** |
| A6 iteration 3 (6F, option) | R45 | at 13 MPa: mean 6.45 N·mm, 24.1 N·mm at 105° (≈ 39 N·mm at 21 MPa), 18.8 % strain, 1 mm travel window, stop ≈ 88° | Labelled |

Note: `results/iteration3/a6/build.json` lists R45 as `"best"` (most torque); the **selection is R60** for the
reasons in the report (wider travel window, lower end-of-range torque). Do not read "best" as "selected".

---

## 4. Material characterisation and constitutive models

### 4.1 Tests performed (2026-11-21, `docs/12` Part 1)

Hanging-weight tension (gauge marks read with calipers/photos, 30 s per step), and a lever-rig compression
(drill press on a lever over the cylinder, scale reads 1/30 of the force; compression read from audio
call-outs and video frames). Room temperature **29 °C** (above the 20–25 °C the procedure asked).

| Specimen | Test | Area (mm²) | L0 / h0 (mm) | Readings | E (MPa) | Provenance |
|---|---|---|---|---|---|---|
| E1-1 | tension, strip 1.0 mm, printed on edge | 5.800 | 20.0 | 16 | **21.85** | MEASURED/CALCULATED |
| E2-1 | tension, strip 2.0 mm, on edge | 11.013 | 20.7 | 15 | **20.27** | MEASURED/CALCULATED |
| F1-1 | tension, 1BA dog-bone 1.0 mm, flat | 5.000 | 20.0 | 16 | 25.41 | MEASURED/CALCULATED |
| F2-1 | tension, 1BA dog-bone 2.0 mm, flat | 9.538 | 20.2 | 16 | 18.75 | MEASURED/CALCULATED |
| C1 | compression Ø9.6 × 9.6 mm (72.382 mm²) | 72.382 | 9.6 | ~5 in 2–10 % | **28.63** | MEASURED (fast, not held) |
| C2 | compression | 72.382 | 9.6 | — | (80.16) **not used**: offset start | REJECTED |
| **Edge group (E1-1 + E2-1, all readings 2–10 %)** | | | | | **20.96** | CALCULATED — the basis |
| Flat group (F1-1 + F2-1) | | | | | 21.86 | CALCULATED |
| SD of the four tension specimens | | | | | **±2.9** → bracket 18.1–23.9 | CALCULATED |

Copies -2 and -3 of every tension specimen were printed but **not tested** (one copy per specimen).
Conditioning masses recorded were 0.045–0.06 kg instead of the ~1–2 kg asked, so the specimens were probably
**not preconditioned** (Mullins first-stretch stiffening may be in the data). Strain resolution: the gap was
read to 0.1 mm on a 20 mm gauge (0.5 % strain), so the first 1–2 steps of E1-1 and F1-1 read zero strain and
were dropped from the fit tables. Sources: `results/material_tests/tension_tests_AB.xlsx`,
`compression_test_C.xlsx`, `compression_C1_C2_from_video.md`, `ansys/summary.csv`, `ansys/README.md`,
`docs/report/BARNES_TPU_material_test_report.pdf`.

Per-reading modulus formula (Neo-Hookean, so E is the small-strain modulus the analyses need):

* tension: E_row = 3σ / ((1+ε) − (1+ε)⁻²)
* compression (ε positive): E_row = 3σ / ((1−ε)⁻² − (1−ε))

E for a specimen = mean of E_row over readings with 2 % ≤ ε ≤ 10 %.

Datasheet facts: SUNLU publishes **density 1.23 g/cm³** and tensile strength 40 ± 6 MPa, **no modulus**; its
elongation rows are self-contradictory (10 ± 5 % vs ≥ 1000 %). Before the tests the project used **12 MPa**
(provisional) within a 5.3–19.3 MPa datasheet bracket (Bambu Lab 5.3 ± 0.7; Jabil 19.3).

### 4.2 The calibrated model (default in all current Type B FEA)

`src/barnes_ui/core/material/calibrated.py` → `calibrated_tpu()`, fitted with
`HyperelasticModel.fit_uniaxial` (bounded least squares on engineering stress) to
`results/material_tests/ansys/uniaxial_tension_edge.csv` (E1-1 + E2-1, 27 points after cleaning).

| Parameter | Value | Provenance |
|---|---|---|
| Model | Neo-Hookean | ASSUMED (choice) |
| C10 | **3.498 MPa** | FITTED |
| µ0 = 2 C10 | **6.996 MPa** | FITTED |
| E0 = 2µ0(1+ν) | **20.98 MPa** | CALCULATED |
| ν | **0.4995** | ASSUMED (not measured) |
| D1 = 2/K, K = E/(3(1−2ν)) | **2.86 × 10⁻⁴ MPa⁻¹** (K = 6,993 MPa) | CALCULATED from assumed ν |
| Fit RMS | 0.124 MPa (4.64 % of stress range) | FITTED |
| Calibration range | ε = 0 to **0.145** | MEASURED range |
| Provenance tag in code | ANALYTICAL_ESTIMATE; status "provisional: one copy per specimen; ±2.9 MPa" | — |
| Temperature | 29 °C | MEASURED |

Calibration flags written into every result (`fea_typeb.calibration_block`): peak strain ≤ 14.5 % "within
calibration"; 14.5–20 % "extrapolated"; > 20 % "beyond the 20 % limit". Env switches:
`BARNES_MATERIAL=calibrated` (default) | `provisional` (+`BARNES_E_MPA`) | `fit` (+`BARNES_MATERIAL_FIT=
"<basis>:<model>"`, reads `results/material_tests/model_fits.json`).

### 4.3 D1 — why two values exist

Both are CALCULATED from an ASSUMED ν; uniaxial tests cannot give the bulk modulus.

| ν assumed | K (MPa) | D1 (MPa⁻¹) | Where |
|---|---|---|---|
| 0.49 | 349 | **0.00573** | `results/material_tests/ansys/summary.csv` (ANSYS starting value) |
| 0.4995 | 6,993 | **0.000286** | every CalculiX run; `docs/14` |

Effect (SIMULATED, module A, same mesh, 2026-12-15): with ν = 0.49 the bending moment is **−3.9 %** at 30°
(7.577 → 7.280 N·mm) and −3.8 % at 60° (15.294 → 14.708); peak strain 9.55 → 9.68 % (30°), 20.86 → 21.10 %
(60°). The small-strain E changes only 0.6 %; the rest is volumetric compliance on the compressed side.
**That run's JSON is not committed** (it is in the session scratchpad only); the numbers are in this file and
in `results/material_tests/ansys/summary.csv`'s note ("about 4 % softer"). Recommendation: use 0.000286;
measure K by confined compression if it matters.

### 4.4 Tension + compression fits (review follow-up; `scripts/fit_material_models.py`)

`results/material_tests/model_fits.{json,md,png}`; Yeoh added to `models.py` and the CalculiX deck writer.

| Fitted to | Model | Parameters (MPa) | E0 (MPa) | RMS tension | RMS compression | Stable −35…+60 %? |
|---|---|---|---|---|---|---|
| tension | Neo-Hookean | C10 3.498 | 20.98 | 0.124 | 0.704 | yes |
| tension | Mooney-Rivlin | C10 3.498, C01 ≈ 0 | 20.98 | 0.124 | 0.704 | yes |
| tension | Yeoh 3rd | 3.382, 4.184, −40.25 | 20.28 | 0.123 | 0.698 | **no** |
| tension | Ogden N=1 | µ1 6.372, α1 2.184 | 20.87 | 0.124 | 0.721 | yes |
| tension | Ogden N=2 | 6.376, 2.183, 0.0254, −0.158 | 20.87 | 0.124 | 0.721 | yes |
| tension+compression | Neo-Hookean | C10 3.814 | 22.88 | 0.193 | 0.549 | yes |
| tension+compression | **Mooney-Rivlin** | C10 ≈ 0 (1e−9), **C01 4.011** | **24.06** | 0.145 | **0.277** | yes (best compromise) |
| tension+compression | Yeoh 3rd | 3.408, 16.6, −177.3 | 20.44 | 0.193 | 0.531 | **no** |
| tension+compression | Ogden N=1 | µ1 157.4, α1 0.1 (at bound) | 23.60 | 0.168 | 0.408 | yes but **degenerate** (FEA failed at first increment) |

Conclusions: a tension-only fit is ~0.7 MPa (~18 %) too soft in compression; no isotropic hyperelastic model
fits both because compression read **35 % stiffer** — a data problem (one fast run, short cylinder with end
friction, different print orientation), not a model-form problem. Yeoh rejected (unstable inside the
range), Ogden-to-both rejected (degenerate).

Sensitivity (SIMULATED, `TYPE B/analysis/results/PIP_material_sensitivity/`): MR tension+compression vs
calibrated NH — **A +14.1 % (30°), +12.7 % (60°)**; **B1 +14.5 %, +13.8 %**; peak strain +0.1 to +1.0 pt;
joint+tendon model A at W = 0.98 N: T30 12.69 → 13.2 N (**+4 %**). The change ≈ the E0 ratio (24.06/20.98 =
+15 %); curve shape adds ~1 %.

### 4.5 Anisotropy

Flat vs edge differ by 4 % (21.86 vs 20.96), within specimen scatter (F1 25.4 vs F2 18.8 = 30 % spread
within one orientation). **No specimen loaded across the layers (Z) exists**; the bent strips' layer bonds
are untested (`docs/13` §3 proposes Z and 45° strips).

---

## 5. Mathematical models, equations and numerical parameters

All equations used, with where they live. Full derivations: `docs/report/BARNES_math_methods.pdf`
(`scripts/build_math_report.py`), `docs/12`, `docs/14`.

### 5.1 Hyperelastic uniaxial responses (engineering stress P, stretch λ = 1 + ε, incompressible)

* Neo-Hookean: P = 2C10 (λ − λ⁻²); µ0 = 2C10.
* Mooney-Rivlin: P = 2(λ − λ⁻²)(C10 + C01/λ); µ0 = 2(C10 + C01).
* Ogden: P = Σ µi (λ^(αi−1) − λ^(−αi/2−1)); µ0 = ½ Σ µi αi.
* Yeoh (3rd): P = 2(λ − λ⁻²)(C10 + 2C20(I1−3) + 3C30(I1−3)²), I1 = λ² + 2/λ; µ0 = 2C10.
* E0 = 2µ0(1 + ν); K = E/(3(1 − 2ν)); D1 = 2/K.
* CalculiX `*HYPERELASTIC, NEO HOOKE`: C10, D1; `YEOH`: C10, C20, C30, D1, D2, D3 (D2 = D3 = 0 written).

### 5.2 Beam/joint relations used for screening and interpretation

* Bending stiffness of a strip: k ∝ E w t³ / ℓ (so a 10 % thinner print is ~27 % softer).
* Surface bending strain: ε ≈ t / (2R) for bend radius R.
* Euler buckling: P_cr = π² E I / (K ℓ)²; in plane I = w t³/12, sideways I = t w³/12; K = 1 (sway, ends
  can translate relative to each other but not rotate) or 0.5 (no sway).
* Free tendon pull to an angle (old method): **T = M_spring(θ) / r** with nominal levers r = 3.40 (deep),
  1.93 (as built), 2.75 (H about pin), 2.60 (K about pin), 2.35 (C). **SUPERSEDED** for loaded cases by §10.
* Old fingertip-load balance: **T·r = M_spring(θ) + W·L cos θ**, L = 44.8 mm → T ≈ T_free + W·L cos θ / r.
  At 30°: L cos θ / r = 11.4 (deep), 14.1 (H), 16.5 (C), 20.1 (as built). **SUPERSEDED** by §10 (it
  over-predicted the loaded tendon force by up to ~30 % for H/K; it holds the lever fixed).
* Lever back-calculated from rig lift-off at 0°: r_eff = W·L / T_liftoff (M_spring(0) ≈ 0).

### 5.3 Rig data reduction (`results/rig_tests/rig_tests_typeB_version_1.xlsx`)

* Tension T = (hanger + weights, kg) × 9.81 × (1 − friction); friction 4.25 % (Setup sheet); **hanger masses
  entered as 0** (so T excludes the hangers' own mass).
* Fingertip load W = (hanger + weights) × 9.81 (hanger entered 0).
* Step-4 set = |angle after 10 min − resting angle|. Step-5 change = (T30(n) − T30(0)) / T30(0).

### 5.4 Fatigue proxy and life fit (`scripts/fatigue_proxy.py`)

* Strain amplitude = peak max principal strain at 60° from the joint+tendon model at the cycling load W
  (linear interpolation between modelled W; clamped to the highest W that reached 60°).
* SED proxy (Neo-Hookean, from principal stretches li): W = (µ0/2)(I1 J^(−2/3) − 3), I1 = Σ li², J = Π li.
* Life N = cycles to the failure rule; first fit N = N0 (ε/ε0)^(−b) through failed joints only.

### 5.5 Recovery fit (`scripts/recovery_fit.py`)

θ(t) − θ_rest = a∞ + Σ ai exp(−t/τi), τ = 0.3, 3, 30, 300 s, ai ≥ 0 (NNLS), fitted to the held angle (t=0)
and the 1 s, 10 s, 60 s, 10 min readings. "Fast" = a(0.3 s) + a(3 s); "slow" = a(30 s) + a(300 s);
"set" = a∞. Joint-level description only, **not** a material Prony series.

---

## 6. FEA methodology, boundary conditions and assumptions

Solver: **CalculiX 2.21** in this container (`ccx`), meshing **Gmsh** (pip `gmsh` 4.15; needs system
`libglu1-mesa`), geometry **CadQuery** (`cadquery` 2.8 via pip). A fresh container needs:
`pip install gmsh reportlab openpyxl cadquery` and `apt-get install -y calculix-ccx libglu1-mesa libxcursor1
libxinerama1 libxft2` (these were installed by hand in this session; no setup script is saved).

### 6.1 Common to all Type B runs

| Item | Value | Provenance |
|---|---|---|
| Body | flex zone + both collars (`fea_typeb.flex_zone`), PIP | — |
| Elements | C3D10 (quadratic tets); element size = thinnest feature / 2 (lattice /1.5) | ASSUMED; mesh check 2 vs 3 through-thickness <1 % (round 1) |
| Sizes used (calibrated runs) | A 0.985, B1 0.665, B2 0.70, H 0.685, K2 0.50, C 0.465 mm (graded near lobes) | — |
| Proximal end | all nodes z ≤ 0.8 fixed | ASSUMED (rigid phalanx on post) |
| Distal end | rigid body (REF at (0,0,9.15)); **x-translation and rotations about y, z held** (in-plane only) | ASSUMED — this is why no run can show sideways buckling |
| Pinned (H, K) | distal rigid body rotates about pin at (·, pin_dy, 4.575); translations held | ASSUMED |
| Strain metric | max principal engineering strain from Green-Lagrange; peaks ignore **0.4 mm** next to each collar (`ROOT_EXCLUSION`) | ASSUMED |
| Usable range | first of 20 % strain, collar contact (proxy), end of run | ASSUMED |
| Material | calibrated Neo-Hookean (§4.2) unless stated | FITTED |

### 6.2 Run types

| Script | What it does | Key settings |
|---|---|---|
| `TYPE B/analysis/fea_typeb.py` | Round-1 style flexion: rotation control to target (PIP 100°) + off-axis cases | increments 0.01 initial, 0.025 max of step; `FIELD_EVERY` 3 |
| `TYPE B/round2/fea_round2.py` | Round-2 squeeze: bend to pose (0/30/60°) holding the angle, then tendon force along its line to `T_MAX` = 150 N (at 12 MPa) with **1 % sideways push**; bearings displacement-driven `S_MAX` 1.5 mm, stop at `DU_STOP` 2 mm | contact penalty `R2_CONTACT_K` × E/h (10 default; 1 for bearings); face tolerance 0.06 mm |
| `TYPE B/round2/fea_c_rolling.py` | C forced along the rolling-lobe path (`bearing_pose`) with lobe contact | see §14.6 — earlier result withdrawn |
| `TYPE B/analysis/fea_tendon.py` | Joint + rigid phalanges + tendon cable + fingertip load + rest block (§10) | spring 2000 N/mm; gap 500 N/mm; contact 1 × E/h |

### 6.3 Key simulated results at the calibrated material and measured strips (`calibrated_resolve.md`)

Pull to 30° = moment ÷ nominal lever (free flexion, no fingertip load). "Rescaled" = design geometry at
12 MPa × 21/12 (**SUPERSEDED**).

| Module | Copy | Pull to 30°: rescaled → calibrated (N) | Change | Rig (N) | Rig ÷ calibrated | Range (°), limit | Peak strain in range |
|---|---|---|---|---|---|---|---|
| A | A1 / A2 | 2.304 → **2.228** | −3.3 % | 2.348 / 2.113 | **1.05 / 0.95** | 57.9, 20 % strain | 20.0 % |
| B1 | B1 | 1.674 → **1.327** | −20.7 % | 1.493 | **1.13** | 77.9, collar contact | 17.4 % |
| B2 | B2 | 1.674 → **1.223** | −27.0 % | 1.277 | **1.04** | 78.0, collar contact | 19.0 % |
| H (pinned) | H1 / H2 | 1.00 → **0.792** | −20.8 % | 1.127 / 1.409 | **1.42 / 1.78** | 74.1, collar contact | 15.7 % |
| K2 (pinned inset) | K2 | 0.864 → **0.931** | +7.8 % | 1.390 | **1.49** | 76.0, collar contact | 18.5 % |
| C (free flexion, no lobe contact) | C | 0.35 (hand) → **1.132** | +223.5 % | 1.029 | **0.91** | 27.3, 20 % strain | 20.0 % |

Material change alone (same geometry, provisional NH at 21 → calibrated): **−0.1 %** for all. Every module
passes 14.5 % somewhere in its range (flag "extrapolated"). Strain at 60°: A 20.9 %, B1 12.9, B2 14.0, H 10.9,
K2 18.4, C 47.8 (free flexion). C's free-flexion strain is not physical for the real rolling joint (no lobe
contact) — see §11 and §14.

Measured-geometry runs at provisional E = 21 (`PIP_measured`, `fea_measured_geometry.md`) give the same
ratios within 0.1 %; G at measured 1.83 × 3.43 predicts 2.95 N (rig 1.41, ratio **0.48**) — G's measurement is
suspect.

---

## 7. Experimental rig design and testing procedures

### 7.1 Hanging-weight bending rig (steps 1–3, and step-4 holds)

`docs/12` Part 2; CAD `TYPE B/round2/test_rig/` (`rig_base`, `pulley`, `load_adapter*`), labels RIG/PUL/ADP.

* Base clamped at a table edge; protractor (5° ticks, read ±2°); Phalanx 1 on the post's dummy MCP tab;
  module; Phalanx 2; load adapter with pointer vane in place of the fingertip.
* Pulley on a **625ZZ** bearing (5 × 16 × 5) — bore 16.2 mm printed; friction **4.25 %** (8.5 g to start
  200 g; MEASURED 2026-11-23).
* Tendon: braided **0.7 mm** line (Dyneema/PE), anchored in the adapter: **ADP-D** (deep, anchor y −2.785)
  or **ADP-S** (as built, y −0.852); tendon bushings bore 1.1 mm at the PIP channel mouths.
* Fingertip hanger on the adapter's **44.8 mm** hole (PIP to fingertip; spares at 30 and 37.5 mm).
* Rest block under the adapter holds 0° for steps 2–3 ("lift-off" = leaving the block).
* Finger **palm side up**; tendon lifts the adapter against the fingertip weight.
* Recorded at **29 °C**; hanger masses entered as **0 kg**.

### 7.2 Automated four-bar fatigue rig (steps 4-cycling and 5)

User-built; servo **OT5116M (standard/positional)** chosen over a continuous MG995; crank 30.0, coupler 106.0,
rocker 43.2 mm; ground link not measured; Arduino Uno + 2 × 18650 cells (test-4 video) or a 12 V supply
(test-5 photo); sketch `firmware/fatigue_rig/fatigue_rig.ino` (US_MIN/US_MAX 500/2500 µs). Media:
`results/rig_tests/media/setup/` (test-4 video, test-5 photo + video). **Cycle rate is not recorded.**

### 7.3 The five rig steps (as executed)

| Step | Procedure | Copies tested |
|---|---|---|
| 1. Free closing curve | No fingertip load; tendon weights in ~20 g then 50 g steps up to the stop, then unloaded | all except K1 |
| 2. Fingertip force held | Rest block in; W = 50, 100, 200, 300, 500 g; tendon added to lift-off, 30°, 60° | all except K1/K2 (K2 PLA pin broke) |
| 3. Where it gives way | Stop above the adapter at 30°, 50–100 g steadying weight, tendon to failure or 4.8 kg | **H2, A2, B2** (copy 2), **C**, **F** |
| 4. Spring-back | 60 s hold at 60°, release, read 1 s/10 s/60 s/10 min; repeated after **1,000 cycles on the four-bar with no fingertip weight** | all tested copies (after-1000 column for most) |
| 5. Cycling | Four-bar 0–60° with fingertip weight = half the step-2 load held at 30°; T30 and rest angle every 1,000 cycles to 10,000 | **C, H1, A1, B1** (copy 1) |

The procedure planned step 3 on copy 1 and step 5 on copy 2; the user did the reverse (one destructive test
per copy) — equally valid. E and G were not taken to step 3 (they buckled sideways at the first step-2 load).
Step-5 fingertip loads (CALCULATED as half the step-2 load held): C 1.47 N (150 g), A1 0.98 N, H1 0.49 N,
B1 0.25 N.

### 7.4 Material test rigs

Tension: specimens hung from a top grip with sandpaper faces, weights in a bag; gap between two marks read by
calipers/photo. Compression: drill press on a lever (aluminium extrusion) over the cylinder, scale under the
lever's far end reads **1/30** of the force, caliper as height gauge; call-outs transcribed from video audio.
Diagrams: `docs/report/figures/material/`; video `results/rig_tests/media/material_tests/`.

---

## 8. Consolidated experimental results and statistics

All values MEASURED (rig workbook `results/rig_tests/rig_tests_typeB_version_1.xlsx`, final version of
2026-11-30, commit `3a5ddce`), tensions as reduced by the workbook (×9.81, −4.25 % friction, hangers 0).
**Statistics: n = 1 for every module except A, B, H (n = 2, but the two copies did different destructive
tests); no repeat readings at any point.** No standard deviations can be computed for any rig quantity.
Earlier workbook versions (v1 partial, 2026-11-26/29) are SUPERSEDED by this file.

### 8.1 Step 1 — free closing curve

| Copy | Rest angle (°) | T to 30° (N) | Largest angle (°) | Angle left at zero load after unloading (°) | Date |
|---|---|---|---|---|---|
| H1-P | −3 | 1.127 | 72 | 9 | 23/11 |
| H2-P | −2 | 1.409 | 74 | 10 | 24/11 |
| K2-P | 0 | 1.390 | 69.7 | 17.5 | (not entered) |
| A1-P | 0 | 2.348 | 71 | 9 | 25/11 |
| A2-P | 2 | 2.113 | 78 | 10 | 25/11 |
| B1-P | −1 | 1.493 | 80 | 11 | 25/11 (entered 25/11/26) |
| B2-P | −6 | 1.277 | 80 | 6 | 26/11 |
| C-P | 0 | 1.029 | 64 | 9 | 26/11 |
| E-P | −25 | 0.376 | 65 | 5 | 26/11 |
| F-P | −15 | 0.329 | 67 | −5 | 26/11 |
| G-P | −3 | 1.409 | 80 | 28 | 26/11 |

K1-P: not tested ("PLA force transmission parts at the joint not strong enough"). Large loading/unloading
hysteresis everywhere (6–17° left bent at zero tendon load; G 28°) = friction in the tendon path + TPU
hysteresis. Channel friction is not measured.

### 8.2 Step 2 — fingertip load held (T in N: lift-off / at 30° / at 60°)

| Copy | 0.49 N (50 g) | 0.98 N (100 g) | 1.96 N (200 g) | 2.94 N (300 g) | 4.91 N | Largest held at 30° | Failure |
|---|---|---|---|---|---|---|---|
| H1-P | 7.23 / 7.42 / 7.98 *(no rest block)* | 14.84 / 14.89 / 14.89 | did not lift off | — | — | **0.98** | did not reach 0 at 200 g |
| H2-P | 5.03 / 5.82 / 6.06 *(no rest block)* | 10.43 / 11.93 / 11.93 | did not lift off | — | — | **0.98** | as H1 |
| A1-P | 3.29 / 5.26 / 6.58 | 9.02 / 10.38 / 11.65 | 13.20 / 10.57 / 16.20 *(worked once)* | did not lift off | — | **1.96 once** | buckled sideways thereafter |
| A2-P | 2.82 / 4.13 / 6.29 | 8.03 / 10.85 / 10.90 | buckled sideways | | | **0.98** | sideways buckling |
| B1-P | 6.25 / 8.13 / 9.91 | buckles sideways | | | | **0.49** | sideways |
| B2-P | buckles sideways | | | | | **0** | sideways |
| **C-P** | 3.76 / 3.99 / 4.93 | 9.77 / 11.13 / 11.13 | 23.76 / 24.70 / 24.70 | 25.13 / 25.64 / 25.64 | rig limit | **2.94** | none (rig could not pull 500 g) |
| E-P | 1.64 / 1.64 / — | buckled sideways | | | | 0.49 | buckled sideways before 60° |
| F-P | 1.17 / 1.93 / — | — | | | | 0.49 | buckles sideways before 60° |
| G-P | buckles sideways | | | | | 0 | sideways |
| K2-P | — | — | — | — | — | — | **PLA pin broke** |

Notes/anomalies: H1/H2 at 50 g were run without the rest block. A1 at 200 g reads T30 (10.57) < lift-off
(13.2) and T60 16.2 — inconsistent ordering, see Q-list. C at 300 g needed barely more than at 200 g (25.6 vs
24.7 N) — unexpected, see Q-list.

### 8.3 Step 3 — giving way at 30°

| Copy | Steadying weight | Result | Tension (N) | Rest 1 min after (°) | Gradual? |
|---|---|---|---|---|---|
| **H2-P** | 100 g | none up to the stop | 45.1 | 0 | yes |
| **C-P** | 100 g | none up to the stop | 47.0 | 0 | yes |
| A2-P | 100 g | **twist** | **9.86** | 6 | no |
| B2-P | 100 g | **squash** | **11.74** | 5 | yes |
| F-P | 50 g | **twist** | **24.42** | −35 | no |

### 8.4 Step 4 — spring-back after 60 s at 60° (angles read; set = |10 min − rest|)

| Copy | Rest | First: 1 s / 10 s / 60 s / 10 min | Set first | After 1,000 cycles: 1 s / 10 s / 60 s / 10 min | Set after 1,000 |
|---|---|---|---|---|---|
| H1-P | −3 | 9 / 2 / 0 / 0 | 3 | 15 / 7 / 4 / 0 | 3 |
| H2-P | −2 | 8 / 1 / 0 / −0.5 | 1.5 | 15 / 8 / 6 / — | — (10 min missing) |
| A1-P | 0 | 13 / 6 / 3 / 0 | 0 | 17 / 13 / 9 / 1 | 1 |
| A2-P | 2 | 15 / 9 / 5 / 0 | 2 | 20 / 13 / 9 / 4 | 2 |
| B1-P | −1 | 13 / 6 / 3 / 0 | 1 | 23 / 18 / 12 / 5 | 6 |
| B2-P | −6 | 9 / 4 / 0 / 0 | **6** (workbook cell overwritten with −1) | 10 / 4 / −1 / −1 | 5 |
| C-P | 0 | 11 / 5 / 0 / −1 | 1 | 12 / 10 / 9 / −1 | 1 |
| E-P | −25 | 0 / −5 / −10 / −15 | 10 | 26 / 25 / 23 / 22 | **47** |
| F-P | −15 | 23 / 15 / 10 / 5 | 20 | 20 / 15 / 13 / 13 | 28 |
| G-P | −3 | 30 / 17 / 13 / 7 | 10 | 31 / 30 / 28 / 16 | 19 |

### 8.5 Step 5 — 10,000 cycles 0–60° with fingertip weight (T30 and rest angle every 1,000)

| Cycles | C-P (W 1.47) T30 N, Δ, rest | H1-P (W 0.49) | A1-P (W 0.98) | B1-P (W 0.25) |
|---|---|---|---|---|
| 0 | 15.40, 0 %, 0° | 7.42, 0 %, 0° | 7.89, 0 %, 0° | 5.87, 0 %, −5° |
| 1,000 | 14.84, −3.7 % | 6.29, −15.2 % | 6.20, −21.4 %, **10°** | 6.95, +18.5 %, 0° |
| 2,000 | 15.45, +0.3 % | 5.96, −19.6 % | 7.00, −11.3 %, 15° | 6.39, +8.9 % |
| 3,000 | 16.16, +4.9 % | 5.82, **−21.5 %** | 6.58, −16.7 %, 16° | 6.48, +10.5 % |
| 4,000 | 16.44, +6.7 % | 6.29, −15.2 % | 6.34, −19.6 %, 17° | 5.54, −5.5 % |
| 5,000 | 15.78, +2.4 % | 7.42, 0.0 % | 5.87, −25.6 %, 17° | 5.35, −8.7 % |
| 6,000 | 15.87, +3.0 % | 5.96, −19.6 % | 6.48, −17.9 % | 5.07, −13.5 % |
| 7,000 | 16.25, +5.5 % | 5.49, −25.9 % | 6.29, −20.2 % | 4.23, **−27.9 %** |
| 8,000 | 16.39, +6.4 % | 5.82, −21.5 % | 6.29, −20.2 % | 5.45, −7.1 % |
| 9,000 | 18.32, +18.9 % | 6.48, −12.7 % | 5.92, −25.0 % | 4.23, −27.9 % |
| 10,000 | 16.48, **+7.0 %**, 0° | 6.29, **−15.2 %**, 0° | 6.01, **−23.8 %**, **17°** | 4.93, **−15.9 %**, 0° |

Readings scatter by ±60–100 g of weights on 600–800 g between checkpoints, comparable with the 20 % rule;
one reading per checkpoint. Note A1's start (7.89 N at 0.98 N) differs from its step-2 value (10.38 N).

### 8.6 Derived verdicts (`results/rig_tests/rig_steps_summary.md`, `fatigue_proxy.md`)

| Copy | Verdict by the strict rule | Verdict used in the reports |
|---|---|---|
| C | never crossed ±20 %; rest unchanged | **passed 10,000** |
| H1 | crossed −20 % at 3,000 | run-out: early −15 to −20 % drop then level, no set (scatter ≈ drift) |
| A1 | crossed at 1,000 (−21.4 %, 10° set) | **failed at 1,000** (both rules) |
| B1 | crossed at 7,000 (−27.9 %), 5° rest drift | failed at 7,000 |

### 8.7 Material statistics

Tension E per specimen (MPa): 21.85, 20.27 (edge), 25.41, 18.75 (flat); mean of four 21.57, SD ≈ 2.9 (the
"±2.9" used); edge group 20.96. Compression 28.63 (one run). n = 1 per specimen type.

---

## 9. Simulation versus experiment correlation

### 9.1 Unloaded (step 1, pull to 30°) — trustworthy for the plain flexures

| Module | Free-flexion FEA (moment/lever) | Joint+tendon FEA (W = 0) | Rig | Rig ÷ tendon FEA | Interpretation |
|---|---|---|---|---|---|
| A | 2.228 | 2.14 | 2.348 / 2.113 | 1.10 / 0.99 | **agrees** |
| B1 | 1.327 | 1.20 | 1.493 | 1.24 | agrees within ~25 % (B1 is the scatter outlier) |
| B2 | 1.223 | 1.11 | 1.277 | 1.15 | agrees |
| H | 0.792 | 0.60 | 1.127 / 1.409 | 1.88 / 2.35 | rig high: friction in pin/plates dominates at low force (hypothesis) |
| K2 | 0.931 | 0.69 | 1.390 | 2.00 | same; K2 also stuck at 17.5° when unloaded (pin binds) |
| C | 1.132 | 0.65 (contact on) | 1.029 | 1.58 | partly friction; C's model not fully trusted |
| G | 2.95 (measured geometry) | — | 1.409 | 0.48 vs free FEA | G measurement suspect; leaves buckle sideways |
| E, F | ~0.04–0.07 design (0.09/0.12 corrected) | — | 0.376 / 0.329 | — | friction-dominated |

The **material** is not the limitation: with measured strips, A and B agree within 5–13 % (free flexion) and
the material-only change was −0.1 %.

### 9.2 Loaded (step 2) — the open discrepancy

| Module | W (N) | Tendon FEA T30 (N) | Rig T30 (N) | Rig ÷ FEA |
|---|---|---|---|---|
| A | 0.49 | 7.49 | 5.26 / 4.13 | 0.70 / 0.55 |
| A | 0.98 | 12.70 | 10.38 / 10.85 | 0.82 / 0.85 |
| A | 1.96 | 22.66 | 10.57 (once) | 0.47 |
| B1 | 0.49 | 9.39 | 8.13 | 0.87 |
| H | 0.49 | 5.89 | 7.42 / 5.82 (no rest block) | 1.26 / 0.99 |
| H | 0.98 | 11.16 | 14.89 / 11.93 | 1.33 / 1.07 |
| C | 0.49 | 5.42 | 3.99 | 0.74 |
| C | 0.98 | 10.65 | 11.13 | **1.05** |
| C | 1.96 / 2.94 | stopped converging at 15.3 N | 24.70 / 25.64 | unresolved |

Effective lever back-calculated at lift-off, r_eff = W × 44.8 / T_liftoff (CALCULATED from MEASURED):

| Copy | W 0.49 | W 0.98 | W 1.96 | Design lever |
|---|---|---|---|---|
| A1 | 6.67 mm | 4.87 | 6.65 | 3.40 |
| A2 | 7.79 | 5.47 | — | 3.40 |
| B1 | 3.51 | — | — | 1.93 |
| H1 | 3.04 (no block) | 2.96 | — | 2.75 |
| H2 | 4.37 (no block) | 4.21 | — | 2.75 |
| C | 5.84 | 4.50 | 3.70 | 3.40 |
| E / F | 13.4 / 18.8 | — | — | 3.40 / 1.93 |

**This table corrects a simplification made earlier in the session**, where the rig lever was quoted as
"4.2–5.5 mm (A), 4.2 mm (H), 4.5 mm (C)" using only selected points. The full picture: H1 is close to its
design lever (2.96 vs 2.75); A, C and H2 read 30–130 % longer; small-load values scatter widely (low tension
readings, rest-block contact, hanger mass entered as 0, friction). Friction in the tendon path would make the
rig read **higher** tension (shorter apparent lever), so friction does not explain A/C. Candidate causes
(unverified): tendon running further palmar than the design channel (bushing seat, line riding the channel
wall), the ADP anchor depth, the fingertip hole distance, the rest-block contact, and the hanger mass.

### 9.3 Giving way (step 3) vs predictions

| Module | Prediction given to tester (docs/12) | Rig | Agreement |
|---|---|---|---|
| A | no failure at 0° up to 47 N; ~18 N at 60° | twisted at 9.9 N at 30° | **wrong mode** (out of plane) |
| B | buckles at ~29 N | squashed at 11.7 N | wrong magnitude; in-plane tendon model reaches its limit at 22.5 N (B1, W 0.98) |
| H | no buckle to 47 N | none to 45 N | **correct** |
| C | ≥ 19 N at 0° | none to 47 N | consistent (bound) |
| F | ≥ 10 N at 0°; may snap sideways | twisted at 24.4 N | consistent with "sideways" |

### 9.4 Strain vs survival

FEA peak strain at 60°: A 20.9 %, B1 12.9, H 10.9, K2 18.4, C 47.8 (free flexion) / 46.3 (tendon model, W 0,
contact on). C ran 10,000 cycles unchanged → for C the FEA strain is either wrong (strap wraps the lobes) or
20 % is far below this TPU's endurance limit. See §11.

---

## 10. Tendon mechanics and force modelling

### 10.1 The joint + phalanges + tendon model (`TYPE B/analysis/fea_tendon.py`)

Built in response to review point 1 ("model the tendon and phalanges; don't mimic with a moment and lever").

| Element | Model | Parameter |
|---|---|---|
| TPU module | meshed flex zone, calibrated NH, measured strips | as §6 |
| Proximal phalanx | fixed (all nodes z ≤ 0.8) | rigid |
| Distal phalanx + adapter | rigid body through the distal collar; carries the tendon entry node and the fingertip node | x, ROTy, ROTz held (in-plane) |
| Pin (H, K) | distal rigid body turns about (0, pin_dy, 4.575) | pin_dy −0.65 / −0.80 |
| Tendon | **SPRINGA** from exit (0, −d, 0.8) [fixed] to entry (0, −d, 8.35) [on distal body], **2,000 N/mm**; pulled by shortening its free length via a temperature-shifted nonlinear spring law F = k (e + T) | d = 3.4 deep / 1.93 as built; s_max = r·θ_target + 0.6 mm (θ_target 75°) |
| Fingertip load | CLOAD +y at (0, 0, 4.575 + 44.8) | W = 0, 0.49, 0.98, 1.96, 2.94 N |
| Rest block | **GAPUNI** one-sided stop at the fingertip node, direction (0, −1, 0), stiffness **500 N/mm** (default 1e12 stalled) | carries W until lift-off |
| Lobe contact (C) | surface-to-surface penalty **1 × E/h** (10 × chattered) | gap 0.5 mm measured |
| Steps | 1: hang W (block carries it); 2: shorten tendon | increments 0.004–0.012 |

Outputs per run (`TYPE B/analysis/results/PIP_tendon/<module>_W<load>.json`): T against angle, lift-off T,
T30, T60, strain and SED frames. Comparison: `scripts/compare_tendon.py` → `results/rig_tests/tendon_fea.*`.
`PIP_tendon_noblock/` holds the first loaded runs **without** the rest block — SUPERSEDED (kept for the record).

### 10.2 What the model shows

* **Tendon force peaks at lift-off and falls as the joint bends** (H at 0.98 N: lift-off 15.9 N, T30 11.2,
  T60 6.8): the fingertip moment arm shrinks with cos θ and the tendon line swings away from the joint centre.
  The fixed-lever formula over-predicted loaded T30 by up to ~30 % (H 14.62 vs 11.16; K 8.24 vs 6.21) and
  under-predicted nothing.
* Lift-off tensions (SIMULATED): A 6.5 / 12.9 / 25.5 N at 0.49 / 0.98 / 1.96 N; B1 11.2 / 22.3; B2 11.3;
  H 8.0 / 15.9 / 31.7; K2 8.5.
* In plane, **B1 at 0.98 N lifts off at 22.5 N and stops converging right there** (in-plane limit at that
  squeeze); B2 carries 0.49 N (T30 9.2 N). The rig's B failures were sideways, earlier.
* A at 1.96 N: T30 22.7 N, peak strain 14.6 % at 30°, 20.2 % at 60° — in-plane strength is adequate; the rig
  failure (sideways after one success) is out of plane.
* H and K strains depend only on angle (one rotational DOF): H 9.7 % (30°) / 11.1 % (60°); K2 14.1 / 18.4 %.
* C with working contact: W 0.98 → T30 10.65 N (rig 11.13); W 0.49 → 5.42 (rig 3.99); W 0 → 0.65 (rig 1.03),
  strain 17.5 % at 30°, 46.3 % at 60°; W ≥ 1.96 → solver stops at ~15.3 N before lift-off (rig held 25 N).

### 10.3 Limits of the tendon model

In-plane only (no sideways buckling or twist); frictionless; the tendon is a straight chord between collar
faces (no wrapping on the module's channel walls or the phalanx channel exit edges); fingertip hole position
assumed 44.8 mm from the joint centre along the straight finger; hanger mass not included. The **lever
discrepancy of §9.2 is the main open question** in tendon mechanics.

### 10.4 Type A tendon routing (for context)

Old hand: fingertip 3.0–3.4 N (guides flush) to 4.3–6.2 N (guides proud), limited by servo stroke (MG995
placeholder, 47 N, 31.4 mm); DIP flexes only 40–51° in the CAD. Iteration 3 (provisional, stand-in distal
phalanx): 4.3–4.6 N with the MCP relieved to 90°; **MCP socket stops flexion at 39° as drawn**
(`results/iteration3/routing`, `results/tendon_routing/`, `docs/11`). The pin carries Type A's compression.

---

## 11. Fatigue, recovery and viscoelastic behaviour

### 11.1 Fatigue proxy (review point 2; `scripts/fatigue_proxy.py`, `results/rig_tests/fatigue_proxy.*`)

| Copy | Cycled with W (N) | Peak strain amplitude (FEA) | Peak SED amplitude (mJ/mm³) | Outcome |
|---|---|---|---|---|
| H1 | 0.49 | **11.1 %** | 0.156 | run-out (−15 % at 10,000; touched −20 % at 3,000; no set) |
| B1 | 0.25 | **13.2 %** | 0.304 | failed: −27.9 % at 7,000, 5° rest drift |
| A1 | 0.98 | **17.2 %** | 0.639 | failed: −21.4 % and 10° set by 1,000; ended −23.8 %, 17° set |
| C | 1.47 (FEA used W ≤ 0.49: heavier runs did not reach 60°) | **43.3 %** | 1.648 | **run-out: +7 %, no set** |

* For the three flexures, strain (and SED) amplitude orders them as the rig did (lower → longer life).
* First joint-level life curve through the two failures (A1, B1): **N ∝ ε^−7.4**, N ≈ 54,400 at 10 %, 2,750 at
  15 %, 330 at 20 % strain amplitude — **two points, one copy each, "life" = 20 % stiffness change or 5° set,
  not fracture: order of magnitude only.**
* **C contradicts the proxy**: highest modelled strain, best survival. Either the strap strain is
  over-predicted (the model does not capture how strap and lobes share deformation) or the 20 % limit is very
  conservative for this TPU; until C's strain is measured, compare only designs of one kind.

### 11.2 Recovery (step 4) — Prony-type joint-level fit (`scripts/recovery_fit.py`, `results/rig_tests/recovery_fit.*`)

| Copy | When | Recovered ≤ 3 s (%) | 30–300 s (%) | Left after 10 min (%) | Set (°) |
|---|---|---|---|---|---|
| H1 | first / after 1,000 | 91 / 83 | 4 / 14 | 5 / 4 | 2.8 / 2.3 |
| H2 | first | 95 | 3 | 2 | 1.4 |
| A1 | first / after 1,000 | 88 / 76 | 12 / 24 | 0 / 0 | 0 / 0 |
| A2 | first / after 1,000 | 84 / 79 | 16 / 19 | 0 / 2 | 0 / 1.1 |
| B1 | first / after 1,000 | 87 / **65** | 12 / 27 | 1 / 8 | 0.5 / **4.8** |
| B2 | first / after 1,000 | 83 / 82 | 9 / 11 | 9 / 7 | 5.6 / 4.6 |
| C | first / after 1,000 | 89 / 83 | 11 / 17 | 0 / 0 | 0 / 0 |
| E | first / after 1,000 | 74 / 41 | 15 / 4 | 11 / **55** | 9.2 / 46.8 |
| F | first / after 1,000 | 58 / 59 | 17 / 4 | 26 / 37 | 19.2 / 27.8 |
| G | first / after 1,000 | 67 / 47 | 19 / 26 | 14 / 27 | 8.9 / 16.9 |

Cycling shifts recovery from fast to slow and adds set (viscoelastic + Mullins behaviour). This is a joint
description, **not** a material model.

### 11.3 What cannot be predicted yet, and the plan (`docs/13-tpu-viscoelastic-fatigue-tests.md`)

* Neo-Hookean is purely elastic: no time dependence. Recovery prediction needs a **Prony series** (shear
  relaxation, 3–4 terms, τ 0.3–1000 s) fitted to stress-relaxation or creep-recovery data on strips, plus
  density for a transient run. **CalculiX has no hyper-viscoelastic material** → ANSYS (or Abaqus).
* Property drift after 100/1,000 cycles needs cycled specimens re-tested and refitted.
* Preconditioning (~10 cycles to the test maximum) for specimens and modules, because Mullins softening is
  concentrated in the first tens of cycles.
* `docs/13` lists: creep-recovery (hanging weights) at 15 % and 7 %; stress relaxation with the HX711 load
  cell; slow compression with squat and tall cylinders; planar tension (60 × 10 × 1.0 mm); Z and 45° strips;
  cycled strips (100, 1,000); life vs strain at 10/15/20 %, two strips per level.
* **None of these tests has been run.**

---

## 12. Buckling analysis and ANSYS methodology

Full procedure: `docs/14-ansys-bent-joint-buckling.md`; geometry: `results/ansys_buckling/geometry/*.step`
(A, B1, B2, H, K2, C, G at measured sizes; `geometry_index.json`). **Not yet run in ANSYS.**

Key settings (each is in `docs/14` with the CalculiX value beside it):

| Item | ANSYS setting |
|---|---|
| Units | mm, t, s, N, MPa |
| Material | NH µ = 6.996 MPa, **D1 = 2.86e-4 MPa⁻¹**; bound case MR C01 = 4.011 (C10 = 0) |
| Elements | SOLID187, mixed u-P (KEYOPT(6)=1), ≥ 3 through thickness (A 0.65, B1 0.44, B2 0.47, H 0.45, K2 0.33, C 0.31 mm); check at t/4 (<3 % change in λ) |
| Proximal | fixed support on the proximal collar (z 0–0.8) |
| Distal | rigid remote point at (0,0,9.15) on the distal collar, **free in all 6 DOF** (H/K: revolute joint at the pin; second case with 0.1–0.2 mm play) |
| Tendon | LINK180 tension-only, A 0.385 mm², E ≈ 39,000 MPa (EA/L ≈ 2,000 N/mm), (0,−d,0.8) → (0,−d,8.35) |
| Fingertip | remote force +y at (0,0,49.375) |
| Rest block | compression-only support / one-way spring 500 N/mm |
| Contact (C, E, F) | augmented Lagrange, normal stiffness factor 0.1–1, keep the 0.5 mm gap, pinball 1 mm |
| Static | large deflection on; full NR, line search; stabilisation off first (≤ 1 % energy if used) |
| Steps | bend to θ (0/30/60°) → hang W → 1 N reference tendon force |
| Eigenvalue buckling | linked, Keep Pre-Stress Load-Pattern = Yes, 6 modes; T_cr = λ × 1 N; classify modes (sway in x / twist / in-plane) |
| Post-buckling | imperfection = mode 1 × 0.02–0.1 mm (UPGEOM) or 1 % lateral force; tendon pulled by displacement (≤ 2 mm) or arc-length; peak T = buckling load |

Hand Euler estimates (straight strips, E = 20.98 MPa; CALCULATED): sideways sway / no-sway axial capacity
A 14.4 / 57.5 N, B1 14.1 / 56.3, B2 7.4 / 29.7, G 44.7 / 179 (in plane 12.7 / 50.9), C strap 4.8 / 19.1;
axial strip stress at sideways sway ≈ 0.8–1.2 MPa. Rig failures (9.9–24.4 N) fall between sway and no-sway.
Calibration cases to run first: **A at 30°, W 0.98 (rig twist at 9.9 N)** and **B2 at 30°, W 0 (squash
11.7 N)**.

One inconsistency inside `docs/14` to fix when it is next edited: it gives density 1.21e-9 t/mm³
("TPU 90A typical") whereas SUNLU publishes **1.23 g/cm³** (1.23e-9 t/mm³), which the rest of the project uses
(density only matters for transient or gravity runs).

---

## 13. Current design ranking and engineering conclusions

### 13.1 Type B ranking from the rig (all tests complete, PIP only)

| Rank | Module | Evidence | Weakness |
|---|---|---|---|
| **1** | **C — B4 rolling contact, deep** | only module to hold the 2 N target (2.94 N); no failure at 47 N; set ≤ 1°; T30 within +7 % over 10,000 cycles, rest unchanged; survived step 3 then 10,000 cycles | n = 1; FEA cannot yet reproduce its strain or its heavy-load behaviour; rig could not test 4.9 N |
| **2** | **H — pinned B5 t1.5, plates outside** | no failure to 45 N; set ≤ 3°; levelled at −15 % after an early drop | held only 0.98 N (did not lift off at 1.96 N); high tendon force; 18.1 mm wide finger |
| 3 | A — B5 t2.0 deep | good spring-back after a hold; matches FEA unloaded | buckled sideways (2 N once); twisted at 9.9 N; 17° set under loaded cycling |
| out | B (B5 t1.5 as built) | — | sideways buckling ≤ 0.49 N; squash 11.7 N; set 5–6°; −28 % at 7,000 |
| out | E, F (B8 knuckles) | — | sag at rest (−25°, −15°); buckled at 0.49 N; 20–47° set |
| out | G (B3 dual leaf) | — | held nothing; 19° set |
| out (redesign) | K (inset pinned) | — | PLA pin broke at the first fingertip load; pin binds (17.5° left) |

### 13.2 Engineering conclusions (with traceability)

1. **Sideways stability decides a Type B joint, not in-plane stiffness.** Evidence: step 2/3 failure modes
   (§8.2–8.3); in-plane tendon FEA shows A carries 22.7 N at 1.96 N in plane (§10.2) while the rig A buckled
   sideways at ~10 N; Euler sway estimates (§12). Guided designs (C lobes, H pin+plates) did not buckle.
2. **The FEA is right about what it models.** Unloaded pull to 30° of A, B within 5–13 % (free flexion) /
   0.99–1.24 (tendon model) once measured strips are used (§9.1). Blind spots: friction, out-of-plane
   buckling, viscoelasticity, the loaded lever (§9.2).
3. **Printed strip sizes matter more than the material model** (B −21/−27 % vs rescaled; material-only
   −0.1 %; tension-vs-compression model choice +13–14 %, mostly the E0 difference) (§4.4, §6.3).
4. **20 % strain is a conservative design limit for this TPU**, at least for C's strap (free-flexion model
   47.8 % at 60°, tendon model 46.3 %, yet 10,000 cycles unchanged) — with the caveat that C's modelled strain
   may be wrong (§11.1).
5. **Fatigue ranking by strain amplitude works within one design kind** (H1 < B1 < A1) (§11.1).
6. **Type A** (pin carries the squeeze) remained the report's "safer route" at the last print decision
   (`DECISION_SENTENCES` in `docs/report/narrative.py`); no Type A rig data exists to update that.

### 13.3 What the print-decision report recommended (as of its last rebuild)

Type A: A8 iteration 3 (8S) and A6 R60 (6S) to print; A3 not printed. Type B: B5 with the deep tendon and
best with a pin; round-2 bearings and the pinned hybrids printed for the rig. Report section 0.1/0.2 now
carry the calibrated and rig results; older rescaled tables are labelled SUPERSEDED.

---

## 14. Mistakes, corrections and retracted conclusions

Kept deliberately: they explain why some files and numbers must not be used.

| # | What was wrong | How found | Correction | Where recorded |
|---|---|---|---|---|
| 14.1 | **Reduced-order vs FEA gap quoted as 23.8 %** (A3) | compared two different spans | 9–20 % (clamp band) | `b8c9e18`, docs/05 |
| 14.2 | **"29×" ROM gap presented as general** | meander run used a joint axis ~2 mm off | specific to that run | docs/handover.md §4 |
| 14.3 | `*RIGID BODY` with an empty member set converged with all displacements zero, reported as success | Phase 3 deck checks | fixed; tests added | docs/08 |
| 14.4 | **H thickness/width entered swapped** (2.10 × 1.37) | geometry cross-check (`87ab15e`) | use 1.37 × 2.10 | `geometry_crosscheck_v1.md` |
| 14.5 | **K thickness/width entered swapped**; the experimental report's geometry table showed them unswapped | report reformat review | 1.73 × 1.00 (FEA already used it) | `380e71e` |
| 14.6 | **C contact faces missed**: `fea_round2.bearing_faces` and `bearing_pose` used the design gap `R2.GAP` = 0.3 mm for every module; the measured C is built with 0.5 mm, so lobe centres were 0.1 mm off (> 0.06 mm tolerance) and only **103/114** faces were found (now **604/613**). Lobes passed through each other. | tendon-model C runs plateaued at 11.3 N while the rig held 47 N | uses `info["bearing_gap"]` (`bfee10d`) | report §13; narrative C bullet |
| 14.7 | **C rolling-contact result withdrawn**: "19 % strain at 30°, 60 % at 60°, 18.4 N·mm at 60°, brackets the rig" came from the run with missing faces | 14.6 | withdrawn in both reports; corrected run (`PIP_calibrated/C_rolling_contact.json`) converged only to **14°** | narrative.py `c_rolling_bullet`, experiments report §10 |
| 14.8 | An earlier C bullet said C "cannot reach a useful PIP range" (free-flexion strain 20 % at 27°) | contradicted by the rig (64°, 10,000 cycles) | rewritten; FEA strain not trusted for C | `9d6434f` |
| 14.9 | **B "collapse matched step 3"** (B1 12.4 N, B2 11.1 N vs rig squash 11.7 N) | the first loaded tendon runs had **no rest block**: the finger hyperextended ~15° under W and folded | retracted; with the GAPUNI rest block B2 carries 0.49 N in plane; B1 at 0.98 N reaches its in-plane limit at lift-off (22.5 N) | `PIP_tendon_noblock/` kept as SUPERSEDED |
| 14.10 | **Rest-block gap element**: default stiffness 1e12 stalled the solve; then the stiffness was put in the wrong field of `*GAP` (block stopped engaging) | inspection of the stalled run | `*GAP` line `0., 0., -1., 0., 0., 500.` | `fea_tendon.py` |
| 14.11 | First tendon runs: contact penalty 10 × E/h made C's lobes chatter in step 1 | stalled increments | 1 × E/h (`TENDON_CONTACT_K`) | `fea_tendon.py` |
| 14.12 | **Missing step-3 results** claimed for H1, A1, B1, E, G | user explained step 3 ran on copy 2, step 5 on copy 1 | report corrected | `d7fffa0` |
| 14.13 | **Rig lever "4.2–5.5 mm"** quoted from selected points | this handover's recomputation (§9.2) | full table: 2.96–7.79 mm, scatter large; H1 ≈ design | this file |
| 14.14 | `results/iteration3/a6/build.json` field `"best"` = R45, but the **selected** A6 is R60 | — | not a bug, but do not read "best" as "selected" | §3.5 |
| 14.15 | B2 step-4 cell "10 min angle minus resting" overwritten with −1 | workbook diff | correct value 6° (0 − (−6)) | §8.4 |
| 14.16 | B1 step-5 by the strict rule stopped at 7,000, though the sheet says "survived" | summary script | reported as failed at 7,000 | `rig_steps_summary.md` |
| 14.17 | Two FEA unit tests error in this container (`ModuleNotFoundError: OCP.collections`) | pytest | pre-existing, environment (cadquery-ocp 7.9 vs project's OCP access layer); not caused by recent changes | §16 |
| 14.18 | Earlier tendon-pin and print issues: tab-pin shanks clipped at 10 mm (fixed); pulley sized for 15 mm instead of the 16 mm 625ZZ OD (fixed); tendon channel too big (bushings) | user feedback | fixed | §2.5 |
| 14.19 | The C rolling-contact run and the free-flexion C run both used a forced/absent contact; the statement "both models bracket the rig" is withdrawn with 14.7 | — | — | — |
| 14.20 | `docs/14` density 1.21 vs project 1.23 g/cm³ | this handover | fix on next edit of docs/14 | §12 |

---

## 15. Repository structure and important file references

### 15.1 Authority map — read these, in this order

| Priority | File | What it is | Status |
|---|---|---|---|
| 1 | `MASTER_HANDOVER.md` (this file) | consolidated memory | current |
| 2 | `docs/report/BARNES_experiments_report.pdf` (`scripts/build_experiments_report.py`) | material + rig tests, theory, results, section 13 review follow-up | **current** (22 pages) |
| 3 | `docs/report/BARNES_print_decision_report.pdf` (`docs/report/narrative.py`, `scripts/build_print_report.py`) | design decisions, Type A and B, sections 0–0.2 updated with calibrated + rig results | current for decisions; older tables marked SUPERSEDED inside |
| 4 | `results/rig_tests/rig_tests_typeB_version_1.xlsx` | **the rig data** (final, 2026-11-30) | MEASURED, authoritative |
| 5 | `results/material_tests/tension_tests_AB.xlsx`, `compression_test_C.xlsx`, `ansys/*` | material data | MEASURED |
| 6 | `src/barnes_ui/core/material/calibrated.py` | calibrated material | current default |
| 7 | `docs/13-tpu-viscoelastic-fatigue-tests.md` | test plan for recovery/fatigue/compression/anisotropy | not yet executed |
| 8 | `docs/14-ansys-bent-joint-buckling.md` + `results/ansys_buckling/geometry/` | ANSYS buckling procedure + STEP | not yet run |
| 9 | `docs/12-tpu-specimen-test-procedure.md` | how the tests were done; expected values at 21 MPa | procedure (some expectations superseded) |
| 10 | `print_ready/LABELS.md` | what every engraved code means | current |

### 15.2 Directory map

| Path | Contents |
|---|---|
| `src/barnes_ui/` | Desktop application (core = engineering, gui = Qt). Rule: core never imports gui (`tests/test_architecture.py`). |
| `src/barnes_ui/core/material/models.py` | Hyperelastic models (NH, MR, Ogden 1/2, **Yeoh** added 2026-11-30), `fit_uniaxial`, `provisional_tpu` |
| `src/barnes_ui/core/fea/deck.py` | CalculiX deck writer (Yeoh support added) |
| `tests/` | ~598 tests; `tests/test_material.py` 29 pass here |
| `TYPE B/build_finger_type_b.py`, `build_flexure_families.py`, `verify_type_b.py` | Type B geometry (55 variants, 38 checks), measured variants |
| `TYPE B/analysis/` | `fea_typeb.py` (flexion FEA, material selection), `fea_tendon.py` (joint+tendon), `REPORT.md` (round 1), `results/` (PIP, MCP, DIP, PIP_pinned, PIP_measured, **PIP_calibrated**, **PIP_tendon**, PIP_tendon_noblock [superseded], PIP_material_sensitivity, verify_E21, convergence) |
| `TYPE B/round2/` | round-2 builder, `fea_round2.py`, `fea_c_rolling.py`, `b5_pinned.py`, `b5_inset.py`, `TEST_PLAN.md`, `predictions.csv` (12 MPa), `fea/results/`, `print_gap05/` (0.5 mm-gap print versions), `deep_offset/`, `test_rig/` (rig CAD, specimens, `automated/` four-bar files + README) |
| `results/rig_tests/` | workbook(s), `calibrated_resolve.*`, `fea_measured_geometry.*`, `geometry_crosscheck_v1.md`, `rig_steps_summary.*`, `tendon_fea.*`, `fatigue_proxy.*`, `recovery_fit.*`, `media/` |
| `results/material_tests/` | workbooks, `ansys/` tables + APDL macro + `summary.csv`, `model_fits.*`, `compression_C1_C2_from_video.md` |
| `results/sunlu_rescale/` | `basis.json` (E 21.0, SD 2.9, density 1.23, servo 47 N), `headline_values.csv` (every older result at 18.1/21.0/23.9 MPa) |
| `results/ansys_buckling/geometry/` | STEP flex zones at measured sizes |
| `results/a3_*`, `a6`, `a8_*`, `iteration3/`, `tendon_routing/`, `tendon_pivot/`, `phase6/`, `selfcontact/` | Type A and application studies |
| `results/TPU_joint_parameter_ranges.xlsx`, `typeB_parameter_ranges.csv`, `docs/typeB_parameter_ranges.md` | parameter ranges per design (min/max/step) |
| `print_ready/` | labelled print files: `type_b_modules/`, `type_b_phalanges/`, `type_a/`, `specimens/`, `rig/`, `plates/`, `auto_rig/`; `LABELS.md` |
| `firmware/` | `fatigue_rig/` (positional servo, used), `fatigue_rig_continuous/`, `auto_rig_winch/` (CV rig, unused), `servo_hold_45/` |
| `tools/auto_rig/` | camera-based automated rig (built, **not used** by the user) |
| `docs/01–11` | feasibility, stack, solver comparison, architecture, plan, required inputs, risks, CalculiX install, phase-6 capabilities, tendon pivot, UI audit, tendon routing |
| `docs/handover.md` | **old** handover of 2026-10-29 (GUI state) — SUPERSEDED as a project summary by this file |
| `docs/branch_archive.md` | SHAs of branches merged and deleted on 2026-11-21 |
| `reference_parts/` | A3 STEP, generated meanders, iteration-3 hand STEP |

### 15.3 Scripts that regenerate the current results

| Script | Produces |
|---|---|
| `scripts/compare_calibrated.py` | `results/rig_tests/calibrated_resolve.*` |
| `scripts/refresh_calibration_blocks.py` | recompute calibration flags in saved runs |
| `scripts/summarise_rig_steps.py` | `rig_steps_summary.*` from the workbook (reads by label) |
| `scripts/compare_tendon.py` | `tendon_fea.*` |
| `scripts/fatigue_proxy.py` | `fatigue_proxy.*` |
| `scripts/recovery_fit.py` | `recovery_fit.*` |
| `scripts/fit_material_models.py` | `results/material_tests/model_fits.*` |
| `scripts/export_ansys_csv.py` | ANSYS tables + `summary.csv` (both D1 values) |
| `scripts/build_experiments_report.py` | experimental report PDF (+ figures in `docs/report/figures/experiments/`) |
| `scripts/build_print_report.py` | print-decision PDF |

FEA command patterns:
`python3 "TYPE B/analysis/fea_typeb.py" <variant> PIP --work W --out X.json [--pinned --pin-dy -0.65]`;
`python3 "TYPE B/analysis/fea_tendon.py" <variant> --offset deep|as-built --W 0.98 [--pinned --pin-dy -0.65] [--contact] --out X.json`;
`python3 "TYPE B/round2/fea_round2.py" <variant> --angle 30 [--offset deep]`. Material via `BARNES_MATERIAL`.
Memory: C contact runs need ~0.4 GB each but can spike; four C contact runs in parallel caused an OOM kill
(16 GB container) — run at most 3.

### 15.4 Git references for the most important states

| State | Commit |
|---|---|
| `main` (PR #1 merge) | `f4b58e3` |
| Measured E = 21 basis | `281e66e`, `808a401` |
| Calibrated material default | `afecddd` |
| Calibrated re-solve | `0739907` |
| Final rig workbook | `3a5ddce` |
| Experimental report reformatted | `380e71e` |
| Review follow-up part 1 (fits, tendon model, contact fix) | `bfee10d` |
| Review follow-up part 2 (results, fatigue, report §13) | `3f4ef17` |
| ANSYS procedure + STEP | `4a00132` |
| D1 note in summary.csv | `358491b` |

---

## 16. Current project status (2026-12-15)

| Area | Status |
|---|---|
| Application (phases 1–7) | built; not used for the recent work; GUI FEA path verified on A3 (Oct) |
| Material | calibrated NH from one copy per tension specimen; compression one fast run; no viscoelastic, planar, Z-direction, or confined data |
| Type B rig testing (PIP) | **complete** for the printed set (steps 1–5); n = 1–2; K discontinued |
| Type B FEA | calibrated + measured strips (free flexion, pinned); joint+tendon model with rest block for A, B1, B2, H, K2, C; round-2 bearing capacities still at the old rescaled basis |
| C modelling | contact bug fixed; loaded runs converge to W ≤ 0.98 N; ≥ 1.96 N stops at ~15 N; rolling-path run converges only to 14° |
| Fatigue / recovery | proxy + joint-level Prony fit done; material-level tests planned (`docs/13`), not run |
| Buckling | procedure + geometry ready (`docs/14`); **no ANSYS run yet** |
| Type A | designs selected and labelled (8S, 6S); **no test data in the repo** |
| Reports | experimental report (22 pp) and print-decision report current as of 2026-11-30/12-15 |
| Branch | `claude/modest-cray-kbb75b` 55 commits ahead of `main`; no open PR |
| Tests | `tests/test_material.py` 29 pass; some FEA/CAD tests error in this container (`OCP.collections` import, environment) |
| Environment | container rebuilt mid-session lost installed tools; no setup script saved (§6) |

---

## 17. Remaining work and technical dependencies

| # | Work | Depends on | Unblocks |
|---|---|---|---|
| R1 | Measure tendon offset on the assembled finger; rerun `fea_tendon.py` with it | user measurement (Q1) | trustworthy loaded predictions (§9.2) |
| R2 | ANSYS bent-joint buckling (eigen + post-buckling), A and B2 first | ANSYS access (Q19) | a model that predicts the dominant failure mode |
| R3 | Repeat copies: two more C, one more H (same spool), full step set | printing | statistics; confidence in the ranking |
| R4 | Material: remaining tension copies, a strip to 25–30 %, slow compression (+ squat/tall), planar, Z/45° | specimens, time | calibration range, compression model, anisotropy |
| R5 | Relaxation / creep-recovery tests → Prony fit → ANSYS transient spring-back | HX711 load cell or photo creep test | recovery prediction |
| R6 | Cycled-specimen tests (100, 1,000) and life vs strain (10/15/20 %) | four-bar strip adapter | material fatigue curve |
| R7 | C: converge W ≥ 1.96 N (augmented Lagrange in ANSYS, or finer contact control), get strap strain | R2 tooling | whether C's strain limit is real |
| R8 | K redesign (pin/plate strength) if K stays in scope | user decision (Q13) | slim finger option |
| R9 | MCP/DIP modules and a full finger test | user plan (Q16) | Type B as a finger, not a joint |
| R10 | Type A tests (8S, 6S) | user (Q15) | Type A vs Type B decision |
| R11 | Fix `docs/14` density (1.23) when next edited; commit the ν = 0.49 sensitivity JSON if wanted (regenerate) | — | consistency |
| R12 | Save an environment setup script (gmsh, cadquery, reportlab, openpyxl, calculix-ccx, libglu1-mesa…) | user approval | fresh containers ready |
| R13 | Merge to `main` (PR) | user decision (Q23) | — |

---

## 18. Unresolved questions and missing measurements (self-challenge)

What I am not sure of, or where the evidence is thin or conflicting.

### 18.1 Missing statistics

* Every rig number is a single reading on one copy (A, B, H have two copies but each did different
  destructive tests). No scatter can be quoted; the rankings rest on n = 1.
* Material E from one copy per specimen; the ±2.9 MPa is across four different specimens (two orientations,
  two thicknesses), not repeatability.
* Cycling checkpoints: one reading each; scatter (±60–100 g on 600–800 g) is comparable to the 20 % rule.

### 18.2 Values assumed rather than recorded

* Hanger masses (0 kg entered). ν (0.4995) and hence D1. Fingertip hole distance (44.8 mm, design). Tendon
  offset at the joint (design 3.40/1.93). Servo tension ceiling 47 N (old MG995 placeholder; the user now uses
  an OT5116M). Density (1.23 vs 1.21 in docs/14). The 2 N, 5°, 1,000-cycle and 20 % strain criteria.
* C's 0.5 mm gap (print-version design value; not seen measured in the workbook — "bearing gap" row blank).

### 18.3 Conflicting or unexplained results

* **Loaded lever discrepancy** (§9.2): rig needs 15–45 % less tendon than the model for A and C at some
  loads, while H1 sits near design. Not explained.
* **A1 step 4 vs step 5**: 1° set after 1,000 no-load cycles vs 10° after 1,000 loaded cycles. Likely the
  fingertip load (creep under load), or read immediately vs after 10 min — unconfirmed.
* **A1 200 g step 2**: T30 (10.57 N) below lift-off (13.2 N) and T60 16.2 N.
* **C step 2**: 300 g needed only +0.9 N over 200 g (25.6 vs 24.7 N); lever implied 3.7 mm at 200 g vs 4.5 at
  100 g.
* **C strain vs survival**: modelled 43–48 % at 60° yet no change in 10,000 cycles.
* **H unloaded**: rig 1.9–2.4× the model; attributed to friction without measurement.
* **G**: measured leaves predict 2× the rig's force; measurement suspected.
* **H1 vs H2** step-2 lift-off at 0.98 N differ by 42 % (14.84 vs 10.43 N) on nominally identical parts.
* **E/F** rest angles −25° and −15° before testing: as-printed sag or assembly preload?

### 18.4 Incomplete calculations / models

* No out-of-plane FEA at all (the dominant failure). No friction in any model. Tendon as a straight chord.
* C: heavy-load runs unresolved; rolling-path run to 14° only; free-flexion strain not physical.
* Round-2 bearing capacities still the old 12 MPa runs × 1.75 (and B4/B8 at 60° unresolved).
* Type A values at 12/13/19.3 MPa scaled to 21 MPa (A8 run at 19.3 MPa was scaled by 21/19.3).
* MCP and DIP not tested; MCP round-1 winners only 0.67–1.10× the return gate at 21 MPa.
* Viscoelastic material model absent; life curve has two points.

### 18.5 Missing acceptance criteria

* No user-specified fingertip force, range of motion, life, speed or finger-width limit. The criteria in
  §1.3 are project choices. No criterion yet for recovery time (e.g. "back within X° in Y s").

### 18.6 Unclear decisions

* Whether Type A or Type B is the main path now (the print report still calls Type A "safer"; all recent
  testing was Type B).
* Whether K is abandoned or to be redesigned.
* Whether the 18.1 mm-wide H is acceptable in the hand.
* Whether `tools/auto_rig/` (camera rig) has any future use.

---

## 19. Specific questions for the user

Each: what is uncertain · where it came up · why it matters · what exactly is needed.

1. **Tendon position at the PIP.** Uncertain: the real tendon offset from the joint centre. Where: §9.2 lever
   table (rig 2.96–7.79 mm vs design 2.75/3.40). Why: every loaded prediction and the fingertip-force
   ranking depend on it. Need: for A, C and H (one copy each, assembled, tendon taut at 0°), the distance in
   mm from the tendon line to the PIP joint centre (A, C) or pin axis (H), measured at the proximal and the
   distal collar faces; and which adapter (ADP-D/ADP-S) and whether tendon bushings were fitted on each copy.
2. **Hanger masses.** Uncertain: Setup sheet says 0 kg for both hangers. Where: workbook Setup. Why: adds an
   unknown constant to every T and W (could be 0.1–0.2 N; large at 50 g loads). Need: mass in g of the tendon
   hanger and of the fingertip hanger (with hook/cord).
3. **Fingertip hook distance.** Uncertain: 44.8 mm is the CAD value. Where: model and lever back-calculation.
   Why: W enters as W × L. Need: measured distance from the PIP joint centre (A, C) and from the H pin to the
   44.8 mm hole on the assembled finger.
4. **Step 4 vs step 5 for A1.** Uncertain: why 1° set after step-4's 1,000 cycles but 10° in step 5 at 1,000.
   Where: §8.4/§8.5. Why: decides whether A takes a set under load (design implication) or it is a reading
   artefact. Need: (a) were the step-4 1,000 cycles run on A1 itself, before step 5, with no fingertip
   weight? (b) were step-5 rest angles read immediately after stopping or after a wait (how long)?
5. **Four-bar operating data.** Uncertain: cycle rate, dwell, actual angle range, ground-link length. Where:
   §7.2 (not recorded). Why: TPU is viscoelastic; rate and dwell change heating, creep and the measured
   drift. Need: cycles per minute, whether it dwelt at the ends, the measured min/max angle, and the
   ground-link length in mm.
6. **Servo force ceiling.** Uncertain: 47 N was the MG995 half-stall placeholder. Where: requirements,
   docs/11, round-2 capacities. Why: sets which designs are "strong enough". Need: the OT5116M model's stall
   torque and the spool/horn radius the hand will use (or the maximum tendon tension you want designs rated
   to).
7. **C bearing gap and strap.** Uncertain: whether 0.5 mm gap and 0.93 × 1.87 mm strap were measured (gap row
   blank). Where: §3.3, contact model. Why: the contact model is sensitive to the gap (this caused the bug).
   Need: feeler-gauge gap between the lobes at 0° and the strap thickness/width at mid-length.
8. **A2 sizes.** A2 was entered identical to A1 (1.97 × 1.97 at all three points). Was A2 measured separately?
9. **G sizes.** Please re-measure G's leaves (thickness and width at three points); 1.83 × 3.43 gives a
   prediction twice the rig.
10. **H at 50 g without the rest block, and "did not reach 0" at 200 g.** Why was the block not used, and at
    200 g did the adapter fail to lift at all (how much tendon weight was reached), and was there rubbing or
    a bind at the pin/plates?
11. **A1 at 200 g** (lift-off 13.2, T30 10.57, T60 16.2 N): please confirm the order and values.
12. **C at 300 g** (T30 25.64 vs 24.70 at 200 g): please confirm; was the rig at its limit or did something
    else change (e.g. the line slipping, block contact)?
13. **K failure.** Which part broke (printed PLA hinge pin, the plate, or the module tab)? Is K worth a
    redesign (e.g. steel Ø2 pin, thicker plate), or should it be dropped?
14. **Functional requirements.** What fingertip force, PIP range, cycle life and maximum finger width does
    the hand need? The 2 N / 1,000 cycles / 5° / 20 % criteria were set by me.
15. **Type A.** Were the iteration-3 A8 (8S) and A6 (6S) parts printed or tested? Is Type A still in scope?
16. **MCP/DIP and full finger.** Do you plan to test M and D modules or a complete Type B finger, and with
    which design?
17. **Repeat prints.** Can you print two more C-P and one more H-P from the same spool (and note the spool,
    nozzle and print settings)?
18. **Material tests.** Are E1-2/E1-3/E2-2/E2-3 and F1-2…F2-3 still untested and available? Can you run a
    relaxation test with the HX711 load cell? Can you make a confined-compression sleeve?
19. **ANSYS.** Which ANSYS version and licence (student/academic limits on nodes matter at t/3 meshing)?
    Mechanical (Workbench) or APDL?
20. **Temperature.** All tests were at 29 °C. Can future tests be at a stated, controlled temperature?
21. **Publication target.** Which venue (from the EMBC/BioRob/ICORR/ASME JMR/HardwareX discussion) and
    deadline, if any — it sets what statistics are needed.
22. **`main` branch.** Should the 55 commits on `claude/modest-cray-kbb75b` be merged to `main` (PR)?
23. **Tendon line.** Confirm the line (0.7 mm braided PE/Dyneema?) and whether it stretched or slipped at the
    anchor during 10,000 cycles.
24. **Step-5 fingertip weights.** Confirm the weights actually hung: C 150 g, A1 100 g, H1 50 g, B1 25 g.

---

## 20. Prioritised next steps

1. **Get answers to Q1–Q3 and Q7** (tendon offset, hanger masses, hook distance, C gap). Rerun
   `fea_tendon.py` for A, H, C with the measured offset and the hanger masses added to W and T; re-run
   `compare_tendon.py`. This is cheap and closes or sharpens the main model–rig discrepancy.
2. **Run the ANSYS buckling calibration cases** (`docs/14` §8): A at 30°, W 0.98 (target: twist ~9.9 N) and
   B2 at 30°, W 0 (target: squash ~11.7 N). If they land, run the matrix; this is the only model that can
   address the dominant failure mode.
3. **Repeat prints and tests of C (×2) and H (×1)**, all five steps, two or three readings per cycling
   checkpoint, hanger masses entered, rest block always used, cycle rate recorded.
4. **Material**: test the remaining tension copies (to get real repeatability), one strip to 25–30 %, slow
   compression with squat and tall cylinders, then refit (`scripts/fit_material_models.py`). Then the
   relaxation test (HX711) → Prony fit for ANSYS recovery runs.
5. **C contact model at heavy loads** (ANSYS augmented Lagrange or CalculiX with finer contact control), to
   get C's strap strain and its ≥ 1.96 N behaviour.
6. Decide Type A vs Type B direction and K's future (Q13–Q16); then MCP/DIP/full-finger work.
7. Housekeeping: fix docs/14 density; save an environment setup script; decide on merging to `main`.

---

## 21. Instructions for the next Claude session

**What we are building.** A tendon-driven prosthetic index finger with 3D-printed SUNLU TPU 90A joints.
Type B (the TPU module is the joint) has been designed, simulated and rig-tested at the PIP; Type A (PLA pin
+ TPU spring) is designed but has no test data here. The user prints and tests; you design, simulate,
analyse, report.

**Why.** To choose a joint that bends under the servo's tendon pull, springs back, holds fingertip load, and
lasts — with every number traceable (the repository's core rule: no invented material data, provenance on
everything, convergence ≠ validity).

**What has been accomplished.** Material measured and a calibrated Neo-Hookean fitted (µ0 6.996 MPa,
E0 20.98, valid to 14.5 %); Type B rig campaign complete; FEA re-solved at measured geometry; a joint +
phalanges + tendon model with a rest block; tension/compression model comparison; fatigue proxy; recovery fit;
test plan for the missing material behaviour (docs/13); ANSYS buckling procedure (docs/14); two PDF reports.

**Current conclusions (trust these).**
* Rig ranking: **C first, H second, A third**; B, E, F, G out; K discontinued (§13.1).
* Sideways stability, not in-plane stiffness, decides Type B joints.
* Free-flexion pull to 30° is predicted within ~5–25 % for A/B at measured sizes (§9.1).
* Material model form matters little (≤ ~15 %, mostly E0); printed sizes matter a lot.
* 20 % strain is conservative for C's strap on the evidence of 10,000 cycles.

**Treat as outdated or withdrawn — do not quote as current.**
* Anything at "12 MPa" or "rescaled × 21/12" for the printed modules (superseded by `calibrated_resolve`).
* The C rolling-contact numbers 19 % / 60 % / 18.4 N·mm (withdrawn, §14.7) and "C cannot reach a useful
  range" (withdrawn, §14.8).
* "B collapse matches step 3" (retracted, §14.9); everything in `TYPE B/analysis/results/PIP_tendon_noblock/`.
* "Rig lever 4.2–5.5 mm" as a clean number (§14.13; use the full table in §9.2).
* The fixed-lever fingertip formula as a prediction (superseded by `fea_tendon.py`).
* `docs/handover.md` as a project summary (it is the Oct-29 GUI handover).
* Earlier workbook versions; `docs/12` "what to expect" values (superseded by measured results).

**Inspect first.** This file → `docs/report/BARNES_experiments_report.pdf` (§13 especially) →
`results/rig_tests/rig_tests_typeB_version_1.xlsx` → `results/rig_tests/{calibrated_resolve,tendon_fea,
rig_steps_summary,fatigue_proxy,recovery_fit}.md` → `src/barnes_ui/core/material/calibrated.py` →
`TYPE B/analysis/fea_tendon.py` → `docs/13`, `docs/14`.

**Environment set-up in a fresh container** (verified working in this session):
```
apt-get install -y calculix-ccx libglu1-mesa libxcursor1 libxinerama1 libxft2
pip install gmsh cadquery reportlab openpyxl
```
Then `python3 -c "import gmsh, cadquery"` and `which ccx`. Run FEA from `TYPE B/analysis` (scripts put the
repo and `TYPE B` on `sys.path`). Keep at most 3 C contact runs in parallel (OOM at 4 on 16 GB).

**Working conventions the user expects.**
* Develop on `claude/modest-cray-kbb75b`; commit with the two trailers in the header table; push after each
  milestone; no PR unless asked; no model identifiers in repository files; the user's email is private.
* Send deliverables (PDFs, files) in chat; report outcomes honestly, including failures and retractions.
* The user writes informally and quickly; check numbers against the workbook rather than assuming what was
  meant (e.g. step 3/5 copy swap, t/w swaps).
* Units mm, N, MPa; angles in degrees; strains engineering unless stated.

**What to prioritise.** §20 items 1–3: measured tendon offset → rerun tendon model; ANSYS calibration cases;
repeat C/H prints.

**What must not be repeated.**
* Do not quote superseded or withdrawn numbers (list above).
* Do not run bearing/contact models with `R2.GAP` hard-coded — always the module's own gap
  (`info["bearing_gap"]`).
* Do not run loaded tendon cases without the rest block.
* Do not hold the distal body in plane when the question is buckling.
* Do not report a solver stop as a failure load without saying so ("stopped converging").
* Do not invent material parameters or fill missing measurements with guesses; ask (§19).
* Do not run four C contact jobs at once.

---

## Appendix A — Master parameter provenance table

| Parameter | Value | Unit | Provenance | Source |
|---|---|---|---|---|
| Filament | SUNLU TPU 90A, 1.75 mm | — | MEASURED (identified) | `964f38f` |
| Density | 1.23 | g/cm³ | ASSUMED (datasheet) | `results/sunlu_rescale/basis.json` |
| E edge (E1-1+E2-1, 2–10 %) | 20.96 | MPa | CALCULATED from MEASURED | `ansys/summary.csv` |
| E flat | 21.86 | MPa | CALCULATED | same |
| E compression C1 | 28.63 | MPa | MEASURED (one fast run) | same |
| E bracket | 18.1–23.9 (±2.9) | MPa | CALCULATED | `basis.json` |
| E provisional (old) | 12.0 | MPa | ASSUMED, SUPERSEDED | — |
| C10 / µ0 / E0 (calibrated) | 3.498 / 6.996 / 20.98 | MPa | FITTED / CALCULATED | `calibrated.py` |
| ν | 0.4995 | — | ASSUMED | `calibrated.py` |
| D1 | 2.86e-4 (0.00573 at ν 0.49) | MPa⁻¹ | CALCULATED from ASSUMED ν | §4.3 |
| Calibration range | 0–14.5 | % | MEASURED | fit |
| MR (tension+compression) C01 | 4.011 | MPa | FITTED | `model_fits.json` |
| Test temperature | 29 | °C | MEASURED | workbooks |
| PIP flex length / collar | 7.55 / 0.8 | mm | ASSUMED (design) | builder |
| Tendon offset deep / as built | 3.40 / 1.93 | mm | ASSUMED (design); rig suggests larger (UNVERIFIED) | builder, §9.2 |
| H / K pin offset | 0.65 / 0.80 palmar | mm | ASSUMED (design) | `b5_pinned.py`, `b5_inset.py` |
| Fingertip hook distance | 44.8 | mm | ASSUMED (design) | docs/12 |
| Measured strips | see §3.3 | mm | MEASURED (H, K swapped back) | workbook |
| Pulley friction | 4.25 | % | MEASURED | workbook Setup |
| Hanger masses | 0 (entered) | kg | UNVERIFIED | workbook Setup |
| Servo tension ceiling | 47 | N | ASSUMED (MG995 placeholder) | `basis.json` |
| Tendon line | 0.7 braided | mm | MEASURED? (bushing bore 1.1 designed for it) | §2.5 |
| Four-bar links | crank 30.0, coupler 106.0, rocker 43.2 | mm | MEASURED (CAD) | automated README |
| Rig T30 (step 1) | §8.1 | N | MEASURED | workbook |
| FEA pull to 30° (calibrated) | §6.3 | N | SIMULATED | `calibrated_resolve.md` |
| Tendon-model T30 / lift-off | §9.2, §10.2 | N | SIMULATED | `tendon_fea.md` |
| Effective rig lever | §9.2 | mm | CALCULATED from MEASURED | this file |
| Life exponent b | 7.4 | — | FITTED (2 points) | `fatigue_proxy.json` |
| Euler sideways capacities | §12 | N | CALCULATED | `docs/14` §9 |
| Tendon spring / rest-block stiffness | 2,000 / 500 | N/mm | ASSUMED (model) | `fea_tendon.py` |
| Contact penalty | 1 × E/h (tendon, bearings), 10 × E/h (A8, round 2 default) | MPa/mm | ASSUMED | scripts |
| Root exclusion for strain | 0.4 | mm | ASSUMED | `fea_typeb.py` |
| Strain design limit | 20 | % | ASSUMED | method |
| A3 FEA stiffness | 6.10327 (12 MPa) / 10.68 (21 MPa) | N·mm/rad | SIMULATED / CALCULATED | `results/a3_mesh_study`, headline values |
| A8 it3 torque at 90° | 1.24 (12 MPa) ≈ 2.17 (21 MPa) | N·mm | SIMULATED / CALCULATED | report §3.5 |
| A6 it3 R60 mean torque | 5.28 (13 MPa) | N·mm | SIMULATED (elastica) | `results/iteration3/a6/sweep.json` |

---

## Appendix B — Consistency check performed on this file

Checked before committing (2026-12-15):

1. **Superseded values are labelled.** Rescaled 12 MPa→21 MPa pulls appear only in the "rescaled → calibrated"
   column and §3.4 tables marked SUPERSEDED/old basis; the withdrawn C rolling numbers appear only in §14 and
   §21's "do not quote" list; no-rest-block B collapse appears only in §14.9 and §21.
2. **Numbers re-read from the repository**, not from memory: rig values from `rig_steps_summary.json` and the
   workbook; calibrated pulls from `calibrated_resolve.md`; tendon results from `tendon_fea.md`; fits from
   `model_fits.md`; fatigue and recovery from their `.md` files; material from `ansys/summary.csv`; round-2
   and Type A from `headline_values.csv`, `PIP_pinned/summary.json`, `iteration3/a6/sweep.json`.
3. **Recomputed here**: mean/SD of the four tension E values (21.57, 2.86); effective levers r = W·44.8/T
   (all entries of §9.2); D1 for both ν.
4. **Known conflicts left visible, not resolved**: loaded lever discrepancy; A1 step 4 vs 5; A1 and C step-2
   anomalies; C strain vs survival; G measurement; density 1.21 (docs/14) vs 1.23 (project).
5. **Corrections made while writing**: A6 iteration-3 numbers taken from `sweep.json` (R60: 11.8 % strain,
   5.28 / 13.3 N·mm at 13 MPa); the rig-lever simplification of the previous session flagged (§14.13).
6. **Every major conclusion has its evidence pointer** (§13.2 lists the sections and files for each).
7. **Not verifiable from the repository**: Type A print/test status, cycle rate, hanger masses, tendon
   position, servo force, functional requirements — all listed as questions in §19.
