"""A multi-part video: title card -> ANOVA steps with captions -> chi-square. Pattern for custom narration."""
import numpy as np
from manim import *

from statanim import ANOVA3D, ChiSquareTest3D


def caption(text):
    return Text(text, font_size=26).to_edge(DOWN, buff=0.35)


class Story(Scene):
    def construct(self):
        title = Text("Two ways to compare groups", font_size=42)
        self.play(Write(title))
        self.wait(1)
        self.play(FadeOut(title))

        rng = np.random.default_rng(1)
        groups = [rng.normal(m, 1.0, 12) for m in (5, 6.2, 8.0)]
        a = ANOVA3D(groups, labels=["Control", "Drug A", "Drug B"], y_label="response")
        a.scale(0.9).shift(UP * 0.2)
        self.add(a)
        steps = [(a.show_points, "Each dot is one measurement"),
                 (a.show_group_means, "Group means"),
                 (a.show_grand_mean, "The grand mean"),
                 (a.show_between, "Between-group spread (SS between)"),
                 (a.show_within, "Within-group spread (SS within)"),
                 (a.show_result, "F compares the two; p is tiny here"),
                 (a.show_posthoc, "Tukey HSD: which pairs differ?")]
        cap = None
        for step, text in steps:
            new = caption(text)
            self.play(step(), FadeIn(new) if cap is None else Transform(cap, new))
            cap = cap or new
            self.wait(0.6)
        self.wait(1.5)
        self.play(FadeOut(a), FadeOut(cap))

        t = ChiSquareTest3D([18, 22, 20, 25, 15, 40], labels=list("ABCDEF"))
        t.scale(0.9)
        self.add(t)
        for step in (t.show_observed, t.show_expected, t.show_contributions, t.show_distribution, t.show_result):
            self.play(step())
            self.wait(0.5)
        self.wait(2)
