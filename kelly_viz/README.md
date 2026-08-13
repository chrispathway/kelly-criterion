# Kelly Criterion — animated visuals

Four 16:9 (1920×1080) clips explaining the Kelly Criterion, designed to sit
above a talking head rather than fill the screen. Pure black background,
glowing lines, 30 fps. Separate from the notebook at the root of the repo and
with much heavier dependencies; every command below is run from the repo root.

**Graphics only.** No titles, captions or takeaway lines — the narration
carries the story. The only text is each line's bet size, the axis ticks, and
the `0.2` callout on the growth curve.

## The setup

A repeated bet on a coin that lands heads 60% of the time (`p = 0.6`,
`q = 0.4`) at even money (`b = 1`). Betting a fraction `f` of your bankroll
multiplies it by `(1 + f)` on a win and `(1 − f)` on a loss.

    f* = (b·p − q) / b = (1·0.6 − 0.4) / 1 = 0.2

## Clips

Intended running order — Kelly is deliberately held back until clip 2.

| File | What it shows |
|---|---|
| `bankroll_bet_sizing` | 100 rounds, **two** bet sizes on one shared coin sequence: under-bet 5% grinds up to 2.7×, over-bet 70% spikes to 12× then dives off the bottom of the chart. No Kelly line — this clip only poses the problem. |
| `strategy_race` | 200 rounds, five fractions on one shared sequence. **This is the Kelly reveal.** Kelly pulls away to 37×; 35% peaks at 26× then collapses to 2.3×; 60% is wiped out. |
| `growth_vs_fraction` | `g(f) = p·ln(1+f) + q·ln(1−f)` with a marker sweeping to the peak at `f = 0.20` and a dashed line dropping to the axis. |
| `kelly_formula` | The formula with the example values substituted and simplified step by step to `0.2 = 20%`. Rendered with Manim. |
| `kelly_formula_legend` | **Still JPG**, not a clip. The bare formula plus a one-line gloss of each letter (`f*`, `b`, `p`, `q`). Same black/green treatment as the animations. |
| `kelly_formula_annotated` | **Still JPG.** The formula with arrows to its three parts — numerator "This is your edge" (amber), denominator "These are the odds" (cyan), result "This is the fraction you should bet" (green). |

Each is written to `output/` as both `.mp4` (1920×1080, h264) and `.gif`
(960×540 — a full-resolution GIF would be roughly 10× larger for no gain,
since the MP4 is what actually gets used).

## Reproducibility

Everything derives from `SEED = 182` in `kelly_viz/kelly_common.py`. Re-running
the build produces byte-identical MP4s.

The seed was picked by searching for one sequence where both reels tell the
archetypal story at once — `bankroll_bet_sizing` uses the first 100 flips and
`strategy_race` uses all 200, so the two clips are consistent with each other.

## Building

Requires the project virtualenv plus Homebrew `cairo`, `pkg-config`, `pango`
(for Manim) and a LaTeX install (for `MathTex`). `ffmpeg` comes bundled via
`imageio-ffmpeg`, so no system ffmpeg is needed.

    python3 -m venv .venv
    .venv/bin/pip install numpy matplotlib imageio-ffmpeg manim

    .venv/bin/python kelly_viz/build_all.py         # four clips + both stills
    .venv/bin/python kelly_viz/build_all.py 1 3     # only selected items
    .venv/bin/python kelly_viz/build_all.py 5 6     # just the two JPG stills

The annotated still assembles its fraction from separate numerator / bar /
denominator mobjects rather than a single `\frac`, so the arrows anchor to real
bounding boxes instead of fragile glyph indices.

To iterate on a clip's layout without rendering every frame:

    cd kelly_viz && ../.venv/bin/python preview.py anim1_bankroll_bet_sizing 0.5 1.0

### A note on the Manim scene

`anim4_kelly_formula.py` sets its frame geometry in the file and the build
driver deliberately does **not** pass `-r`/`--fps` on the command line — those
flags reset the world aspect *after* the module is imported, which squashes the
layout into the middle of the frame.
