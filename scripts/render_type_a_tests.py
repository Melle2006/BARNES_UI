"""Step-by-step pictures for docs/15-type-a-spring-tests.md.

    python3 scripts/render_type_a_tests.py       # needs cadquery, numba, matplotlib

Writes docs/figures/type_a_tests/:
  1_size_and_fit.png, 2_mounting.png, 2b_reading_the_angle.png, 3_test1_pin_friction.png, 4_test2_torque_angle.png,
  5_test3_opening.png, 6_test4_cycles.png
The bones, rings and guide are the CAD parts, to scale. The bent 6S leaf is the shape from the
elastica model at that angle (iteration3_a6.py). Stick, clamp, cup and phone are schematic.
Also writes docs/type_a_angle_card.pdf: the angle card and pointer, A4, print at 100 %.
"""

from __future__ import annotations

import functools
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mp  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
IT3 = REPO / "results" / "iteration3"
OUT = REPO / "docs" / "figures" / "type_a_tests"

PIN_Y, DIP = 39.18, 21.34
PLA_P, PLA_M = (0.80, 0.81, 0.84), (0.66, 0.69, 0.74)
TPU, TPU2, LID = (0.88, 0.50, 0.24), (0.33, 0.52, 0.78), (0.42, 0.70, 0.50)
WOOD, STEEL, INK, NOTE, GOOD, BAD = "#c9a77c", "#8c8c8c", "#222222", "#b5481d", "#2e7d32", "#b3261e"
FS = 10
plt.rcParams.update({"font.size": FS, "savefig.dpi": 160})


# ---------------------------------------------------------------- geometry
def tris(shape):
    v, f = shape.tessellate(0.06, 0.25)
    return np.array([(p.x, p.y, p.z) for p in v])[np.array(f)]


@functools.lru_cache(None)
def parts():
    import cadquery as cq
    load = lambda p: cq.importers.importStep(str(IT3 / p))
    a6, a8 = "a6/A6_it3_R60_t3.2_w6_tr19", "a8/A8_it3_2turn_w1.2_h1.8_s0.75_a5.5_collared.step"
    leaf = load(a6 + "_mp_body.step")
    ring = leaf.intersect(cq.Workplane().box(60, 14, 60).translate((0, 54, 0)))
    many = lambda w: np.concatenate([tris(s) for s in w.solids().vals()])
    return dict(pp=many(load("Index_PP_study.step")), mp=many(load("Index_MP_study.step")), ring=many(ring), leaf=many(leaf),
                guide=many(load(a6 + "_pp_body.step")), lid=many(load(a6 + "_lid_body.step")), a8=many(load(a8)))


@functools.lru_cache(None)
def leaf_solution():
    import iteration3_a6
    iteration3_a6.configure()
    import a6_rom_check as rom
    import make_a6_designs as a6
    a6.set_section(6.0, 3.2)
    leaf = rom.Leaf(60.0, 19.0)
    return leaf, rom.sweep(leaf, (54.0 - PIN_Y, 0.0))


@functools.lru_cache(None)
def leaf_ribbon(flex):
    """Outline of the 3.2 mm leaf in the middle phalanx's straight frame, (y, z)."""
    leaf, rows = leaf_solution()
    deg = min(rows, key=lambda d: abs(d - flex))
    s = np.asarray(leaf.shoot(*rows[deg][0]))
    c = np.c_[54.0 - s[:, 0], s[:, 1]]
    t = np.gradient(c, axis=0)
    n = np.c_[-t[:, 1], t[:, 0]] / np.linalg.norm(t, axis=1)[:, None]
    return np.r_[c + 1.6 * n, (c - 1.6 * n)[::-1]]


def place(yz, elev, flex=0.0, at=(0.0, 0.0)):
    """(y, z) in the study frame to the page: flex about the PIP pin, then tilt; the pin lands on `at`."""
    d = np.asarray(yz, float) - (PIN_Y, 0.0)
    a = np.radians(elev - flex)
    return np.stack([d[..., 0] * np.cos(a) - d[..., 1] * np.sin(a),
                     d[..., 0] * np.sin(a) + d[..., 1] * np.cos(a)], -1) + at


LIGHT = np.array([0.75, 0.15, 0.64])


def solid(ax, t, colour, proj, order, z):
    """Shaded flat view of triangles t (n, 3, 3): proj maps them to the page, order is the depth axis."""
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    axis, sign = order
    keep = n[:, axis] * sign > -0.02
    t, n = t[keep], n[keep]
    i = np.argsort(t[:, :, axis].mean(1) * sign)
    light = np.roll(LIGHT, axis) * np.where(np.arange(3) == axis, sign, 1)
    sh = 0.62 + 0.38 * np.clip(n[i] @ light, 0, 1)
    rgb = np.clip(np.array(colour)[None] * sh[:, None], 0, 1)
    ax.add_collection(PolyCollection(proj(t[i]), facecolors=rgb, edgecolors=rgb, linewidths=0.25, zorder=z))


def side(ax, t, colour, elev, flex, at, z):
    solid(ax, t, colour, lambda q: place(q[..., 1:], elev, flex, at), (0, 1), z)


def finger(ax, elev, flex, spring="6S", at=(0, 0), stick=True, stick_len=62, pins=True, tie=True):
    """The mounted finger in side view. Returns the pin and DIP hole positions on the page."""
    P = parts()
    if stick:
        ax.add_patch(mp.Polygon(place([(24, -7.4), (24, -17.4), (24 - stick_len, -17.4), (24 - stick_len, -7.4)], elev, 0, at),
                                fc=WOOD, ec=INK, lw=0.9, zorder=2))
        ax.add_patch(mp.Polygon(place([(23.5, -7.7), (23.5, -6.4), (12, -6.4), (12, -7.7)], elev, 0, at), fc="#f3e3a0", ec="none", zorder=2.5))
    side(ax, P["mp"], PLA_M, elev, flex, at, 3)
    side(ax, P["pp"], PLA_P, elev, 0, at, 4)
    if spring == "6S":
        ax.add_patch(mp.Polygon(place(leaf_ribbon(flex), elev, flex, at), fc=TPU, ec=np.array(TPU) * 0.6, lw=0.7, zorder=5))
        side(ax, P["ring"], TPU, elev, flex, at, 6)
        side(ax, P["guide"], TPU2, elev, 0, at, 7)
        side(ax, P["lid"], LID, elev, 0, at, 8)
    if tie and stick:
        ax.add_patch(mp.Polygon(place([(8.2, -18.2), (10.4, -18.2), (10.4, 5.6), (8.2, 5.6)], elev, 0, at), fc="#333333", ec="none", zorder=6.5))
    pin, dip = place((PIN_Y, 0), elev, 0, at), place((PIN_Y + DIP, 0), elev, flex, at)
    if pins:
        for p, r in ((pin, 1.6), (dip, 1.3)):
            ax.add_patch(mp.Circle(p, r, fc=STEEL, ec=INK, lw=0.8, zorder=9))
    return pin, dip


# ---------------------------------------------------------------- page helpers
def panel(ax, title, xlim, ylim):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=11, fontweight="bold", color=INK, loc="left")


def under(ax, text):
    ax.text(0.0, -0.02, text, transform=ax.transAxes, ha="left", va="top", fontsize=FS, color=INK, linespacing=1.35)


def label(ax, text, xy, xytext, colour=INK, ha="center", va="center"):
    ax.annotate(text, xy, xytext, ha=ha, va=va, fontsize=FS, color=colour, zorder=30, linespacing=1.2,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#bbbbbb", lw=0.8),
                arrowprops=dict(arrowstyle="-", color="#555555", lw=1.0, shrinkA=0, shrinkB=0))


def dim(ax, p0, p1, text=None, off=(0, 0), ha="center", va="center"):
    ax.annotate("", p0, p1, arrowprops=dict(arrowstyle="<->", color=NOTE, lw=1.3, shrinkA=0, shrinkB=0), zorder=25)
    if text:
        m = (np.array(p0) + p1) / 2 + off
        ax.text(*m, text, color=NOTE, fontsize=FS, ha=ha, va=va, zorder=26, bbox=dict(fc="white", ec="none", pad=1.0, alpha=0.9))


def arc(ax, c, r, a0, a1, text=None, tr=None, ha="center", arrow=False):
    ang = np.radians(np.linspace(a0, a1, 60))
    pts = np.c_[c[0] + r * np.cos(ang), c[1] + r * np.sin(ang)]
    ax.plot(*pts.T, color=NOTE, lw=1.7, zorder=24)
    if arrow:
        ax.annotate("", pts[-1], pts[-6], arrowprops=dict(arrowstyle="-|>", color=NOTE, lw=1.7, shrinkA=0, shrinkB=0), zorder=24)
    if text:
        m = np.radians((a0 + a1) / 2)
        tr = tr or r + 5
        ax.text(c[0] + tr * np.cos(m), c[1] + tr * np.sin(m), text, color=NOTE, fontsize=FS + 1, fontweight="bold", ha=ha,
                va="center", zorder=26, bbox=dict(fc="white", ec="none", pad=1.0, alpha=0.9))


def ray(ax, c, a, r0, r1):
    a = np.radians(a)
    u = np.array([np.cos(a), np.sin(a)])
    ax.plot(*np.array([c + r0 * u, c + r1 * u]).T, "--", color=NOTE, lw=1.1, zorder=23)


def cup(ax, dip, drop, text=None, w=13):
    x, y = dip
    ax.plot([x, x], [y, y - drop], color=INK, lw=1.2, zorder=10)
    ax.plot([x - w / 2, x, x + w / 2], [y - drop - 5, y - drop, y - drop - 5], color=INK, lw=1.0, zorder=10)
    ax.add_patch(mp.Polygon([(x - w / 2, y - drop - 5), (x + w / 2, y - drop - 5), (x + w / 2 - 1.5, y - drop - 15),
                             (x - w / 2 + 1.5, y - drop - 15)], fc="#dfeaf5", ec=INK, lw=1.0, zorder=10))
    if text:
        ax.text(x, y - drop - 17, text, ha="center", va="top", fontsize=FS, color=INK)


def clamp(ax, elev, at=(0, 0), s=-33, text="clamp"):
    c = place((s, -12.4), elev, 0, at)
    ax.add_patch(mp.Rectangle((c[0] - 7, c[1] - 11), 14, 22, fc="#5c6670", ec=INK, lw=0.9, zorder=12))
    ax.text(*c, text, color="white", ha="center", va="center", fontsize=8, zorder=13, rotation=90)


def push(ax, tip, frm):
    ax.annotate("", tip, frm, arrowprops=dict(arrowstyle="-|>", color=INK, lw=2.4, mutation_scale=18), zorder=28)


def clock(ax, c, text, r=5):
    ax.add_patch(mp.Circle(c, r, fc="white", ec=INK, lw=1.2, zorder=20))
    ax.plot([c[0], c[0], c[0] + 0.55 * r], [c[1] + 0.7 * r, c[1], c[1]], color=INK, lw=1.2, zorder=21)
    ax.text(c[0], c[1] - r - 2, text, ha="center", va="top", color=NOTE, fontsize=FS, fontweight="bold")


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.15, facecolor="white")
    plt.close(fig)
    print("wrote", OUT / name)


# ---------------------------------------------------------------- figures
def fig_size():
    P = parts()
    fig, ax = plt.subplots(2, 2, figsize=(12, 7.6), gridspec_kw=dict(hspace=0.42, wspace=0.12))
    a = ax[0, 0]
    panel(a, "6S leaf: thickness (side view)", (0, 62), (-6, 27))
    solid(a, P["leaf"], TPU, lambda q: q[..., 1:], (0, 1), 3)
    for y in (31, 37, 43):
        col = P["leaf"][np.abs(P["leaf"][:, :, 1].mean(1) - y) < 1.2]
        zz = col[..., 2][col[..., 2] > 8]
        a.annotate("", (y, zz.max() - 0.1), (y, zz.max() + 5), arrowprops=dict(arrowstyle="-|>", color=NOTE, lw=1.4), zorder=20)
        a.annotate("", (y, zz.min() + 0.1), (y, zz.min() - 5), arrowprops=dict(arrowstyle="-|>", color=NOTE, lw=1.4), zorder=20)
    a.text(37, 21.5, "3.2 mm at three points", color=NOTE, ha="center", fontsize=FS)
    label(a, "T-head", (8.3, 12), (6, 22))
    label(a, "ring for the\nmiddle phalanx", (52, 0), (38, -2))
    under(a, "Calipers across the leaf's thin direction. Accept 2.9 to 3.5 mm.\n0.1 mm changes the torque by about 10 %.")

    a = ax[0, 1]
    panel(a, "6S guide, lid off: slider travel (top view)", (0, 62), (-15, 18))
    top = lambda q: np.stack([q[..., 1], q[..., 0]], -1)
    solid(a, P["guide"], TPU2, top, (2, 1), 3)
    solid(a, P["leaf"], TPU, top, (2, 1), 5)
    dim(a, (6.7, 11.5), (25.7, 11.5), "slides 19 mm", (0, 3))
    a.plot([25.7, 25.7], [-6, 12.5], ":", color=NOTE, lw=1.3, zorder=20)
    dim(a, (37, -3), (37, 3))
    a.text(38, -6.5, "width 6.0 mm", color=NOTE, ha="center", fontsize=FS, zorder=30)
    label(a, "T-head", (8, 0), (4, -11.5))
    under(a, "Push the T-head along the channel by hand: it must run all\n19 mm without catching. Then press the lid on.")

    a = ax[1, 0]
    panel(a, "8S strip: width (top view) and height (side view)", (10, 60), (-36, 13))
    solid(a, P["a8"], TPU2, top, (2, 1), 3)
    solid(a, P["a8"], TPU2, lambda q: np.stack([q[..., 1], q[..., 2] - 34], -1), (0, 1), 3)
    a.text(34.5, 10, "width 1.2 mm, across the strip, at three points", color=NOTE, ha="center", fontsize=FS)
    strip = P["a8"][(P["a8"][:, :, 1].mean(1) > 22) & (P["a8"][:, :, 1].mean(1) < 47)]
    for y in (26.4, 34.5, 42.5):
        c = strip[np.abs(strip[:, :, 1].mean(1) - y) < 0.7][..., 0].mean()
        a.add_patch(mp.Circle((y, c), 1.9, fc="none", ec=NOTE, lw=1.6, zorder=20))
    a.annotate("", (34.5, -23.0), (34.5, -18.5), arrowprops=dict(arrowstyle="-|>", color=NOTE, lw=1.4), zorder=20)
    a.annotate("", (34.5, -25.0), (34.5, -29.5), arrowprops=dict(arrowstyle="-|>", color=NOTE, lw=1.4), zorder=20)
    a.text(34.5, -30, "height 1.8 mm", color=NOTE, ha="center", va="top", fontsize=FS)
    under(a, "Accept 1.6 to 2.0 mm high and 1.1 to 1.3 mm wide.\nThe strip must not touch the finger at 0°.")

    a = ax[1, 1]
    panel(a, "Both springs: ring fit and pen mark", (-24, 34), (-16, 17))
    a.add_patch(mp.Circle((-9, 0), 7.4, fc=PLA_P, ec=INK, lw=0.9))
    a.add_patch(mp.Wedge((-9, 0), 8.6, -30, 210, width=1.2, fc=TPU2, ec=INK, lw=0.9))
    a.text(-9, 0, "Ø14.8\nbone", ha="center", va="center", fontsize=FS)
    x = 7.4 * np.cos(np.radians(30))
    dim(a, (-9 - x, -10.5), (-9 + x, -10.5), "opening 12.8 mm, palm side", (0, -3))
    solid(a, P["pp"][P["pp"][:, :, 1].mean(1) > 15], PLA_P, lambda q: q[..., 1:] + np.array([-5, 0]), (0, 1), 3)
    ring = P["a8"][P["a8"][:, :, 1].max(1) < 21.05]
    solid(a, ring, TPU2, lambda q: q[..., 1:] + np.array([-5, 0]), (0, 1), 5)
    a.plot([13.5, 21], [2, 2], color="black", lw=3, zorder=9)
    label(a, "pen line across\nring and bone", (20, 2), (27, 13))
    under(a, "Clip on from the back of the finger. The ring must not turn by hand.\nIf the two halves of the line separate later, the ring has slipped.")
    save(fig, "1_size_and_fit.png")


def fig_mount():
    fig, ax = plt.subplots(2, 2, figsize=(12, 8.6), gridspec_kw=dict(hspace=0.36, wspace=0.08))
    lim = ((-78, 38), (-34, 27))
    P = parts()
    a = ax[0, 0]
    panel(a, "1. Glue the proximal phalanx to a stick, palm side down", *lim)
    a.add_patch(mp.Polygon(place([(24, -7.4), (24, -17.4), (-38, -17.4), (-38, -7.4)], 0), fc=WOOD, ec=INK, lw=0.9, zorder=2))
    a.add_patch(mp.Polygon(place([(23.5, -7.7), (23.5, -6.4), (12, -6.4), (12, -7.7)], 0), fc="#f3e3a0", ec="none", zorder=5))
    side(a, P["pp"], PLA_P, 0, 0, (0, 0), 4)
    a.add_patch(mp.Polygon(place([(8.2, -18.2), (10.4, -18.2), (10.4, 5.6), (8.2, 5.6)], 0), fc="#333333", ec="none", zorder=6.5))
    p, e = place((PIN_Y, 0), 0), place((24, 0), 0)
    a.plot([e[0]] * 2, [-17, -25], ":", color=NOTE, lw=1.2)
    a.plot([p[0]] * 2, [0, -25], ":", color=NOTE, lw=1.2, zorder=20)
    dim(a, (e[0], -23), (p[0], -23), "15 mm clear", (0, -4))
    label(a, "zip tie round the neck", place((9.3, 5), 0), (-46, 18))
    label(a, "hot glue, under the bone only", place((14, -7), 0), (-50, -27))
    label(a, "back of the finger", place((26, 7.4), 0), (2, 19))
    under(a, "Stick about 10 × 10 × 100 mm. Stop it 15 mm before the pin hole,\nor the finger cannot close to 90°.")

    a = ax[0, 1]
    panel(a, "2. Pin the middle phalanx on", *lim)
    pin, dip = finger(a, 0, 0, None)
    label(a, "PIP: M3 bolt or\n3 mm steel rod", pin, (-18, 20))
    label(a, "DIP hole: 3 mm\nbamboo skewer", dip, (21, 20))
    dim(a, (pin[0], -12), (dip[0], -12), "21.3 mm", (0, -4))
    a.plot([pin[0]] * 2, [0, -13.5], ":", color=NOTE, lw=1.2, zorder=20)
    a.plot([dip[0]] * 2, [0, -13.5], ":", color=NOTE, lw=1.2, zorder=20)
    under(a, "Weigh the bare middle phalanx first and check the 21.3 mm\nwith calipers. Both go in the Setup sheet.")

    a = ax[1, 0]
    panel(a, "3. Clip the spring on and draw the pen lines", *lim)
    finger(a, 0, 0, "6S")
    for y0, y1 in ((26.5, 32), (45.5, 51)):
        a.plot(*place([(y0, 3), (y1, 3)], 0).T, color="black", lw=2.6, zorder=20)
    label(a, "guide and lid", place((12, 14), 0), (-50, 18))
    label(a, "leaf", place((39, 13.3), 0), (4, 22))
    label(a, "pen lines", place((48, 3), 0), (28, 17))
    q = place((30.5, 3), 0)
    a.plot([q[0], 19], [q[1], 15.5], color="#555555", lw=1.0, zorder=21)
    under(a, "6S is shown. 8S goes on the same way, strip on the back of the finger.\nDo Test 1 before this step, with no spring on.")

    a = ax[1, 1]
    panel(a, "4. Hang the cup from the DIP rod (end view)", (-34, 34), (-36, 16))
    for sgn in (-1, 1):
        a.add_patch(mp.Rectangle((3.1 if sgn > 0 else -7.4, -6), 4.3, 12, fc=PLA_M, ec=INK, lw=0.9, zorder=3))
    a.add_patch(mp.Rectangle((-9, -1.5), 24, 3, fc="#e3c48f", ec=INK, lw=0.8, zorder=4))
    a.plot([-0.5, 0.5], [0, 0], color=INK, lw=7, zorder=6)
    cup(a, (0, 0), 14)
    label(a, "thread tied in the\nmiddle of the skewer", (0.8, -9), (20, -13))
    label(a, "3 mm skewer,\nabout 25 mm", (-8, 0), (-23, 7))
    label(a, "cup: foil for 8S,\nplastic for 6S", (-5, -25), (-23, -21))
    under(a, "One thread in the middle does not twist the joint. Make it 100 mm long (drawn\nshort here) so the cup hangs below the angle card. Water: 1 mL = 1 g.")
    save(fig, "2_mounting.png")


# ---- the angle card. Page frame: PIP pin at (0, 0), finger along +x, palm down (-y), mm.
R_IN, R_OUT, POINTER = 42.0, 62.0, 60.0


def card_outline():
    """Closed outline of the card, with the window cut in from the 0° side."""
    p = lambda r, a: np.c_[r * np.cos(np.radians(a)), r * np.sin(np.radians(a))]
    return np.r_[p(R_OUT, np.linspace(8, -176, 185)), p(9, np.linspace(-176, -455, 100)),
                 p(R_IN, np.linspace(-95, 8, 104))]


def draw_card(ax, elev=0.0, z=14, fs=7.5, alpha=0.94):
    a = np.radians(elev)
    M = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    ax.add_patch(mp.Polygon(card_outline() @ M, fc="#fffdf3", ec=INK, lw=0.8, zorder=z, alpha=alpha))
    for d in range(-5, 96):
        t = np.radians(-d)
        u = np.array([np.cos(t), np.sin(t)])
        L = 8 if d % 10 == 0 else 5.5 if d % 5 == 0 else 3.5
        ax.plot(*(np.array([(R_OUT - 1) * u, (R_OUT - 1 - L) * u]) @ M).T, color=INK, lw=0.9 if d % 5 == 0 else 0.45, zorder=z + 1)
        if d % 10 == 0:
            ax.text(*((R_OUT - 13.5) * u @ M), str(d), fontsize=fs, ha="center", va="center", rotation=elev - d, color=INK, zorder=z + 1)


def draw_pointer(ax, ang, z=17, at=(0, 0)):
    a = np.radians(ang)
    M = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    ax.add_patch(mp.Polygon(np.array([(-5, -4), (28, -4), (POINTER, 0), (28, 4), (-5, 4)]) @ M + at, fc="#f7d9d2", ec=NOTE, lw=1.0, zorder=z, alpha=0.95))
    ax.plot(*(np.array([(0, 0), (POINTER, 0)]) @ M + at).T, color=NOTE, lw=0.9, zorder=z + 1)
    for d, r in ((0, 1.6), (DIP, 1.5)):
        ax.add_patch(mp.Circle(np.array([d, 0]) @ M + at, r, fc="white", ec=INK, lw=0.9, zorder=z + 2))


def fig_angle():
    fig, ax = plt.subplots(2, 2, figsize=(12, 10.2), gridspec_kw=dict(hspace=0.3, wspace=0.08))
    a = ax[0, 0]
    panel(a, "1. Read the pointer line on the card: 35° here", (-68, 68), (-68, 30))
    finger(a, 0, 35, "6S")
    draw_card(a)
    draw_pointer(a, -35)
    a.add_patch(mp.Rectangle((-44, -16.4), 24, 8, fc="none", ec=GOOD, lw=1.8, ls="--", zorder=20))
    label(a, "card, taped to the stick:\ndoes not move", (-32, -16), (-42, 18))
    label(a, "pointer, on both pins:\nmoves with the finger", (30, -21), (38, 20))
    under(a, "Look square on, with one eye in line with the PIP pin. Read to 1°\n(1° is about 1 mm on the scale). Take a photo as a record.")

    a = ax[0, 1]
    panel(a, "2. Order on the pins (from above)", (-34, 44), (-36, 14))
    P = parts()
    tp = lambda q: np.stack([q[..., 1] - PIN_Y, -q[..., 0]], -1)
    solid(a, P["mp"], PLA_M, tp, (2, 1), 3)
    solid(a, P["pp"], PLA_P, tp, (2, 1), 4)
    a.add_patch(mp.Rectangle((-1.5, -21), 3, 30, fc=STEEL, ec=INK, lw=0.8, zorder=5))
    a.add_patch(mp.Rectangle((DIP - 1.5, -16), 3, 24, fc="#e3c48f", ec=INK, lw=0.8, zorder=5))
    a.add_patch(mp.Rectangle((-3.2, -10), 6.4, 2.5, fc="#777777", ec=INK, lw=0.8, zorder=6))
    a.add_patch(mp.Rectangle((-34, -10.9), 43, 0.9, fc="#fffdf3", ec=INK, lw=0.9, zorder=7))
    a.add_patch(mp.Rectangle((-3.2, -11.9), 6.4, 1.0, fc="#777777", ec=INK, lw=0.8, zorder=6))
    a.add_patch(mp.Rectangle((-5, -12.8), 42, 0.9, fc="#f7d9d2", ec=NOTE, lw=0.9, zorder=7))
    a.add_patch(mp.Rectangle((-3.4, -16.5), 6.8, 2.4, fc="#444444", ec=INK, lw=0.8, zorder=6))
    a.add_patch(mp.Rectangle((-34, -5), 19, 10, fc=WOOD, ec=INK, lw=0.8, zorder=2))
    a.add_patch(mp.Rectangle((-30, -10), 12, 5, fc="#9fc79f", ec=INK, lw=0.8, zorder=7))
    label(a, "2.5 mm of washers\n(5 × M3)", (-3, -8.7), (-22, -20))
    label(a, "card", (8, -10.4), (13, -24))
    label(a, "pointer", (33, -12.4), (34, -21))
    label(a, "nut, left loose", (-3, -15.3), (-20, -30))
    label(a, "washer", (3, -11.4), (12, -32))
    label(a, "5 mm packing\non the stick", (-26, -6), (-24, 10))
    label(a, "skewer: tape the\npointer to it", (DIP, -15.5), (32, -31))
    under(a, "Bottom of the picture is the side you look from. M3 bolt, 35 mm, head at the back.\nNothing may squeeze the joint: it must still swing freely.")

    a = ax[1, 0]
    panel(a, "3. Set the zero, once, before clipping a spring on", (-68, 68), (-66, 30))
    finger(a, 0, 0, None)
    draw_card(a)
    draw_pointer(a, 0)
    a.add_patch(mp.Rectangle((-24, 7.6), 52, 5, fc="#f3e6a0", ec=INK, lw=0.9, zorder=18))
    for x in range(-22, 28, 2):
        a.plot([x, x], [7.6, 9.2], color=INK, lw=0.5, zorder=19)
    label(a, "steel ruler, flat on the\nback of both phalanges", (-10, 11), (-38, 23))
    label(a, "pointer on 0", (57, 0), (50, 16), NOTE)
    under(a, "The joint has no stop at 0° and can bend backwards, so do not judge\nstraight by eye. Turn the card until the pointer reads 0, then tape it down.")

    a = ax[1, 1]
    panel(a, "4. Set the pose with the phone's level on the stick", (-66, 66), (-52, 40))
    for cx, e, t in ((-44, -90, "Test 1\n90° (plumb)"), (-4, 45, "Test 2\n45° up"), (44, 0, "Test 3\n0° (level)")):
        t0 = np.radians(e)
        M = np.array([[np.cos(t0), np.sin(t0)], [-np.sin(t0), np.cos(t0)]])
        q = lambda b: np.array(b) @ M + (cx, 0)
        a.add_patch(mp.Polygon(q([(-20, -5), (20, -5), (20, 5), (-20, 5)]), fc=WOOD, ec=INK, lw=0.9))
        a.add_patch(mp.Polygon(q([(-14, -5), (12, -5), (12, -9), (-14, -9)]), fc="#2b2b2b", ec=INK, lw=0.9))
        a.text(cx, -30, t, ha="center", va="top", fontsize=FS, color=NOTE, fontweight="bold", linespacing=1.3)
    label(a, "phone edge\non the stick", q([(0, -9)])[0], (44, -20))
    under(a, "Use the Measure or a level app, to within 1°. Take the phone off again\nbefore reading. Check the pose again after moving the clamp.")
    save(fig, "2b_reading_the_angle.png")


def card_pdf():
    """A4 sheet at true scale: card, two pointers and a 100 mm check bar."""
    fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4))
    a = fig.add_axes([0, 0, 1, 1])
    a.axis("off")
    a.set_xlim(-105, 105)
    a.set_ylim(-205, 92)
    a.text(-90, 78, "Type A angle card", fontsize=16, fontweight="bold")
    a.text(-90, 72, "Print at 100 % (no 'fit to page'). The bar below must measure exactly 100 mm.\n"
           "Glue the sheet to thin card, then cut along the outlines. Make the holes at the crosses.", fontsize=10, va="top", linespacing=1.4)
    a.plot([-50, 50], [54, 54], color=INK, lw=1.2)
    for x in range(-50, 51, 10):
        a.plot([x, x], [54, 56.5 if x % 50 else 58], color=INK, lw=1)
    a.text(0, 50, "100 mm", ha="center", va="top", fontsize=9)
    draw_card(a, fs=9, alpha=1)
    a.add_patch(mp.Circle((0, 0), 1.6, fc="none", ec=INK, lw=0.7, zorder=20))
    a.plot([-3, 3], [0, 0], color=INK, lw=0.5, zorder=20)
    a.plot([0, 0], [-3, 3], color=INK, lw=0.5, zorder=20)
    a.text(-33, -13, "tape to the stick here", fontsize=8, ha="center", va="center", zorder=20, color=GOOD)
    a.text(13, 4, "cut out this window", fontsize=8, color="#777777")
    a.text(0, -73, "Card: Ø3.2 mm hole for the PIP bolt. Finger points right, palm down.", ha="center", fontsize=9)
    for y, t in ((-95, "Pointer"), (-118, "Spare pointer")):
        draw_pointer(a, 0, at=(-28, y))
        a.text(-90, y, t, fontsize=10, va="center")
    a.text(-90, -132, "Left hole Ø3.2 mm (PIP bolt, turns freely). Right hole Ø3 mm (skewer, tight). Holes 21.3 mm apart.\n"
           "If your PIP-to-DIP distance differs, move the right hole along the line.", fontsize=9, va="top", linespacing=1.4)
    out = REPO / "docs" / "type_a_angle_card.pdf"
    fig.savefig(out)
    plt.close(fig)
    print("wrote", out)


def fig_t1():
    fig, ax = plt.subplots(1, 3, figsize=(12, 5.6), gridspec_kw=dict(wspace=0.05))
    lim = ((-36, 36), (-46, 83))
    for a, flex, title in zip(ax, (0, 30, 8), ("1. Finger straight down, no spring", "2. Bend to about 30°, let go gently", "3. Read where it stops")):
        panel(a, title, *lim)
        pin, dip = finger(a, -90, flex, None)
        clamp(a, -90, s=-30)
        if flex:
            ray(a, pin, -90, 8, 42)
    label(ax[0], "stick on the\npalm side", (-14, 24), (-26, 8))
    label(ax[0], "no cup: only the\nskewer and pointer", (0, -21.3), (20, -38))
    arc(ax[1], (0, 0), 34, -90, -120, "30°", 41)
    push(ax[1], (4, -22), (20, -22))
    ax[1].text(22, -28, "your finger", ha="center", fontsize=FS)
    arc(ax[2], (0, 0), 36, -90, -98)
    label(ax[2], "resting angle:\nenter this", (-2.5, -36), (-22, -38), NOTE)
    ax[2].text(20, -34, "dashed line:\nplumb (0°)", ha="center", va="center", fontsize=FS, color=NOTE)
    under(ax[0], "Check that the stick is plumb with the\nphone's level.")
    under(ax[1], "Bend it towards the palm, as in normal use.\nDo not drop or flick it.")
    under(ax[2], "Three tries. Pass: average 10° or less.\nMore means a tight pin: ease the hole.")
    save(fig, "3_test1_pin_friction.png")


def fig_t2():
    fig = plt.figure(figsize=(12, 10.6))
    g = fig.add_gridspec(2, 1, height_ratios=(1.45, 1), hspace=0.1)
    top = g[0].subgridspec(1, 2, width_ratios=(1.45, 1), wspace=0.08)
    a = fig.add_subplot(top[0])
    panel(a, "The setup (side view, as the phone sees it)", (-72, 76), (-74, 48))
    flex = 35
    pin, dip = finger(a, 45, flex, "6S")
    clamp(a, 45, s=-30)
    cup(a, dip, 38)
    base = place((-38, -7.4), 45)
    ray(a, pin, 45, 8, 48)
    ray(a, pin, 45 - flex, 26, 48)
    arc(a, pin, 42, 45, 45 - flex, "flexion", 54)
    e = place((6, -17.4), 45)
    a.plot([e[0] - 2, e[0] + 26], [e[1], e[1]], "--", color=NOTE, lw=1.1, zorder=23)
    arc(a, e, 20, 0, 45, "45°", 27)
    label(a, "stick, clamped to\nthe table edge", place((-14, -17), 45), (0, -62))
    label(a, "back of the finger up,\npalm down", place((20, 16), 45), (-50, 22))
    label(a, "mass pulls\nstraight down", (dip[0], dip[1] - 24), (52, -30))
    label(a, "wait 10 s after\neach change", (dip[0] + 5, dip[1] - 48), (54, -52))
    a = fig.add_subplot(top[1])
    panel(a, "Where the phone goes (from above)", (-38, 46), (-62, 28))
    P = parts()
    tp = lambda q: np.stack([q[..., 1] - PIN_Y, q[..., 0]], -1)
    a.add_patch(mp.Rectangle((-62, -5), 48, 10, fc=WOOD, ec=INK, lw=0.9, zorder=1))
    for k, c, z in (("mp", PLA_M, 3), ("pp", PLA_P, 4), ("leaf", TPU, 5), ("guide", TPU2, 6), ("lid", LID, 7)):
        solid(a, P[k], c, tp, (2, 1), z)
    a.add_patch(mp.FancyBboxPatch((-17, -53), 34, 5, boxstyle="round,pad=0.6", fc="#2b2b2b", ec=INK, zorder=5))
    for x in (-24, 24):
        a.plot([0, x], [-47, -9], "--", color=NOTE, lw=1.1)
    a.plot([0, 0], [-47, -9], color=NOTE, lw=1.3)
    a.plot([0, 3, 3], [-12.0, -12.0, -9], color=NOTE, lw=1.1)
    a.text(0, -58, "phone on a stand, level with the PIP pin", ha="center", va="top", fontsize=FS)
    label(a, "square to the\nfinger's side", (0, -28), (28, -36), NOTE)
    label(a, "PIP pin", (0, -7), (-26, -20))
    low = g[1].subgridspec(1, 4, wspace=0.04)
    data = ((2, "Empty cup", "6S: near 0°\n8S: already about 20°"), (30, "30°", "6S: about 29 g\n8S: about 1 g"),
            (60, "60°", "6S: about 45 g\n8S: about 5 g"), (85, "85°: last reading", "6S: about 71 g\n8S: about 11 g"))
    for i, (f, title, txt) in enumerate(data):
        a = fig.add_subplot(low[i])
        panel(a, title, (-46, 38), (-62, 30))
        pin, dip = finger(a, 45, f, "6S", stick_len=40)
        cup(a, dip, 18 if f < 80 else 14)
        under(a, txt)
    fig.text(0.125, 0.045, "Masses are predictions. Then take them off in the same steps and read again. At 90° the bones touch: a reading there does not count.",
             fontsize=FS, color=NOTE)
    save(fig, "4_test2_torque_angle.png")


def fig_t3():
    fig, ax = plt.subplots(2, 3, figsize=(12, 8.4), gridspec_kw=dict(hspace=0.2, wspace=0.08))
    lim = ((-77, 44), (-62, 28))
    steps = ((90, "1. Push until the bones touch"), (6, "2. Let go, wait 10 s, read"), (90, "3. Hold it there for 60 s"), (8, "4. Let go, read three times"))
    for a, (f, title) in zip((*ax[0], ax[1, 0]), steps):
        panel(a, title, *lim)
        pin, dip = finger(a, 0, f, "6S")
        clamp(a, 0, s=-28)
        cup(a, dip, 14 if f > 50 else 22)
        if f > 50:
            push(a, (dip[0] + 9, dip[1] + 5), (dip[0] + 25, dip[1] + 5))
        else:
            ray(a, pin, 0, 26, 43)
            ray(a, pin, -f, 26, 43)
            arc(a, pin, 38, 0, -f)
    label(ax[0, 0], "dummy fingertip:\nmass from Setup", (-5, -46), (-42, -46))
    label(ax[0, 0], "horizontal,\npalm down", place((-10, -10), 0), (-60, 14))
    label(ax[0, 1], "opening\nangle", (38, -2), (30, 16), NOTE)
    clock(ax[0, 1], (-28, -38), "10 s")
    clock(ax[0, 2], (-28, -38), "60 s")
    for x, t in ((-46, "1 s"), (-26, "10 s"), (-6, "10 min")):
        clock(ax[1, 0], (x, -38), t)
    under(ax[0, 0], "One fingertip on the back of the middle\nphalanx. The bones stop it at 90°.")
    under(ax[0, 1], "Slide your finger away; do not flick. Three\ntries, use the middle one. Pass: 10° or less.")
    under(ax[0, 2], "Keep it still. The spring creeps while\nit is held bent.")
    under(ax[1, 0], "Film it; take 1 s and 10 s from the video.\nPass: the 10 min angle is within 5° of step 2.")
    for a, f, title, col, txt in ((ax[1, 1], 6, "Expected: 6S, about 6° (passes)", GOOD, "Close to straight."),
                                  (ax[1, 2], 47, "Expected: 8S, about 47° (fails)", BAD, "The weight wins (strip not drawn).")):
        panel(a, title, *lim)
        a.title.set_color(col)
        a._left_title.set_color(col)
        pin, dip = finger(a, 0, f, "6S" if f == 6 else None)
        a.add_patch(mp.Wedge(pin, 40, -10, 0, fc=GOOD, alpha=0.22, ec="none", zorder=1))
        ray(a, pin, -f, 26, 43)
        cup(a, dip, 18)
        under(a, txt + "\nGreen: 10° pass zone. For a 4 g fingertip.")
    save(fig, "5_test3_opening.png")


def fig_t4():
    P = parts()
    fig = plt.figure(figsize=(12, 10.6))
    g = fig.add_gridspec(3, 1, height_ratios=(1.1, 0.42, 0.85), hspace=0.36)
    row = g[0].subgridspec(1, 3, wspace=0.05)
    for i, (f, title) in enumerate(((0, "1. Start straight"), (90, "2. Push until the bones touch"), (6, "3. Let the spring bring it back"))):
        a = fig.add_subplot(row[i])
        panel(a, title, (-77, 44), (-46, 28))
        pin, dip = finger(a, 0, f, "6S")
        clamp(a, 0, s=-28)
        if i == 0:
            under(a, "No cup, no thread. The skewer and\npointer can stay on.")
        if i == 1:
            push(a, (dip[0] + 9, dip[1] + 3), (dip[0] + 25, dip[1] + 3))
            arc(a, pin, 31, 0, -80, arrow=True)
            under(a, "The bones are the 90° stop. Touch, do not\npress. One cycle about every 2 s.")
        if i == 2:
            arc(a, pin, 31, -88, -14, arrow=True)
            under(a, "Do not pull it back by hand.\nIf it stops coming back, note the count.")
    a = fig.add_subplot(g[1])
    a.set_xlim(0, 100); a.set_ylim(0, 20); a.axis("off")
    a.set_title("When to stop and check", fontsize=11, fontweight="bold", loc="left", color=INK)
    a.plot([8, 92], [15, 15], color=INK, lw=2)
    for x, n in ((8, "0"), (40, "100"), (92, "1,000")):
        a.plot(x, 15, "o", ms=13, color=NOTE)
        a.text(x, 17.6, f"{n} cycles", ha="center", va="bottom", fontsize=FS, fontweight="bold")
        a.text(x, 11.5, ("wait 5 min, then\n" if n != "0" else "") + "mass to reach 60° (Test 2 pose), 3 tries\nopening angle (Test 3 pose)\ncracks, pen lines",
               ha="center", va="top", fontsize=FS, linespacing=1.35)
    row = g[2].subgridspec(1, 2, wspace=0.08)
    a = fig.add_subplot(row[0])
    panel(a, "Where to look on 6S (side view, lid and guide off)", (0, 62), (-6, 27))
    solid(a, P["leaf"], TPU, lambda q: q[..., 1:], (0, 1), 3)
    for p, t, q in (((47.5, 12), "leaf root", (54, 23)), ((9.5, 12.5), "T-head neck", (14, 23))):
        a.add_patch(mp.Circle(p, 3.6, fc="none", ec=BAD, lw=2, zorder=20))
        label(a, t, (p[0], p[1] + 3.6), q, BAD)
    a.text(28, 3, "also look for a worn, shiny\ntrack on the sliding part", ha="center", va="center", fontsize=FS)
    a = fig.add_subplot(row[1])
    panel(a, "Where to look on 8S (top view)", (10, 60), (-13, 14))
    solid(a, P["a8"], TPU2, lambda q: np.stack([q[..., 1], q[..., 0]], -1), (2, 1), 3)
    for y in (21.3, 47.7):
        a.add_patch(mp.Circle((y, 0), 2.6, fc="none", ec=BAD, lw=2, zorder=20))
        label(a, "", (y, 2.6), (34.5, 11.5))
    label(a, "strip meets ring", (34.5, 11.5), (34.5, 11.5), BAD)
    save(fig, "6_test4_cycles.png")


if __name__ == "__main__":
    for f in (fig_size, fig_mount, fig_angle, card_pdf, fig_t1, fig_t2, fig_t3, fig_t4):
        f()
