"""Principal component analysis in 2-D: axes of maximum variance and the projection onto them."""

from __future__ import annotations

from typing import Optional

import numpy as np
from manim import Animation, Arrow, Dot, LaggedStart, Line, DOWN, LEFT, RIGHT, UP, Text, VGroup, Rectangle

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import PALETTE, FlatAxes, StagedGroup, as_manim, fmt_num, nice_range, reveal_layer

__all__ = ["PCAProjection"]


class PCAProjection(StagedGroup):
    """2-D scatter with principal axes, projection onto PC1 and explained variance.

    ``data`` must be an ``(n, 2)`` array.  Axis scales are equal so the components look orthogonal.

    >>> p = PCAProjection(X)
    >>> for step in (p.show_points, p.show_mean, p.show_axes, p.show_projection, p.show_variance): scene.play(step())

    Attributes: ``components`` (rows = PC1, PC2), ``explained_variance``, ``explained_variance_ratio``.
    """

    def __init__(self, data, width: float = 7.2, max_height: float = 4.6, theme: Optional[ColorTheme] = None) -> None:
        super().__init__()
        X = np.asarray(data, dtype=float)
        if X.ndim != 2 or X.shape[1] != 2 or X.shape[0] < 3:
            raise ValueError("data must be an (n, 2) array with n >= 3")
        self.theme = theme or DARK_THEME
        self.X, self.mean = X, X.mean(axis=0)
        Xc = X - self.mean
        evals, evecs = np.linalg.eigh(np.cov(Xc, rowvar=False))
        order = np.argsort(evals)[::-1]
        self.explained_variance = evals[order]
        self.components = evecs[:, order].T                      # rows are unit vectors
        for k in range(2):                                        # deterministic sign: first non-zero entry positive
            if self.components[k][np.argmax(np.abs(self.components[k]))] < 0:
                self.components[k] *= -1
        self.explained_variance_ratio = self.explained_variance / self.explained_variance.sum()
        scores = Xc @ self.components.T
        proj = self.mean + np.outer(scores[:, 0], self.components[0])
        self.reconstruction_error = float(np.mean(np.sum((X - proj) ** 2, axis=1)))

        pad = 0.08
        xa, xb, xs = nice_range(X[:, 0].min() - pad * np.ptp(X[:, 0]), X[:, 0].max() + pad * np.ptp(X[:, 0]), 6)
        ya, yb, ys = nice_range(X[:, 1].min() - pad * np.ptp(X[:, 1]), X[:, 1].max() + pad * np.ptp(X[:, 1]), 5)
        w, h = width, width * (yb - ya) / (xb - xa)              # equal aspect
        if h > max_height:
            h, w = max_height, max_height * (xb - xa) / (yb - ya)
        self.axes = FlatAxes((xa, xb, xs), (ya, yb, ys), w, h, self.theme, grid=False, tick_font_size=14)
        ax = self.axes
        self.points_layer = VGroup(*[Dot(ax.c2p(x, y), radius=0.055, color=as_manim(PALETTE[0])).set_opacity(0.9) for x, y in X])
        mc = ax.c2p(*self.mean)
        self.mean_layer = VGroup(Line(mc + LEFT * 0.14, mc + RIGHT * 0.14, color=as_manim("#FFFFFF"), stroke_width=3),
                                 Line(mc + UP * 0.14, mc + DOWN * 0.14, color=as_manim("#FFFFFF"), stroke_width=3))
        arrows = VGroup()
        for k, col in enumerate((PALETTE[3], PALETTE[1])):
            tip = self.mean + 2 * np.sqrt(self.explained_variance[k]) * self.components[k]
            tail = self.mean - 2 * np.sqrt(self.explained_variance[k]) * self.components[k]
            arrows.add(Line(ax.c2p(*tail), ax.c2p(*self.mean), color=as_manim(col), stroke_width=4),
                       Arrow(ax.c2p(*self.mean), ax.c2p(*tip), buff=0, color=as_manim(col), stroke_width=5, max_tip_length_to_length_ratio=0.18),
                       Text(f"PC{k + 1}", font_size=20, color=as_manim(col)).next_to(ax.c2p(*tip), UP + RIGHT, buff=0.05))
        self.axes_layer = arrows
        self.projection_layer = VGroup(
            *[Line(ax.c2p(*p), ax.c2p(*q), color=as_manim("#9CA3AF"), stroke_width=1.2, stroke_opacity=0.7) for p, q in zip(X, proj)],
            *[Dot(ax.c2p(*q), radius=0.045, color=as_manim(PALETTE[3])) for q in proj])
        bars = []
        for k, col in enumerate((PALETTE[3], PALETTE[1])):
            r = self.explained_variance_ratio[k]
            lab = Text(f"PC{k + 1}  {r * 100:.1f}%", font_size=18, color=as_manim(col))
            bar = Rectangle(width=max(r * 2.6, 0.02), height=0.22, stroke_width=0, fill_color=as_manim(col), fill_opacity=0.9)
            bars.append(VGroup(lab, bar).arrange(RIGHT, buff=0.2))
        self.variance_layer = VGroup(Text("explained variance", font_size=16, color=as_manim("#9CA3AF")), *bars).arrange(
            DOWN, aligned_edge=LEFT, buff=0.16)
        self.variance_layer.next_to(ax, RIGHT, buff=0.5).align_to(ax, UP)
        self.add(self.axes)
        self._finish(self.points_layer, self.mean_layer, self.projection_layer, self.axes_layer, self.variance_layer)

    def show_points(self, run_time: float = 1.4) -> Animation:
        return LaggedStart(*[reveal_layer(d, 0.4) for d in self.points_layer], lag_ratio=0.02, run_time=run_time)

    def show_mean(self, run_time: float = 0.8) -> Animation:
        return reveal_layer(self.mean_layer, run_time)

    def show_axes(self, run_time: float = 1.2) -> Animation:
        return LaggedStart(*[reveal_layer(m, 0.6) for m in self.axes_layer], lag_ratio=0.25, run_time=run_time)

    def show_projection(self, run_time: float = 1.4) -> Animation:
        """Drop every point onto PC1 (the line of maximum variance)."""
        return reveal_layer(self.projection_layer, run_time)

    def show_variance(self, run_time: float = 1.0) -> Animation:
        return LaggedStart(*[reveal_layer(m, 0.5) for m in self.variance_layer], lag_ratio=0.3, run_time=run_time)
