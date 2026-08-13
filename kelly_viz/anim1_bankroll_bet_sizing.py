"""Animation 1 - bankroll_bet_sizing: too little vs too much.

Two bet sizes on one shared coin sequence, 100 rounds, log bankroll.
Kelly is deliberately absent here - it is the reveal in a later clip.
Graphics only: no titles, no captions, just the lines and their bet size.
"""

from pathlib import Path

import numpy as np

from kelly_common import (
    BG, C_OVER, C_UNDER, FPS, SEED,
    apply_style, bankroll_path, declutter, flip_sequence, glow_line, log_frac,
    new_figure, partial_log, render, set_glow_data, style_axes,
)

ROUNDS = 100
Y_FLOOR, Y_CEIL = 1e-4, 30.0     # red dives off the bottom - that IS the point

T_INTRO, T_DRAW, T_HOLD = 0.4, 4.6, 1.3
DURATION = T_INTRO + T_DRAW + T_HOLD

STRATEGIES = [
    # fraction, label, colour, linewidth
    (0.05, "5%", C_UNDER, 6.0),
    (0.70, "70%", C_OVER, 6.5),
]


def build(out_dir: Path, scratch: Path):
    apply_style()
    wins = flip_sequence(ROUNDS, SEED)
    x = np.arange(ROUNDS + 1, dtype=float)

    fig = new_figure()
    ax = fig.add_axes([0.10, 0.115, 0.88, 0.845])
    style_axes(ax)
    ax.set_yscale("log")
    ax.set_xlim(0, ROUNDS * 1.09)      # gutter on the right to hold the labels
    ax.set_ylim(Y_FLOOR, Y_CEIL)
    ax.set_yticks([1e-4, 1e-2, 1, 10])
    ax.set_yticklabels(["0.0001x", "0.01x", "1x", "10x"])
    ax.set_xticks([0, 25, 50, 75, 100])

    ax.axhline(1.0, color="#FFFFFF", alpha=0.16, lw=1.6, ls=(0, (6, 6)), zorder=1)

    series = []
    for f, label, colour, lw in STRATEGIES:
        y = bankroll_path(wins, f)
        artists, _ = glow_line(ax, colour, lw)
        tip, = ax.plot([], [], "o", color=colour, ms=lw * 1.9, zorder=40,
                       mec=BG, mew=2.0)
        txt = ax.text(0, 0, label, fontsize=38, fontweight="bold", color=colour,
                      va="center", zorder=45, alpha=0.0,
                      transform=ax.get_xaxis_transform())
        series.append(dict(f=f, y=y, artists=artists, tip=tip, txt=txt))

    n_frames = int(round(DURATION * FPS))

    def draw(i):
        t = i / FPS
        prog = np.clip((t - T_INTRO) / T_DRAW, 0.0, 1.0)
        drawn = prog * ROUNDS

        tips = []
        for s in series:
            px, py = partial_log(x, s["y"], drawn)
            set_glow_data(s["artists"], px, py)
            if len(px) == 0:
                tips.append((0.0, 0.5))
                continue
            tx, ty = px[-1], py[-1]
            on = ty >= Y_FLOOR
            s["tip"].set_data([tx], [ty if on else Y_FLOOR])
            s["tip"].set_alpha(1.0 if on else 0.0)
            tips.append((tx, log_frac(ty, Y_FLOOR, Y_CEIL)))

        spread = declutter([f for _, f in tips], 0.075)
        for s, (tx, _), fy in zip(series, tips, spread):
            s["txt"].set_position((tx + 2.5, fy))
            s["txt"].set_alpha(min(1.0, prog * 8))

    return render(fig, draw, n_frames, "bankroll_bet_sizing", out_dir, scratch)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    print(build(root / "output", root / ".render_cache"))
