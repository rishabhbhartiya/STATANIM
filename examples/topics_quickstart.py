"""Newer statanim topics: one scene per topic.  LaTeX is not required.

    manim -ql examples/topics_quickstart.py BayesScene
    manim -ql examples/topics_quickstart.py AnovaScene
    manim -ql examples/topics_quickstart.py ChiSquareScene
    manim -ql examples/topics_quickstart.py ChiSquareTableScene
    manim -ql examples/topics_quickstart.py MLEScene
    manim -ql examples/topics_quickstart.py SimpsonScene
"""
import numpy as np
from manim import *

from statanim import (ANOVA3D, BetaBinomialUpdate3D, ChiSquareTest3D, MLE3D, SimpsonParadox3D)


class BayesScene(Scene):
    def construct(self):
        bb = BetaBinomialUpdate3D(prior_a=1, prior_b=1)
        self.play(FadeIn(bb))
        self.play(bb.observe(7, 3, run_time=2))       # 7 heads, 3 tails  → Beta(8, 4)
        self.play(bb.observe(14, 6, run_time=2))      # 14 more heads, 6 more tails
        self.wait(2)


class AnovaScene(Scene):
    def construct(self):
        rng = np.random.default_rng(1)
        groups = [rng.normal(m, 1.0, 14) for m in (5, 6.2, 8.0)]
        a = ANOVA3D(groups, labels=["Control", "Drug A", "Drug B"], y_label="response")
        self.add(a)
        for step in (a.show_points, a.show_group_means, a.show_grand_mean,
                     a.show_between, a.show_within, a.show_result):
            self.play(step())
            self.wait(0.5)
        self.wait(2)


class ChiSquareScene(Scene):
    def construct(self):
        t = ChiSquareTest3D([18, 22, 20, 25, 15, 40], labels=list("ABCDEF"))
        self.add(t)
        for step in (t.show_observed, t.show_expected, t.show_contributions,
                     t.show_distribution, t.show_result):
            self.play(step())
            self.wait(0.5)
        self.wait(2)


class ChiSquareTableScene(Scene):
    def construct(self):
        t = ChiSquareTest3D([[30, 10, 12], [20, 40, 25]], labels=["Red", "Green", "Blue"],
                            row_labels=["Men", "Women"])
        self.add(t)
        for step in (t.show_observed, t.show_expected, t.show_contributions,
                     t.show_distribution, t.show_result):
            self.play(step())
            self.wait(0.5)
        self.wait(2)


class MLEScene(Scene):
    def construct(self):
        data = np.random.default_rng(3).normal(5, 1.2, 12)
        m = MLE3D(data, model="normal")
        self.add(m)
        self.play(m.animate_theta(m.theta_range[0], m.theta_range[1], run_time=4))
        self.play(m.animate_theta(m.theta_range[1], m.mle, run_time=2.5))
        self.play(m.show_mle())
        self.wait(2)


class SimpsonScene(Scene):
    def construct(self):
        sp = SimpsonParadox3D.example(x_label="hours of exercise", y_label="health score")
        self.add(sp)
        for step in (sp.show_points, sp.show_pooled, sp.show_groups, sp.show_result):
            self.play(step())
            self.wait(0.7)
        self.wait(2)
