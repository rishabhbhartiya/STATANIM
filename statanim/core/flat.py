"""Flat, LaTeX-free building blocks used by the newer statanim topics.

``FlatAxes`` draws axes with plain ``Text`` tick labels (Manim's own ``Axes``
renders numbers through LaTeX).  Everything built from it works in both
``Scene`` and ``ThreeDScene`` and never needs a LaTeX install.
"""

from __future__ import annotations

from typing import Callable, Optional, Sequence

import numpy as np
from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, Line, ManimColor, Polygon, Text, UpdateFromAlphaFunc, VGroup, VMobject,
)

from statanim.core.colors import DARK_THEME, ColorTheme

__all__ = ["FlatAxes", "StagedGroup", "PALETTE", "as_manim", "fmt_num", "nice_range", "hide_layer", "reveal_layer", "show_layer"]

#: Distinct, colour-blind-friendlier series colours that read well on dark and light themes.
PALETTE = ["#4C9AFF", "#FF7A59", "#2DD4A7", "#FFC857", "#B388FF", "#FF6B9D", "#7DD3FC", "#A3E635"]


def as_manim(color) -> ManimColor:
    """Accept a hex string, ManimColor or a theme ``StatColor`` and return a ManimColor."""
    if hasattr(color, "to_manim"):
        return color.to_manim()
    return ManimColor(color)


def _leaves(mob):
    return [m for m in mob.get_family() if isinstance(m, VMobject)]


def hide_layer(*layers) -> None:
    """Make layers invisible *while keeping them in the group* (so shift/scale/move_to still move them).

    The original opacities are remembered for :func:`reveal_layer` / :func:`show_layer`.
    """
    for layer in layers:
        for m in _leaves(layer):
            if not hasattr(m, "_stat_opacity"):
                m._stat_opacity = (m.get_fill_opacity(), m.get_stroke_opacity())
            m.set_fill(opacity=0, family=False)
            m.set_stroke(opacity=0, family=False)


def show_layer(*layers) -> None:
    """Instantly restore layers hidden with :func:`hide_layer`."""
    for layer in layers:
        for m in _leaves(layer):
            if hasattr(m, "_stat_opacity"):
                m.set_fill(opacity=m._stat_opacity[0], family=False)
                m.set_stroke(opacity=m._stat_opacity[1], family=False)


def reveal_layer(layer, run_time: float = 1.0):
    """Animation that fades a hidden layer in to its original opacity."""
    leaves = _leaves(layer)
    for m in leaves:
        if not hasattr(m, "_stat_opacity"):
            m._stat_opacity = (m.get_fill_opacity(), m.get_stroke_opacity())

    def _update(_mob, alpha):
        for m in leaves:
            fo, so = m._stat_opacity
            m.set_fill(opacity=fo * alpha, family=False)
            m.set_stroke(opacity=so * alpha, family=False)

    return UpdateFromAlphaFunc(layer, _update, run_time=run_time)


def fmt_num(v: float, decimals: Optional[int] = None) -> str:
    """Compact number formatting for tick labels and read-outs."""
    if decimals is not None:
        return f"{v:.{decimals}f}".replace("-", "−")
    return f"{v:g}".replace("-", "−")


def nice_range(lo: float, hi: float, n: int = 5) -> tuple[float, float, float]:
    """Round ``[lo, hi]`` outwards to tidy tick values; returns ``(lo, hi, step)``."""
    span = max(hi - lo, 1e-12)
    raw = span / n
    mag = 10 ** np.floor(np.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    return float(np.floor(lo / step) * step), float(np.ceil(hi / step) * step), float(step)


class StagedGroup(VGroup):
    """Base class for objects whose parts are revealed step by step.

    Subclasses build their mobjects, then call ``self._finish(layer1, layer2, ...)``.  All layers live in
    the group from the start (so ``shift`` / ``scale`` / ``move_to`` keep them aligned) but are hidden
    until a ``show_*`` method returns :func:`reveal_layer` for them.
    """

    _layers: list

    def _finish(self, *layers: VGroup, center: bool = True) -> None:
        self._layers = list(layers)
        self.add(*layers)
        if center:
            self.move_to(ORIGIN)
        hide_layer(*layers)

    def show_all(self):
        """Reveal every layer immediately (no animation)."""
        show_layer(*self._layers)
        return self


class FlatAxes(VGroup):
    """2D axes with a data → screen mapping that survives ``shift`` / ``scale``.

    Parameters
    ----------
    x_range, y_range : (min, max, step)
    width, height    : size on screen in Manim units
    x_tick_labels    : optional ``{value: label}`` (categorical axes)
    """

    def __init__(
        self,
        x_range: Sequence[float] = (0, 1, 0.25),
        y_range: Sequence[float] = (0, 1, 0.25),
        width: float = 8.0,
        height: float = 4.5,
        theme: Optional[ColorTheme] = None,
        x_label: Optional[str] = None,
        y_label: Optional[str] = None,
        x_tick_labels: Optional[dict] = None,
        y_tick_labels: bool = True,
        x_decimals: Optional[int] = None,
        y_decimals: Optional[int] = None,
        grid: bool = True,
        tick_font_size: int = 16,
        label_font_size: int = 20,
    ) -> None:
        super().__init__()
        self.theme = theme or DARK_THEME
        self.x0, self.x1 = float(x_range[0]), float(x_range[1])
        self.y0, self.y1 = float(y_range[0]), float(y_range[1])
        xs = float(x_range[2]) if len(x_range) > 2 else (self.x1 - self.x0) / 4
        ys = float(y_range[2]) if len(y_range) > 2 else (self.y1 - self.y0) / 4
        left, bottom = -width / 2, -height / 2
        axis_col = as_manim(self.theme.axis)
        tick_col = as_manim(self.theme.tick)
        label_col = as_manim(self.theme.label)
        grid_col = as_manim(self.theme.grid_minor)

        self.xaxis = Line([left, bottom, 0], [left + width, bottom, 0], color=axis_col, stroke_width=2.5)
        self.yaxis = Line([left, bottom, 0], [left, bottom + height, 0], color=axis_col, stroke_width=2.5)
        self.add(self.xaxis, self.yaxis)

        if grid:
            self.grid_lines = VGroup(*[
                Line(self.c2p(self.x0, y), self.c2p(self.x1, y), color=grid_col, stroke_width=1, stroke_opacity=0.5)
                for y in np.arange(self.y0 + ys, self.y1 + 1e-9, ys)
            ])
            self.add(self.grid_lines)

        self.x_ticks = VGroup()
        values = list(x_tick_labels) if x_tick_labels else list(np.arange(self.x0, self.x1 + 1e-9, xs))
        for v in values:
            p = self.c2p(v, self.y0)
            self.x_ticks.add(Line(p, p + DOWN * 0.08, color=tick_col, stroke_width=2))
            text = x_tick_labels[v] if x_tick_labels else fmt_num(v, x_decimals)
            self.x_ticks.add(Text(text, font_size=tick_font_size, color=label_col).next_to(p + DOWN * 0.08, DOWN, buff=0.08))
        self.add(self.x_ticks)

        self.y_ticks = VGroup()
        if y_tick_labels:
            for v in np.arange(self.y0, self.y1 + 1e-9, ys):
                p = self.c2p(self.x0, v)
                self.y_ticks.add(Line(p, p + LEFT * 0.08, color=tick_col, stroke_width=2))
                self.y_ticks.add(Text(fmt_num(v, y_decimals), font_size=tick_font_size, color=label_col)
                                 .next_to(p + LEFT * 0.08, LEFT, buff=0.08))
        self.add(self.y_ticks)

        self.x_label_mob = self.y_label_mob = None
        if x_label:
            self.x_label_mob = Text(x_label, font_size=label_font_size, color=label_col)
            self.x_label_mob.next_to(self.xaxis, DOWN, buff=0.45 if not x_tick_labels else 0.5)
            self.x_label_mob.align_to(self.xaxis, RIGHT)
            self.add(self.x_label_mob)
        if y_label:
            self.y_label_mob = Text(y_label, font_size=label_font_size, color=label_col)
            self.y_label_mob.next_to(self.yaxis, UP, buff=0.15).align_to(self.yaxis, LEFT)
            self.add(self.y_label_mob)

    # ── coordinate mapping ─────────────────────────────────────────────────
    def c2p(self, x: float, y: float = 0.0) -> np.ndarray:
        """Data coordinates → scene coordinates (valid after shift/scale)."""
        o = self.xaxis.get_start()
        ux = (self.xaxis.get_end() - o) / (self.x1 - self.x0)
        uy = (self.yaxis.get_end() - o) / (self.y1 - self.y0)
        return o + (x - self.x0) * ux + (y - self.y0) * uy

    def p2c(self, point: np.ndarray) -> tuple[float, float]:
        o = self.xaxis.get_start()
        ux = (self.xaxis.get_end() - o) / (self.x1 - self.x0)
        uy = (self.yaxis.get_end() - o) / (self.y1 - self.y0)
        d = np.asarray(point) - o
        return self.x0 + d[0] / ux[0], self.y0 + d[1] / uy[1]

    # ── plotting helpers ───────────────────────────────────────────────────
    def _curve_points(self, f: Callable, x_range, num: int):
        a, b = x_range if x_range else (self.x0, self.x1)
        xs = np.linspace(a, b, num)
        ys = np.clip(np.asarray([f(x) for x in xs], dtype=float), self.y0, self.y1)
        return xs, ys

    def plot(self, f: Callable, x_range=None, color="#4C9AFF", stroke_width: float = 3.5, num: int = 240) -> VMobject:
        """Line plot of ``f`` (values are clipped to the y-range)."""
        xs, ys = self._curve_points(f, x_range, num)
        curve = VMobject(color=ManimColor(color), stroke_width=stroke_width)
        curve.set_points_as_corners([self.c2p(x, y) for x, y in zip(xs, ys)])
        return curve

    def area(self, f: Callable, x_range=None, color="#4C9AFF", opacity: float = 0.35, num: int = 160) -> Polygon:
        """Filled region between ``f`` and the x-axis."""
        xs, ys = self._curve_points(f, x_range, num)
        pts = [self.c2p(xs[0], self.y0)] + [self.c2p(x, y) for x, y in zip(xs, ys)] + [self.c2p(xs[-1], self.y0)]
        return Polygon(*pts, stroke_width=0, fill_color=ManimColor(color), fill_opacity=opacity)

    def vline(self, x: float, color="#FFC857", stroke_width: float = 2.5, dashed: bool = True, y_to: Optional[float] = None):
        from manim import DashedLine
        a, b = self.c2p(x, self.y0), self.c2p(x, self.y1 if y_to is None else y_to)
        return (DashedLine(a, b, dash_length=0.08) if dashed else Line(a, b)).set_color(ManimColor(color)).set_stroke(width=stroke_width)
