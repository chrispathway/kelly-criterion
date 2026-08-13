"""Animation 4 - kelly_formula, rendered with Manim.

f* = (b·p − q) / b  ->  substitute b=1, p=0.6, q=0.4  ->  0.2  ->  20%
Graphics only: the equation is the whole frame, no title or prose.

All geometry is configured here, NOT on the command line: passing -r/--resolution
resets the world aspect after this module is imported, which squashes the layout.

    manim render --format=mp4 anim4_kelly_formula.py KellyFormula
"""

from manim import (
    DOWN, UP, FadeIn, Indicate, MathTex, Scene, TransformMatchingTex, Write,
    config,
)

BLACK = "#000000"
GREEN = "#00FF88"

config.background_color = BLACK
config.pixel_width = 1920
config.pixel_height = 1080
config.frame_width = 16.0         # 16:9 world, matching the pixel buffer
config.frame_height = 9.0
config.frame_rate = 30

MAX_W = 13.5                      # keep every step inside the 16-unit frame


class KellyFormula(Scene):
    def construct(self):
        steps = [
            MathTex(r"f^{*}", r"=", r"\frac{b \cdot p - q}{b}", font_size=150),
            MathTex(r"f^{*}", r"=", r"\frac{1 \cdot 0.6 - 0.4}{1}",
                    font_size=150),
            MathTex(r"f^{*}", r"=", r"\frac{0.6 - 0.4}{1}", font_size=150),
            MathTex(r"f^{*}", r"=", r"\frac{0.2}{1}", font_size=150),
            MathTex(r"f^{*}", r"=", r"0.2", font_size=150),
        ]

        # One uniform scale for every step (so glyph size never jumps), then
        # anchor each on its "=" so "f* =" stays rock steady while the right
        # hand side collapses.
        widest = max(steps, key=lambda s: s.width)
        if widest.width > MAX_W:
            k = MAX_W / widest.width
            for s in steps:
                s.scale(k)
        widest.move_to([0, 0.35, 0])
        eq_pos = widest[1].get_center()
        for s in steps:
            s.shift(eq_pos - s[1].get_center())

        s1, s2, s3, s4, s5 = steps
        s5[2].set_color(GREEN)

        pct = MathTex(r"=\;20\%", font_size=112, color=GREEN)

        self.play(Write(s1), run_time=1.0)
        self.wait(0.45)
        self.play(TransformMatchingTex(s1, s2), run_time=0.75)   # substitute
        self.wait(0.4)
        self.play(TransformMatchingTex(s2, s3), run_time=0.65)   # 1·0.6 -> 0.6
        self.wait(0.35)
        self.play(TransformMatchingTex(s3, s4), run_time=0.65)   # 0.6-0.4 -> 0.2
        self.wait(0.3)
        self.play(TransformMatchingTex(s4, s5), run_time=0.65)   # /1 -> 0.2
        self.play(Indicate(s5[2], color=GREEN, scale_factor=1.22), run_time=0.6)

        # The steps were anchored on the widest one's "=", which leaves the
        # collapsed result off-centre; settle it back to the middle.
        self.play(s5.animate.move_to([0, 1.0, 0]), run_time=0.5)
        pct.next_to(s5, DOWN, buff=1.0)
        self.play(FadeIn(pct, shift=UP * 0.2), run_time=0.5)
        self.wait(1.1)
