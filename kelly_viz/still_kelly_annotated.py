"""Static still - the Kelly formula with arrows explaining each part.

The fraction is assembled from separate mobjects (numerator / bar / denominator)
rather than a single \\frac, so the arrows can anchor to the real bounding boxes
instead of fragile glyph indices.

    manim render -s --format=png still_kelly_annotated.py KellyAnnotated
"""

from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Line, MathTex, Scene, Text, VGroup, config,
)

BLACK = "#000000"
GREEN = "#00FF88"     # the result
AMBER = "#FFC24A"     # the edge (numerator)
CYAN = "#38BDD8"      # the odds (denominator)
WHITE = "#FFFFFF"

config.background_color = BLACK
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_width = 16.0
config.frame_height = 9.0

FONT = "Helvetica Neue"
LABEL_SIZE = 38


def label(text, colour):
    return Text(text, font=FONT, font_size=LABEL_SIZE, color=colour,
                weight="BOLD", line_spacing=0.8)


def arrow(start, end, colour):
    return Arrow(start, end, color=colour, buff=0.22, stroke_width=6,
                 tip_length=0.30, max_tip_length_to_length_ratio=0.16,
                 max_stroke_width_to_length_ratio=6)


class KellyAnnotated(Scene):
    def construct(self):
        lhs = MathTex(r"f^{*}", font_size=140, color=GREEN)
        eq = MathTex(r"=", font_size=140, color=WHITE)
        num = MathTex(r"b \cdot p - q", font_size=140, color=AMBER)
        den = MathTex(r"b", font_size=140, color=CYAN)

        bar = Line(LEFT, RIGHT, color=WHITE, stroke_width=6)
        bar.set_width(num.width + 0.55)
        num.next_to(bar, UP, buff=0.28)
        den.next_to(bar, DOWN, buff=0.28)
        frac = VGroup(num, bar, den)

        formula = VGroup(lhs, eq, frac).arrange(RIGHT, buff=0.55)
        formula.move_to([2.55, 0.15, 0])

        # --- annotations -------------------------------------------------
        edge = label("This is your edge", AMBER)
        edge.move_to([num.get_center()[0], 3.05, 0])

        odds = label("These are the odds", CYAN)
        odds.move_to([den.get_center()[0], -3.05, 0])

        # kept narrow (3 lines) so it sits beside the formula rather than
        # under it, which leaves the frame balanced left-to-right
        result = label("This is the\nfraction you\nshould bet", GREEN)
        result.move_to([-5.15, 0.15, 0])

        arrows = VGroup(
            arrow(edge.get_bottom(), num.get_top(), AMBER),
            arrow(odds.get_top(), den.get_bottom(), CYAN),
            arrow(result.get_right(), lhs.get_left(), GREEN),
        )

        self.add(formula, edge, odds, result, arrows)
