"""Bias–variance trade-off with polynomial fits of increasing degree."""

from __future__ import annotations

import warnings
from typing import Optional

import numpy as np
from manim import Animation, DOWN, DashedLine, Dot, LEFT, Line, RIGHT, UP, Text, UpdateFromAlphaFunc, VGroup, VMobject

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import (
    PALETTE, FlatAxes, StagedGroup, as_manim, fmt_num, nice_range, reveal_layer, show_layer,
)

__all__ = ["BiasVarianceTradeoff"]


class BiasVarianceTradeoff(StagedGroup):
    """Left: many polynomial fits to resampled noisy data of sin(2πx). Right: bias², variance and total error vs degree.

    The training inputs are fixed (equally spaced); each resample draws fresh noise, which is the textbook set-up
    for the decomposition  expected error = bias² + variance + noise².

    >>> b = BiasVarianceTradeoff(max_degree=11, n_train=14, noise=0.3)
    >>> scene.play(FadeIn(b)); scene.play(b.show_data()); scene.play(b.show_fits()); scene.play(b.show_curves())
    >>> scene.play(b.animate_degree(1, 11, run_time=8))

    Attributes (arrays indexed by degree - 1): ``bias_squared``, ``variance``, ``total_error``;
    ``best_degree`` minimises the total (bias² + variance + noise²).
    """

    def __init__(self, max_degree: int = 11, n_train: int = 14, noise: float = 0.3, resamples: int = 80,
                 degree: int = 1, seed: int = 0, show_lines: int = 14, theme: Optional[ColorTheme] = None) -> None:
        super().__init__()
        if max_degree < 2 or n_train <= max_degree or noise <= 0 or resamples < 10:
            raise ValueError("need max_degree >= 2, n_train > max_degree, noise > 0, resamples >= 10")
        if not 1 <= degree <= max_degree:
            raise ValueError("degree must be between 1 and max_degree")
        self.theme = theme or DARK_THEME
        self.max_degree, self.noise, self.n_show = int(max_degree), float(noise), int(min(show_lines, resamples))
        rng = np.random.default_rng(seed)
        self.grid = np.linspace(0, 1, 120)
        self.truth = np.sin(2 * np.pi * self.grid)
        D, R = self.max_degree, int(resamples)
        self.preds = np.empty((D, R, self.grid.size))
        self.train = []
        x = np.linspace(0, 1, n_train)            # fixed design: only the noise is resampled
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for r in range(R):
                y = np.sin(2 * np.pi * x) + rng.normal(0, noise, n_train)
                self.train.append((x, y))
                for d in range(1, D + 1):
                    self.preds[d - 1, r] = np.polyval(np.polyfit(2 * x - 1, y, d), 2 * self.grid - 1)
        mean_pred = self.preds.mean(axis=1)
        self.bias_squared = ((mean_pred - self.truth) ** 2).mean(axis=1)
        self.variance = self.preds.var(axis=1).mean(axis=1)
        self.total_error = self.bias_squared + self.variance + noise ** 2
        self.best_degree = int(np.argmin(self.total_error)) + 1
        self.degree = int(degree)

        self.fit_axes = FlatAxes((0, 1, 0.25), (-1.8, 1.8, 0.9), 5.4, 3.7, self.theme, x_label="x", x_decimals=2, y_decimals=1,
                                 grid=False, tick_font_size=13, label_font_size=17)
        self.fit_axes.shift(LEFT * 3.5)
        ytop = min(float(self.total_error.max()), max(4 * float(self.total_error.min()), 1.0)) * 1.1
        _, yhi, ys = nice_range(0, ytop, 4)
        self.err_axes = FlatAxes((1, D, 1), (0, yhi, ys), 5.0, 3.7, self.theme, x_label="polynomial degree",
                                 y_label="error", x_decimals=0, y_decimals=2, grid=False, tick_font_size=13, label_font_size=17)
        self.err_axes.shift(RIGHT * 3.4)

        truth = self.fit_axes.plot(lambda x: np.sin(2 * np.pi * x), color="#FFFFFF", stroke_width=3)
        truth.set_stroke(opacity=0.9)
        x0, y0 = self.train[0]
        pts = VGroup(*[Dot(self.fit_axes.c2p(a, b), radius=0.05, color=as_manim(PALETTE[3])) for a, b in zip(x0, y0)])
        self.data_layer = VGroup(truth, pts, Text("truth: sin(2πx)", font_size=16, color=as_manim("#FFFFFF")).next_to(self.fit_axes, UP, buff=0.12).align_to(self.fit_axes, LEFT))
        self.fit_lines = [VMobject(color=as_manim(PALETTE[0]), stroke_width=1.6, stroke_opacity=0.45) for _ in range(self.n_show)]
        self.mean_fit = VMobject(color=as_manim(PALETTE[1]), stroke_width=5)
        self.degree_text = Text("", font_size=22, color=as_manim(self.theme.title))
        self.fits_layer = VGroup(*self.fit_lines, self.mean_fit, self.degree_text)

        deg = np.arange(1, D + 1)
        def curve(vals, color, w=4):
            c = VMobject(color=as_manim(color), stroke_width=w)
            c.set_points_as_corners([self.err_axes.c2p(d, float(np.clip(v, 0, yhi))) for d, v in zip(deg, vals)])
            return c
        legend = VGroup(Text("bias²", font_size=16, color=as_manim(PALETTE[0])), Text("variance", font_size=16, color=as_manim(PALETTE[1])),
                        Text("total", font_size=16, color=as_manim("#FFFFFF"))).arrange(RIGHT, buff=0.35).next_to(self.err_axes, UP, buff=0.12)
        noise_line = DashedLine(self.err_axes.c2p(1, noise ** 2), self.err_axes.c2p(D, noise ** 2), color=as_manim("#6B7280"), dash_length=0.08)
        self.curves_layer = VGroup(curve(self.bias_squared, PALETTE[0]), curve(self.variance, PALETTE[1]),
                                   curve(self.total_error, "#FFFFFF", 5), noise_line, legend)
        self.marker = Line(self.err_axes.c2p(self.degree, 0), self.err_axes.c2p(self.degree, yhi), color=as_manim(PALETTE[3]), stroke_width=3)
        self.marker_layer = VGroup(self.marker)
        self.add(self.fit_axes, self.err_axes)
        self._yhi = yhi
        self._finish(self.data_layer, self.fits_layer, self.curves_layer, self.marker_layer)
        self._set_degree(self.degree)

    def _set_degree(self, d: int) -> None:
        self.degree = int(d)
        P = self.preds[d - 1]
        for line, pred in zip(self.fit_lines, P[: self.n_show]):
            line.set_points_as_corners([self.fit_axes.c2p(x, float(np.clip(y, -1.8, 1.8))) for x, y in zip(self.grid, pred)])
        self.mean_fit.set_points_as_corners([self.fit_axes.c2p(x, float(np.clip(y, -1.8, 1.8))) for x, y in zip(self.grid, P.mean(axis=0))])
        txt = Text(f"degree {d}   bias² {self.bias_squared[d - 1]:.3f}   variance {self.variance[d - 1]:.3f}", font_size=18,
                   color=as_manim(self.theme.title)).next_to(self.fit_axes, DOWN, buff=0.7)
        self.degree_text.become(txt)
        self.marker.put_start_and_end_on(self.err_axes.c2p(d, 0), self.err_axes.c2p(d, self._yhi))

    def show_data(self, run_time: float = 1.2) -> Animation:
        return reveal_layer(self.data_layer, run_time)

    def show_fits(self, run_time: float = 1.2) -> Animation:
        return reveal_layer(self.fits_layer, run_time)

    def show_curves(self, run_time: float = 1.4) -> Animation:
        return reveal_layer(self.curves_layer, run_time)

    def animate_degree(self, start: int, end: int, run_time: float = 6.0) -> Animation:
        """Step the model complexity from ``start`` to ``end`` (integers)."""
        def _upd(mob, alpha):
            show_layer(self.marker_layer)
            self._set_degree(int(round(start + (end - start) * alpha)))
        return UpdateFromAlphaFunc(self, _upd, run_time=run_time)
