"""Render a handful of frames from a scene as PNGs, for fast visual iteration.

Usage: python preview.py anim1_bankroll_bet_sizing [frac ...]
"""

import importlib
import sys
from pathlib import Path

import kelly_common
from kelly_common import BG, DPI


def main():
    module_name = sys.argv[1]
    fracs = [float(a) for a in sys.argv[2:]] or [0.15, 0.45, 0.75, 1.0]
    out = Path(__file__).resolve().parent.parent / ".preview"
    out.mkdir(exist_ok=True)

    captured = {}

    def fake_render(fig, draw_frame, n_frames, name, out_dir, scratch, fps=30):
        captured["n"] = n_frames
        for fr in fracs:
            i = min(n_frames - 1, int(fr * (n_frames - 1)))
            draw_frame(i)
            p = out / f"{name}_{int(fr * 100):03d}.png"
            fig.savefig(p, dpi=DPI, facecolor=BG)
            print(p)
        return out, out

    kelly_common.render = fake_render
    mod = importlib.import_module(module_name)
    mod.render = fake_render
    root = Path(__file__).resolve().parent.parent
    mod.build(root / "output", root / ".render_cache")
    print("total frames would be:", captured.get("n"))


if __name__ == "__main__":
    main()
