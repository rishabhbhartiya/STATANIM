"""More statistics topics: one scene per topic.  LaTeX is not required.

    manim -ql examples/topics_more.py HypothesisScene      # also: CLTScene, NaturalFrequencyScene, PCAScene,
                                                           #       BiasVarianceScene, ROCScene, MontyHallScene, TimeSeriesScene
"""
import numpy as np
from manim import *

from statanim import (BiasVarianceTradeoff, CLTPlot, HypothesisTestPlot, MontyHallSimulation, NaturalFrequencyGrid,
                      PCAProjection, ROCCurve, TimeSeriesDiagnostics)


def play_steps(scene, obj, steps, pause=0.5, hold=2.0):
    scene.add(obj)
    for step in steps:
        scene.play(step())
        scene.wait(pause)
    scene.wait(hold)


class HypothesisScene(Scene):
    def construct(self):
        sample = np.random.default_rng(2).normal(105, 10, 30)
        h = HypothesisTestPlot(data=sample, mu0=100, test="t", tail="two", alpha=0.05)
        play_steps(self, h, (h.show_null, h.show_rejection, h.show_statistic, h.show_pvalue, h.show_decision))


class CLTScene(Scene):
    def construct(self):
        c = CLTPlot("exponential", n=30, trials=800)
        self.add(c)
        self.play(c.show_population())
        self.play(c.show_means(run_time=6))
        self.play(c.show_normal())
        self.wait(2)


class NaturalFrequencyScene(Scene):
    def construct(self):
        g = NaturalFrequencyGrid(prevalence=0.01, sensitivity=0.9, false_positive_rate=0.09)
        play_steps(self, g, (g.show_population, g.show_condition, g.show_test, g.show_posterior), pause=0.8, hold=3)


class PCAScene(Scene):
    def construct(self):
        X = np.random.default_rng(0).multivariate_normal([2, 1], [[3, 2], [2, 2]], 120)
        p = PCAProjection(X)
        play_steps(self, p, (p.show_points, p.show_mean, p.show_axes, p.show_projection, p.show_variance))


class BiasVarianceScene(Scene):
    def construct(self):
        b = BiasVarianceTradeoff(max_degree=11, n_train=14, noise=0.3)
        self.add(b)
        for step in (b.show_data, b.show_fits, b.show_curves):
            self.play(step())
        self.play(b.animate_degree(1, 11, run_time=9))
        self.play(b.animate_degree(11, b.best_degree, run_time=3))
        self.wait(2)


class ROCScene(Scene):
    def construct(self):
        rng = np.random.default_rng(0)
        y = np.r_[np.zeros(200), np.ones(150)].astype(int)
        s = np.r_[rng.normal(0, 1, 200), rng.normal(1.2, 1, 150)]
        r = ROCCurve(y, s)
        self.add(r)
        self.play(r.show_scores())
        self.play(r.show_roc())
        self.play(r.animate_threshold(r.score_range[1], r.score_range[0], run_time=7))
        self.play(r.show_auc())
        self.wait(2)


class MontyHallScene(Scene):
    def construct(self):
        m = MontyHallSimulation(trials=1000)
        self.add(m)
        self.play(m.show_doors())
        self.play(m.show_theory())
        self.play(m.show_simulation(run_time=8))
        self.play(m.show_result())
        self.wait(2)


class TimeSeriesScene(Scene):
    def construct(self):
        t = TimeSeriesDiagnostics(phi=(0.7,), n=200, forecast_steps=30)
        play_steps(self, t, (t.show_series, t.show_acf, t.show_pacf, t.show_forecast))
