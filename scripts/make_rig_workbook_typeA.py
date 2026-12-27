"""Workbook for the Type A spring tests (docs/15-type-a-spring-tests.md).

    python3 scripts/make_rig_workbook_typeA.py

Writes results/rig_tests/rig_tests_typeA.xlsx: Read me, Summary, Setup, one sheet per spring
copy (6S-1, 8S-1, then 6S-2, 8S-2), and Predictions. Blue cells on cream are for you to fill in.
"""

from __future__ import annotations

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "results" / "rig_tests" / "rig_tests_typeA.xlsx"
PRED = REPO / "results" / "iteration3" / "type_a_predictions.csv"

HEAD = PatternFill("solid", fgColor="DDE6F0")
IN = PatternFill("solid", fgColor="FFF8DC")
RES = PatternFill("solid", fgColor="E2F0D9")
PLACE = PatternFill("solid", fgColor="FFD98A")
BAD = PatternFill("solid", bgColor="F4B6B0")
THIN = Side(style="thin", color="BBBBBB")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

#: label, design key, title, thickness-direction size, other size, added masses (g), ring moment (g·mm)
#: Ring moment: the part of the spring carried by the middle phalanx, from the CAD volume × 1.23 g/cm³
#: (8S distal collar 0.32 g at 11.8 mm; 6S ring and part of the leaf, about 0.68 g at 11.5 mm).
SPRINGS = [
    ("6S-1", "6S", "A6 sliding leaf, R60, 3.2 × 6 mm", "leaf thickness", 3.2, "leaf width", 6.0,
     (0, 10, 20, 30, 40, 50, 60, 70), 7.9),
    ("8S-1", "8S", "A8 meander strip, 1.2 × 1.8 mm", "strip height (away from the finger)", 1.8, "strip width", 1.2,
     (0, 1, 2, 3, 4, 6, 8, 10), 3.8),
]
SPRINGS += [(s[0][:-1] + "2",) + s[1:] for s in SPRINGS]


def c(ws, ref, v=None, inp=False, bold=False, fmt=None, fill=None, wrap=False):
    x = ws[ref]
    x.value = v
    x.font = Font(name="Arial", size=10, bold=bold, color="0000CC" if inp else "000000")
    if inp:
        x.fill = IN
    if fill:
        x.fill = fill
    if fmt:
        x.number_format = fmt
    x.alignment = Alignment(wrap_text=wrap, vertical="center")
    x.border = BOX
    return x


def text(ws, ref, v, bold=False, size=10, merge=None, height=None):
    ws[ref] = v
    ws[ref].font = Font(name="Arial", size=size, bold=bold)
    ws[ref].alignment = Alignment(wrap_text=bool(merge), vertical="center")
    if merge:
        ws.merge_cells(f"{ref}:{merge}")
    if height:
        ws.row_dimensions[ws[ref].row].height = height


def head(ws, row, labels, height=44):
    for i, h in enumerate(labels):
        c(ws, f"{chr(65 + i)}{row}", h, bold=True, fill=HEAD, wrap=True)
    ws.row_dimensions[row].height = height


def yesno(ws, *refs):
    dv = DataValidation(type="list", formula1='"yes,no"', allow_blank=True)
    ws.add_data_validation(dv)
    for r in refs:
        dv.add(r)


def readme(wb):
    ws = wb.active
    ws.title = "Read me"
    text(ws, "A1", "Type A spring tests: what to do, in what order", True, 12)
    text(ws, "A2", "Procedure and reasons: docs/15-type-a-spring-tests.md. Blue on cream = you fill in. Orange = a placeholder "
         "to replace with your own measurement. Green = calculated.", merge="D2", height=32)
    head(ws, 4, ["Step", "What", "On which parts", "Why it is needed"], 20)
    rows = [
        ("1", "Setup sheet: weigh the bones, enter the fingertip weight, do Test 1 (pin friction)", "Bones and pin, once",
         "The A8 gives only about 0.6 N·mm at 30°, so a tight pin would look like a weak spring"),
        ("2", "Size and fit check", "Every spring", "Torque follows printed size: 0.1 mm on the A6 leaf is about 10 %"),
        ("3", "Test 2: torque against angle", "6S-1 and 8S-1, then second copies",
         "It is what the spring is for, and it is the only check on the predictions"),
        ("4", "Test 3: opening and spring-back with the fingertip weight", "6S-1 and 8S-1, then second copies",
         "Shows whether the spring really opens the finger. A spring that fails here stops here"),
        ("5", "Test 4: 1,000 cycles", "Copy 1 of each spring that passed Test 3", "Two of the four Type B joints cycled failed by 7,000 cycles, one by 1,000"),
    ]
    for i, row in enumerate(rows):
        for col, v in zip("ABCD", row):
            c(ws, f"{col}{5 + i}", v, wrap=True)
        ws.row_dimensions[5 + i].height = 44
    text(ws, "A11", "Print 6S-1 and 8S-1 first. Print the second copies only of a spring that passes Test 3.", True)
    text(ws, "A13", "Example of a filled Test 2 row (6S; made-up angles, to show the format):", True)
    head(ws, 14, ["Mass added (g)", "Angle, loading (°)", "Angle, unloading (°)", "Notes"], 20)
    for col, v in zip("ABCD", (30, 29, 35, "guide squeaks slightly")):
        c(ws, f"{col}15", v)
        ws[f"{col}15"].alignment = Alignment(horizontal="left")
    for col, w in zip("ABCD", (16, 52, 36, 66)):
        ws.column_dimensions[col].width = w


def setup(wb):
    ws = wb.create_sheet("Setup")
    text(ws, "A1", "Setup: once per set of bones (every spring sheet uses these)", True, 12)
    head(ws, 2, ["Item", "Value", "Where it comes from"], 20)
    rows = [
        (3, "Date", None, "in", None, ""),
        (4, "Room temperature (°C)", None, "in", "0", "Type B was at 29 °C; stay close to it"),
        (5, "Hinge pin used (material, diameter)", None, "in", None, "Bones have Ø3.2 mm holes: M3 bolt or 3 mm steel rod"),
        (6, "Middle phalanx mass, bare (g)", 3.4, "place", "0.0", "Placeholder: CAD volume in solid PLA. Weigh yours"),
        (7, "Middle phalanx centre of mass from the PIP pin (mm)", 11.4, "calc", "0.0", "CAD (Index_MP_study.step)"),
        (8, "PIP pin to DIP hole, centre to centre (mm)", 21.34, "place", "0.00", "CAD value. Check with calipers"),
        (9, "Everything beyond the DIP hole: fingertip mass with sensor (g)", 4, "place", "0.0",
         "Placeholder: no fingertip CAD exists for iteration 3. Weigh yours"),
        (10, "Its centre of mass from the PIP pin, finger straight (mm)", 28, "place", "0.0", "Placeholder: middle of a 13.6 mm fingertip"),
        (11, "Dummy fingertip: mass to hang at the DIP hole in Test 3 (g)", "=B9*B10/B8", "res", "0.0",
         "Total on the DIP hole: skewer, pointer, thread, cup and water together"),
        (12, "Skewer + pointer (g)", 0.3, "place", "0.00", "Placeholder. Weigh them together; they stay on in every test"),
        (13, "TEST 1: pin friction", None, "title", None, ""),
        (14, "Resting angle after release from 30°, try 1 (°, from the angle card)", None, "in", "0.0", "No spring, proximal phalanx pointing straight down"),
        (15, "Try 2", None, "in", "0.0", ""),
        (16, "Try 3", None, "in", "0.0", ""),
        (17, "Average (°)", '=IF(COUNT(B14:B16)=0,"",AVERAGE(B14:B16))', "res", "0.0", ""),
        (18, "Pin friction torque (N·mm)", '=IF(B17="","",(B6*B7+B12*B8)*0.00981*SIN(RADIANS(B17)))', "res", "0.000", "Weight × lever of the middle phalanx, skewer and pointer × sin(angle)"),
        (19, "Friction low enough to test springs?", '=IF(B17="","",IF(B17<=B23,"yes","no: ease the pin first"))', "res", None, ""),
        (21, "LIMITS (project choices; change them here if the hand needs something else)", None, "title", None, ""),
        (23, "Test 1: largest resting angle (°)", 10, "in", "0", "Keeps pin friction near 10 % of the A8's torque at 30°"),
        (24, "Test 3: finger must open to within (° of straight)", 10, "in", "0", "New choice, not from Type B: please confirm"),
        (25, "Test 3: largest set after the 60 s hold (°)", 5, "in", "0", "Same as Type B"),
        (26, "Test 4: largest change in torque after 1,000 cycles (%)", 20, "in", "0", "Same as Type B"),
        (27, "Test 4: largest change in opening angle (°)", 5, "in", "0", "Same as Type B"),
        (28, "Tendon lever at the PIP, finger closed (mm)", 9, "in", "0.0", "results/iteration3/routing (8.9-9.5 mm); only used for the 'cost to the tendon' line"),
    ]
    for r, lab, v, kind, fmt, src in rows:
        if kind == "title":
            text(ws, f"A{r}", lab, True)
            continue
        c(ws, f"A{r}", lab, bold=True, wrap=True)
        c(ws, f"B{r}", v, inp=kind in ("in", "place"), fmt=fmt, fill={"place": PLACE, "res": RES}.get(kind), wrap=kind == "res")
        c(ws, f"C{r}", src, wrap=True)
        ws.row_dimensions[r].height = 30
    for col, w in zip("ABC", (60, 16, 66)):
        ws.column_dimensions[col].width = w


def predictions(wb):
    ws = wb.create_sheet("Predictions")
    text(ws, "A1", "Predicted spring torque at E = 21.0 MPa (no friction)", True, 12)
    text(ws, "A2", "6S: elastica model. 8S: contact FEA, rescaled from 19.3 MPa. Made by scripts/type_a_spring_predictions.py. "
         "±14 % for the measured spread in E.", merge="G2", height=30)
    head(ws, 4, ["Angle (°)", "6S torque (N·mm)", "8S torque (N·mm)", "Weight closing the joint, 6S (N·mm)",
                 "Weight closing the joint, 8S (N·mm)", "6S holds it?", "8S holds it?"], 58)
    data = list(csv.reader(PRED.open()))[1:]
    for i, (a, s6, s8) in enumerate(data):
        r = 5 + i
        c(ws, f"A{r}", int(a))
        c(ws, f"B{r}", float(s6), fmt="0.00")
        c(ws, f"C{r}", float(s8), fmt="0.00")
        for col, ring in (("D", 7.9), ("E", 3.8)):
            c(ws, f"{col}{r}", f"=0.00981*(Setup!$B$6*Setup!$B$7+{ring}+Setup!$B$9*Setup!$B$10)*COS(RADIANS(A{r}))", fmt="0.00")
        c(ws, f"F{r}", f"=IF(B{r}>=D{r},1,0)")
        c(ws, f"G{r}", f"=IF(C{r}>=E{r},1,0)")
    c(ws, "I4", "Predicted opening angle in Test 3 (°)", bold=True, fill=HEAD, wrap=True)
    c(ws, "J4", "6S", bold=True, fill=HEAD)
    c(ws, "K4", "8S", bold=True, fill=HEAD)
    c(ws, "I5", "finger horizontal, palm down", wrap=True)
    c(ws, "J5", "=INDEX(A5:A105,MATCH(1,F5:F105,0))", fill=RES)
    c(ws, "K5", "=INDEX(A5:A105,MATCH(1,G5:G105,0))", fill=RES)
    for col, w in zip("ABCDEFGHIJK", (10, 12, 12, 18, 18, 10, 10, 3, 34, 8, 8)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A5"


def spring_sheet(wb, s):
    label, key, title, dim1, nom1, dim2, nom2, masses, ring = s
    pc = {"6S": "B", "8S": "C"}[key]
    ws = wb.create_sheet(label)
    text(ws, "A1", f"{label}: {title}", True, 12)
    text(ws, "A2", "Fill Setup first. Angles are read off the angle card, 0° when straight. The bones touch at about 90°: "
         "leave out any reading taken while they touch.")
    text(ws, "A4", "SIZE AND FIT CHECK", True)
    head(ws, 5, ["", "Point 1", "Point 2", "Point 3", "Average", "Design", "Within 10 %?"], 20)
    for r, d, n in ((6, dim1, nom1), (7, dim2, nom2)):
        c(ws, f"A{r}", f"{d} (mm)", bold=True, wrap=True)
        for col in "BCD":
            c(ws, f"{col}{r}", None, inp=True, fmt="0.00")
        c(ws, f"E{r}", f'=IF(COUNT(B{r}:D{r})=0,"",AVERAGE(B{r}:D{r}))', fmt="0.00", fill=RES)
        c(ws, f"F{r}", n, fmt="0.0")
        c(ws, f"G{r}", f'=IF(E{r}="","",IF(ABS(E{r}/F{r}-1)<=0.1,"yes","no"))', fill=RES)
    fits = ["Both rings clip on and do not turn by hand? (yes / no)",
            "Slider runs its full 19 mm with a light push, and the lid stays on? (yes / no)" if key == "6S"
            else "Strip clear of the finger at 0°? (yes / no)"]
    for r, lab in zip((8, 9), fits):
        c(ws, f"A{r}", lab, bold=True, wrap=True)
        c(ws, f"B{r}", None, inp=True)
        ws.row_dimensions[r].height = 30
    c(ws, "A10", "Size correction to the prediction", bold=True)
    corr = ("(E7/F7)*(E6/F6)^3" if key == "6S" else "(E6/F6)^1.6")
    c(ws, "B10", f'=IF({"OR(E6=\"\",E7=\"\")" if key == "6S" else "E6=\"\""},1,{corr})', fmt="0.00", fill=RES)
    text(ws, "C10", "width × thickness³ (beam)" if key == "6S" else "height^1.6 (fitted to the 1.5 and 1.8 mm FEA runs); width not corrected")

    text(ws, "A12", "TEST 2: TORQUE AGAINST ANGLE (finger pointing 45° up, palm down, mass on the DIP hole)", True)
    c(ws, "A13", "Proximal phalanx angle above horizontal (°)", bold=True)
    c(ws, "B13", 45, inp=True, fmt="0.0")
    c(ws, "A14", "Skewer + pointer + thread + empty cup (g)", bold=True)
    c(ws, "B14", None, inp=True, fmt="0.0")
    head(ws, 15, ["Mass added (g)", "Angle, loading (°)", "Angle, unloading (°)", "Mean angle (°)", "Spring torque (N·mm)",
                  "Predicted at that angle (N·mm)", "Measured ÷ predicted", "Gap, unloading − loading (°)", "Notes"], 46)
    r0 = 16
    for i, m in enumerate(masses):
        r = r0 + i
        c(ws, f"A{r}", m, inp=True, fmt="0.0")
        c(ws, f"B{r}", None, inp=True, fmt="0.0")
        c(ws, f"C{r}", None, inp=True, fmt="0.0")
        c(ws, f"D{r}", f'=IF(COUNT(B{r}:C{r})=0,"",AVERAGE(B{r}:C{r}))', fmt="0.0")
        c(ws, f"E{r}", f'=IF(D{r}="","",{moment(f"A{r}", f"D{r}", ring)})', fmt="0.00", fill=RES)
        c(ws, f"F{r}", f'=IF(D{r}="","",IF(OR(D{r}<0,D{r}>=100),"",{interp(pc, f"D{r}")}*$B$10))', fmt="0.00")
        c(ws, f"G{r}", f'=IF(OR(E{r}="",F{r}="",F{r}=0),"",E{r}/F{r})', fmt="0.00", fill=RES)
        c(ws, f"H{r}", f'=IF(COUNT(B{r}:C{r})<2,"",C{r}-B{r})', fmt="0.0", fill=RES)
        c(ws, f"I{r}", None, inp=True)
    r1 = r0 + len(masses) - 1
    r = r1 + 2
    a = {}
    lines = [
        ("ratio", "Measured ÷ predicted, average from 25° to 87°",
         f'=IF(COUNTIFS(D{r0}:D{r1},">=25",D{r0}:D{r1},"<=87",G{r0}:G{r1},">0")=0,"",AVERAGEIFS(G{r0}:G{r1},D{r0}:D{r1},">=25",D{r0}:D{r1},"<=87"))', "0.00"),
        ("gap", "Largest loading / unloading gap (°)", f'=IF(COUNT(H{r0}:H{r1})=0,"",MAX(H{r0}:H{r1}))', "0.0"),
        ("max", "Largest angle reached (°)", f'=IF(COUNT(B{r0}:C{r1})=0,"",MAX(B{r0}:C{r1}))', "0.0"),
        ("cost", "Tendon pull used up by the spring at the largest torque (N)",
         f'=IF(COUNT(E{r0}:E{r1})=0,"",MAX(E{r0}:E{r1})/Setup!$B$28)', "0.00"),
    ]
    for k, lab, f, fmt in lines:
        c(ws, f"A{r}", lab, bold=True, wrap=True)
        c(ws, f"B{r}", f, fmt=fmt, fill=RES)
        a[k] = f"B{r}"
        ws.row_dimensions[r].height = 30
        r += 1
    c(ws, f"A{r}", "Crack, rubbing or ring slip seen? (yes / no)", bold=True)
    c(ws, f"B{r}", None, inp=True)
    a["dmg"] = f"B{r}"
    c(ws, f"A{r + 1}", "Closed fully (85° or more) undamaged?", bold=True)
    c(ws, f"B{r + 1}", f'=IF(OR({a["max"]}="",{a["dmg"]}=""),"",IF(AND({a["max"]}>=85,{a["dmg"]}="no"),"yes","no"))', fill=RES)
    text(ws, f"C{r + 1}", "Then push it by hand until the bones touch and look for cracks")
    a["reach"] = f"B{r + 1}"
    r += 3

    text(ws, f"A{r}", "TEST 3: OPENING AND SPRING-BACK (finger horizontal, palm down, dummy fingertip on the DIP hole)", True)
    r += 1
    c(ws, f"A{r}", "Total to hang on the DIP hole (g): skewer, pointer, thread, cup, water", bold=True)
    c(ws, f"B{r}", "=Setup!B11", fmt="0.0", fill=RES)
    c(ws, f"A{r + 1}", "Predicted opening angle (°)", bold=True)
    c(ws, f"B{r + 1}", f"=Predictions!{'J' if key == '6S' else 'K'}5", fmt="0", fill=RES)
    c(ws, f"A{r + 2}", "Opening angle: bones touching, let go, read after 10 s; middle of 3 tries (°)", bold=True, wrap=True)
    c(ws, f"B{r + 2}", None, inp=True, fmt="0.0")
    a["open"] = f"B{r + 2}"
    ws.row_dimensions[r + 2].height = 30
    for k, lab in enumerate(("Then hold with the bones touching for 60 s, let go: 1 s after (°)", "10 s after (°)", "10 min after (°)")):
        c(ws, f"A{r + 3 + k}", lab, bold=True)
        c(ws, f"B{r + 3 + k}", None, inp=True, fmt="0.0")
    c(ws, f"A{r + 6}", "Set: 10 min angle − opening angle (°)", bold=True)
    c(ws, f"B{r + 6}", f'=IF(OR({a["open"]}="",B{r + 5}=""),"",B{r + 5}-{a["open"]})', fmt="0.0", fill=RES)
    a["set"] = f"B{r + 6}"
    c(ws, f"A{r + 7}", "Opens the finger?", bold=True)
    c(ws, f"B{r + 7}", f'=IF({a["open"]}="","",IF({a["open"]}<=Setup!$B$24,"yes","no"))', fill=RES)
    a["open_ok"] = f"B{r + 7}"
    c(ws, f"A{r + 8}", "Springs back after a hold?", bold=True)
    c(ws, f"B{r + 8}", f'=IF({a["set"]}="","",IF(ABS({a["set"]})<=Setup!$B$25,"yes","no"))', fill=RES)
    a["set_ok"] = f"B{r + 8}"
    r += 10

    text(ws, f"A{r}", "TEST 4: 1,000 CYCLES, 0 → 90° (copy 1 only, and only if it opened the finger in Test 3)", True)
    r += 1
    head(ws, r, ["Cycles done", "Mass added to reach 60°, try 1 (g)", "Try 2 (g)", "Try 3 (g)", "Torque at 60° (N·mm)", "Change (%)",
                 "Opening angle, as Test 3, middle of 3 (°)", "Ring moved from its mark (mm)", "Crack? (yes / no)"], 46)
    s = r + 1
    for i, n in enumerate((0, 100, 1000)):
        q = s + i
        c(ws, f"A{q}", n, fmt="0")
        for col in "BCD":
            c(ws, f"{col}{q}", None, inp=True, fmt="0.0")
        c(ws, f"E{q}", f'=IF(COUNT(B{q}:D{q})=0,"",{moment(f"AVERAGE(B{q}:D{q})", "60", ring)})', fmt="0.00", fill=RES)
        c(ws, f"F{q}", f'=IF(OR(E{q}="",$E${s}=""),"",(E{q}/$E${s}-1)*100)', fmt="0.0", fill=RES)
        for col in "GHI":
            c(ws, f"{col}{q}", None, inp=True, fmt="0.0")
    e = s + 2
    yesno(ws, "B8", "B9", a["dmg"], f"I{s}", f"I{s + 1}", f"I{e}")
    c(ws, f"A{e + 2}", "Survived 1,000 cycles?", bold=True)
    c(ws, f"B{e + 2}", f'=IF(COUNTIF(I{s}:I{e},"yes")>0,"no",IF(OR(F{e}="",G{e}="",G{s}="",I{e}=""),"",'
      f'IF(AND(ABS(F{e})<=Setup!$B$26,ABS(G{e}-G{s})<=Setup!$B$27),"yes","no")))', fill=RES)
    a["life"] = f"B{e + 2}"
    a["drift"] = f"F{e}"
    ws.conditional_formatting.add(f"B{r0}:C{r1}", CellIsRule(operator="greaterThan", formula=["88"], fill=BAD))
    ws.column_dimensions["A"].width = 56
    for col in "BCDEFGH":
        ws.column_dimensions[col].width = 14
    ws.column_dimensions["I"].width = 24
    return a


def moment(added, angle, ring):
    """Torque about the PIP pin (N·mm) of the hung mass, the middle phalanx and the spring's far ring."""
    return (f"0.00981*(($B$14+{added})*Setup!$B$8+Setup!$B$6*Setup!$B$7+{ring})*COS(RADIANS($B$13-{angle}))")


def interp(col, ref):
    """Prediction at a measured angle, linear between the 1° rows."""
    return (f"(INDEX(Predictions!${col}$5:${col}$105,INT({ref})+1)+({ref}-INT({ref}))*"
            f"(INDEX(Predictions!${col}$5:${col}$105,INT({ref})+2)-INDEX(Predictions!${col}$5:${col}$105,INT({ref})+1)))")


def summary(wb, refs):
    ws = wb.create_sheet("Summary", 1)
    text(ws, "A1", "Summary: fills itself from the spring sheets", True, 12)
    head(ws, 3, ["Spring", "Design", "Closed fully undamaged?", "Measured ÷ predicted torque", "Largest gap, loading / unloading (°)",
                 "Opening angle with fingertip weight (°)", "Opens the finger?", "Set after 60 s hold (°)", "Springs back?",
                 "Torque change after 1,000 cycles (%)", "Survived 1,000?", "Cost to the tendon (N)", "What next"], 62)
    for i, s in enumerate(SPRINGS):
        r = 4 + i
        a, q = refs[s[0]], f"'{s[0]}'!"
        copy1 = s[0].endswith("1")
        nxt = (f'=IF(OR(C{r}="no",G{r}="no"),"stop: no cycles, no second copy",IF(OR(C{r}="",G{r}=""),"to test",'
               + (f'IF(I{r}="no","takes a set: discuss before cycling",IF(K{r}="","cycle it",IF(K{r}="yes","passes: compare second copy","failed in cycling")))))'
                  if copy1 else '"done: compare with copy 1"))'))
        vals = [s[0], s[2]] + [f"={q}{a[k]}" for k in ("reach", "ratio", "gap", "open_ok", "set", "set_ok", "drift", "life", "cost")]
        vals.insert(5, f'=IF({q}{a["open"]}="","",{q}{a["open"]})')
        if not copy1:
            vals[9] = vals[10] = "copy 1 only"
        for j, v in enumerate(vals + [nxt]):
            c(ws, f"{chr(65 + j)}{r}", v, fmt={3: "0.00", 4: "0.0", 5: "0.0", 7: "0.0", 9: "0.0", 11: "0.00"}.get(j), wrap=True)
        ws.row_dimensions[r].height = 32
    ws.conditional_formatting.add("C4:K7", FormulaRule(formula=['C4="no"'], fill=BAD))
    text(ws, "A9", "Pin friction (Test 1):", True)
    ws["C9"] = '=IF(Setup!B19="","not done yet",Setup!B19)'
    ws["C9"].font = Font(name="Arial", size=10)
    text(ws, "A11", "If both springs pass, take the one that costs the tendon less. If neither opens the finger, change the design (preload) before "
         "printing more. Measured ÷ predicted between 0.75 and 1.25 means the model can be trusted for the next version.",
         merge="M11", height=32)
    for col, w in zip("ABCDEFGHIJKLM", (9, 34, 12, 12, 14, 15, 11, 12, 11, 14, 12, 12, 32)):
        ws.column_dimensions[col].width = w


def main():
    wb = Workbook()
    readme(wb)
    setup(wb)
    refs = {s[0]: spring_sheet(wb, s) for s in SPRINGS}
    predictions(wb)
    summary(wb, refs)
    for ws in wb:
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
