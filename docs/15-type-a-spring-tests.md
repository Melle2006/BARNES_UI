# Type A spring tests

How to print and test the two Type A springs for the iteration 3 index PIP: the A6 sliding leaf
(**6S**) and the A8 meander strip (**8S**). Record in
[`results/rig_tests/rig_tests_typeA.xlsx`](../results/rig_tests/rig_tests_typeA.xlsx).

> **Waiting for the tendon-channel design (2026-12-27).** The spring prints (6S-1, 8S-1) can start if the new design
> keeps the Ø14.8 mm shafts and the PIP position. **Do not print or glue the bones yet.** Section 8 lists what will change.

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
| 6S-1 (three pieces) | `6S-1_A6_it3_R60_t3.2_w6_tr19.stl` | Leaf body and guide body on their side, engraved side up; lid flat, top down | Leaf and guide: under the part, inside the ring and inside the guide's channel. Lid: none |
| 8S-1 | `8S-1_A8_it3_2turn_w1.2_h1.8_s0.75_a5.5_collared.stl` | On its back: strip down, ring openings up | Under the strip's raised ends and the backs of the rings; none inside the rings |
| Index proximal and middle phalanx, one spare set | your iteration 3 CAD | as you print them now | PLA. The proximal one gets glued to a stick |

TPU: SUNLU 90A, dried, 100 % infill, 0.4 mm lines, 0.2 mm layers: the same settings as the test
strips and Type B. Assemble 6S by laying the T-head in the channel and pressing the lid on.

**Ready to print:** `print_ready/plates/TypeA_6S-1_8S-1_A1.3mf` is a Bambu Studio project with 6S-1 and 8S-1 already turned,
placed and set up (`..._A1mini.3mf` for the A1 mini). Do not auto-arrange or auto-orient it. Supports are Normal (auto), snug, and
**"On build plate only" must be off**: laid on its side, the channel's upper wall and the tops of the rings would otherwise
print in mid-air. An earlier version of this table said no support in the channel; that was wrong. Pull the channel support out through the
open side and trim any strings before fitting the leaf.

![The plate](../print_ready/plates/TypeA_6S-1_8S-1_plate.png)

**Size and fit check (every spring).** Measure at three points: leaf thickness and width (6S,
3.2 × 6.0 mm), or strip height and width (8S, 1.8 × 1.2 mm). Reprint if either is more than 10 % out.
Both rings must clip on and not turn by hand. The 6S slider must run its full 19 mm.

![Where to measure each spring, and how the rings fit](figures/type_a_tests/1_size_and_fit.png)

## 4. Setup

The Type B rig base does not fit: its post takes a Type B tab, and these bones end in a ball.
The iteration 3 middle phalanx also has no tendon hole in the CAD. So the mass hangs from the DIP pin hole.

**You need:**

* a straight stick, 10 × 10 × 100 mm, hot glue and a zip tie;
* an M3 × 35 mm bolt, a nut and 6 washers for the PIP. The part inside the bones must be plain or filed smooth;
* a 3 mm bamboo skewer cut to about 25 mm, for the DIP hole. Do not use a thinner rod: in the 3.2 mm hole it
  would sit off-centre and shift the angle reading by up to 2°;
* the **angle card and pointer**, [`type_a_angle_card.pdf`](type_a_angle_card.pdf), glued to thin card;
* thread, a foil cup for 8S and a small plastic cup for 6S (it must hold 80 mL);
* a syringe and water (1 mL = 1 g), and a scale that reads 0.1 g;
* a clamp, a steel ruler, and a phone.

### 4.1 Mounting

1. Glue the **palm side** of the spare proximal phalanx to the stick, and add the zip tie round its
   neck, with its head on the far side from you. Stop the stick and the glue **15 mm short of the PIP pin**.
2. Weigh the bare middle phalanx, then pin it on. **Do not tighten the nut**: it would squeeze the joint.
3. Weigh the skewer and pointer together. They stay on in every test.
4. After Test 1, clip the spring on and draw a pen line across each ring onto the bone. It shows if a ring slips.
5. Clamp the stick at least 65 mm behind the PIP pin, so the clamp clears the card.

![Mounting the finger in four steps](figures/type_a_tests/2_mounting.png)

### 4.2 Reading the angle

The old rig's protractor is not needed. The angle card is taped to the stick and does not move. The pointer sits on both
the PIP bolt and the skewer, so it always follows the middle phalanx.

![The angle card, the order of parts on the pins, setting the zero and setting the pose](figures/type_a_tests/2b_reading_the_angle.png)

1. Print the PDF on A4 at **100 %**. The bar on it must measure 100 mm; if not, the scale is still right but the
   pointer holes are not.
2. Put the parts on the bolt in the order shown, and tape the pointer to the skewer.
3. **Set the zero with no spring on.** Hold a ruler flat along the back of both phalanges, turn the card until the pointer reads 0,
   and tape it to the 5 mm packing on the stick.
4. Read to 1°, looking square on. Check the zero again with the ruler if the card is ever knocked.

**No printer?** Take a side photo from about 50 cm, level with the PIP pin, and measure in any photo-angle app: the angle between
the edge of the stick and the line from the PIP bolt to the skewer. Expect about ±2°, against ±1° with the card.

**What 0° and 90° mean.** 0° is both backs flat against the ruler. The joint has no stop there and can bend backwards. At
90° the two bones touch (from the CAD), and nothing goes further.

### 4.3 Setting the pose

Hold the phone's edge against the stick and use its level: 90° for Test 1, 45° for Test 2, 0° for Test 3, each
within 1°. If Test 2 ends up at, say, 43°, enter 43 in the sheet instead of 45.

### 4.4 The fingertip weight

Weigh the fingertip with its sensor and pad. To find its centre of mass, balance it across the edge of the ruler and measure
from the balance point to its DIP hole. Add 21.3 mm and enter that in Setup. No fingertip yet? Keep the placeholders
and redo Test 3 when you have it: that result depends directly on this weight.

## 5. The tests

Do them in order, on the same day, at about the same room temperature. Write the temperature down. The angle card and
pointer are on in every test, but are left out of these pictures so that you can see the joint.

### Test 1: pin friction (bones only, once)

![Test 1: finger hanging straight down, bent to 30° and released](figures/type_a_tests/3_test1_pin_friction.png)

1. No spring, no cup. Set the stick **plumb**, finger pointing down.
2. Push the joint to 30° on the card with one fingertip, then slide the fingertip away. Do not flick it.
3. When it stops moving, read the card. Do it three times.

**Pass:** average of 10° or less. If not: check that the nut is loose and the pointer does not rub the card, then ease the hole, and repeat.

### Test 2: torque against angle

![Test 2: the 45° setup, the phone position and the joint at 0, 30, 60 and 85°](figures/type_a_tests/4_test2_torque_angle.png)

1. Clip the spring on. Close it until the bones touch and let it open, **10 times**. Leave it straight and unloaded for 5 minutes. TPU
   softens most in its first few cycles; this gets that out of the way.
2. Set the stick **45° up, palm down**. Weigh the skewer, pointer, thread and empty cup together and enter it. For 8S keep this
   under 1 g.
3. Hang the empty cup, hold the finger straight, then let it down gently. Wait 10 s and read. This is the "0 g added" row.
4. Add water to reach each mass in the sheet. Wait 10 s, read. Do not tap or touch the finger.
5. **Stop before the bones touch** (about 85°). If you cannot slide a strip of paper between them, they are touching: leave
   that row empty.
6. Draw the water out again to the same masses, with 10 s waits, and read the unloading angles.
7. Take the cup off. Close the joint by hand until the bones touch, and look for cracks (8S: where the strip meets the rings; 6S: leaf
   root and T-head), rubbing, and pen lines that no longer match.

| If this happens | Do this |
|---|---|
| You add too much water | Do not take it out: that mixes loading and unloading. Type the real mass in the sheet and carry on |
| The finger jumps between two steps | Note it, and add a row in between on the next run. On 6S it means the slider sticks |
| The cup touches the stick, card or clamp | That reading does not count. Use a longer thread |
| A ring slips (pen lines more than 0.5 mm apart) | Stop. Note the mass and angle, and photograph it: the grip has failed, not the spring |

| Expected torque (N·mm, E = 21 MPa, no friction) | 30° | 60° | 85° | Total mass at 85° |
|---|---|---|---|---|
| 6S | 6.3 | 9.6 | 11.7 | about 71 g |
| 8S | 0.58 | 1.34 | 2.05 | about 11 g |

**Pass:** closes to 85° or more with no crack, rubbing or slip. The workbook averages the loading and unloading
angles, so most of the friction cancels. Measured ÷ predicted between 0.75 and 1.25 means the
model can be used for the next version; it is not a pass or fail for the spring. A large gap between loading and
unloading on 6S means the slider is dragging.

### Test 3: opening and spring-back

![Test 3: the four steps, and the results expected for 6S and 8S](figures/type_a_tests/5_test3_opening.png)

1. Set the stick **level, palm down**. This is the worst case: all the weight pulls the finger closed.
2. Hang the dummy fingertip. The Setup sheet gives the **total** on the DIP hole: skewer, pointer, thread, cup and water together (5.2 g for
   the placeholders).
3. With one fingertip on the back of the middle phalanx, close it until the bones touch. Slide your finger away and read after 10 s. Do
   this three times and enter the middle value. This is the **opening angle**.
4. Start a video. Close it again, hold for 60 s, and slide your finger away. Time zero is the frame where your finger leaves.
5. Read 1 s and 10 s from the video, and 10 min off the card. Do not touch the finger or table in between.

**Pass:** opening angle of 10° or less, and the 10-minute angle within 5° of it.
The 10° is a new limit that I chose: Type B never had one. Change it in Setup if the hand needs something else.

### Test 4: 1,000 cycles (copy 1, only after passing Test 3)

![Test 4: one cycle, when to check, and where cracks would start](figures/type_a_tests/6_test4_cycles.png)

1. **Starting values.** In the Test 2 pose, add water until the pointer reads 60° (±1°) after 10 s. Always come up from straight, and
   straighten the finger between tries. Do it three times. Then read the opening angle as in Test 3.
2. Set the stick level and take the cup off. **One cycle** is: from rest, close until the bones just touch, then let the spring open
   it by itself until it stops. One about every 2 s. Do not press once the bones touch.
3. Count with a tally app, or film it. The 10 warm-up closings of Test 2 do not count. Breaks are fine; note any over 5 minutes.
4. At 100 and 1,000 cycles, wait 5 minutes, then repeat step 1. Check for cracks and ring slip.

**What counts as a crack:** a line that opens when you close the joint. Check with the phone's macro camera. Layer lines do not
open. **Ring slip:** measure the gap between the two halves of the pen line with calipers.

**Stop early** if there is a crack, or if the finger no longer opens by itself. Write the count in Notes.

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

* The 90° contact: overlap check of the two CAD phalanges. They are clear at 90.0° and overlap at 90.5°, on the palm side. A printed pair can
  differ by a degree or two.
* Diagrams: the bones, rings and guide are the CAD parts, to scale. The bent 6S leaf is the shape the elastica model
  gives at that angle. Stick, clamp, cup and phone are schematic, and 8S is not drawn bent.
* 6S torque: the frictionless planar elastica model of the sweep, re-run at 21 MPa. 8S torque: the contact FEA run at
  19.3 MPa, scaled to 21. Both are in `results/iteration3/type_a_predictions.csv`. The spread in measured E gives ±14 %.
* Bone sizes, hole positions and centre of mass: `results/iteration3/Index_PP_study.step` and `Index_MP_study.step`.
* The spring's own weight on the middle phalanx is included from CAD volumes; for 6S that share is an estimate,
  because the leaf slides.
* Regenerate with `scripts/type_a_spring_predictions.py`, `scripts/make_rig_workbook_typeA.py` and
  `scripts/render_type_a_tests.py`.

## 8. When the tendon-channel design is ready

| Part of this procedure | What the channel changes |
|---|---|
| Stick mount (4.1) | The glue and stick must leave the channel's openings clear |
| Middle phalanx mass, centre of mass, the 90° contact | Measured again from the new CAD |
| Spring rings | Checked against the channel. The rings are open on the palm side by 12.8 mm |
| Tests 1 to 4 | Same steps, with **no line threaded**, so channel friction does not mix with the spring |
| One new test | Pull the tendon with weights and read the angle, with and without the spring. It gives the channel friction and the real tendon lever, which no other test here measures |

The new test is not written yet. It depends on where the line enters, where it is anchored, and the line's diameter.
