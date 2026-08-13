"""Charts for the Kelly notebook. Black background, glowing lines."""

import matplotlib.pyplot as plt
import numpy as np

import kelly

BG = "#000000"
FG = "#FFFFFF"
DIM = "#8A8A8A"
KELLY_C = "#00FF88"
SERIES = ["#3D6FA8", "#38BDD8", "#00FF88", "#FFA23A", "#FF2D55"]


def use_dark_style():
    """Apply the look once, at the top of the notebook."""
    plt.rcParams.update({
        "figure.figsize": (11, 6),
        "figure.facecolor": BG,
        "figure.dpi": 110,
        "savefig.facecolor": BG,
        "axes.facecolor": BG,
        "axes.edgecolor": "#3A3A3A",
        "axes.labelcolor": FG,
        "axes.labelsize": 13,
        "axes.titlesize": 15,
        "axes.titlecolor": FG,
        "axes.titlepad": 16,
        "axes.grid": True,
        "grid.color": FG,
        "grid.alpha": 0.10,
        "grid.linewidth": 0.8,
        "text.color": FG,
        "xtick.color": DIM,
        "ytick.color": DIM,
        "xtick.labelsize": 11,
        "ytick.labelsize": 11,
        "legend.frameon": False,
        "legend.fontsize": 12,
        "legend.labelcolor": FG,
        "lines.solid_capstyle": "round",
    })


def glow(ax, x, y, color, lw=2.4, label=None, layers=4, zorder=3, **kw):
    """A line with a soft halo: fat translucent strokes under a solid core."""
    for i in range(layers, 0, -1):
        ax.plot(x, y, color=color, lw=lw * (1 + 1.9 * i / layers),
                alpha=0.07, zorder=zorder, **kw)
    line, = ax.plot(x, y, color=color, lw=lw, label=label, zorder=zorder + 1,
                    **kw)
    return line


def _clean(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    return ax


def _default_f_max(bet):
    """Show the whole hump: a little past the point where growth turns negative."""
    return float(min(0.95, max(1.25 * bet.break_even, 1.5 * bet.kelly, 0.05)))


def growth_curve(bet, ax=None, f_max=None):
    """Expected growth per round against bet size, with the peak marked.

    The peak is the Kelly fraction. Where the curve crosses back below zero,
    the bet is large enough that repeating it grinds the bankroll down even
    though every single bet still has a positive expected value.
    """
    ax = ax or plt.gca()
    _clean(ax)
    f_max = f_max or _default_f_max(bet)
    f = np.linspace(0, f_max, 800)
    g = bet.growth_rate(f)

    glow(ax, f, g, KELLY_C)
    ax.axhline(0, color=DIM, lw=1, alpha=0.6, zorder=1)

    peak = bet.kelly
    ax.plot([peak], [bet.growth_rate(peak)], "o", color=KELLY_C, ms=11,
            zorder=6)
    ax.axvline(peak, color=KELLY_C, ls=(0, (4, 4)), lw=1.4, alpha=0.7,
               zorder=2)
    ax.annotate(f"Kelly  f* = {peak:.1%}", (peak, bet.growth_rate(peak)),
                textcoords="offset points", xytext=(0, 24), color=KELLY_C,
                fontsize=13, fontweight="bold", ha="center")

    past_peak = f > peak
    if np.any(g[past_peak] < 0):
        zero = float(np.interp(0.0, g[past_peak][::-1], f[past_peak][::-1]))
        ax.axvline(zero, color="#FF2D55", ls=(0, (4, 4)), lw=1.4, alpha=0.7,
                   zorder=2)
        # anchored on the axis floor (data x, axes y) so it never lands on the
        # curve, wherever the crossing happens to be
        ax.text(zero, 0.04, f" break even  {zero:.1%}", color="#FF2D55",
                fontsize=12, ha="left", va="bottom",
                transform=ax.get_xaxis_transform())

    ax.set_xlabel("fraction of bankroll bet each round")
    ax.set_ylabel("expected growth per round")
    ax.set_xlim(0, f_max)
    lo, hi = g[np.isfinite(g)].min(), g.max()
    ax.set_ylim(lo - 0.05 * (hi - lo), hi + 0.22 * (hi - lo))   # room to label
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    return ax


def race(bet, fractions, labels, n_rounds=200, seed=0, ax=None, floor=1e-4):
    """One run of luck played at several bet sizes, on a log scale.

    Same wins, same losses, same order for every line. Only the sizing differs.
    """
    ax = ax or plt.gca()
    _clean(ax)
    _, paths = bet.race(fractions, n_rounds=n_rounds, seed=seed)

    for i, (path, label) in enumerate(zip(paths, labels)):
        is_kelly = abs(fractions[i] - bet.kelly) < 1e-9
        colour = KELLY_C if is_kelly else SERIES[i % len(SERIES)]
        glow(ax, np.arange(path.size), np.maximum(path, floor / 10),
             colour, lw=3.4 if is_kelly else 2.0, label=label,
             zorder=5 if is_kelly else 3)

    ax.axhline(1.0, color=DIM, lw=1, alpha=0.5, zorder=1)
    ax.set_yscale("log")
    ax.set_ylim(floor, max(paths.max() * 2.5, 10))
    ax.set_xlim(0, n_rounds)
    ax.set_xlabel("round")
    ax.set_ylabel("bankroll (multiple of what you started with)")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}x")
    ax.legend(loc="upper left")
    return ax


def outcome_vs_fraction(bet, n_rounds=200, n_trials=2000, seed=1, points=41,
                        ax=None, f_max=None, show_mean=True):
    """Simulated outcome against bet size: where does the typical run peak?

    The median is what a run actually tends to do, and it peaks at Kelly. The
    average keeps climbing with bet size because it is dragged upwards by a
    handful of enormous runs that almost never happen.
    """
    ax = ax or plt.gca()
    _clean(ax)
    f_max = f_max or _default_f_max(bet)
    grid = np.linspace(1e-3, f_max, points)
    finals = bet.final_bankrolls(grid, n_rounds=n_rounds, n_trials=n_trials,
                                 seed=seed)
    median = np.median(finals, axis=0)

    if show_mean:
        # the exact expectation, not the sample mean: no realistic number of
        # trials contains the rare runs that the average is made of
        glow(ax, grid, bet.expected_final(grid, n_rounds), "#FFA23A", lw=1.8,
             label="average outcome", ls=(0, (5, 3)), layers=2)
    glow(ax, grid, median, KELLY_C, lw=2.8, label="typical outcome (median)")

    best = grid[int(np.argmax(median))]
    ax.axvline(bet.kelly, color=FG, ls=(0, (4, 4)), lw=1.3, alpha=0.55,
               zorder=2)
    ax.annotate(f"Kelly  {bet.kelly:.1%}", (bet.kelly, median.max()),
                textcoords="offset points", xytext=(12, 6), color=FG,
                fontsize=13, fontweight="bold")
    ax.plot([best], [median.max()], "o", color=KELLY_C, ms=10, zorder=6)

    ax.axhline(1.0, color=DIM, lw=1, alpha=0.5, zorder=1)
    ax.set_yscale("log")
    ax.set_ylim(min(1e-3, median.min()), None)
    ax.set_xlim(0, f_max)
    ax.set_xlabel("fraction of bankroll bet each round")
    ax.set_ylabel(f"bankroll after {n_rounds} rounds")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}x")
    ax.legend(loc="upper left")
    return ax, grid, finals, best


def spread(bet, fractions, labels, n_rounds=200, n_trials=2000, seed=1,
           ax=None):
    """How wide the range of outcomes gets as the bet size grows.

    Each bar runs from the worst tenth of runs to the best tenth, with the
    median marked. Betting more stretches the bad end down much faster than it
    pushes the good end up.
    """
    ax = ax or plt.gca()
    _clean(ax)
    finals = bet.final_bankrolls(fractions, n_rounds=n_rounds,
                                 n_trials=n_trials, seed=seed)
    lo, mid, hi = np.quantile(finals, [0.10, 0.50, 0.90], axis=0)
    y = np.arange(len(fractions))
    # bars that run off the left edge are runs that ended at practically zero
    floor = 1e-4

    for i in y:
        is_kelly = abs(fractions[i] - bet.kelly) < 1e-9
        colour = KELLY_C if is_kelly else SERIES[i % len(SERIES)]
        ax.plot([max(lo[i], floor), max(hi[i], floor)], [i, i], color=colour,
                lw=7 if is_kelly else 5, alpha=0.35, solid_capstyle="round")
        ax.plot([max(mid[i], floor)], [i], "o", color=colour,
                ms=11 if is_kelly else 9)

    ax.axvline(1.0, color=DIM, lw=1, alpha=0.6)
    ax.set_xscale("log")
    ax.set_xlim(floor, max(hi.max() * 3, 10))
    ax.set_yticks(y, labels)
    ax.set_ylim(len(fractions) - 0.5, -0.5)
    ax.set_xlabel(f"bankroll after {n_rounds} rounds "
                  f"(worst 10% to best 10%, dot = median)")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}x")
    ax.grid(axis="y", alpha=0)
    return ax


def save_readme_image(path, p=0.60, b=1.0, n_rounds=200, n_trials=4000):
    """Render the chart used in the README."""
    use_dark_style()
    bet = kelly.Bet(p=p, b=b)
    fig, ax = plt.subplots(figsize=(11, 6))
    outcome_vs_fraction(bet, n_rounds=n_rounds, n_trials=n_trials, ax=ax)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path
