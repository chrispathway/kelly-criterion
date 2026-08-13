"""Static still - the Kelly formula plus a legend of what each letter means.

Rendered as a single frame with Manim so the math matches the animated clips,
then converted to JPG by build_all.py.

    manim render -s --format=png still_kelly_legend.py KellyLegend
"""

import numpy as np
from manim import LEFT, RIGHT, MathTex, Scene, Text, VGroup, config

BLACK = "#000000"
GREEN = "#00FF88"
WHITE = "#FFFFFF"
GREY = "#C6C6C6"

config.background_color = BLACK
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_width = 16.0
config.frame_height = 9.0

FONT = "Helvetica Neue"

# symbol, plain-language meaning
LEGEND = [
    (r"f^{*}", "the fraction of your bankroll to bet", GREEN),
    (r"b", "net odds  —  win b for every 1 staked", WHITE),
    (r"p", "probability of winning", WHITE),
    (r"q", "probability of losing   (q = 1 − p)", WHITE),
]

SYM_RIGHT = -3.1        # symbols right-aligned to this x
DESC_LEFT = -2.35       # descriptions left-aligned to this x
ROW_Y0 = -0.20
ROW_STEP = 1.12


class KellyLegend(Scene):
    def construct(self):
        formula = MathTex(r"f^{*}", r"=", r"\frac{b \cdot p - q}{b}",
                          font_size=150)
        formula[0].set_color(GREEN)
        formula.move_to([0, 2.70, 0])

        rows = []
        for i, (sym, desc, colour) in enumerate(LEGEND):
            y = ROW_Y0 - i * ROW_STEP
            s = MathTex(sym, font_size=62, color=colour)
            s.align_to(np.array([SYM_RIGHT, 0, 0]), RIGHT)
            s.set_y(y)

            d = Text(desc, font=FONT, font_size=38, color=GREY)
            d.align_to(np.array([DESC_LEFT, 0, 0]), LEFT)
            d.set_y(y)

            rows.append(VGroup(s, d))

        legend = VGroup(*rows)
        legend.set_x(0)          # centre the block, keeping the two columns
        self.add(formula, legend)
