# TPU tests for recovery, fatigue and a better material model

Part of the response to the review of the experimental report. The joints are now analysed
with a hyperelastic model fitted to one tension test per specimen (docs/12). Three things that
model cannot do, and the tests that fix each:

| Gap | Why it matters | Test (section) |
|---|---|---|
| Time: creep, relaxation, recovery | spring-back time, set after a hold, rate effects | 1. Creep-recovery and stress relaxation on strips |
| Compression and shear | half of every bent strip is in compression; a tension-only fit is ~18 % soft there | 2. Slow compression, planar (pure-shear) tension |
| Print direction | strips bend across their layers; only in-layer directions were tested | 3. Specimens loaded across the layers |
| Cycling: softening, set, life | life of the joint; property drift after 100 and 1,000 cycles | 4. Preconditioning, cycled specimens, life against strain |

All specimens: same spool, presets and drying as the joints (docs/12, section 1). Test at one
temperature and write it down (the first campaign ran at 29 °C).

## 1. Creep-recovery and stress relaxation (gives the Prony series)

A neo-Hookean (or any hyperelastic) model is purely elastic: it springs back instantly and
completely. The rig's step 4 shows the joints recover 60-90 % within seconds and the rest over
minutes, and that cycling moves recovery towards the slow side
(`results/rig_tests/recovery_fit.md`). To model this the material needs a viscoelastic
(Prony series) part, fitted to time data on strips.

**1a. Creep-recovery (hanging weights, the docs/12 tension rig).** Edge strips E1 and E2.
Precondition (section 4a). Hang the load for about 15 % strain (docs/12 table) **at once**
(lower it in about 1 s), then read the mark gap at 1, 3, 10, 30, 60, 180, 600 and 1,800 s
(photos from a fixed phone, with a ruler in the plane of the marks). Lift the load off at
1,800 s and read the gap at the same times again. Repeat at about 7 % strain. Two copies each.
Gives the creep compliance J(t) and the recovery curve.

**1b. Stress relaxation (better: what ANSYS fits directly).** Clamp the strip between a fixed
grip and the HX711 load cell used by the automated rig (`tools/auto_rig/`, 1-5 kg cell),
stretch it to 15 % in about 1 s with a screw or a slotted block, hold the length, and log the
force at 10 Hz for 30 min. Repeat at 7 %. Gives the relaxation modulus G(t)/G0 directly.

**Fitting.** ANSYS: Engineering Data → Viscoelastic → Prony Shear Relaxation, curve-fit the
normalised G(t) (from 1b, or 1a converted by interconversion), 3-4 terms with τ spread from
0.3 s to 1,000 s, combined with the hyperelastic model; add density (1.21 g/cm³ for TPU 90A,
check the spool) and, for a transient spring-back run, the model itself provides the damping.
CalculiX has no hyper-viscoelastic material, so recovery runs go to ANSYS (or Abaqus).

## 2. Compression and shear (for a model valid on both sides of the strip)

**2a. Slow compression.** The one usable run (C1) was loaded fast, which stiffens TPU, and a
10 × 10 mm cylinder has end friction. Repeat on three cylinders with held 0.2 mm steps and 30 s
reads (docs/12, section 4), ends greased, and add two **squat discs (Ø20 × 5 mm)** and two
**tall cylinders (Ø10 × 20 mm)**: if the squat discs read much stiffer, the difference is end
friction, not the material.

**2b. Planar tension (pure shear).** A wide, short strip: 60 mm wide, 10 mm between grips,
1.0 mm thick, printed on edge like the joint strips; grips clamped across the full width so the
strip cannot narrow. Load in steps as in docs/12 tension, reading the gap between two marks at
mid-width. Gives the third deformation mode; with uniaxial tension and compression it lets a
Yeoh or Ogden fit be trusted in bending.

**Fitting.** `scripts/fit_material_models.py` (add the planar data as a third data set):
Mooney-Rivlin, Yeoh, Ogden N = 1-2, checked for stability over −35 to +60 %. On the present
data the tension + compression fits cannot match both (compression reads 35 % stiffer than
tension), and the 3rd-order Yeoh fit is unstable inside the range: the new compression data
must settle whether the 35 % is the material or the test.

## 3. Print direction

The joint strips are printed standing on edge and bend about an axis across their layers:
the tensile strain on the strip surface runs **along** the printed lines in the layer, which the
edge strips (E1, E2) test, but the layer bonds carry the shear and any peel. Add:

* **Z strips:** tension strips printed standing **upright** (long axis vertical, 6 × 1.0 mm
  section, 70 mm tall with a brim), so the load crosses every layer bond. Two copies. Expect
  lower stiffness and much lower strength; record where they break.
* **45° strips** printed on edge with the infill at 45°, two copies, for in-plane anisotropy.

If Z reads more than 15 % below edge, the strips need a transversely isotropic model (ANSYS:
anisotropic hyperelastic) or at least a check of the layer-bond stress at the strip roots.

## 4. Cycling: preconditioning, cycled specimens, life against strain

**4a. Preconditioning (Mullins).** TPU softens most over its first 5-20 cycles to a new
maximum strain. Before every material test, cycle the specimen 10 times to its test maximum
(by hand, 2-3 s per cycle), rest 5 min, then test. Precondition the rig modules the same way
(10 cycles to 60°) before step 1, so the rig and the material data describe the same,
preconditioned material.

**4b. Cycled specimens.** Cycle tension strips on the four-bar rig (a strip-holding adapter in
place of the finger: one end on the rocker, one fixed) to 15 % strain for 100 and 1,000 cycles,
then repeat the docs/12 tension test and test 1a on them. Refit after each stage. This gives
the property drift (softening, set) that the joints show after cycling.

**4c. Life against strain.** The fatigue proxy (`scripts/fatigue_proxy.py`) ranks designs by
the peak strain (and strain energy density) amplitude of each cycle, from the joint + tendon
FEA at the cycling load. To turn the ranking into a life estimate, cycle strips at three strain
amplitudes (about 10, 15 and 20 %) to a stop rule (stiffness change of 20 %, a visible crack, or
10,000 cycles), two strips per level, and fit N = N0 (ε / ε0)^−b. The four joints cycled so
far give a first estimate on the joint level (in the experimental report).
