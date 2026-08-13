"""Companion clip - growth_vs_fraction: why 0.2 is optimal.

g(f) = p*ln(1+f) + q*ln(1-f), swept by a marker that halts exactly at the peak,
with a dashed line dropping to the axis at 0.2. Graphics only.
"""

from pathlib import Path

import numpy as np

from kelly_common import (
    BG, C_KELLY, C_OVER, FPS, KELLY_F,
    apply_style, ease, fade, glow_line, growth_rate, new_figure, render,
    set_glow_data, style_axes,
)

F_MAX = 1.0
Y_LO, Y_HI = -0.105, 0.036
F_ZERO = 0.3934                   # g(f) crosses zero here

T_INTRO, T_CURVE, T_SWEEP, T_DROP, T_HOLD = 0.3, 1.5, 2.2, 0.7, 1.5
DURATION = T_INTRO + T_CURVE + T_SWEEP + T_DROP + T_HOLD

G_PEAK = float(growth_rate(KELLY_F))


def build(out_dir: Path, scratch: Path):
    apply_style()
    f = np.linspace(0.0, F_MAX, 1400)[:-1]      # drop f=1 (g -> -inf)
    g = growth_rate(f)

    fig = new_figure()
    ax = fig.add_axes([0.10, 0.125, 0.88, 0.835])
    style_axes(ax)
    ax.set_xlim(0, F_MAX)
    ax.set_ylim(Y_LO, Y_HI)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xticklabels(["0", "0.2", "0.4", "0.6", "0.8", "1.0"])
    ax.set_yticks([0.0])
    ax.set_yticklabels(["0"])
    ax.axhline(0.0, color="#FFFFFF", alpha=0.22, lw=1.8, ls=(0, (6, 6)), zorder=1)

    curve_artists, _ = glow_line(ax, C_KELLY, 7.0)
    # the losing region (g < 0) is redrawn in red as the curve passes it
    loss_artists, _ = glow_line(ax, C_OVER, 7.0, zorder=5)

    marker, = ax.plot([], [], "o", color="#FFFFFF", ms=24, zorder=50,
                      mec=BG, mew=3)
    drop, = ax.plot([], [], color=C_KELLY, lw=3.5, ls=(0, (7, 6)), zorder=20,
                    alpha=0.0)
    peak_dot, = ax.plot([], [], "o", color=C_KELLY, ms=28, zorder=51,
                        mec=BG, mew=3, alpha=0.0)

    # the black bbox masks the dashed drop line running behind the label
    xlab = ax.text(KELLY_F, Y_LO + 0.002, "0.2", fontsize=46, fontweight="bold",
                   color=C_KELLY, ha="center", va="bottom", zorder=52, alpha=0.0,
                   bbox=dict(facecolor=BG, edgecolor="none", pad=7))

    n_frames = int(round(DURATION * FPS))

    def draw(i):
        t = i / FPS

        # 1. curve draws in
        cp = ease(np.clip((t - T_INTRO) / T_CURVE, 0.0, 1.0))
        n = max(2, int(cp * len(f)))
        set_glow_data(curve_artists, f[:n], g[:n])
        neg = f[:n] >= F_ZERO
        set_glow_data(loss_artists, f[:n][neg], g[:n][neg])

        # 2. marker sweeps left->right and stops dead on the peak
        t_sweep = T_INTRO + T_CURVE
        sp = ease(np.clip((t - t_sweep) / T_SWEEP, 0.0, 1.0))
        if t >= t_sweep:
            fx = sp * KELLY_F
            marker.set_data([fx], [growth_rate(fx)])
            marker.set_alpha(1.0)
        else:
            marker.set_alpha(0.0)

        # 3. dashed line drops from the peak to the axis
        t_drop = t_sweep + T_SWEEP
        dp = ease(np.clip((t - t_drop) / T_DROP, 0.0, 1.0))
        if dp > 0:
            drop.set_data([KELLY_F, KELLY_F],
                          [G_PEAK, G_PEAK + (Y_LO - G_PEAK) * dp])
            drop.set_alpha(0.95)
            peak_dot.set_data([KELLY_F], [G_PEAK])
            peak_dot.set_alpha(1.0)
            marker.set_alpha(0.0)
            xlab.set_alpha(fade(t, t_drop + T_DROP * 0.55, 0.35))

    return render(fig, draw, n_frames, "growth_vs_fraction", out_dir, scratch)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    print(build(root / "output", root / ".render_cache"))
