# Type A spring tests

How to print and test the two Type A springs for the iteration 3 index PIP: the A6 sliding leaf
(**6S**) and the A8 meander strip (**8S**). Record in
[`results/rig_tests/rig_tests_typeA.xlsx`](../results/rig_tests/rig_tests_typeA.xlsx).

## 1. The short version

1. Print one of each first: **6S-1 and 8S-1**.
2. Do the size check and Tests 1, 2 and 3 on them (about an hour each, plus one 10-minute wait).
3. Cycle a spring (Test 4), and print its second copy, only if it opens the finger in Test 3.

**Expect the 8S to fail Test 3.** At E = 21 MPa it gives 0.58 N·mm at 30°. With the finger
horizontal and palm down, a middle phalanx (3.4 g) and a 4 g fingertip pull the joint closed
with about 1.3 N·mm there. The prediction is that 8S leaves the finger hanging about 47° bent, and
6S about 6° bent. Both masses are placeholders (CAD volume, and a guess for the fingertip),
so weigh yours first: the workbook updates the prediction.

## 2. Which tests, and why

In Type B the TPU is the joint, so it had to survive the tendon's squeeze. In Type A the pin takes
the squeeze and the TPU only has to open the finger. The tests follow from that.

| Test | Question it answers | Why it is necessary |
|---|---|---|
| Size and fit check | Is the part what was simulated? | Torque follows printed size: 0.1 mm on the 6S leaf changes it by about 10 %. In Type B, printed sizes explained more of the error than the material did |
| 1. Pin friction (once per set of bones) | Does the bare joint swing freely? | The 8S gives only about 0.6 N·mm at 30°. Without this, a tight pin looks like a weak spring |
| 2. Torque against angle | How hard does the spring push, and does it reach 90° undamaged? | This is the spring's whole job. It is also the only check on the models: no Type A part has been measured yet |
| 3. Opening and spring-back | Does it open a real finger, and still do so after a long grip? | Enough torque on paper is not the same as opening against weight and friction. TPU also creeps, and the Type B joints kept up to 47° of set |
| 4. 1,000 cycles | Does it last? | Of the four Type B joints cycled, one failed by 1,000 cycles and another by 7,000 |

### Left out on purpose

| Type B test or part | Why it is not needed here |
|---|---|
| Step 1, closing curve with a tendon | Test 2 replaces it. Hanging the mass directly on the phalanx avoids friction in the pulley and tendon path, which could swamp the few grams that 8S needs |
| Step 2, fingertip force held | In Type A this is set by the tendon lever, the motor and the pin, not by the spring. The spring only takes a small share of the pull, which the workbook works out from Test 2 |
| Step 3, where it gives way | The pin carries the compression, so the TPU cannot buckle under the tendon. At 47 N a 3 mm pin sees about 3.3 MPa of shear, which is low even for PLA. **Exception:** if you use a printed pin, print it lying flat; one printed standing up can split between layers |
| New material tests | Same filament as the E = 21 MPa tests. **Exception:** on a new spool, repeat one E1 strip |
| 10,000 cycles | Only for the final design. It also needs a four-bar adapter for these bones, which does not exist yet |
| 8F and 6F | 8F is weaker than 8S (1.54 against 2.16 N·mm at 90°), and 8S is already too weak. 6F has almost the same torque as 6S up to 87°, then hits its stop. Print 8F only if 8S cracks |

## 3. Printing

| Part | File (`print_ready/type_a/`) | Orientation | Supports |
|---|---|---|---|
| 6S-1 (three pieces) | `6S-1_A6_it3_R60_t3.2_w6_tr19.stl` | Leaf body and guide body on their side, thumb side down; lid flat, top down | Under the leaf's arch and the guide's free end; none in the channel |
| 8S-1 | `8S-1_A8_it3_2turn_w1.2_h1.8_s0.75_a5.5_collared.stl` | On its back: strip down, ring openings up | A little under the ring feet; none inside the rings |
| Index proximal and middle phalanx, one spare set | your iteration 3 CAD | as you print them now | PLA. The proximal one gets glued to a stick |

TPU: SUNLU 90A, dried, 100 % infill, 0.4 mm lines, 0.2 mm layers: the same settings as the test
strips and Type B. Assemble 6S by laying the T-head in the channel and pressing the lid on.

**Size and fit check (every spring).** Measure at three points: leaf thickness and width (6S,
3.2 × 6.0 mm), or strip height and width (8S, 1.8 × 1.2 mm). Reprint if either is more than 10 % out.
Both rings must clip on and not turn by hand. The 6S slider must run its full 19 mm.

![Where to measure each spring, and how the rings fit](figures/type_a_tests/1_size_and_fit.png)

## 4. Setup

The Type B rig base does not fit: its post takes a Type B tab, and these bones end in a ball.
The iteration 3 middle phalanx also has no tendon hole in the CAD. So the mass hangs from the DIP pin hole.

**You need:**

* a straight stick about 10 × 10 × 100 mm, hot glue and a zip tie;
* an M3 bolt or 3 mm steel rod for the PIP, and a thin rod about 25 mm long for the DIP hole;
* thread, and a very light cup (under 1 g for 8S: folded foil works);
* a syringe of water as the weights (1 mL = 1 g), and a scale that reads 0.1 g;
* a clamp, and a phone on a stand level with the joint, square to its side.

**Steps:**

1. Glue the **palm side** of the spare proximal phalanx to the stick, and add the zip tie round its
   neck. Stop the stick and the glue **24 mm from the ball centre** (15 mm short of the PIP
   pin), or the finger cannot close to 90°. Keep the glue under the stick, clear of the rings.
2. Pin the middle phalanx on. Put the thin rod through the DIP hole and loop the thread over both ends.
3. Weigh the middle phalanx and your fingertip (sensor included). Enter them in **Setup**.
4. After Test 1, clip the spring on and draw a pen line across each ring onto the bone. It shows if a ring slips.

![Mounting the finger in four steps](figures/type_a_tests/2_mounting.png)

**Reading the angle.** Flexion is the angle between the two phalanges, 0° when straight. Take a
side photo and measure it there (about ±2°). **Never go past 95°**: the 6S slider hits its stop at about 98°.

## 5. The tests

### Test 1: pin friction (bones only, once)

![Test 1: finger hanging straight down, bent to 30° and released](figures/type_a_tests/3_test1_pin_friction.png)

1. No spring, no cup. Clamp the stick so the finger points **straight down**.
2. Bend the joint to about 30°, let go gently, and read the angle where it stops. Do it three times.

**Pass:** average of 10° or less. If not, ease the hole or change the pin, then repeat.

### Test 2: torque against angle

![Test 2: the 45° setup, the phone position and the joint at 0, 30, 60 and 90°](figures/type_a_tests/4_test2_torque_angle.png)

1. Clip the spring on. Bend it to 90° and back **10 times**, then wait 5 minutes. TPU softens most in
   its first few cycles; this gets that out of the way.
2. Clamp the stick so the finger points **45° up, palm down**. Hang the empty cup.
3. Add the masses in the workbook one at a time. Wait 10 s, then read the angle. Stop at 90°.
4. Take them off in the same steps, reading again.
5. Look for cracks (8S: where the strip meets the rings; 6S: leaf root and T-head), rubbing, and
   pen lines that no longer match.

| Expected torque (N·mm, E = 21 MPa, no friction) | 30° | 60° | 90° | Added mass to reach 90° |
|---|---|---|---|---|
| 6S | 6.3 | 9.6 | 12.0 | about 79 g |
| 8S | 0.58 | 1.34 | 2.16 | about 13 g |

**Pass:** reaches 90° with no crack, rubbing or slip. The workbook averages the loading and unloading
angles, so most of the friction cancels. Measured ÷ predicted between 0.75 and 1.25 means the
model can be used for the next version; it is not a pass or fail for the spring. A large gap between loading and
unloading on 6S means the slider is dragging.

### Test 3: opening and spring-back

![Test 3: the four steps, and the results expected for 6S and 8S](figures/type_a_tests/5_test3_opening.png)

1. Clamp the stick **horizontal, palm down**. This is the worst case: all the weight pulls the finger closed.
2. Hang the dummy fingertip. The Setup sheet gives its mass, cup included (5.2 g for the placeholders).
3. Bend to 90°, let go, and read after 10 s. This is the **opening angle**.
4. Hold at 90° for 60 s and let go. Read at 1 s, 10 s (from a video) and 10 min.

**Pass:** opening angle of 10° or less, and the 10-minute angle within 5° of it.
The 10° is a new limit that I chose: Type B never had one. Change it in Setup if the hand needs something else.

### Test 4: 1,000 cycles (copy 1, only after passing Test 3)

![Test 4: one cycle, when to check, and where cracks would start](figures/type_a_tests/6_test4_cycles.png)

1. Tape a **7.8 mm spacer** to the end of the stick. The middle phalanx meets it at 90°. Take it off for the Test 2 checks.
2. In the Test 2 pose, find the mass that brings the joint to 60°, three times. Read the opening angle as in Test 3.
3. Bend by hand from 0 to 90° and let the spring return it, about one cycle every 2 s (about 35 minutes in all).
4. Stop at 100 and 1,000 cycles. Wait 5 minutes, then repeat step 2 and check for cracks and ring slip.

**Pass:** no crack, torque at 60° within 20 % of the start, opening angle within 5° of the start.
Three readings each time, because single readings on Type B scattered almost as much as the 20 % limit.

## 6. What the result decides

| Result | Next step |
|---|---|
| Only 6S opens the finger (expected) | Cycle 6S-1, print 6S-2 and repeat Tests 2 and 3 on it. Drop the A8 as the only spring |
| Both open it | Cycle both, and take the one that costs the tendon less |
| Neither opens it | Print no more copies. Both springs have zero torque when straight, so some droop is built in. The fix is **preload**: shape the spring so it still pushes at 0° |
| Torque below 0.75 of the prediction | Check size, pin friction and ring slip before blaming the model |

## 7. Where the numbers come from

* Diagrams: the bones, rings and guide are the CAD parts, to scale. The bent 6S leaf is the shape the elastica model
  gives at that angle. Stick, clamp, cup and phone are schematic, and 8S is not drawn bent.
* 6S torque: the frictionless planar elastica model of the sweep, re-run at 21 MPa. 8S torque: the contact FEA run at
  19.3 MPa, scaled to 21. Both are in `results/iteration3/type_a_predictions.csv`. The spread in measured E gives ±14 %.
* Bone sizes, hole positions and centre of mass: `results/iteration3/Index_PP_study.step` and `Index_MP_study.step`.
* The spring's own weight on the middle phalanx is included from CAD volumes; for 6S that share is an estimate,
  because the leaf slides.
* Regenerate with `scripts/type_a_spring_predictions.py`, `scripts/make_rig_workbook_typeA.py` and
  `scripts/render_type_a_tests.py`.
