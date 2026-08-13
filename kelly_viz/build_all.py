"""Render every Kelly Criterion clip to output/ as both MP4 and GIF.

    python kelly_viz/build_all.py            # all four
    python kelly_viz/build_all.py 1 4        # only selected clips
"""

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import anim1_bankroll_bet_sizing as a1          # noqa: E402
import anim2_strategy_race as a2                # noqa: E402
import anim3_growth_vs_fraction as a3           # noqa: E402
from kelly_common import FFMPEG, GIF_FPS, GIF_WIDTH, SEED  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
SCRATCH = ROOT / ".render_cache"


def _run(cmd, env=None):
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if p.returncode != 0:
        raise RuntimeError(f"failed: {' '.join(map(str, cmd))}\n"
                           f"{p.stdout[-2000:]}\n{p.stderr[-3000:]}")
    return p


def build_manim():
    """Render the Manim scene, then derive a matching GIF."""
    env = dict(os.environ)
    env["PATH"] = "/Library/TeX/texbin:" + env.get("PATH", "")
    media = SCRATCH / "manim"
    scene_file = Path(__file__).resolve().parent / "anim4_kelly_formula.py"

    # No -r / --fps here on purpose: those flags reset the world aspect after
    # the scene module sets it, which squashes the layout. See the scene file.
    _run([sys.executable, "-m", "manim", "render", "--format", "mp4",
          "--media_dir", str(media), "--disable_caching",
          "-o", "kelly_formula", str(scene_file), "KellyFormula"], env=env)

    produced = sorted(media.rglob("kelly_formula.mp4"))
    if not produced:
        raise RuntimeError(f"manim produced no mp4 under {media}")
    mp4 = OUT / "kelly_formula.mp4"
    shutil.copy2(produced[-1], mp4)

    gif = OUT / "kelly_formula.gif"
    palette = SCRATCH / "kf_palette.png"
    vf = f"fps={GIF_FPS},scale={GIF_WIDTH}:-2:flags=lanczos"
    _run([FFMPEG, "-y", "-loglevel", "error", "-i", str(mp4),
          "-vf", f"{vf},palettegen=stats_mode=diff", str(palette)])
    _run([FFMPEG, "-y", "-loglevel", "error", "-i", str(mp4), "-i", str(palette),
          "-lavfi", f"{vf}[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=3",
          "-loop", "0", str(gif)])
    return mp4, gif


def build_still(module, scene, name):
    """Render a single-frame Manim scene and convert it to a JPG."""
    env = dict(os.environ)
    env["PATH"] = "/Library/TeX/texbin:" + env.get("PATH", "")
    media = SCRATCH / f"still_{name}"
    scene_file = Path(__file__).resolve().parent / module

    _run([sys.executable, "-m", "manim", "render", "-s", "--format", "png",
          "--media_dir", str(media), "--disable_caching",
          "-o", name, str(scene_file), scene], env=env)

    produced = sorted(media.rglob(f"{name}*.png"))
    if not produced:
        raise RuntimeError(f"manim produced no png under {media}")

    jpg = OUT / f"{name}.jpg"
    _run([FFMPEG, "-y", "-loglevel", "error", "-i", str(produced[-1]),
          "-vf", "scale=1920:1080", "-q:v", "2", str(jpg)])
    return jpg, jpg


def main():
    which = set(sys.argv[1:]) or {"1", "2", "3", "4", "5", "6"}
    OUT.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)

    jobs = [
        ("1", "bankroll_bet_sizing", lambda: a1.build(OUT, SCRATCH)),
        ("2", "strategy_race", lambda: a2.build(OUT, SCRATCH)),
        ("3", "growth_vs_fraction", lambda: a3.build(OUT, SCRATCH)),
        ("4", "kelly_formula", build_manim),
        ("5", "kelly_formula_legend",
         lambda: build_still("still_kelly_legend.py", "KellyLegend",
                             "kelly_formula_legend")),
        ("6", "kelly_formula_annotated",
         lambda: build_still("still_kelly_annotated.py", "KellyAnnotated",
                             "kelly_formula_annotated")),
    ]

    print(f"seed = {SEED}   (all clips reproducible)\n")
    results = []
    for key, name, fn in jobs:
        if key not in which:
            continue
        t0 = time.time()
        print(f"[{key}/4] rendering {name} ...", flush=True)
        mp4, gif = fn()
        results.append((name, mp4, gif))
        print(f"      done in {time.time() - t0:.1f}s\n", flush=True)

    shutil.rmtree(SCRATCH, ignore_errors=True)

    print("=" * 62)
    print("OUTPUT FILES")
    print("=" * 62)
    for name, mp4, gif in results:
        for p in dict.fromkeys((mp4, gif)):        # the still yields one file
            size = p.stat().st_size / 1e6
            print(f"  {p}  ({size:.1f} MB)")
    print("=" * 62)


if __name__ == "__main__":
    main()
