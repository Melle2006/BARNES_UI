"""Draws docs/figures/test_rig/type_a_setup.png: the three poses of docs/15 (side view, to scale)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "docs/figures/test_rig/type_a_setup.png"
PIN, DIP = 39.18, 21.34
fig, axes = plt.subplots(1, 3, figsize=(13, 5.4))


def draw(ax, elev, flex, mass, spring, title):
    a, b = np.radians(elev), np.radians(elev - flex)
    u, v = np.array([np.cos(a), np.sin(a)]), np.array([np.cos(b), np.sin(b)])
    n = np.array([-np.sin(a), np.cos(a)])          # dorsal side
    nb = np.array([-np.sin(b), np.cos(b)])
    pin, dip = PIN * u, PIN * u + DIP * v
    s0, s1 = -55 * u - 10.4 * n, 24 * u - 10.4 * n
    ax.plot(*zip(s0, s1), color="#c9a97a", lw=17, solid_capstyle="butt", zorder=1)
    ax.plot(*zip(0 * u, pin), color="#b5bac1", lw=26, solid_capstyle="round", zorder=2)
    ax.plot(*zip(pin, dip), color="#8e959e", lw=26, solid_capstyle="round", zorder=3)
    if spring:
        p0, p1 = 25 * u + 10 * n, pin + 12 * v + 10 * nb
        ctrl = pin + 15 * (n + nb) / np.linalg.norm(n + nb)
        t = np.linspace(0, 1, 40)[:, None]
        ax.plot(*((1 - t) ** 2 * p0 + 2 * t * (1 - t) * ctrl + t ** 2 * p1).T, color="#c2571a", lw=5, zorder=4)
        ax.annotate("spring", ctrl + 1 * n, ctrl + 18 * n + 4 * u, ha="center", fontsize=9, color="#c2571a",
                    arrowprops=dict(arrowstyle="-", color="#c2571a"))
    ax.plot(*pin, "o", color="white", mec="black", ms=9, zorder=5)
    ax.plot(*dip, "o", color="white", mec="black", ms=7, zorder=5)
    if mass:
        ax.plot([dip[0]] * 2, [dip[1], dip[1] - 38], color="black", lw=1.2, zorder=6)
        ax.add_patch(plt.Rectangle((dip[0] - 7, dip[1] - 50), 14, 12, fc="#dde6f0", ec="black", zorder=6))
        ax.text(dip[0], dip[1] - 55, mass, ha="center", va="top", fontsize=9)
    mid = 0.5 * (s0 + s1) - 22 * n - 10 * u
    ax.text(*mid, "stick, clamped\nto the table", ha="center", va="center", fontsize=9, color="#7a5c2e")
    ax.set_title(title, fontsize=10.5)
    ax.set_xlim(-62, 78); ax.set_ylim(-82, 78)
    ax.set_aspect("equal"); ax.set_axis_off()
    return pin, dip


p, d = draw(axes[0], -90, 6, None, False, "Test 1: pin friction\nno spring, finger pointing straight down")
axes[0].plot([p[0]] * 2, [p[1], p[1] - 36], "k--", lw=0.9)
axes[0].text(p[0] + 12, p[1] - 30, "resting angle\nfrom plumb", fontsize=9, va="center")
p, d = draw(axes[1], 45, 40, "added mass", True, "Test 2: torque against angle (also Test 4 checks)\nfinger 45° up, palm down")
u = np.array([np.cos(np.pi / 4), np.sin(np.pi / 4)])
axes[1].plot(*zip(p, p + 38 * u), "k--", lw=0.9)
axes[1].text(*(p + 40 * u), "flexion\nangle", fontsize=9, ha="center", va="bottom")
p, d = draw(axes[2], 0, 12, "dummy fingertip", True, "Test 3: opening and spring-back\nfinger horizontal, palm down")
axes[2].plot([p[0], p[0] + 38], [p[1]] * 2, "k--", lw=0.9)
axes[2].text(p[0] + 38, p[1] + 5, "opening\nangle", fontsize=9, ha="center", va="bottom")
fig.tight_layout()
fig.savefig(OUT, dpi=130)
