"""Rig steps 2-5 per module copy, from the rig workbook.

    python3 scripts/summarise_rig_steps.py [workbook]

Reads results/rig_tests/rig_tests_typeB_version_1.xlsx by label (not by fixed row, since
some tabs have extra rows) and writes results/rig_tests/rig_steps_summary.json/.md:
step 2 largest fingertip load held at 30 deg and how it failed, step 3 how it gave way,
step 4 spring-back (first time, after 1,000 cycles), step 5 cycling (cycles reached, the
pull-to-30 change, and whether the workbook's 20 % stop rule was crossed).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import openpyxl

REPO = Path(__file__).resolve().parents[1]
WB = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "results/rig_tests/rig_tests_typeB_version_1.xlsx"
OUT = REPO / "results/rig_tests"


def find(ws, text, col=1):
    for r in range(1, ws.max_row + 1):
        v = ws.cell(r, col).value
        if isinstance(v, str) and v.startswith(text):
            return r
    return None


def num(x):
    return x if isinstance(x, (int, float)) else None


def sheet(ws):
    v = lambda r, c: ws.cell(r, c).value
    out = dict(copy=ws.title, module=v(1, 1).split(": ", 1)[-1], note=v(1, 2))
    r = find(ws, "Measured tendon pull to 30")
    out["T30_N"] = num(v(r, 5)) if r else None
    r = find(ws, "resting angle, empty")
    out["resting_deg"] = num(v(r, 5)) if r else None
    # step 2
    r2 = find(ws, "Fingertip weights added (g)")
    held, notes, rows = 0.0, [], []
    if r2:
        r = r2 + 1
        while isinstance(v(r, 1), (int, float)):
            W, T30, note = num(v(r, 2)), num(v(r, 6)), v(r, 9)
            rows.append(dict(W_N=W, T_liftoff_N=num(v(r, 4)), T30_N=T30, T60_N=num(v(r, 8)), note=note))
            if T30 is not None and W:
                held = max(held, W)
            if note and any(k in str(note).lower() for k in ("buckl", "twist", "squash", "reach", "cannot", "break")):
                notes.append(str(note))
            r += 1
    once = any(rw["W_N"] == held and rw["note"] and "once" in str(rw["note"]).lower() for rw in rows)
    out["step2"] = dict(rows=rows, held_at_30_N=held, held_only_once=once,
                        holds_2N=held >= 1.96 - 1e-6 and not once,
                        failure=notes[0] if notes else ("none recorded" if rows else "not tested"))
    # step 3
    r = find(ws, "How it gave way")
    t = find(ws, "Tension at that point")
    rest = find(ws, "Resting angle 1 min after")
    out["step3"] = dict(how=v(r, 5) if r else None, T_N=num(v(t, 5)) if t else None,
                        rest_after_deg=num(v(rest, 5)) if rest else None)
    # step 4
    r = find(ws, "10 min after")
    d = find(ws, "10 min angle minus")
    s60 = find(ws, "60 s after")
    f10 = num(v(r, 2)) if r else None
    out["step4"] = dict(first_10min_deg=f10,
                        set_first_deg=abs(f10 - out["resting_deg"]) if f10 is not None and out["resting_deg"] is not None else None,
                        after1000_60s_deg=num(v(s60, 3)) if s60 else None,
                        after1000_10min_deg=num(v(r, 3)) if r else None)
    if out["step4"]["after1000_10min_deg"] is not None and out["resting_deg"] is not None:
        out["step4"]["set_after1000_deg"] = abs(out["step4"]["after1000_10min_deg"] - out["resting_deg"])
    # step 5
    r5 = find(ws, "Cycles")
    cyc = []
    if r5:
        r = r5 + 1
        while isinstance(v(r, 1), (int, float)):
            if num(v(r, 4)) is not None:
                cyc.append(dict(cycles=v(r, 1), rest_deg=num(v(r, 2)), T30_N=num(v(r, 4))))
            r += 1
    if cyc:
        T0 = cyc[0]["T30_N"]
        for c in cyc:
            c["change_pct"] = round(100 * (c["T30_N"] - T0) / T0, 1)
        stop = next((c["cycles"] for c in cyc if abs(c["change_pct"]) >= 20), None)
        out["step5"] = dict(points=cyc, cycles_reached=cyc[-1]["cycles"], end_change_pct=cyc[-1]["change_pct"],
                            max_abs_change_pct=max(abs(c["change_pct"]) for c in cyc),
                            stop_rule_20pct_at=stop,
                            rest_drift_deg=max(c["rest_deg"] for c in cyc if c["rest_deg"] is not None)
                            - min(c["rest_deg"] for c in cyc if c["rest_deg"] is not None))
    return out


def main():
    wb = openpyxl.load_workbook(WB, data_only=True)
    rows = [sheet(wb[n]) for n in wb.sheetnames if n.endswith("-P")]
    (OUT / "rig_steps_summary.json").write_text(json.dumps(rows, indent=1))
    L = ["# Rig steps 2-5 (Type B, PIP)", "", f"From `{WB.relative_to(REPO)}`; made by `scripts/summarise_rig_steps.py`.", "",
         "| Copy | Fingertip load held at 30° (N) | Step 2 failure | Step 3: gave way | Step 4 set, first / after 1,000 cycles (°) | Step 5 |",
         "|---|---|---|---|---|---|"]
    for r in rows:
        s2, s3, s4, s5 = r["step2"], r["step3"], r["step4"], r.get("step5")
        if s3["how"] and str(s3["how"]).startswith("none"):
            g = f"none up to {s3['T_N']:.0f} N"
        else:
            g = f"{s3['how']} at {s3['T_N']:.1f} N" if s3["how"] and s3["T_N"] else (s3["how"] or "")
        if s3["rest_after_deg"] is not None and s3["how"]:
            g += f", rest {s3['rest_after_deg']:g}°"
        st = "" if not s5 else (f"{s5['cycles_reached']} cycles, end {s5['end_change_pct']:+.0f} %, max |Δ| "
                                f"{s5['max_abs_change_pct']:.0f} %" + (f"; 20 % rule crossed at {s5['stop_rule_20pct_at']}"
                                                                      if s5['stop_rule_20pct_at'] else ""))
        a = s4.get("set_after1000_deg")
        L.append(f"| {r['copy']} | {s2['held_at_30_N']:.2f} | {'(held 2 N)' if s2['holds_2N'] else ('held 2 N once, then buckled sideways' if s2['held_only_once'] else s2['failure'])} | {g} | "
                 f"{'' if s4['set_first_deg'] is None else s4['set_first_deg']} / {'' if a is None else a} | {st} |"
                 + (f" {r['note']}" if r["note"] else ""))
    (OUT / "rig_steps_summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
