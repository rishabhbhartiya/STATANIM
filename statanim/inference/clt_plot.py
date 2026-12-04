"""Central Limit Theorem: any population → means of samples look normal."""

from __future__ import annotations

from typing import Optional

import numpy as np
from manim import Animation, DOWN, LEFT, RIGHT, UP, LaggedStart, Rectangle, Text, UpdateFromAlphaFunc, VGroup
from scipy import stats

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import (
    PALETTE, FlatAxes, StagedGroup, as_manim, fmt_num, nice_range, reveal_layer, show_layer,
)

__all__ = ["CLTPlot", "CLT_POPULATIONS"]


def _population(name: str):
    if name == "exponential":
        d = stats.expon()
        return d, (0.0, 6.0)
    if name == "uniform":
        return stats.uniform(0, 1), (-0.1, 1.1)
    if name == "skewed":
        return stats.lognorm(0.9), (0.0, 7.0)
    if name == "bimodal":
        return _Bimodal(), (-4.5, 4.5)
    raise ValueError(f"population must be one of {sorted(CLT_POPULATIONS)}")


class _Bimodal:
    """50/50 mixture of N(-2, 0.6) and N(2, 0.6) with the scipy-frozen-distribution interface we need."""

    def pdf(self, x):
        return 0.5 * stats.norm.pdf(x, -2, 0.6) + 0.5 * stats.norm.pdf(x, 2, 0.6)

    def mean(self):
        return 0.0

    def std(self):
        return float(np.sqrt(0.6 ** 2 + 4.0))

    def rvs(self, size, random_state):
        pick = random_state.random(size) < 0.5
        return np.where(pick, random_state.normal(-2, 0.6, size), random_state.normal(2, 0.6, size))


CLT_POPULATIONS = ("exponential", "uniform", "skewed", "bimodal")


class CLTPlot(StagedGroup):
    """Population density on top, histogram of sample means below, normal limit overlaid.

    >>> c = CLTPlot("exponential", n=30, trials=800)
    >>> scene.play(FadeIn(c))
    >>> scene.play(c.show_population()); scene.play(c.show_means(run_time=6)); scene.play(c.show_normal())

    ``population`` is one of ``"exponential" | "uniform" | "skewed" | "bimodal"``.
    Works in ``Scene`` and ``ThreeDScene``; no LaTeX required.
    """

    BINS = 36

    def __init__(
        self,
        population: str = "exponential",
        n: int = 30,
        trials: int = 600,
        seed: int = 0,
        width: float = 8.2,
        theme: Optional[ColorTheme] = None,
    ) -> None:
        super().__init__()
        if n < 1 or trials < 10:
            raise ValueError("need n >= 1 and trials >= 10")
        self.theme = theme or DARK_THEME
        self.population, self.n, self.trials = population, int(n), int(trials)
        dist, (x0, x1) = _population(population)
        self.mu, self.sigma = float(dist.mean()), float(dist.std())
        self.se = self.sigma / np.sqrt(self.n)
        rng = np.random.default_rng(seed)
        self.sample_means = np.array([np.mean(dist.rvs(size=self.n, random_state=rng)) for _ in range(self.trials)])

        # top: population
        gx = np.linspace(x0, x1, 400)
        peak = float(np.nanmax(dist.pdf(gx[gx > x0 + 1e-3])))
        _, ytop, ystep = nice_range(0, min(peak, 3.0) * 1.1, 3)
        xa, xb, xs = nice_range(x0, x1, 6)
        self.top = FlatAxes((xa, xb, xs), (0, ytop, ystep), width, 1.9, self.theme, x_label="population",
                            y_tick_labels=False, grid=False, tick_font_size=13, label_font_size=17)
        self.top.shift(UP * 2.0)          # position the axes BEFORE building anything with c2p
        self.population_layer = VGroup(
            self.top.plot(dist.pdf, x_range=(x0 + 1e-3, x1), color=PALETTE[3], stroke_width=3.5),
            self.top.area(dist.pdf, x_range=(x0 + 1e-3, x1), color=PALETTE[3], opacity=0.25))

        # bottom: sample means
        lo, hi = self.mu - 4 * self.se, self.mu + 4 * self.se
        ba, bb, bs = nice_range(lo, hi, 6)
        self.edges = np.linspace(lo, hi, self.BINS + 1)
        self.bin_w = float(self.edges[1] - self.edges[0])
        norm = stats.norm(self.mu, self.se)
        _, ybot, ybs = nice_range(0, float(norm.pdf(self.mu)) * 1.35, 3)
        self.bottom = FlatAxes((ba, bb, bs), (0, ybot, ybs), width, 2.5, self.theme, x_label=f"mean of n = {self.n}",
                               y_tick_labels=False, grid=False, tick_font_size=13, label_font_size=17)
        self.bottom.shift(DOWN * 1.2)
        self.bars = VGroup(*[Rectangle(width=0.1, height=0.01, stroke_width=0.6, stroke_color=as_manim("#FFFFFF"),
                                       fill_color=as_manim(PALETTE[0]), fill_opacity=0.8) for _ in range(self.BINS)])
        self.hist_layer = VGroup(self.bars)
        self.normal_layer = VGroup(
            self.bottom.plot(norm.pdf, x_range=(lo, hi), color=PALETTE[1], stroke_width=4),
            Text(f"N(μ, σ/√n)", font_size=18, color=as_manim(PALETTE[1])).next_to(self.bottom.c2p(self.mu + 1.6 * self.se, float(norm.pdf(self.mu + 1.6 * self.se))), UP + RIGHT, buff=0.1))
        rows = [f"n = {self.n}    {self.trials} sample means",
                f"mean of means = {self.sample_means.mean():.3f}    (μ = {self.mu:.3f})",
                f"sd of means  = {self.sample_means.std(ddof=1):.3f}    (σ/√n = {self.se:.3f})"]
        self.stats_layer = VGroup(*[Text(r, font_size=17, color=as_manim(self.theme.label)) for r in rows]).arrange(DOWN, aligned_edge=LEFT, buff=0.1)

        self.stats_layer.next_to(self.bottom, DOWN, buff=0.55)
        self.add(self.top, self.bottom)
        self._finish(self.population_layer, self.hist_layer, self.normal_layer, self.stats_layer)
        self._update_bars(self.trials)
        self._bars_hidden = True
        from statanim.core.flat import hide_layer
        hide_layer(self.hist_layer)

    # ── internals ──────────────────────────────────────────────────────────
    def _update_bars(self, k: int) -> None:
        counts, _ = np.histogram(self.sample_means[:max(1, k)], bins=self.edges)
        dens = counts / (max(1, k) * self.bin_w)
        for i, bar in enumerate(self.bars):
            xl, xr = self.edges[i], self.edges[i + 1]
            base_l, base_r = self.bottom.c2p(xl, 0), self.bottom.c2p(xr, 0)
            top = self.bottom.c2p(xl, float(min(dens[i], self.bottom.y1)))
            h = max(top[1] - base_l[1], 1e-4)
            bar.stretch_to_fit_width(max(base_r[0] - base_l[0], 1e-4))
            bar.stretch_to_fit_height(h)
            bar.move_to([(base_l[0] + base_r[0]) / 2, base_l[1] + h / 2, 0.0])

    # ── staged reveals ─────────────────────────────────────────────────────
    def show_population(self, run_time: float = 1.2) -> Animation:
        return reveal_layer(self.population_layer, run_time)

    def show_means(self, run_time: float = 5.0) -> Animation:
        """Draw the sample means one after another; the histogram builds up."""
        def _upd(_m, alpha):
            if self._bars_hidden:
                show_layer(self.hist_layer)
                self._bars_hidden = False
            self._update_bars(int(round(alpha * self.trials)) or 1)
        return UpdateFromAlphaFunc(self, _upd, run_time=run_time, rate_func=lambda t: t ** 1.6)

    def show_normal(self, run_time: float = 1.2) -> Animation:
        return LaggedStart(reveal_layer(self.normal_layer, run_time), *[reveal_layer(t, 0.6) for t in self.stats_layer],
                           lag_ratio=0.4, run_time=run_time + 0.8)

    def show_all(self):
        show_layer(*self._layers)
        self._bars_hidden = False
        self._update_bars(self.trials)
        return self
