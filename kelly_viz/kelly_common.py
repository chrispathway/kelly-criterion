"""Shared simulation, styling and encoding helpers for the Kelly Criterion reels.

Aesthetic: pure black, glowing lines, large white labels, 1080x1920 (9:16).
Everything is driven by SEED so renders are byte-reproducible.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# ---------------------------------------------------------------- game setup

SEED = 182          # chosen so both reels tell the archetypal story (see README)
P_WIN = 0.6         # coin lands heads 60% of the time
Q_LOSS = 0.4
B_ODDS = 1.0        # even money
KELLY_F = (B_ODDS * P_WIN - Q_LOSS) / B_ODDS   # == 0.2

# ------------------------------------------------------------------- canvas

WIDTH, HEIGHT, DPI = 1920, 1080, 100    # 16:9 - sits above a talking head
FPS = 30
GIF_FPS = 20
GIF_WIDTH = 960     # GIFs are downscaled 2x; a full-res GIF is ~10x too large

BG = "#000000"
FG = "#FFFFFF"
GRID = "#FFFFFF"

C_KELLY = "#00FF88"   # bright green
C_OVER = "#FF2D55"    # red
C_UNDER = "#3D6FA8"   # dim blue
C_MID = "#38BDD8"     # cyan (f = 0.10)
C_AGGR = "#FFA23A"    # orange (f = 0.35)

FONT_STACK = ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"]


def apply_style() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": FONT_STACK,
        "figure.facecolor": BG,
        "savefig.facecolor": BG,
        "axes.facecolor": BG,
        "text.color": FG,
        "axes.labelcolor": FG,
        "xtick.color": FG,
        "ytick.color": FG,
        "axes.edgecolor": "#2A2A2A",
        "savefig.pad_inches": 0,
    })


def new_figure():
    fig = plt.figure(figsize=(WIDTH / DPI, HEIGHT / DPI), dpi=DPI)
    fig.patch.set_facecolor(BG)
    return fig


# --------------------------------------------------------------- simulation

def flip_sequence(n: int, seed: int = SEED) -> np.ndarray:
    """Deterministic win/loss sequence shared by every strategy (fair comparison)."""
    return np.random.default_rng(seed).random(n) < P_WIN


def bankroll_path(wins: np.ndarray, f: float) -> np.ndarray:
    """Bankroll starting at 1.0; a win multiplies by (1+f), a loss by (1-f)."""
    return np.concatenate([[1.0], np.cumprod(np.where(wins, 1.0 + f, 1.0 - f))])


def growth_rate(f):
    """Long-run log growth rate g(f) = p*ln(1+f) + q*ln(1-f)."""
    f = np.asarray(f, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return P_WIN * np.log1p(f) + Q_LOSS * np.log1p(-f)


# ------------------------------------------------------------ glowing lines

def glow_line(ax, color, lw, zorder=3, layers=5, spread=1.7, alpha=0.085):
    """A line rendered as a stack of translucent fat strokes plus a solid core.

    Returns (all_artists, core) - set data on all_artists, style via core.
    """
    artists = []
    for i in range(layers, 0, -1):
        artists.append(ax.plot(
            [], [], color=color, lw=lw * (1 + i * spread), alpha=alpha / i,
            solid_capstyle="round", solid_joinstyle="round", zorder=zorder,
        )[0])
    core = ax.plot(
        [], [], color=color, lw=lw, solid_capstyle="round",
        solid_joinstyle="round", zorder=zorder + layers + 1,
    )[0]
    artists.append(core)
    return artists, core


def set_glow_data(artists, x, y) -> None:
    for a in artists:
        a.set_data(x, y)


def partial_log(x: np.ndarray, y: np.ndarray, t: float):
    """First `t` (fractional) points of a path, interpolating the tip in log-space.

    Log-space interpolation keeps the moving tip on the drawn curve of a log axis.
    """
    t = float(np.clip(t, 0.0, len(x) - 1))
    i = int(np.floor(t))
    frac = t - i
    if i >= len(x) - 1:
        return x.copy(), y.copy()
    if frac <= 1e-9:
        return x[: i + 1].copy(), y[: i + 1].copy()
    ly = np.log(y[i]) + frac * (np.log(y[i + 1]) - np.log(y[i]))
    return (
        np.concatenate([x[: i + 1], [x[i] + frac * (x[i + 1] - x[i])]]),
        np.concatenate([y[: i + 1], [np.exp(ly)]]),
    )


def ease(t: float) -> float:
    """Smoothstep - eases the draw so starts/stops feel intentional."""
    t = float(np.clip(t, 0.0, 1.0))
    return t * t * (3.0 - 2.0 * t)


def fade(t: float, start: float, dur: float) -> float:
    """Opacity ramp of length `dur` beginning at `start` (all in [0,1] timeline)."""
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    return ease((t - start) / dur)


def log_frac(y, lo, hi):
    """Position of `y` within a log axis, as a 0-1 fraction of axis height."""
    return (np.log10(np.maximum(y, 1e-300)) - np.log10(lo)) / (
        np.log10(hi) - np.log10(lo))


def declutter(fracs, min_gap):
    """Nudge axis-fraction label positions apart, preserving their order.

    Keeps end-of-line labels legible when several trajectories finish close
    together, without moving any label far from its line.
    """
    order = sorted(range(len(fracs)), key=lambda i: fracs[i], reverse=True)
    out = list(fracs)
    for a, b in zip(order, order[1:]):                 # push down from the top
        out[b] = min(out[b], out[a] - min_gap)
    for a, b in zip(order[::-1], order[-2::-1]):       # then back up off the floor
        out[b] = max(out[b], out[a] + min_gap)
    return [float(np.clip(v, 0.02, 0.98)) for v in out]


def style_axes(ax, xlabel=None, ylabel=None):
    ax.set_facecolor(BG)
    ax.grid(True, which="major", color=GRID, alpha=0.07, lw=1.2)
    ax.grid(True, which="minor", color=GRID, alpha=0.03, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#333333")
        ax.spines[side].set_linewidth(1.5)
    ax.tick_params(labelsize=26, length=7, width=1.5, colors="#AAAAAA", pad=10)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=27, color="#888888", labelpad=16,
                      fontweight="bold")
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=27, color="#888888", labelpad=16,
                      fontweight="bold")
    return ax


# ------------------------------------------------------------------ encoding

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def _run(cmd):
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{' '.join(cmd)}\n{proc.stderr[-2500:]}")


def render(fig, draw_frame, n_frames: int, name: str, out_dir: Path,
           scratch: Path, fps: int = FPS) -> tuple[Path, Path]:
    """Rasterise `n_frames` via draw_frame(i), then encode an MP4 and a GIF."""
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = scratch / f"frames_{name}"
    if frames.exists():
        shutil.rmtree(frames)
    frames.mkdir(parents=True)

    for i in range(n_frames):
        draw_frame(i)
        fig.savefig(frames / f"f_{i:05d}.png", dpi=DPI, facecolor=BG)
        if (i + 1) % 30 == 0 or i == n_frames - 1:
            print(f"    {name}: {i + 1}/{n_frames} frames", flush=True)
    plt.close(fig)

    pattern = str(frames / "f_%05d.png")
    mp4 = out_dir / f"{name}.mp4"
    gif = out_dir / f"{name}.gif"
    palette = frames / "palette.png"

    _run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(fps),
          "-i", pattern, "-c:v", "libx264", "-profile:v", "high",
          "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow",
          "-movflags", "+faststart", str(mp4)])

    vf = f"fps={GIF_FPS},scale={GIF_WIDTH}:-2:flags=lanczos"
    _run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(fps),
          "-i", pattern, "-vf", f"{vf},palettegen=stats_mode=diff", str(palette)])
    _run([FFMPEG, "-y", "-loglevel", "error", "-framerate", str(fps),
          "-i", pattern, "-i", str(palette), "-lavfi",
          f"{vf}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle",
          "-loop", "0", str(gif)])

    shutil.rmtree(frames, ignore_errors=True)
    return mp4, gif
