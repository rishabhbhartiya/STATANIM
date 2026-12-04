"""Chi-square tests: goodness of fit (1-D counts) and independence (2-D table)."""

from __future__ import annotations

import warnings
from typing import Optional, Sequence

import numpy as np
from manim import (
    Animation, DOWN, LEFT, ORIGIN, RIGHT, UP, LaggedStart, Line, ManimColor, Rectangle, Text, VGroup,
)
from scipy import stats

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import (
    PALETTE, FlatAxes, as_manim, fmt_num, hide_layer, nice_range, reveal_layer, show_layer,
)

__all__ = ["ChiSquareTest3D"]


class ChiSquareTest3D(VGroup):
    """Observed vs expected counts, each cell's χ² contribution, and the p-value tail.

    * 1-D ``observed`` → goodness of fit (``expected`` = counts or probabilities, default uniform)
    * 2-D ``observed`` → test of independence (expected from the margins)

    Works in ``Scene`` and ``ThreeDScene``; no LaTeX required.

    >>> t = ChiSquareTest3D([18, 22, 20, 25, 15], labels=list("ABCDE"))
    >>> scene.play(FadeIn(t)); scene.play(t.show_observed()); scene.play(t.show_expected())
    >>> scene.play(t.show_contributions()); scene.play(t.show_distribution()); scene.play(t.show_result())
    """

    def __init__(
        self,
        observed,
        expected=None,
        labels: Optional[Sequence[str]] = None,
        row_labels: Optional[Sequence[str]] = None,
        alpha: float = 0.05,
        theme: Optional[ColorTheme] = None,
        warn: bool = True,
    ) -> None:
        super().__init__()
        self.theme = theme or DARK_THEME
        self.alpha = alpha
        self.observed = np.asarray(observed, dtype=float)
        if self.observed.ndim not in (1, 2):
            raise ValueError("observed must be 1-D (goodness of fit) or 2-D (independence)")
        if (self.observed < 0).any():
            raise ValueError("counts must be non-negative")
        self.kind = "gof" if self.observed.ndim == 1 else "independence"

        if self.kind == "gof":
            n = self.observed.sum()
            if expected is None:
                exp = np.full(self.observed.shape, n / self.observed.size)
            else:
                exp = np.asarray(expected, dtype=float)
                if exp.shape != self.observed.shape:
                    raise ValueError("expected must have the same shape as observed")
                if np.isclose(exp.sum(), 1.0):
                    exp = exp * n
            self.expected = exp
            self.df = self.observed.size - 1
            self.statistic = float(((self.observed - exp) ** 2 / exp).sum())
            self.p_value = float(stats.chi2.sf(self.statistic, self.df))
        else:
            chi2, p, dof, exp = stats.chi2_contingency(self.observed, correction=False)
            self.expected, self.df, self.statistic, self.p_value = exp, int(dof), float(chi2), float(p)
        self.contributions = (self.observed - self.expected) ** 2 / self.expected
        # Classic rule of thumb: every expected count >= 1 and at most 20% of cells below 5.
        self.low_expected_cells = int((self.expected < 5).sum())
        self.assumptions_ok = bool((self.expected >= 1).all() and self.low_expected_cells <= 0.2 * self.expected.size)
        if warn and not self.assumptions_ok:
            warnings.warn(
                f"{self.low_expected_cells} of {self.expected.size} cells have expected count < 5; the χ² "
                "approximation is unreliable (consider merging categories, an exact test, or more data).",
                UserWarning, stacklevel=2)
        self.cramers_v = (float(np.sqrt(self.statistic / (self.observed.sum() * max(1, min(self.observed.shape) - 1))))
                          if self.kind == "independence" else None)

        self.labels = list(labels) if labels else (
            [f"c{i + 1}" for i in range(self.observed.shape[-1])])
        self.row_labels = list(row_labels) if row_labels else (
            [f"r{i + 1}" for i in range(self.observed.shape[0])] if self.kind == "independence" else None)

        if self.kind == "gof":
            self._build_bars()
        else:
            self._build_tiles()
        self._build_density()
        self._build_panel()

        self.density_layer.next_to(self.main, RIGHT, buff=0.8).align_to(self.main, UP).shift(DOWN * 0.1)
        self.panel.next_to(self.density_layer, DOWN, buff=0.35).align_to(self.density_layer, LEFT)
        self._layers = [self.observed_layer, self.expected_layer, self.contrib_layer, self.density_layer, self.panel]
        self.add(self.main, *self._layers)
        self.move_to(ORIGIN)
        hide_layer(*self._layers)

    # ── 1-D layout ─────────────────────────────────────────────────────────
    def _build_bars(self) -> None:
        k = self.observed.size
        top = max(self.observed.max(), self.expected.max()) * 1.18
        lo, hi, step = nice_range(0, top, 5)
        self.axes = FlatAxes((0.4, k + 0.6, 1), (0, hi, step), 6.0, 4.0, self.theme, y_label="count",
                             x_tick_labels={i + 1: self.labels[i] for i in range(k)}, y_decimals=0)
        self.main = VGroup(self.axes)
        bw = 0.62
        bars, ticks, contrib = VGroup(), VGroup(), VGroup()
        for i in range(k):
            x = i + 1
            a, b = self.axes.c2p(x - bw / 2, 0), self.axes.c2p(x + bw / 2, self.observed[i])
            bars.add(Rectangle(width=abs(b[0] - a[0]), height=abs(b[1] - a[1]), stroke_width=0,
                               fill_color=as_manim(PALETTE[0]), fill_opacity=0.85).move_to((a + b) / 2))
            e = self.axes.c2p(x, self.expected[i])
            half = (self.axes.c2p(x + bw / 2 + 0.08, 0)[0] - self.axes.c2p(x, 0)[0])
            ticks.add(Line(e + LEFT * half, e + RIGHT * half, color=as_manim(PALETTE[3]), stroke_width=5))
            contrib.add(Text(f"{self.contributions[i]:.2f}", font_size=16, color=as_manim(PALETTE[1])).next_to(
                self.axes.c2p(x, max(self.observed[i], self.expected[i])), UP, buff=0.12))
        self.observed_layer, self.expected_layer, self.contrib_layer = bars, ticks, contrib

    # ── 2-D layout ─────────────────────────────────────────────────────────
    def _build_tiles(self) -> None:
        r, c = self.observed.shape
        size = min(1.7, 6.0 / max(r, c))
        tiles, obs_txt, exp_txt, contrib = VGroup(), VGroup(), VGroup(), VGroup()
        resid = (self.observed - self.expected) / np.sqrt(self.expected)
        vmax = max(2.0, float(np.abs(resid).max()))
        for i in range(r):
            for j in range(c):
                col = np.array(ManimColor(PALETTE[0] if resid[i, j] > 0 else PALETTE[1]).to_rgb())
                base = np.array([0.1, 0.1, 0.12])
                mix = base + (col - base) * min(1.0, abs(resid[i, j]) / vmax)
                center = np.array([(j - (c - 1) / 2) * size, ((r - 1) / 2 - i) * size, 0.0])
                tile = Rectangle(width=size * 0.94, height=size * 0.94, stroke_width=1.2,
                                 stroke_color=as_manim(self.theme.grid_major), fill_color=ManimColor(mix.tolist()),
                                 fill_opacity=1).move_to(center)
                tiles.add(tile)
                obs_txt.add(Text(f"{self.observed[i, j]:g}", font_size=28, color=as_manim("#FFFFFF")).move_to(center + UP * 0.05 * size))
                exp_txt.add(Text(f"E = {self.expected[i, j]:.1f}", font_size=15, color=as_manim("#FFE9A8")).move_to(center + DOWN * 0.28 * size))
                contrib.add(Text(f"{self.contributions[i, j]:.2f}", font_size=15, color=as_manim("#FFFFFF"))
                            .move_to(tile.get_corner(UP + LEFT) + np.array([0.3, -0.17, 0.0])))
        col_lab = VGroup(*[Text(self.labels[j], font_size=20, color=as_manim(self.theme.label)).next_to(tiles[j], UP, buff=0.12)
                           for j in range(c)])
        row_lab = VGroup(*[Text(self.row_labels[i], font_size=20, color=as_manim(self.theme.label)).next_to(tiles[i * c], LEFT, buff=0.18)
                           for i in range(r)])
        legend = Text("blue: more than expected   orange: fewer   corner: (O − E)² / E", font_size=14,
                      color=as_manim(self.theme.label)).next_to(tiles, DOWN, buff=0.3)
        self.main = VGroup(tiles, col_lab, row_lab, legend)
        self.observed_layer, self.expected_layer, self.contrib_layer = obs_txt, exp_txt, contrib
        self._tiles = tiles

    # ── χ² density with tail ───────────────────────────────────────────────
    def _build_density(self) -> None:
        dist = stats.chi2(self.df)
        x_hi = max(float(dist.ppf(0.995)), self.statistic * 1.25, 1.0)
        xs = np.linspace(0.02, x_hi, 300)
        ymax = float(min(dist.pdf(xs).max(), dist.pdf(0.25) if self.df == 1 else np.inf)) * 1.15
        lo, hi, step = nice_range(0, x_hi, 4)
        _, yhi, ystep = nice_range(0, ymax, 3)
        self.dens_axes = FlatAxes((0, hi, step), (0, yhi, ystep), 4.2, 2.2, self.theme, x_label="χ²",
                                  y_tick_labels=False, grid=False, tick_font_size=14, label_font_size=18)
        curve = self.dens_axes.plot(dist.pdf, x_range=(0.02, hi), color=PALETTE[0], stroke_width=3.5)
        tail_x = (min(self.statistic, hi), hi)
        tail = self.dens_axes.area(dist.pdf, x_range=tail_x, color=PALETTE[1], opacity=0.6) if self.statistic < hi else VGroup()
        stat_line = self.dens_axes.vline(min(self.statistic, hi), color="#FFFFFF", dashed=True)
        stat_lab = Text(f"χ² = {self.statistic:.2f}", font_size=16, color=as_manim("#FFFFFF")).next_to(
            self.dens_axes.c2p(min(self.statistic, hi), yhi), UP, buff=0.08)
        title = Text(f"χ² distribution, df = {self.df}", font_size=16, color=as_manim(self.theme.label)).next_to(
            self.dens_axes, UP, buff=0.55).align_to(self.dens_axes, LEFT)
        self.density_layer = VGroup(self.dens_axes, curve, tail, stat_line, stat_lab, title)

    def _build_panel(self) -> None:
        p = self.p_value
        reject = p < self.alpha
        rows = [(f"χ² = {self.statistic:.3f}   df = {self.df}", "#FFFFFF", 22),
                ("p < 0.0001" if p < 1e-4 else f"p = {p:.4f}", "#FFFFFF", 22)]
        if self.cramers_v is not None:
            rows.append((f"Cramér's V = {self.cramers_v:.2f}", "#9CA3AF", 18))
        rows.append(("Reject H₀" if reject else "Fail to reject H₀", "#2DD4A7" if reject else "#FF7A59", 22))
        if not self.assumptions_ok:
            rows.append((f"⚠ {self.low_expected_cells} of {self.expected.size} cells have E < 5", "#FFC857", 16))
        self.panel = VGroup(*[Text(t, font_size=s, color=as_manim(c)) for t, c, s in rows]).arrange(DOWN, aligned_edge=LEFT, buff=0.15)

    # ── staged reveals ─────────────────────────────────────────────────────
    def show_observed(self, run_time: float = 1.2) -> Animation:
        return LaggedStart(*[reveal_layer(m, 0.6) for m in self.observed_layer], lag_ratio=0.2, run_time=run_time)

    def show_expected(self, run_time: float = 1.2) -> Animation:
        return LaggedStart(*[reveal_layer(m, 0.6) for m in self.expected_layer], lag_ratio=0.2, run_time=run_time)

    def show_contributions(self, run_time: float = 1.2) -> Animation:
        """Per-cell (O − E)² / E."""
        return LaggedStart(*[reveal_layer(m, 0.6) for m in self.contrib_layer], lag_ratio=0.15, run_time=run_time)

    def show_distribution(self, run_time: float = 1.5) -> Animation:
        return reveal_layer(self.density_layer, run_time)

    def show_result(self, run_time: float = 1.2) -> Animation:
        return LaggedStart(*[reveal_layer(t, 0.6) for t in self.panel], lag_ratio=0.25, run_time=run_time)

    def show_all(self) -> "ChiSquareTest3D":
        show_layer(*self._layers)
        return self
