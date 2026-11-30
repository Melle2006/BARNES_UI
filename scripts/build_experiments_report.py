"""Experimental report: every physical test run so far on the Type B joints, with the
theory and predictions behind each test, the data, pictures and diagrams, and the results.

    python3 scripts/build_experiments_report.py

Reads only committed data:
  results/material_tests/ (tension and compression specimens, ANSYS tables)
  results/rig_tests/rig_tests_typeB_version_1.xlsx (rig steps 1-5)
  results/rig_tests/calibrated_resolve.json, TYPE B/analysis/results/PIP_calibrated/*.json (FEA)
  results/rig_tests/media/ (photos and videos; still frames are cut with ffmpeg)
Writes docs/report/BARNES_experiments_report.pdf and its figures in docs/report/figures/experiments/.
"""
from __future__ import annotations

import csv
import json
import shutil
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_LEFT  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet  # noqa: E402
from reportlab.lib.units import mm  # noqa: E402
from reportlab.lib.utils import ImageReader  # noqa: E402
from reportlab.pdfbase import pdfmetrics  # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont  # noqa: E402
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether,  # noqa: E402
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph, Spacer, Table,
                                TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents  # noqa: E402
from PIL import Image as PILImage, ImageChops  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "docs" / "report"
FIG = OUT / "figures" / "experiments"
MAT = OUT / "figures" / "material"
MODELS = OUT / "figures" / "models"
DOCFIG = REPO / "docs" / "figures"
MEDIA = REPO / "results" / "rig_tests" / "media"
WB = REPO / "results" / "rig_tests" / "rig_tests_typeB_version_1.xlsx"
CAL = REPO / "TYPE B" / "analysis" / "results" / "PIP_calibrated"
BRANCH = "claude/modest-cray-kbb75b"
GH = f"https://github.com/Melle2006/BARNES_UI/blob/{BRANCH}/"
GH_TREE = f"https://github.com/Melle2006/BARNES_UI/tree/{BRANCH}/"
G = 9.81
FINGERTIP_L = 44.8          # mm, fingertip hole on the load adapter

# ---------------------------------------------------------------------------
# styles
# ---------------------------------------------------------------------------
pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB", italic="DV", boldItalic="DVB")
ss = getSampleStyleSheet()
INK, MUTED, ACCENT, RULE = (colors.HexColor(c) for c in ("#1d2430", "#5b6472", "#1f5fa8", "#d5dae1"))
S = dict(
    title=ParagraphStyle("t", parent=ss["Title"], fontName="DVB", fontSize=26, leading=31, textColor=INK, alignment=TA_LEFT),
    cover2=ParagraphStyle("c2", parent=ss["Normal"], fontName="DV", fontSize=18, leading=23, textColor=ACCENT),
    sub=ParagraphStyle("s", parent=ss["Normal"], fontName="DV", fontSize=10.5, leading=14, textColor=MUTED),
    h1=ParagraphStyle("h1", parent=ss["Heading1"], fontName="DVB", fontSize=16, leading=20, textColor=ACCENT, spaceBefore=4, spaceAfter=8),
    toc1=ParagraphStyle("toc1", parent=ss["Normal"], fontName="DVB", fontSize=10, leading=15, textColor=INK, leftIndent=0),
    toc2=ParagraphStyle("toc2", parent=ss["Normal"], fontName="DV", fontSize=8.8, leading=12, textColor=MUTED, leftIndent=14),
    big=ParagraphStyle("big", parent=ss["Normal"], fontName="DVB", fontSize=17, leading=20, textColor=ACCENT, alignment=1),
    tile=ParagraphStyle("tile", parent=ss["Normal"], fontName="DV", fontSize=7.8, leading=10, textColor=MUTED, alignment=1),
    h2=ParagraphStyle("h2", parent=ss["Heading2"], fontName="DVB", fontSize=11.5, leading=15, textColor=INK, spaceBefore=9, spaceAfter=4),
    h3=ParagraphStyle("h3", parent=ss["Heading3"], fontName="DVB", fontSize=10, leading=13, textColor=INK, spaceBefore=6, spaceAfter=3),
    body=ParagraphStyle("b", parent=ss["Normal"], fontName="DV", fontSize=9.2, leading=13, textColor=INK, spaceAfter=5, alignment=4),
    eq=ParagraphStyle("eq", parent=ss["Normal"], fontName="DV", fontSize=9.4, leading=13, textColor=INK, leftIndent=18, spaceAfter=5, spaceBefore=1),
    bullet=ParagraphStyle("bu", parent=ss["Normal"], fontName="DV", fontSize=9.2, leading=12.4, textColor=INK, leftIndent=11, bulletIndent=2, spaceAfter=2),
    cap=ParagraphStyle("c", parent=ss["Normal"], fontName="DV", fontSize=8, leading=10, textColor=MUTED, spaceAfter=8),
    cell=ParagraphStyle("cell", parent=ss["Normal"], fontName="DV", fontSize=7.6, leading=9.4, textColor=INK),
    cellb=ParagraphStyle("cellb", parent=ss["Normal"], fontName="DVB", fontSize=7.6, leading=9.4, textColor=INK),
    box=ParagraphStyle("box", parent=ss["Normal"], fontName="DV", fontSize=9.2, leading=12.6, textColor=INK),
)
W = A4[0] - 32 * mm


def P(text, style="body"):
    return Paragraph(text, S[style])


def B(items):
    return [Paragraph(t, S["bullet"], bulletText="•") for t in items]


def T(rows, widths=None, header=True):
    data = [[c if not isinstance(c, str) else Paragraph(c, S["cellb" if (header and i == 0) else "cell"])
             for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
          ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eef2f7")))
    for i in range(1 + header, len(rows), 2):
        st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#fafbfc")))
    t.setStyle(TableStyle(st))
    return t


def BOX(paras):
    t = Table([[[Paragraph(p, S["box"]) for p in paras]]], colWidths=[W])
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.8, ACCENT), ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f3f7fc")),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [t, Spacer(1, 6)]


def FIGURE(path, caption, width=W, max_h=105 * mm):
    path = Path(path)
    if not path.exists():
        return [P(f"[figure missing: {path.name}]", "cap")]
    iw, ih = ImageReader(str(path)).getSize()
    w, h = width, width * ih / iw
    if h > max_h:
        h, w = max_h, max_h * iw / ih
    return [KeepTogether([Image(str(path), width=w, height=h), P(caption, "cap")])]


PREP = None   # set in story(): folder for cropped / combined images


def _white_bbox(im, thresh=245):
    g = im.convert("L")
    mask = g.point(lambda v: 255 if v < thresh else 0)
    return mask.getbbox()


def crop_white(path, pad=12):
    """Copy of an image with its white margins cut away (photos are returned as they are)."""
    path = Path(path)
    if path.suffix.lower() in (".jpg", ".jpeg"):
        return path
    out = PREP / f"crop_{path.stem}.png"
    im = PILImage.open(path)
    if im.mode in ("RGBA", "LA"):
        bg = PILImage.new("RGB", im.size, "white")
        bg.paste(im, mask=im.split()[-1])
        im = bg
    im = im.convert("RGB")
    bb = _white_bbox(im)
    if bb:
        x0, y0, x1, y1 = bb
        im = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))
    im.save(out)
    return out


def crop_title(path):
    """A CAD render without its title lines: skip the text block at the top (rows up to the
    first white gap after the first ink), then cut the white margins."""
    im = PILImage.open(path)
    if im.mode == "RGBA":
        bg = PILImage.new("RGB", im.size, "white")
        bg.paste(im, mask=im.split()[-1])
        im = bg
    g = np.asarray(im.convert("L"))
    ink = (g < 200).any(axis=1)
    # the title block sits in the top third: cut at the end of the longest white run there
    top = int(len(ink) * 0.35)
    best, run, cut = 0, 0, 0
    seen = False
    for r in range(top):
        if ink[r]:
            seen = True
            run = 0
        elif seen:
            run += 1
            if run > best:
                best, cut = run, r
    im = im.crop((0, cut, im.width, im.height))
    out = PREP / f"model_{Path(path).stem}.png"
    im.save(out)
    return crop_white(out)


def stack(paths, name, height=900, gap=24):
    """Images side by side at a common height, white gap between, saved as one PNG."""
    ims = []
    for p in paths:
        im = PILImage.open(crop_white(p)).convert("RGB")
        ims.append(im.resize((int(im.width * height / im.height), height)))
    wtot = sum(i.width for i in ims) + gap * (len(ims) - 1)
    out = PILImage.new("RGB", (wtot, height), "white")
    x = 0
    for i in ims:
        out.paste(i, (x, 0))
        x += i.width + gap
    p = PREP / f"{name}.png"
    out.save(p, quality=90)
    return p


def ROW(paths, height=45 * mm, caption="", name=None):
    """Side-by-side images as one figure, full width unless that makes it taller than ~1.6 x height."""
    paths = [Path(p) for p in paths if Path(p).exists()]
    if not paths:
        return []
    p = stack(paths, name or ("row_" + "_".join(x.stem[:12] for x in paths)))
    return FIGURE(p, caption, max_h=height * 1.6)


_EQN = [0]


def EQ(tex, size=12):
    """A displayed equation (matplotlib mathtext), centred, numbered."""
    _EQN[0] += 1
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, f"${tex}$", fontsize=size)
    p = PREP / f"eq_{_EQN[0]}.png"
    fig.savefig(p, dpi=300, bbox_inches="tight", pad_inches=0.04, transparent=False, facecolor="white")
    plt.close(fig)
    iw, ih = ImageReader(str(p)).getSize()
    h = ih / 300 * 72
    w = iw / 300 * 72
    t = Table([[Image(str(p), width=w, height=h), Paragraph(f"({_EQN[0]})", S["cap"])]],
              colWidths=[W - 16 * mm, 16 * mm])
    t.setStyle(TableStyle([("ALIGN", (0, 0), (0, 0), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("ALIGN", (1, 0), (1, 0), "RIGHT"), ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return [t]


def EXPOBS(expected, observed):
    """Two-column box: what we expected / what we saw."""
    hdr = ParagraphStyle("eh", parent=S["cellb"], textColor=colors.white, fontSize=8.4)
    cell = ParagraphStyle("ec", parent=S["body"], fontSize=8.6, leading=11.6, alignment=0, spaceAfter=0)
    t = Table([[Paragraph("WHAT WE EXPECTED", hdr), Paragraph("WHAT WE SAW", hdr)],
               [Paragraph(expected, cell), Paragraph(observed, cell)]], colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#5b6472")),
                           ("BACKGROUND", (1, 0), (1, 0), ACCENT),
                           ("BACKGROUND", (0, 1), (0, 1), colors.HexColor("#f4f5f7")),
                           ("BACKGROUND", (1, 1), (1, 1), colors.HexColor("#eef4fb")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [Spacer(1, 2), t, Spacer(1, 8)]


def SECTION():
    """Start a main section on a new page only if little room is left."""
    return CondPageBreak(95 * mm)


def link(path, label=None, tree=False):
    url = (GH_TREE if tree else GH) + path.replace(" ", "%20")
    return f'<link href="{url}" color="#1f5fa8">{label or path}</link>'


def f(x, nd=2, unit=""):
    return "–" if x is None else f"{x:.{nd}f}{unit}"


# ---------------------------------------------------------------------------
# data: the rig workbook
# ---------------------------------------------------------------------------
COPIES = ["H1-P", "H2-P", "K1-P", "K2-P", "A1-P", "A2-P", "B1-P", "B2-P", "C-P", "E-P", "F-P", "G-P"]
MODULE = {
    "A": dict(name="B5 crossed strip t2.0, deep tendon", phal="X1, X2 (deep)", lever=3.40, design="t 2.00 × w 1.95",
              render="B5_t200_a45_deep.png", idea="Two strips crossing at 45° (a cross-axis flexure): a near-fixed pivot "
              "without a pin; the thicker strip and deep tendon lever give the most force."),
    "B": dict(name="B5 crossed strip t1.5, as built", phal="S1, S2 (as built)", lever=1.93, design="t 1.50 × w 1.95",
              render="B5_t150_a45.png", idea="The round-1 FEA winner as originally built: the reference for what the "
              "deep tendon and the pins add."),
    "C": dict(name="B4 rolling contact, strap t1.0, deep (0.5 mm gap)", phal="X1, X2 (deep)", lever=2.35,
              design="strap t 1.00 × w 1.95", render="B4_t100_a60_deep.png", idea="Two lobes that roll on each other, "
              "held by crossed straps (a rolling-contact joint): the lobes take the tendon's squeeze in compression."),
    "E": dict(name="B8 knuckle, 2 mm dorsal, r1.25, deep (0.5 mm gap)", phal="X1, X2 (deep)", lever=3.40,
              design="return leaf 0.75", render="B8_y20_r125_deep.png", idea="A knuckle seated in a cup (a printed "
              "plain bearing) with thin return leaves: the pivot is the knuckle, the leaves only spring it back."),
    "F": dict(name="B8 knuckle, central, r1.5, as built (0.5 mm gap)", phal="S1, S2 (as built)", lever=1.93,
              design="return leaf 0.75", render="B8_y00_r150.png", idea="As E, knuckle on the centre line."),
    "G": dict(name="B3 dual leaf t1.5 × w3.0, as built (control)", phal="S1, S2 (as built)", lever=1.93,
              design="t 1.50 × w 3.00", render="B3_t150_w30.png", idea="Two plain parallel leaves: the simplest "
              "flexure, kept as a control."),
    "H": dict(name="Pinned B5, PLA plates outside (B5 t1.5 deep)", phal="H1, H2 + 2 hinge pins Ø2", lever=2.75,
              design="t 1.50 × w 1.95", render="B5_pinned_straight.png", idea="A hybrid: the B5 strips spring the "
              "joint back, a steel/filament hinge pin through outer PLA plates carries the tendon's squeeze."),
    "K": dict(name="Inset pinned B5 (strips t1.75)", phal="K1, K2 + 2 hinge pins Ø2 × 1.8", lever=2.60,
              design="t 1.75 × w 0.90", render="B5_inset_straight.png", idea="As H with the plates and pin set inside "
              "the module's width, for a narrower finger."),
}
#: what docs/12 (Part 2, section 9) told the tester to expect, at E = 21 MPa
EXPECT = {
    "A": ("2.3 N (235 g)", "no failure up to the 47 N (4.8 kg) stop at 0°; about 18 N at 60° (20 % strain)"),
    "B": ("1.7 N (175 g)", "buckles at about 29 N"),
    "C": ("0.35 N (35 g)", "at least 19 N at 0° (26 N on the compression modulus); lever falls as it rolls"),
    "E": ("0.04 N", "at least 8.6 N at 0°; may snap sideways before it seats"),
    "F": ("0.07 N", "at least 10 N at 0°; may snap sideways before it seats"),
    "G": ("1.4 N (145 g)", "buckles sideways, below 17 N"),
    "H": ("1.0 N (100 g)", "reaches the 47 N stop with no buckle (the pins carry it)"),
    "K": ("0.9 N (90 g)", "as H"),
}


def find(ws, text, col=1, start=1):
    for r in range(start, ws.max_row + 1):
        v = ws.cell(r, col).value
        if isinstance(v, str) and v.startswith(text):
            return r
    return None


def num(x):
    return x if isinstance(x, (int, float)) else None


def read_copy(ws):
    v = lambda r, c: ws.cell(r, c).value  # noqa: E731
    d = dict(copy=ws.title, title=v(1, 1), note=v(1, 2), date=v(4, 2), temp=v(4, 4))
    for key, lab in (("w", "strip / leaf width"), ("t", "strip / leaf thickness"), ("mass", "module mass"),
                     ("rest", "resting angle, empty"), ("T30_pred", "Predicted tendon pull to reach 30"),
                     ("T30", "Measured tendon pull to 30"), ("maxang", "Largest angle reached in step 1")):
        r = find(ws, lab)
        d[key] = num(v(r, 5)) if r else None
    r = find(ws, "Reading")
    up, down = [], []
    if r:
        r += 1
        while isinstance(v(r, 1), (int, float)) and num(v(r, 4)) is not None and num(v(r, 5)) is not None:
            (up if v(r, 2) == "up" else down).append((v(r, 4), v(r, 5)))
            r += 1
    d["s1_up"], d["s1_down"] = up, down
    # step 2
    r = find(ws, "Fingertip weights added (g)")
    rows = []
    if r:
        r += 1
        while isinstance(v(r, 1), (int, float)):
            rows.append(dict(W=num(v(r, 2)), Tlift=num(v(r, 4)), T30=num(v(r, 6)), T60=num(v(r, 8)), note=v(r, 9)))
            r += 1
    d["s2"] = rows
    d["s2_note"] = next((str(ws.cell(rr, 3).value) for rr in [find(ws, "STEP 2") or 1] if ws.cell(rr, 3).value), None)
    # step 3
    d["s3"] = {}
    for key, lab in (("angle", "Angle held against the stop"), ("Wsteady", "Fingertip weights left on"),
                     ("T", "Tension at that point"), ("how", "How it gave way"), ("rest_after", "Resting angle 1 min after"),
                     ("gradual", "Gave way gradually")):
        rr = find(ws, lab)
        d["s3"][key] = v(rr, 5) if rr else None
    # step 4
    s4 = {}
    for key, lab in (("held", "held before release"), ("1s", "1 s after"), ("10s", "10 s after"), ("60s", "60 s after"),
                     ("600s", "10 min after")):
        rr = find(ws, lab)
        s4[key] = (num(v(rr, 2)), num(v(rr, 3))) if rr else (None, None)
    d["s4"] = s4
    # step 5
    r = find(ws, "Cycles")
    pts = []
    if r:
        r += 1
        while isinstance(v(r, 1), (int, float)):
            if num(v(r, 4)) is not None:
                pts.append(dict(n=v(r, 1), rest=num(v(r, 2)), T30=num(v(r, 4))))
            r += 1
    d["s5"] = pts
    return d


def load_rig():
    wb = openpyxl.load_workbook(WB, data_only=True)
    setup = wb["Setup"]
    st = dict(date=setup["B3"].value, temp=setup["B4"].value, friction=setup["B7"].value,
              hang_t=setup["B8"].value, hang_f=setup["B9"].value)
    return st, {n: read_copy(wb[n]) for n in COPIES}


def fea_curves():
    out = {}
    for key, run in (("A", "A"), ("B1", "B1"), ("B2", "B2"), ("H", "H_pinned"), ("K", "K2_pinned"), ("C", "C")):
        p = CAL / f"{run}.json"
        if p.exists():
            out[key] = json.loads(p.read_text())
    return out


def interp(seq, x, kx, ky):
    for p, q in zip(seq, seq[1:]):
        if p[kx] <= x <= q[kx]:
            k = (x - p[kx]) / (q[kx] - p[kx])
            return p[ky] + k * (q[ky] - p[ky])
    return None


# ---------------------------------------------------------------------------
# figures
# ---------------------------------------------------------------------------
PAL = {"A": "#1f5fa8", "B": "#d9822b", "C": "#2e9e5b", "E": "#8e6bbf", "F": "#b5487a", "G": "#7a7a7a",
       "H": "#c23b3b", "K": "#3aa6b5"}


def style_ax(ax):
    ax.grid(alpha=0.25)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def fig_modules():
    order = ("A", "B", "C", "E", "F", "G", "H", "K")
    fig, axs = plt.subplots(2, 4, figsize=(10, 5.6))
    for ax, m in zip(axs.flat, order):
        p = MODELS / MODULE[m]["render"]
        ax.axis("off")
        if p.exists():
            ax.imshow(PILImage.open(crop_title(p)))
        ax.set_title(f"{m}", fontsize=13, fontweight="bold", color="#1f5fa8", loc="left")
        ax.text(0.5, -0.04, MODULE[m]["name"], transform=ax.transAxes, ha="center", va="top", fontsize=7.2,
                wrap=True, color="#1d2430")
    fig.tight_layout(h_pad=2.2)
    p = FIG / "modules.png"
    fig.savefig(p, dpi=170, bbox_inches="tight")
    plt.close(fig)
    return p


def fig_material():
    raw = REPO / "results/material_tests/ansys/raw"
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.9))
    for name, col, lab in (("E1-1", "#1f5fa8", "E1-1 edge 1.0 mm"), ("E2-1", "#5b8fd1", "E2-1 edge 2.0 mm"),
                           ("F1-1", "#d9822b", "F1-1 flat 1.0 mm"), ("F2-1", "#e8ad6b", "F2-1 flat 2.0 mm")):
        rows = [r for r in csv.reader(open(raw / f"{name}.csv"))][1:]
        e = np.array([float(r[0]) for r in rows])
        s = np.array([float(r[1]) for r in rows])
        ax[0].plot(100 * e, s, "o-", ms=3, lw=1, color=col, label=lab)
    lam = np.linspace(1, 1.2, 60)
    for E, ls, lab in ((20.98, "-", "Neo-Hookean fit, E0 = 20.98 MPa"), (12.0, ":", "provisional, E = 12 MPa")):
        ax[0].plot(100 * (lam - 1), E / 3 * (lam - lam ** -2), ls, color="k", lw=1.4, label=lab)
    ax[0].axvspan(14.5, 20, color="#f3c623", alpha=0.15, lw=0)
    ax[0].text(15, 0.3, "beyond the\ntested strain", fontsize=7, color="#7a6400")
    ax[0].set_xlabel("engineering strain (%)")
    ax[0].set_ylabel("engineering stress (MPa)")
    ax[0].set_title("Tension: printed on edge vs flat", fontsize=10)
    ax[0].legend(fontsize=7, loc="upper left")
    style_ax(ax[0])
    rows = [r for r in csv.reader(open(raw / "C1.csv"))][1:]
    e = np.array([abs(float(r[0])) for r in rows])
    s = np.array([abs(float(r[1])) for r in rows])
    ax[1].plot(100 * e, s, "s-", ms=3, color="#2e9e5b", label="C1 compression (one fast run)")
    lam = np.linspace(1, 0.88, 60)
    for E, ls, lab in ((28.6, "--", "Neo-Hookean, E = 28.6 MPa"), (20.98, "-", "tension fit, 20.98 MPa")):
        ax[1].plot(100 * (1 - lam), -E / 3 * (lam - lam ** -2), ls, color="k", lw=1.2, label=lab)
    ax[1].set_xlabel("compressive strain (%)")
    ax[1].set_ylabel("compressive stress (MPa)")
    ax[1].set_title("Compression: Ø9.6 × 9.6 mm cylinder", fontsize=10)
    ax[1].legend(fontsize=7)
    style_ax(ax[1])
    fig.tight_layout()
    p = FIG / "material_curves.png"
    fig.savefig(p, dpi=170)
    plt.close(fig)
    return p


def fig_step1(rig, fea):
    fig, axs = plt.subplots(3, 4, figsize=(11, 7.6), sharey=False)
    for ax, c in zip(axs.flat, COPIES):
        d = rig[c]
        m = c[0]
        if d["s1_up"]:
            ax.plot([a for _, a in d["s1_up"]], [t for t, _ in d["s1_up"]], "o-", ms=3, color=PAL[m], label="loading")
        if d["s1_down"]:
            ax.plot([a for _, a in d["s1_down"]], [t for t, _ in d["s1_down"]], "o--", ms=3, color=PAL[m], alpha=0.5,
                    mfc="white", label="unloading")
        key = {"A1-P": "A", "A2-P": "A", "B1-P": "B1", "B2-P": "B2", "H1-P": "H", "H2-P": "H", "K2-P": "K", "C-P": "C"}.get(c)
        if key and key in fea:
            lev = MODULE[m]["lever"]
            cur = fea[key]["curve"]
            ax.plot([q["angle"] for q in cur], [q["moment"] / lev for q in cur], "-", color="k", lw=1.1,
                    label="FEA (calibrated)")
        ax.axvline(30, color="#bbb", lw=0.8)
        ax.set_title(f"{c}: " + MODULE[m]["name"].split(",")[0], fontsize=8)
        ax.set_xlim(-30, 85)
        if d["s1_up"]:
            ax.set_ylim(0, max(t for t, _ in d["s1_up"]) * 1.1)
        else:
            ax.text(0.5, 0.5, "not tested\n(" + ("PLA parts too weak" if m == "K" else "") + ")", ha="center",
                    va="center", transform=ax.transAxes, fontsize=8, color=MUTED.hexval().replace("0x", "#"))
        style_ax(ax)
        ax.tick_params(labelsize=7)
    for ax in axs[-1]:
        ax.set_xlabel("joint angle (°)", fontsize=8)
    for ax in axs[:, 0]:
        ax.set_ylabel("tendon tension T (N)", fontsize=8)
    axs.flat[0].legend(fontsize=6.5, loc="upper left")
    fig.tight_layout()
    p = FIG / "step1_curves.png"
    fig.savefig(p, dpi=160)
    plt.close(fig)
    return p


def fig_t30(rows):
    labs = [r["copy"] for r in rows]
    x = np.arange(len(rows))
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.bar(x - 0.27, [r["pred_design"] or 0 for r in rows], 0.27, color="#c9d3e0", label="predicted before the tests (design geometry, 21 MPa)")
    ax.bar(x, [r["fea_cal"] or 0 for r in rows], 0.27, color="#5b8fd1", label="FEA, calibrated material, measured strips")
    ax.bar(x + 0.27, [r["rig"] or 0 for r in rows], 0.27, color="#1d2430", label="rig, step 1")
    ax.set_xticks(x, labs, fontsize=8)
    ax.set_ylabel("tendon pull to reach 30° (N)")
    ax.legend(fontsize=7.5, frameon=False)
    style_ax(ax)
    fig.tight_layout()
    p = FIG / "t30_compare.png"
    fig.savefig(p, dpi=170)
    plt.close(fig)
    return p


def fig_step2(rig):
    tested = [c for c in COPIES if not c.startswith("K")]
    held = []
    for c in tested:
        hs = [r["W"] for r in rig[c]["s2"] if r["T30"] is not None and r["W"]]
        held.append(max(hs) if hs else 0.0)
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.8), gridspec_kw=dict(width_ratios=[1.2, 1]))
    ax[0].bar(range(len(tested)), held, color=[PAL[c[0]] for c in tested])
    ax[0].axhline(1.96, color="k", ls="--", lw=1)
    ax[0].text(len(tested) - 0.5, 2.03, "target 2 N (204 g)", ha="right", fontsize=7.5)
    ax[0].set_xticks(range(len(tested)), tested, fontsize=7.5, rotation=0)
    ax[0].set_ylabel("largest fingertip load held at 30° (N)")
    ax[0].set_title("Step 2: fingertip load held", fontsize=10)
    style_ax(ax[0])
    # T at 30 deg vs W, measured, with the lever theory
    for c in ("A1-P", "A2-P", "H1-P", "H2-P", "C-P", "B1-P"):
        d = rig[c]
        m = c[0]
        pts = [(0.0, d["T30"])] + [(r["W"], r["T30"]) for r in d["s2"] if r["T30"] is not None]
        ax[1].plot([p[0] for p in pts], [p[1] for p in pts], "o", color=PAL[m], ms=4, label=c)
        Ws = np.linspace(0, max(p[0] for p in pts), 10)
        lev = MODULE[m]["lever"]
        ax[1].plot(Ws, (Ws * FINGERTIP_L * np.cos(np.radians(30)) + d["T30"] * lev) / lev, "-", color=PAL[m], lw=0.8, alpha=0.6)
    ax[1].set_xlabel("fingertip load W (N)")
    ax[1].set_ylabel("tendon tension at 30° (N)")
    ax[1].set_title("Step 2: measured (dots) vs lever theory (lines)", fontsize=10)
    ax[1].legend(fontsize=6.5, ncol=2, frameon=False)
    style_ax(ax[1])
    fig.tight_layout()
    p = FIG / "step2.png"
    fig.savefig(p, dpi=170)
    plt.close(fig)
    return p


def fig_step4(rig):
    ts = [1, 10, 60, 600]
    keys = ["1s", "10s", "60s", "600s"]
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.7), sharey=True)
    for c in COPIES:
        d = rig[c]
        if d["s4"]["held"][0] is None:
            continue
        rest = d["rest"] or 0.0
        for j, a in enumerate(ax):
            vals = [d["s4"][k][j] for k in keys]
            pts = [(t, v - rest) for t, v in zip(ts, vals) if v is not None]
            if pts:
                a.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", ms=3.5, color=PAL[c[0]], label=c,
                       ls="-" if c[1] in "1-" else "--")
    for a, ttl in zip(ax, ("first time", "after 1,000 cycles")):
        a.set_xscale("log")
        a.set_xticks(ts, ["1 s", "10 s", "60 s", "10 min"])
        a.axhspan(-5, 5, color="#2e9e5b", alpha=0.1, lw=0)
        a.set_title(f"Step 4 spring-back, {ttl}", fontsize=10)
        a.set_xlabel("time after release from 60°")
        style_ax(a)
    ax[0].set_ylabel("angle left above the resting angle (°)")
    ax[1].legend(fontsize=6.5, ncol=2, frameon=False)
    ax[0].text(1.1, 3.2, "pass band ±5°", fontsize=7, color="#2e7d4a")
    fig.tight_layout()
    p = FIG / "step4.png"
    fig.savefig(p, dpi=170)
    plt.close(fig)
    return p


def fig_step5(rig):
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 3.7))
    for c in ("C-P", "H1-P", "A1-P", "B1-P"):
        pts = rig[c]["s5"]
        if not pts:
            continue
        T0 = pts[0]["T30"]
        ax[0].plot([p["n"] for p in pts], [100 * (p["T30"] - T0) / T0 for p in pts], "o-", ms=3.5, color=PAL[c[0]], label=c)
        ax[1].plot([p["n"] for p in pts], [p["rest"] for p in pts], "o-", ms=3.5, color=PAL[c[0]], label=c)
    ax[0].axhspan(-20, 20, color="#2e9e5b", alpha=0.1, lw=0)
    ax[0].set_ylabel("change in tendon pull to 30° (%)")
    ax[0].set_title("Step 5: pull to 30° (fingertip weight on)", fontsize=10)
    ax[1].set_ylabel("resting angle (°)")
    ax[1].axhspan(-5, 5, color="#2e9e5b", alpha=0.1, lw=0)
    ax[1].set_title("Step 5: resting angle", fontsize=10)
    for a in ax:
        a.set_xlabel("cycles (0-60°)")
        style_ax(a)
        a.legend(fontsize=7, frameon=False)
    fig.tight_layout()
    p = FIG / "step5.png"
    fig.savefig(p, dpi=170)
    plt.close(fig)
    return p


def fig_step3(rig):
    rows = [(c, rig[c]["s3"]) for c in COPIES if rig[c]["s3"].get("how")]
    fig, ax = plt.subplots(figsize=(7.5, 2.9))
    for i, (c, s) in enumerate(rows):
        none = str(s["how"]).startswith("none")
        ax.barh(i, s["T"], color=PAL[c[0]], hatch="//" if none else None, edgecolor="white")
        ax.text(s["T"] + 0.6, i, ("no failure (stop reached)" if none else s["how"]), va="center", fontsize=8)
    ax.axvline(47, color="k", ls=":", lw=1)
    ax.text(46.5, len(rows) - 0.4, "rig limit 47 N", ha="right", fontsize=7)
    ax.set_yticks(range(len(rows)), [c for c, _ in rows], fontsize=8)
    ax.set_xlabel("tendon tension when it gave way, held at 30° (N)")
    ax.set_xlim(0, 62)
    style_ax(ax)
    fig.tight_layout()
    p = FIG / "step3.png"
    fig.savefig(p, dpi=170)
    plt.close(fig)
    return p


def fig_theory():
    """Sketch of the forces on the joint on the rig: tendon at lever r, fingertip load at L."""
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.set_aspect("equal")
    ax.axis("off")
    th = np.radians(30)
    ax.plot([-40, 0], [0, 0], color="#555", lw=10, solid_capstyle="butt", alpha=0.35)
    ax.text(-38, 4.5, "proximal phalanx (fixed)", fontsize=8)
    ex, ey = 46 * np.cos(th), 46 * np.sin(th)
    ax.plot([0, ex], [0, ey], color="#1f5fa8", lw=10, solid_capstyle="butt", alpha=0.35)
    ax.text(ex * 0.45 - 8, ey * 0.45 + 5, "distal phalanx + adapter", fontsize=8, rotation=30)
    ax.add_patch(plt.Circle((0, 0), 2.2, color="k"))
    ax.text(-4, -7, "joint centre", fontsize=8)
    ax.annotate("", xy=(-40, 3.4), xytext=(-8, 3.4), arrowprops=dict(arrowstyle="->", color="#c23b3b", lw=1.6))
    ax.text(-34, 7.6, "tendon T, at lever r above the centre", fontsize=8, color="#c23b3b")
    ax.plot([0, 0], [0, 3.4], color="#c23b3b", lw=1)
    ax.text(1.2, 0.8, "r", fontsize=9, color="#c23b3b")
    fx, fy = FINGERTIP_L * np.cos(th), FINGERTIP_L * np.sin(th)
    ax.annotate("", xy=(fx, fy - 15), xytext=(fx, fy), arrowprops=dict(arrowstyle="->", color="#2e9e5b", lw=1.6))
    ax.text(fx + 1.5, fy - 12, "fingertip load W\n(44.8 mm hole)", fontsize=8, color="#2e9e5b")
    ax.plot([0, fx], [-12, -12], color="#2e9e5b", lw=0.8)
    ax.text(fx / 2 - 6, -16.5, "L cos θ = 44.8 cos θ", fontsize=8, color="#2e9e5b")
    a = np.linspace(0, th, 20)
    ax.plot(14 * np.cos(a), 14 * np.sin(a), color="k", lw=0.8)
    ax.text(15.5, 3, "θ", fontsize=9)
    ax.text(-40, -24, "Moment balance about the joint centre:   T · r  =  M_spring(θ)  +  W · L cos θ", fontsize=9)
    ax.set_xlim(-42, 62)
    ax.set_ylim(-27, 30)
    p = FIG / "theory_forces.png"
    fig.savefig(p, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return p


def video_stills():
    """Still frames from the videos: (file, [times as fractions of the clip])."""
    picks = {
        "material_tests/tension_compression_test_setup_2026-11-21.mp4": [0.375, 0.875],
        "assembly/typeB_phalanx_assembly_timelapse_2026-11-24.mp4": [0.375, 0.875],
        "setup/test4_cyclic_fatigue_setup_2026-11-27.mp4": [0.125, 0.625],
        "setup/test5_fingertip_load_setup_2026-11-29.mp4": [0.5],
    }
    out = {}
    for rel, fr in picks.items():
        src = MEDIA / rel
        if not src.exists() or not shutil.which("ffmpeg"):
            continue
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(src)], capture_output=True, text=True).stdout.strip() or 0)
        paths = []
        for k, x in enumerate(fr):
            p = FIG / f"still_{src.stem}_{k}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * x:.2f}", "-i", str(src), "-frames:v", "1",
                            "-vf", "scale=720:-2", "-q:v", "3", str(p)], check=False)
            if p.exists():
                paths.append(p)
        out[rel] = paths
    return out


# ---------------------------------------------------------------------------
# the report
# ---------------------------------------------------------------------------
def story():
    global PREP
    FIG.mkdir(parents=True, exist_ok=True)
    PREP = FIG / "prep"
    PREP.mkdir(exist_ok=True)
    setup, rig = load_rig()
    fea = fea_curves()
    calrows = {r["copy"]: r for r in json.loads((REPO / "results/rig_tests/calibrated_resolve.json").read_text())}
    summ = {r["copy"]: r for r in json.loads((REPO / "results/rig_tests/rig_steps_summary.json").read_text())}
    mat = json.loads((CAL / "A.json").read_text())["material"]
    stills = video_stills()
    f_mat, f_s1, f_s2, f_s3, f_s4, f_s5, f_th = (fig_material(), fig_step1(rig, fea), fig_step2(rig), fig_step3(rig),
                                                 fig_step4(rig), fig_step5(rig), fig_theory())
    s = []
    # ---------------------------------------------------------------- cover
    s += [Spacer(1, 38 * mm), P("BARNES Type B finger joints", "title"),
          P("Experimental report", "cover2"), Spacer(1, 3 * mm),
          P("TPU material tests and PIP joint rig tests · 21-30 November 2026", "sub"), Spacer(1, 12 * mm)]
    tiles = [("20.96 MPa", "TPU modulus, printed on edge<br/>(12 MPa assumed before)"),
             ("12 modules", "8 designs, up to 5 rig tests each"),
             ("2.94 N", "largest fingertip load held at 30°<br/>(C; target 2 N)"),
             ("10,000", "cycles survived unchanged<br/>by C, the rolling-contact joint")]
    tt = Table([[[Paragraph(v, S["big"]), Spacer(1, 3), Paragraph(t, S["tile"])] for v, t in tiles]],
               colWidths=[W / 4] * 4)
    tt.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.6, RULE), ("INNERGRID", (0, 0), (-1, -1), 0.6, RULE),
                            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f6f8fb")),
                            ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    s += [tt, Spacer(1, 12 * mm)]
    s += BOX([
        "<b>Summary.</b> We printed SUNLU TPU 90A specimens and twelve PIP joint modules (eight designs), measured the "
        "material, and put every module through up to five rig tests: the tendon pull to close it, the fingertip load "
        "it holds, where it gives way, how it springs back, and how it survives 10,000 cycles.",
        "<b>Material.</b> E = 20.96 MPa printed on edge (21.86 flat), far above the 12 MPa all earlier predictions "
        "assumed, so every predicted force rose by 1.75×. A Neo-Hookean fit (µ0 = 7.0 MPa) is valid to 14.5 % strain.",
        "<b>Joints.</b> The FEA predicts the free closing pull of the plain flexures (A, B) within 5-13 % once the "
        "measured strip sizes are used; pinned joints read 40-80 % high (hinge friction). Under fingertip load almost "
        "every flexure failed by <b>sideways buckling</b>, which the in-plane analyses never modelled. Only <b>C, the "
        "rolling-contact joint</b>, held the 2 N target, did not give way at the rig's 47 N, sprang back within 1° and "
        "stayed within ±20 % over 10,000 cycles. H (pinned) is second, A third; B, E, F and G are ruled out; K's PLA "
        "pin broke.",
    ])
    s += [NextPageTemplate("body"), PageBreak()]
    toc = TableOfContents()
    toc.levelStyles = [S["toc1"], S["toc2"]]
    toc.dotsMinLevel = 0
    s += [P("Contents", "h1"), toc, PageBreak()]

    # ---------------------------------------------------------------- 1
    s += [P("1. Aims and what was tested", "h1")]
    s += [P("Type B is a tendon-driven finger whose joints are printed TPU modules pinned between printed phalanges. "
            "All design decisions until now came from FEA at a guessed material stiffness. The experiments had three "
            "aims:")]
    s += B(["<b>Calibrate the material</b>: measure the TPU's stiffness on the spool the joints are printed from, so the "
            "predictions can be put on a real basis.",
            "<b>Test the joints as joints</b>: tendon pull, fingertip load, failure, spring-back and fatigue, on a "
            "bending rig that holds a finger the way the hand does.",
            "<b>Check the predictions and pick a design</b>: compare each module with what the analyses said, find "
            "what the analyses miss, and rank the designs."])
    tl = [["Date", "What"],
          ["21 Nov", "Material tests: tension specimens E1-1, E2-1 (on edge), F1-1, F2-1 (flat); compression cylinders C1, C2"],
          ["23 Nov", "Rig set-up (pulley friction 4.25 %, 29 °C); H1-P, K1-P"],
          ["24 Nov", "H2-P; phalanx assembly (time-lapse)"],
          ["25 Nov", "A1-P, A2-P, B1-P"],
          ["26 Nov", "B2-P, C-P, E-P, F-P, G-P"],
          ["27-30 Nov", "Cycling on the servo four-bar rig: 1,000 cycles for step 4, 10,000 cycles for step 5 (C, B1, H1, A1)"]]
    s += [T(tl, widths=[22 * mm, W - 22 * mm]), Spacer(1, 6)]
    s += [P("1.1 The modules", "h2")]
    rows = [["Label", "Design", "Idea", "Phalanges", "Copies"]]
    for m, cps in (("A", "A1-P, A2-P"), ("B", "B1-P, B2-P"), ("C", "C-P"), ("E", "E-P"), ("F", "F-P"), ("G", "G-P"),
                   ("H", "H1-P, H2-P"), ("K", "K1-P, K2-P")):
        rows.append([f"<b>{m}</b> ({cps})", MODULE[m]["name"], MODULE[m]["idea"], MODULE[m]["phal"], str(len(cps.split(",")))])
    s += [T(rows, widths=[23 * mm, 34 * mm, W - 103 * mm, 30 * mm, 16 * mm])]
    s += FIGURE(fig_modules(), "Figure 1. The eight module designs (CAD renders of the PIP modules; H and K shown "
                "fitted between their phalanges, module in blue).", max_h=118 * mm)
    if stills.get("assembly/typeB_phalanx_assembly_timelapse_2026-11-24.mp4"):
        s += ROW(stills["assembly/typeB_phalanx_assembly_timelapse_2026-11-24.mp4"], 48 * mm,
                 "Figure 2. Assembling a Type B finger (stills from the time-lapse): threading the tendon line through the "
                 "phalanges and the module.")
    s += [SECTION()]

    # ---------------------------------------------------------------- 2
    s += [P("2. Theory and expectations", "h1")]
    s += [P("2.1 The material model", "h2")]
    s += [P("TPU is a rubber-like solid: nearly incompressible and non-linear. The analyses use the one-constant "
            "Neo-Hookean model. For a strip pulled to stretch λ = 1 + ε, the engineering stress is")]
    s += EQ(r"\sigma = \frac{E}{3}\left(\lambda - \frac{1}{\lambda^{2}}\right) \quad\Rightarrow\quad "
            r"E = \frac{3\sigma}{(1+\varepsilon) - (1+\varepsilon)^{-2}}")
    s += [P("and in compression (ε counted positive)")]
    s += EQ(r"E = \frac{3\sigma}{(1-\varepsilon)^{-2} - (1-\varepsilon)}")
    s += [P("E here is the small-strain Young's "
            "modulus; the shear modulus is µ = E/3. Taking E from each reading with this formula, rather than the "
            "straight-line slope, removes the curve's bending-over, which would read about 10 % low. "
            "<b>Expectation:</b> SUNLU publishes no modulus; the plausible range for a 90A TPU was 5.3-19.3 MPa, and "
            "all earlier analyses used 12 MPa. Every force and moment in them scales in direct proportion to E.")]
    s += [P("2.2 What closes the joint: tendon pull and lever", "h2")]
    s += FIGURE(f_th, "Figure 3. Forces on the joint on the rig. The tendon runs at lever r above the joint centre; the "
                "fingertip load hangs from the adapter's 44.8 mm hole.", max_h=62 * mm)
    s += [P("With no fingertip load the tendon only has to bend the TPU:")]
    s += EQ(r"T = \frac{M_{spring}(\theta)}{r} \qquad k_{bend} \propto \frac{E\,w\,t^{3}}{\ell}")
    s += [P("where M_spring is the "
            "joint's bending moment at angle θ (from the FEA) and r the tendon lever: 3.40 mm for the deep modules "
            "(A, C, E), 1.93 mm as built (B, F, G), 2.75 mm for H and 2.60 mm for K about their pins, 2.35 mm for C. "
            "For a strip of thickness t, width w and free length ℓ, bending stiffness goes as <b>E w t³ / ℓ</b>, so a "
            "10 % thinner print is about 27 % softer: printed sizes matter as much as the material.")]
    s += [P("2.3 Fingertip load: the lever penalty", "h2")]
    s += [P("With a fingertip load W at the 44.8 mm hole, moment balance about the joint centre gives")]
    s += EQ(r"T\,r = M_{spring}(\theta) + W\,L\cos\theta \quad\Rightarrow\quad "
            r"T = T_{free} + W\,\frac{L\cos\theta}{r}, \qquad L = 44.8\ \mathrm{mm}")
    s += [P("At 30° the ratio 44.8 cos 30° / r is 11.4 (deep), 14.1 (H), 16.5 (C) and 20.1 (as built): every newton at "
            "the fingertip costs 11-20 N of tendon, and that tension squeezes the joint along its length. "
            "<b>Expectation:</b> a module needs about 23-40 N of tendon to hold the 2 N target at 30°, inside the rig's "
            "47 N; the question is whether the joint survives the squeeze.")]
    s += [P("2.4 The squeeze: buckling", "h2")]
    s += [P("The tendon pushes the two phalanges together. A thin strip loaded end-on buckles at the Euler load")]
    s += EQ(r"P_{cr} = \frac{\pi^{2} E I}{(K\ell)^{2}}, \qquad I_{in\,plane} = \frac{w\,t^{3}}{12}, "
            r"\qquad I_{sideways} = \frac{t\,w^{3}}{12}")
    s += [P("using the first I for bending in the joint's plane and the second for bending sideways. "
            "For the crossed strips w ≈ t (A: 1.97 × 1.97 mm), so the strip is no stiffer sideways than in plane, and "
            "nothing but the phalanges' own fit stops a sideways fold. The round-2 FEA studied the squeeze <i>in plane</i> "
            "(with a 1 % sideways nudge) and predicted capacities of 18-53 N for A, 29 N for B. The pinned designs "
            "(H, K) put the squeeze on a pin; C's lobes take it in compression.")]
    s += [P("2.5 Strain limit and spring-back", "h2")]
    s += EQ(r"\varepsilon_{surface} \approx \frac{t}{2R}")
    s += [P("is a bent strip's surface strain for a bend radius R. The designs were held to a peak "
            "strain of 20 %, well below TPU's break (several hundred %), to keep creep and permanent set small; the "
            "calibration covers only 0-14.5 %. <b>Expectation:</b> joints kept under 20 % spring back to within 5° and "
            "survive 1,000 cycles.")]
    s += [P("2.6 What the tester was told to expect (docs/12, at E = 21 MPa)", "h2")]
    rows = [["Module", "Tendon pull to 30°, no fingertip load", "Expected way of giving way"]]
    for m in ("A", "B", "C", "E", "F", "G", "H", "K"):
        rows.append([f"<b>{m}</b> {MODULE[m]['name']}", EXPECT[m][0], EXPECT[m][1]])
    s += [T(rows, widths=[62 * mm, 40 * mm, W - 102 * mm])]
    s += [P("<b>Pass criteria</b> (each design): holds at least 2 N at the fingertip at 30°; gives way gradually (squash), "
            "not suddenly (buckle or twist); springs back to within 5° after 10 min; survives 1,000 cycles. Cycling "
            "stop rule: the tendon pull to 30° changes by 20 %, or the resting angle by 5°.")]
    s += [SECTION()]

    # ---------------------------------------------------------------- 3
    s += [P("3. Material tests (specimens)", "h1")]
    s += [P("3.1 Set-up and method", "h2")]
    s += [P("Specimens were printed with the joints (same spool and presets, 100 % infill): tension strips standing on "
            "edge (E1 1.0 mm, E2 2.0 mm), the way the joint strips are printed, and 1BA dog-bones flat (F1, F2), plus "
            "Ø10 × 10 mm cylinders for compression. <b>Tension</b>: each specimen hung from a top grip, loaded with "
            "weighed masses in steps, 30 s per step, the gap between two marks read for strain. <b>Compression</b>: a "
            "drill press pushed down on a lever over the cylinder; the scale under the lever's other end read 1/30 of "
            "the force, a caliper read the compression. E for each specimen is the mean of the per-reading E between "
            "2 % and 10 % strain (section 2.1).")]
    row = [p for p in (DOCFIG / "specimen_tests/print_orientation.png", MAT / "tension_rig_asbuilt.png") if p.exists()]
    s += ROW(row, 50 * mm, "Figure 4. Left: how each specimen sat on the print bed. Right: the tension rig as built "
             "(diagram from the setup video, not to scale).")
    row = [p for p in (MAT / "compression_rig_asbuilt.png", MAT / "photo_compression_rig.jpg") if p.exists()]
    s += ROW(row, 50 * mm, "Figure 5. The compression rig: diagram (left; the lever's tilt is exaggerated) and a frame "
             "from the setup video (right): lever, hinge bracket on wooden blocks, press above the cylinder, leg on the scale.")
    st = stills.get("material_tests/tension_compression_test_setup_2026-11-21.mp4")
    if st:
        s += ROW(st, 52 * mm, "Figure 6. Stills from the test video (21 Nov): the drill press over the lever and "
                 "cylinder, the caliper used as a height gauge, and the laptop logging the readings.")
    s += [P("3.2 Results", "h2")]
    rows = [["Specimen", "What", "Area (mm²)", "E (MPa)", "Note"],
            ["E1-1", "tension, on edge, 1.0 mm", "5.80", "21.85", "16 readings"],
            ["E2-1", "tension, on edge, 2.0 mm", "11.01", "20.27", "15 readings"],
            ["F1-1", "tension, flat dog-bone, 1.0 mm", "5.00", "25.41", "16 readings"],
            ["F2-1", "tension, flat dog-bone, 2.0 mm", "9.54", "18.75", "16 readings"],
            ["C1", "compression, cylinder", "72.4", "28.63", "one fast run, held steps not used"],
            ["C2", "compression, cylinder", "72.4", "(80.2)", "not used: the length reading started offset"],
            ["<b>Edge, E1 + E2</b>", "all readings 2-10 %", "", "<b>20.96</b>", "the main value: joint strips are printed this way"],
            ["Flat, F1 + F2", "all readings 2-10 %", "", "21.86", ""]]
    s += [T(rows, widths=[26 * mm, 46 * mm, 20 * mm, 18 * mm, W - 110 * mm])]
    s += FIGURE(f_mat, "Figure 7. Left: tension curves of the four specimens with the calibrated Neo-Hookean fit and the "
                "old 12 MPa assumption. Right: compression of C1 against Neo-Hookean curves at 28.6 MPa and at the "
                "tension value.", max_h=78 * mm)
    s += [P("3.3 What it means", "h2")]
    s += B([
        "<b>The TPU is 1.75 times stiffer than assumed</b> (21 vs 12 MPa) and above the expected 5.3-19.3 MPa range. Every "
        "earlier force and moment was multiplied by 21/12.",
        "<b>Print direction hardly matters</b>: edge 20.96 vs flat 21.86 MPa (4 %), well under the 15 % that would have "
        "called for separate values. But the two thicknesses of one orientation differ by up to 30 % (F1 25.4, F2 18.8), "
        "so the specimen-to-specimen spread (±2.9 MPa on the edge pair) is the real uncertainty.",
        "<b>Compression reads 35 % stiffer</b> (28.6 MPa). Part of that is normal for a short cylinder with friction at its "
        "ends; the run was also loaded fast, which stiffens a viscoelastic material.",
        f"<b>The calibrated model</b>: Neo-Hookean fitted with HyperelasticModel.fit_uniaxial to the edge data: "
        f"C10 = {mat['C10_MPa']:.3f} MPa, µ0 = {mat['mu0_MPa']:.3f} MPa, E0 = {mat['E0_MPa']:.2f} MPa, "
        f"{mat['fit_points']} points, RMS error 0.124 MPa (4.6 % of the range), valid 0-14.5 % strain, at 29 °C, "
        "one copy per specimen. Mooney-Rivlin and Yeoh fit no better on this data.",
        "<b>Caveats</b>: one copy of each specimen; the conditioning loads were much lighter than asked, so first-stretch "
        "stiffening may be in the data; tested at 29 °C (above the 20-25 °C asked).",
    ])
    s += [SECTION()]

    # ---------------------------------------------------------------- 4
    s += [P("4. The joint rig, set-up and measured geometry", "h1")]
    s += [P("The rig holds a finger palm side up at a table edge: Phalanx 1 on a fixed post, the module, Phalanx 2, and a "
            "load adapter in place of the fingertip with a pointer over a protractor. The tendon runs back over a "
            "bearing pulley to a hanger of weights (tension T); a second hanger on the adapter's 44.8 mm hole gives the "
            "fingertip load W. Steps 1-3 used hanging weights; for the cycling (steps 4 and 5) a servo four-bar "
            "linkage drove the finger 0-60° under Arduino control.")]
    row = [p for p in (DOCFIG / "test_rig/rig_overview.png", DOCFIG / "test_rig/rig_side_60.png") if p.exists()]
    s += ROW(row, 55 * mm, "Figure 8. The bending rig (CAD): overview (left) and side view at 60° with the angle read "
             "where the pointer crosses the protractor (right).")
    s += FIGURE(DOCFIG / "test_rig/rig_exploded.png", "Figure 9. Assembly order: base, pulley, Phalanx 1, module, "
                "Phalanx 2, adapter, tendon and hangers.", max_h=70 * mm)
    st4 = stills.get("setup/test4_cyclic_fatigue_setup_2026-11-27.mp4", [])
    photo5 = MEDIA / "setup/test5_fingertip_load_setup_2026-11-29.jpg"
    if st4:
        s += ROW(st4, 48 * mm, "Figure 10. The servo four-bar rig cycling a finger for step 4 (no fingertip weight): "
                 "servo, crank, coupler and rocker over the protractor base, driven by an Arduino Uno from a 2-cell "
                 "battery (stills from the video, 27 Nov).")
    if photo5.exists():
        s += FIGURE(photo5, "Figure 11. Step 5 set-up (29 Nov): the four-bar rig clamped at the table edge, the line "
                    "over the edge to the hanging weight, Arduino and 12 V supply under the table, laptop logging, and "
                    "the scale used to weigh the loads.", max_h=80 * mm)
    s += [P("4.1 Set-up values", "h2")]
    s += B([f"Room temperature {setup['temp']} °C throughout (above the 20-25 °C asked; TPU softens slightly when warm).",
            f"Pulley friction {setup['friction']:.2f} % (8.5 g to start 200 g moving); the workbook reduces every tension by it.",
            "Hanger masses were entered as 0 kg, so the tensions and fingertip loads exclude the hangers' own mass "
            "(under 20 g each by the procedure); each value may be low by up to about 0.2 N.",
            "Angles read by eye on 5° ticks: about ±2°."])
    s += [P("4.2 Measured strip sizes", "h2")]
    s += [P("Each module was measured at three points before testing. The prints came out thinner than designed for "
            "B and C and wider for K; H's thickness and width were entered the wrong way round (1.37 × 2.10 mm, the "
            "same strips as B1), and so were K's (entered 1.0 × 1.73, design 1.75 × 0.90). By the w t³ rule these differences "
            "change the stiffness by −26 % to +8 %.")]
    rows = [["Copy", "Design t × w (mm)", "Measured t × w (mm)", "Stiffness vs design", "Module mass (g)"]]
    for c in COPIES:
        d = rig[c]
        m = c[0]
        t_, w_ = d["t"], d["w"]
        if c.startswith("H") and t_ and w_ and t_ < w_:
            pass
        swapped = c[0] in "HK" and t_ and w_ and ((c[0] == "H" and t_ > w_) or (c[0] == "K" and t_ < w_))
        if swapped:
            t_, w_ = w_, t_
        dt = MODULE[m]["design"]
        try:
            td, wd = [float(x) for x in dt.replace("strap ", "").replace("t ", "").replace("w ", "").split(" × ")]
            k = f"{(w_ * t_ ** 3) / (wd * td ** 3):.2f}" if t_ and w_ else "–"
        except ValueError:
            k = "–"
        rows.append([c, dt, f"{f(t_)} × {f(w_)}" + (" (t/w swapped back)" if swapped else ""), k, f(d["mass"], 1)])
    s += [T(rows, widths=[18 * mm, 40 * mm, 50 * mm, 30 * mm, W - 138 * mm])]
    s += [SECTION()]

    # ---------------------------------------------------------------- 5
    s += [P("5. Step 1: free closing curve", "h1")]
    s += [P("<b>Method.</b> No fingertip load. Tendon weight added in small steps (20 g, then 50 g past 200 g) until "
            "the angle stopped growing, then removed in steps. <b>Theory:</b> T = M_spring(θ)/r (section 2.2); the curve "
            "should rise roughly linearly and stop where the collars meet (74-78° for the B5 types). The gap between "
            "loading and unloading measures friction and the TPU's hysteresis.")]
    s += EXPOBS("Tendon pull to 30°: A 2.3 N, B 1.7 N, G 1.4 N, H 1.0 N, K 0.9 N, C 0.35 N, E and F about 0.05 N. Curves rise steadily and stop where the collars meet (74-78°).", "A and B within 5-13 % of the FEA at their measured sizes. H and K 40-80 % high (pin and plate friction). C 1.03 N: three times the hand estimate, matching the FEA. E and F about 0.35 N, almost all friction. Stops at 72-80°.")
    s += FIGURE(f_s1, "Figure 12. Tendon tension against angle for every copy (dots: loading; open dots: unloading) "
                "with the calibrated FEA (moment ÷ lever, at the measured strip sizes) where it was run.", max_h=150 * mm)
    rows_t30 = []
    tab = [["Copy", "Predicted before (N)", "FEA calibrated (N)", "Rig (N)", "Rig ÷ FEA", "Largest angle (°)", "Rest after unloading (°)"]]
    pred_design = {"A": 2.3, "B": 1.7, "C": 0.35, "E": 0.04, "F": 0.07, "G": 1.4, "H": 1.0, "K": 0.9}
    for c in COPIES:
        d = rig[c]
        if d["T30"] is None:
            continue
        cr = calrows.get(c)
        fe = cr["T30_calibrated_N"] if cr else None
        rows_t30.append(dict(copy=c, pred_design=pred_design[c[0]], fea_cal=fe, rig=d["T30"]))
        last_down = d["s1_down"][-1][1] if d["s1_down"] else None
        tab.append([c, f(pred_design[c[0]]), f(fe), f"<b>{f(d['T30'])}</b>", f(d["T30"] / fe) if fe else "–",
                    f(d["maxang"], 0), f(last_down, 1)])
    s += [T(tab, widths=[16 * mm, 28 * mm, 28 * mm, 18 * mm, 18 * mm, 26 * mm, W - 134 * mm])]
    s += FIGURE(fig_t30(rows_t30), "Figure 13. Tendon pull to reach 30°: the prediction given to the tester (design "
                "sizes), the FEA re-solved at the calibrated material and measured sizes, and the rig.", max_h=68 * mm)
    s += [P("<b>Results and discussion</b>", "h3")]
    s += B([
        "<b>A and B match the FEA within 5-13 %</b> once the measured strips are used (A1 1.05, A2 0.95, B1 1.13, B2 1.04). "
        "B's readings first looked 11-24 % low against the prediction; that was its thinner print, not the model.",
        "<b>H and K read 40-80 % high</b> (H1 1.42, H2 1.78, K2 1.49). The FEA is frictionless; the extra is most likely "
        "rub between the PLA plates and on the pin. K2 also stayed at 17.5° when fully unloaded: the pin binds.",
        "<b>C matches the free-flexion FEA</b> (1.03 N rig vs 1.13 N) but not the old hand estimate (0.35 N).",
        "<b>E and F</b> needed 0.33-0.38 N, against 0.04-0.07 N predicted: almost all of it is friction in the knuckle; "
        "both also sagged badly at rest (−25° and −15°).",
        "<b>G</b> needed 1.41 N, half of what its measured (thicker, wider) leaves predict: the leaves buckle sideways "
        "instead of bending (seen again in step 2). Re-measure G before reading more into it.",
        "<b>Hysteresis</b>: on unloading most joints stayed 6-17° bent with no tendon weight (A, B, C, H, K; G 28°), i.e. friction "
        "in the tendon path and pulley, plus the TPU's own hysteresis, holds them. The 4.25 % pulley friction is "
        "corrected; the friction of the line in the phalanx channels is not.",
        "<b>Range</b>: the B5 types stopped at 72-80° (collars meeting, as predicted 74-78°); C at 64°; A at 71-78°.",
    ])
    s += [SECTION()]

    # ---------------------------------------------------------------- 6
    s += [P("6. Step 2: fingertip load held", "h1")]
    s += [P("<b>Method.</b> A rest block holds the adapter at 0°. For fingertip loads of 50, 100, 200, 300 and 500 g, "
            "tendon weight is added until the adapter lifts off the block, then to 30° and 60°. <b>Theory:</b> "
            "T ≈ T_free + W · 44.8 cos θ / r (section 2.3). <b>Expected:</b> each module would need about 23-40 N to "
            "hold 2 N at 30°, inside the rig's 47 N, unless the squeeze buckled it.")]
    s += EXPOBS("About 23-40 N of tendon holds the 2 N target at 30°, inside the rig’s 47 N. Risk: the squeeze buckles the strips in plane (FEA capacities 18-53 N).", "<b>Only C held 2 N</b> (2.94 N); A1 once. A, B, E, F, G <b>buckled sideways</b> at 0.5-2 N; H held 0.98 N and did not lift off at 2 N. Measured tension is 20-50 % below the lever line for A and C.")
    s += FIGURE(f_s2, "Figure 14. Left: the largest fingertip load each copy held at 30° (dashed: the 2 N target). Right: "
                "tendon tension at 30° against fingertip load, measured (dots) and from the lever balance (lines, using "
                "each copy's own free pull and its nominal lever).", max_h=78 * mm)
    tab = [["Copy", "Held at 30° (N)", "T at 30° for 0.49 / 0.98 / 1.96 / 2.94 N (N)", "What stopped it"]]
    for c in COPIES:
        if c.startswith("K"):
            continue
        d = rig[c]
        sm = summ[c]["step2"]
        bys = {round(r["W"], 2): r["T30"] for r in d["s2"] if r["W"]}
        vals = " / ".join(f(bys.get(w), 1) for w in (0.49, 0.98, 1.96, 2.94))
        why = "held 2 N" if sm["holds_2N"] else ("held 2 N once, then buckled sideways" if sm["held_only_once"] else sm["failure"])
        tab.append([c, f"<b>{f(sm['held_at_30_N'])}</b>", vals, why])
    tab.append(["K1-P, K2-P", "–", "–", "PLA hinge pin broke at the first load; tests stopped"])
    s += [T(tab, widths=[20 * mm, 22 * mm, 56 * mm, W - 98 * mm])]
    s += [P("<b>Results and discussion</b>", "h3")]
    s += B([
        "<b>Only C held the 2 N target</b> (2.94 N; at 4.9 N the tendon needed more than the rig gives). A1 held 2 N once "
        "and then buckled sideways at that load on every try; A2, H1 and H2 held 0.98 N; B1, E, F 0.49 N; B2 and G "
        "nothing.",
        "<b>The failure was sideways buckling, not lack of strength</b>: A, B, E, F and G all folded out of the joint's "
        "plane. This is the mode section 2.4 warned about and the in-plane FEA could not show. The two designs with "
        "sideways guidance did not buckle: H (pin in outer plates) and C (lobes).",
        "<b>H didn't lift off at 200 g</b> although that needed only about 28 N by the lever balance; the reason is not "
        "recorded (pin friction, or the plates binding under the squeeze, are the likely ones).",
        "<b>The lever balance over-predicts the tension for A and C</b> (figure 14, right): measured tensions are 20-50 % "
        "below the lines. For C this means its effective tendon lever is about twice the nominal 2.35 mm, consistent "
        "with the pivot moving along the lobes as they roll. For H the measured points sit on or near the line.",
        "H1 and H2 at 50 g were run without the rest block (noted in the workbook); their lift-off values are not "
        "comparable with the others'.",
    ])
    s += [SECTION()]

    # ---------------------------------------------------------------- 7
    s += [SECTION()]
    s += [P("7. Step 3: where it gives way", "h1")]
    s += [P("<b>Method.</b> (One copy of each two-copy design; single copies last.) A stop clamped above the adapter holds the "
            "joint at 30° with 50-100 g at the fingertip to steady it; tendon weight is added in 100-200 g steps until "
            "the joint gives way (an angle jump, a twist, a squash) or the 4.8 kg stop. <b>Expected:</b> see section 2.6.")]
    s += EXPOBS("A: no failure at 0° (18 N at 60°). B: buckles at 29 N. H, K: nothing up to 47 N. C: at least 19 N. E, F: at least 9-10 N, may snap sideways.", "H2 and C: nothing up to 45-47 N, back to 0°. A2 twisted at 9.9 N (left 6°). B2 squashed at 11.7 N and recovered. F twisted at 24.4 N (left 35° bent).")
    s += FIGURE(f_s3, "Figure 15. Tendon tension at which each tested copy gave way while held at 30° (hatched: reached "
                "the rig's limit without failing).", max_h=62 * mm)
    tab = [["Copy", "Expected", "Measured", "Left at, 1 min after (°)", "Gradual?"]]
    for c in COPIES:
        s3 = rig[c]["s3"]
        if not s3.get("how"):
            continue
        how = s3["how"]
        meas = f"none up to {s3['T']:.0f} N" if str(how).startswith("none") else f"{how} at {s3['T']:.1f} N"
        tab.append([c, EXPECT[c[0]][1], f"<b>{meas}</b>", f(num(s3["rest_after"]), 0), str(s3["gradual"] or "–")])
    s += [T(tab, widths=[16 * mm, 66 * mm, 40 * mm, 28 * mm, W - 150 * mm])]
    s += [P("One destructive test per copy: for H, A and B, step 3 was run on copy 2 (H2, A2, B2) and step 5 on copy 1 "
            "(H1, A1, B1), the reverse of the plan, which is equally valid. C, the single copy, did both: step 3 (no "
            "failure at 47 N) and then 10,000 cycles. E and G, single copies, were not taken to step 3: both had "
            "already buckled sideways at the first fingertip load in step 2.", "cap")]
    s += [P("<b>Results and discussion</b>", "h3")]
    s += B([
        "<b>H2 and C met their expectations</b>: no failure at the rig's 45-47 N, and both returned to 0°. The pin and the "
        "lobes carry the squeeze. C then went on to 10,000 cycles unchanged, so the 47 N squeeze did it no lasting harm.",
        "<b>A2 gave way far below expectation</b>: it twisted at 9.9 N (expected no failure at 0°, about 18 N at 60°) and "
        "was left 6° bent. The prediction assumed in-plane buckling; the real mode was a twist out of plane.",
        "<b>B2 squashed at 11.7 N</b> (expected buckling at 29 N) and recovered to within 5°: the gentlest failure, and the "
        "only one that matched the 'squash' pass criterion.",
        "<b>F twisted at 24.4 N</b>, more than its 10 N lower bound, but was left 35° bent: a permanent failure.",
        "Pattern: every free flexure failed out of plane at 10-25 N of tendon, i.e. 0.6-1.5 N at the fingertip.",
    ])

    # ---------------------------------------------------------------- 8
    s += [SECTION()]
    s += [P("8. Step 4: spring-back", "h1")]
    s += [P("<b>Method.</b> No fingertip load. The joint is held at 60° for 60 s with tendon weight, then the line is "
            "slackened by lifting the hanger; the angle is read 1 s, 10 s, 60 s and 10 min later. Repeated after 1,000 "
            "cycles on the four-bar rig (no fingertip weight). <b>Theory:</b> TPU is viscoelastic, so it creeps under a "
            "held strain and recovers over time; at under 20 % strain it should come back to within 5° of its resting "
            "angle in 10 min.")]
    s += EXPOBS("Back to within 5° of the resting angle 10 min after a 60 s hold at 60°, for joints kept under 20 % strain; also after 1,000 cycles.", "A, H, C: 0-3°, also after 1,000 cycles. B: 5-6°, on the limit. E, F, G: 10-20° first time, 19-47° after cycling (permanent set).")
    s += FIGURE(f_s4, "Figure 16. Angle above the resting angle after release from a 60 s hold at 60°, first time (left) "
                "and after 1,000 cycles (right). Shaded: the ±5° pass band.", max_h=76 * mm)
    tab = [["Copy", "Resting angle (°)", "1 s / 10 s / 60 s / 10 min, first (°)", "Set, first (°)",
            "1 s / 10 s / 60 s / 10 min, after 1,000 (°)", "Set after 1,000 (°)", "Within 5°?"]]
    for c in COPIES:
        d = rig[c]
        if d["s4"]["held"][0] is None:
            continue
        rest = d["rest"] or 0.0
        a = [d["s4"][k][0] for k in ("1s", "10s", "60s", "600s")]
        b = [d["s4"][k][1] for k in ("1s", "10s", "60s", "600s")]
        set1 = None if a[3] is None else abs(a[3] - rest)
        set2 = None if b[3] is None else abs(b[3] - rest)
        ok = "yes" if (set1 is not None and set1 <= 5 and (set2 is None or set2 <= 5)) else "no"
        tab.append([c, f(rest, 1), " / ".join(f(x, 1) for x in a), f(set1, 1), " / ".join(f(x, 1) for x in b), f(set2, 1),
                    f"<b>{ok}</b>"])
    s += [T(tab, widths=[15 * mm, 18 * mm, 40 * mm, 16 * mm, 40 * mm, 20 * mm, W - 149 * mm])]
    s += [P("<b>Results and discussion</b>", "h3")]
    s += B([
        "<b>A, H and C spring back well</b>: 0-3° left after 10 min, also after 1,000 cycles (H2's 10 min reading after "
        "cycling is missing; it was 6° at 60 s).",
        "<b>B is on the limit</b>: B1 6° after cycling; B2 6° first time against its −6° resting angle (the workbook "
        "cell that should compute this was overwritten with −1).",
        "<b>E, F and G take a large permanent set</b>: 10-20° first time, 19-47° after cycling. E and F also sagged "
        "−25° and −15° at rest before testing. As expected for the thin 0.75 mm return leaves of the knuckles; G's "
        "leaves buckle rather than bend, which leaves a kink.",
    ])
    s += [SECTION()]

    # ---------------------------------------------------------------- 9
    s += [P("9. Step 5: 10,000 cycles", "h1")]
    s += [P("<b>Method.</b> The four-bar rig cycled the finger 0-60° with a fingertip weight of half the step-2 load held "
            "at 30°. Every 1,000 cycles the resting angle and the tendon weight needed to reach 30° were recorded. "
            "Stop rule: pull changes by 20 % or the resting angle by 5°. <b>Expected:</b> joints that pass step 4 "
            "survive 1,000 cycles; the pull should fall slightly as the TPU softens (cyclic softening) and then settle.")]
    s += EXPOBS("Survive 1,000 cycles; a small early softening of the pull, then level.", "<b>C: within +7 % for 10,000 cycles</b>, rest angle unchanged. H1: −15 % early, then level. A1: −24 % and a 17° set (failed at 1,000). B1: −28 % at 7,000.")
    s += FIGURE(f_s5, "Figure 17. Change in the tendon pull to 30° (left) and the resting angle (right) every 1,000 "
                "cycles. Shaded: the ±20 % and ±5° stop bands.", max_h=76 * mm)
    tab = [["Copy", "Fingertip load (N)", "Start T30 (N)", "End change", "Largest change", "±20 % first crossed at",
            "Resting angle start → end (°)", "Verdict by the rules"]]
    verdict = {"C-P": "<b>passed</b> 10,000", "H1-P": "stopped at 3,000 (but scatter ≈ drift)",
               "A1-P": "<b>failed</b> at 1,000 (both rules)", "B1-P": "stopped at 7,000"}
    for c in ("C-P", "H1-P", "A1-P", "B1-P"):
        sm = summ[c].get("step5")
        if not sm:
            continue
        held = summ[c]["step2"]["held_at_30_N"]
        pts = sm["points"]
        tab.append([c, f(held / 2), f(pts[0]["T30_N"]), f"{sm['end_change_pct']:+.0f} %", f"{sm['max_abs_change_pct']:.0f} %",
                    f"{sm['stop_rule_20pct_at']:,}" if sm["stop_rule_20pct_at"] else "never",
                    f"{pts[0]['rest_deg']:g} → {pts[-1]['rest_deg']:g}", verdict[c]])
    s += [T(tab, widths=[15 * mm, 20 * mm, 18 * mm, 18 * mm, 20 * mm, 24 * mm, 28 * mm, W - 143 * mm])]
    s += [P("<b>Results and discussion</b>", "h3")]
    s += B([
        "<b>C passed</b>: its pull stayed within +7 % for 10,000 cycles (one +19 % reading at 9,000, back to +7 % at "
        "10,000) and its resting angle never moved. This is the strongest single result of the campaign.",
        "<b>H1 dropped 15-20 % in the first 1,000-3,000 cycles and then held level</b>, ending at −15 % with an unchanged "
        "resting angle: the classic early cyclic softening of TPU. By the letter of the rule it stopped at 3,000 "
        "(−22 %), but its readings scatter by as much as its drift (585-790 g of weights; 0 % at 5,000).",
        "<b>A1 failed early</b>: −21 % and a 10° set by 1,000 cycles, settling at 17° bent and about −24 %. In step 4 its "
        "1,000-cycle spring-back was only 1°: the difference is most likely the fingertip weight, which step 5 carries "
        "and step 4's cycling did not, so A1 takes a set under load. Worth confirming how each angle was read.",
        "<b>B1 drifted down</b> and crossed −20 % at 7,000 cycles (−28 %), with its resting angle moving 5°.",
        "<b>Scatter</b>: ±60-100 g on 600-800 g between checkpoints, close to the 20 % threshold; repeat readings at "
        "each checkpoint would separate drift from noise.",
    ])
    s += [SECTION()]

    # ---------------------------------------------------------------- 10
    s += [SECTION()]
    s += [P("10. FEA against the rig", "h1")]
    s += [P("After the material tests the FEA was re-run directly (not rescaled) with the calibrated material and the "
            "measured strip sizes, for the printed designs A, B, H, K and C (CalculiX, nonlinear, second-order "
            "tetrahedra; the distal collar turned as a rigid body; pinned designs about their pin).")]
    tab = [["Copy", "Pull to 30°: rescaled → calibrated (N)", "Rig (N)", "Rig ÷ calibrated", "Usable range (°), limit",
            "Peak strain in range", "Calibration flag"]]
    for c, r in calrows.items():
        tab.append([c, f"{r['T30_rescaled_N']:.2f} → <b>{r['T30_calibrated_N']:.2f}</b>", f(r["T30_rig_N"]),
                    f"<b>{r['rig_over_calibrated']:.2f}</b>", f"{r['range_calibrated_deg']:.0f}, {r['range_limit']}",
                    f"{r['peak_strain_in_range_pct']:.1f} %",
                    r["flag_peak_in_range"].replace("EXTRAPOLATED 14.5-20 %", "extrapolated").replace("BEYOND 20 % (extrapolated)", "beyond 20 %")])
    s += [T(tab, widths=[14 * mm, 40 * mm, 16 * mm, 20 * mm, 34 * mm, 24 * mm, W - 148 * mm])]
    s += [P("Calibration flag: 'extrapolated' = the peak strain in the usable range lies between the tested 14.5 % and the "
            "20 % design limit.", "cap")]
    s += B([
        "The material change alone moved every result by −0.1 % (the calibrated E0 is 20.98 MPa); the changes from the "
        "old rescaled values come from the printed sizes.",
        "<b>Every module goes past the tested 14.5 % strain somewhere in its range</b> (none past 20 %, except A at its "
        "58° limit and C), so those parts of the curves rest on the Neo-Hookean shape beyond the data.",
        "<b>C</b>: free flexion (no lobe contact) puts its 0.93 mm strap at 20 % strain by 27°; a second run forcing the "
        "lobes to roll with contact gives 19 % at 30° and 60 % at 60°, and a moment of 18.4 N·mm at 60° against 5.1 free "
        "and about 9 on the rig. The two models bracket the real joint; both say C exceeds 20 % before 60°, yet it ran "
        "10,000 cycles to 60° unchanged. So 20 % is a conservative limit for this TPU, and for C the rig outranks the "
        "FEA's strain limit.",
        "<b>What the FEA misses</b>: sideways buckling (the analyses bend in plane), friction in pins, knuckles and the "
        "tendon path, and creep/cyclic softening.",
    ])

    # ---------------------------------------------------------------- 11
    s += [SECTION()]
    s += [P("11. Expectations against outcomes, and ranking", "h1")]
    tab = [["Module", "Expected", "Observed", "Verdict"],
           ["<b>C</b> rolling contact", "light (0.35 N to 30°); ≥19 N squeeze; strap strain a worry",
            "1.03 N to 30°; held 2.94 N; no failure at 47 N; set 1°; ±7 % over 10,000 cycles", "<b>1st: passes every criterion</b>"],
           ["<b>H</b> pinned, outside", "1.0 N to 30°; no buckle to 47 N", "1.1-1.4 N (friction); held 0.98 N; no failure "
            "at 45 N; set ≤3°; −15 % after early drop", "<b>2nd</b>: strong, but needs high tendon and held < 2 N"],
           ["<b>A</b> crossed strip t2.0", "2.3 N; no failure at 0°, 18 N at 60°", "2.1-2.3 N (matches); 2 N once then "
            "buckled sideways; twisted at 9.9 N; 17° set under cycling", "<b>3rd</b>: good spring, poor stability"],
           ["<b>B</b> crossed strip t1.5", "1.7 N; buckles at 29 N", "1.3-1.5 N (thin print); ≤0.49 N; squashed at "
            "11.7 N; 5-6° set; −28 % at 7,000", "out"],
           ["<b>E, F</b> knuckles", "almost no pull; may snap sideways", "0.3-0.4 N (friction); sag at rest; buckled at "
            "0.49 N; 20-47° set", "out"],
           ["<b>G</b> dual leaf", "1.4 N; buckles sideways", "1.4 N; held nothing; 19° set", "out"],
           ["<b>K</b> inset pinned", "0.9 N; as H", "1.39 N; pin binds; PLA pin broke at the first fingertip load",
            "out (redesign the pin parts)"]]
    s += [T(tab, widths=[30 * mm, 48 * mm, 70 * mm, W - 148 * mm])]
    s += [P("The three lessons", "h3")]
    s += B([
        "<b>Sideways stability decides the joint</b>, not in-plane stiffness. Designs with a guide (lobes, pin and plates) "
        "survived the fingertip load; the free flexures folded sideways at 10-25 N of tendon.",
        "<b>The FEA is right about what it models</b>: with the measured material and sizes it predicts the free closing "
        "pull of the plain flexures within 5-13 %. Its blind spots are friction, out-of-plane buckling and fatigue.",
        "<b>The 20 % strain limit is conservative</b> for this TPU: C exceeded it in both models and survived 10,000 cycles.",
    ])

    # ---------------------------------------------------------------- 12
    s += [SECTION()]
    s += [P("12. Limitations and next tests", "h1")]
    s += B([
        "<b>One copy per specimen and mostly one copy per module</b> (C has one, and it carries the conclusion). Print and "
        "test two more C and one more H.",
        "<b>Material</b>: repeat the tension copies (E1-2, E1-3, E2-2, E2-3), run one strip to 25-30 % strain to extend the "
        "calibration, and repeat compression with held steps.",
        "<b>Rig</b>: hanger masses entered as zero; friction in the tendon channels not measured; angles ±2° by eye. Take "
        "two or three readings at each cycling checkpoint.",
        "<b>Missing data</b>: H2's 10 min spring-back after cycling; A1's step-4 vs step-5 set needs explaining; G should "
        "be re-measured. Each destructive test (3 and 5) was run on one copy per design, so neither has a repeat.",
        "<b>Analysis</b>: C with free bending, the tendon's squeeze and lobe contact together; a sideways-buckling check "
        "for the crossed strips (and a guided version of A to test the fix).",
    ])

    # ---------------------------------------------------------------- appendix
    s += [SECTION()]
    s += [P("Appendix: data, scripts and media", "h1")]
    s += B([
        "Rig workbook (all steps): " + link("results/rig_tests/rig_tests_typeB_version_1.xlsx"),
        "Steps 2-5 summary: " + link("results/rig_tests/rig_steps_summary.md") + " (made by "
        + link("scripts/summarise_rig_steps.py") + ")",
        "FEA vs rig: " + link("results/rig_tests/calibrated_resolve.md") + "; FEA results "
        + link("TYPE B/analysis/results/PIP_calibrated", tree=True),
        "Material data: " + link("results/material_tests/tension_tests_AB.xlsx") + ", "
        + link("results/material_tests/compression_test_C.xlsx") + ", ANSYS tables "
        + link("results/material_tests/ansys", tree=True),
        "Calibrated material: " + link("src/barnes_ui/core/material/calibrated.py"),
        "Test procedure: " + link("docs/12-tpu-specimen-test-procedure.md"),
        "Photos and videos: " + link("results/rig_tests/media", tree=True),
        "This report: " + link("scripts/build_experiments_report.py") + " → docs/report/BARNES_experiments_report.pdf",
    ])
    return s


class Doc(BaseDocTemplate):
    def __init__(self, path):
        super().__init__(str(path), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=17 * mm,
                         bottomMargin=17 * mm, title="BARNES Type B experimental report", author="BARNES project")
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.section = ""
        self.addPageTemplates([PageTemplate("cover", [frame], onPage=self.cover_page),
                               PageTemplate("body", [frame], onPageEnd=self.body_page)])

    def afterFlowable(self, fl):
        if isinstance(fl, Paragraph):
            st = fl.style.name
            if st == "h1" and fl.getPlainText() == "Contents":
                self.section = "Contents"
            elif st in ("h1", "h2"):
                txt = fl.getPlainText()
                key = f"h{id(fl)}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(txt, key, level=0 if st == "h1" else 1, closed=st == "h1")
                self.notify("TOCEntry", (0 if st == "h1" else 1, txt, self.page, key))
                if st == "h1":
                    self.section = txt

    def beforeDocument(self):
        self.section = ""

    def cover_page(self, canvas, doc):
        canvas.saveState()
        canvas.setFillColor(ACCENT)
        canvas.rect(0, A4[1] - 14 * mm, A4[0], 14 * mm, stroke=0, fill=1)
        canvas.rect(0, 0, 6 * mm, A4[1], stroke=0, fill=1)
        canvas.setFont("DV", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(16 * mm, 12 * mm, "BARNES project · Type B tendon-driven finger · experimental report")
        canvas.restoreState()

    def body_page(self, canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.6)
        canvas.line(16 * mm, A4[1] - 12 * mm, A4[0] - 16 * mm, A4[1] - 12 * mm)
        canvas.line(16 * mm, 12 * mm, A4[0] - 16 * mm, 12 * mm)
        canvas.setFont("DV", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(16 * mm, A4[1] - 10.5 * mm, "BARNES Type B · experimental report")
        canvas.drawRightString(A4[0] - 16 * mm, A4[1] - 10.5 * mm, self.section)
        canvas.drawRightString(A4[0] - 16 * mm, 8 * mm, f"{doc.page}")
        canvas.restoreState()


def build():
    out = OUT / "BARNES_experiments_report.pdf"
    doc = Doc(out)
    doc.multiBuild(story())
    print(out)


if __name__ == "__main__":
    build()
