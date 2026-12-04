"""One-sample z / t test: null distribution, rejection region, statistic and p-value."""

from __future__ import annotations

from typing import Optional, Sequence

import numpy as np
from manim import Animation, DOWN, LEFT, RIGHT, UP, LaggedStart, Text, VGroup
from scipy import stats

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import PALETTE, FlatAxes, StagedGroup, as_manim, fmt_num, nice_range, reveal_layer
from statanim.core.math_utils import t_test_one_sample, z_test_one_sample

__all__ = ["HypothesisTestPlot"]


class HypothesisTestPlot(StagedGroup):
    """Classic hypothesis-test picture, built step by step.

    Give either raw ``data`` (the statistic and p-value are computed with the library's own
    :func:`~statanim.core.math_utils.t_test_one_sample` / ``z_test_one_sample``) or a precomputed
    ``statistic`` (and ``df`` for a t test).

    >>> h = HypothesisTestPlot(data=sample, mu0=100, test="t", tail="two", alpha=0.05)
    >>> scene.play(FadeIn(h))
    >>> for step in (h.show_null, h.show_rejection, h.show_statistic, h.show_pvalue, h.show_decision):
    ...     scene.play(step())

    Works in ``Scene`` and ``ThreeDScene``; no LaTeX required.
    """

    def __init__(
        self,
        data: Optional[Sequence[float]] = None,
        mu0: float = 0.0,
        test: str = "t",
        tail: str = "two",
        alpha: float = 0.05,
        sigma: Optional[float] = None,
        statistic: Optional[float] = None,
        df: Optional[float] = None,
        width: float = 8.2,
        height: float = 3.8,
        theme: Optional[ColorTheme] = None,
    ) -> None:
        super().__init__()
        if test not in ("t", "z"):
            raise ValueError("test must be 't' or 'z'")
        if tail not in ("two", "left", "right"):
            raise ValueError("tail must be 'two', 'left' or 'right'")
        if not 0 < alpha < 1:
            raise ValueError("alpha must be in (0, 1)")
        if data is None and statistic is None:
            raise ValueError("provide either data or statistic")
        self.theme = theme or DARK_THEME
        self.test, self.tail, self.alpha, self.mu0 = test, tail, alpha, mu0

        if data is not None:
            x = np.asarray(data, dtype=float)
            if x.size < 2:
                raise ValueError("need at least 2 observations")
            if test == "z":
                if sigma is None:
                    raise ValueError("a z test needs the population sigma")
                res = z_test_one_sample(x, mu0, sigma, tail=tail)
            else:
                res = t_test_one_sample(x, mu0, tail=tail)
            self.statistic, self.p_value = float(res.statistic), float(res.p_value)
            self.df = float(x.size - 1) if test == "t" else None
            self.n, self.sample_mean = x.size, float(x.mean())
        else:
            if test == "t" and df is None:
                raise ValueError("a t test needs df when only the statistic is given")
            self.statistic, self.df = float(statistic), (float(df) if test == "t" else None)
            self.n = self.sample_mean = None
            dist0 = stats.t(self.df) if test == "t" else stats.norm()
            self.p_value = float({"two": 2 * dist0.sf(abs(self.statistic)), "left": dist0.cdf(self.statistic),
                                  "right": dist0.sf(self.statistic)}[tail])

        self.dist = stats.t(self.df) if test == "t" else stats.norm()
        a = alpha
        self.critical = {"two": (self.dist.ppf(a / 2), self.dist.ppf(1 - a / 2)),
                         "left": (self.dist.ppf(a), None), "right": (None, self.dist.ppf(1 - a))}[tail]
        self.reject = self.p_value < alpha

        reach = max(float(self.dist.ppf(0.9995)), abs(self.statistic) * 1.2, 3.2)
        _, hi, step = nice_range(0, reach, 6)
        ymax = float(self.dist.pdf(0)) * 1.18
        _, yhi, ystep = nice_range(0, ymax, 4)
        self.axes = FlatAxes((-hi, hi, step), (0, yhi, ystep), width, height, self.theme,
                             x_label=("t" if test == "t" else "z"), y_label="density", y_decimals=2, grid=False)
        pdf = self.dist.pdf
        self.null_layer = VGroup(self.axes.plot(pdf, x_range=(-hi, hi), color=PALETTE[0], stroke_width=4),
                                 self.axes.area(pdf, x_range=(-hi, hi), color=PALETTE[0], opacity=0.15))
        reg = VGroup()
        lo_c, hi_c = self.critical
        if lo_c is not None:
            reg.add(self.axes.area(pdf, x_range=(-hi, lo_c), color=PALETTE[1], opacity=0.55), self.axes.vline(lo_c, color=PALETTE[1]))
        if hi_c is not None:
            reg.add(self.axes.area(pdf, x_range=(hi_c, hi), color=PALETTE[1], opacity=0.55), self.axes.vline(hi_c, color=PALETTE[1]))
        cl = "α/2 each tail" if tail == "two" else "α"
        reg.add(Text(f"rejection region ({cl} = {fmt_num(alpha if tail != 'two' else alpha / 2, 3)})", font_size=16,
                     color=as_manim(PALETTE[1])).move_to(self.axes.c2p(-hi, yhi * 0.9), aligned_edge=LEFT).shift(RIGHT * 0.25))
        self.rejection_layer = reg

        s_clip = float(np.clip(self.statistic, -hi, hi))
        self.statistic_layer = VGroup(
            self.axes.vline(s_clip, color="#FFFFFF", stroke_width=3.5, dashed=False),
            Text(f"{'t' if test == 't' else 'z'} = {self.statistic:.2f}", font_size=20, color=as_manim("#FFFFFF")).next_to(
                self.axes.c2p(s_clip, self.axes.y1), UP, buff=0.08))
        tails = []
        s = self.statistic
        if tail == "two":
            tails = [(-hi, -abs(s)), (abs(s), hi)]
        elif tail == "left":
            tails = [(-hi, s)]
        else:
            tails = [(s, hi)]
        self.pvalue_layer = VGroup(*[self.axes.area(pdf, x_range=(max(-hi, a_), min(hi, b_)), color=PALETTE[3], opacity=0.75)
                                     for a_, b_ in tails if b_ > a_])
        alt = {"two": "≠", "left": "<", "right": ">"}[tail]
        stat_name = f"t({self.df:g})" if test == "t" else "z"
        rows = [(f"H₀: μ = {fmt_num(mu0)}     H₁: μ {alt} {fmt_num(mu0)}", "#9CA3AF", 20),
                (f"{stat_name} = {self.statistic:.3f}", "#FFFFFF", 24),
                ("p < 0.0001" if self.p_value < 1e-4 else f"p = {self.p_value:.4f}", "#FFC857", 24),
                (f"{'Reject' if self.reject else 'Fail to reject'} H₀  (α = {fmt_num(alpha, 3)})",
                 "#2DD4A7" if self.reject else "#FF7A59", 24)]
        self.decision_layer = VGroup(*[Text(t, font_size=sz, color=as_manim(c)) for t, c, sz in rows]).arrange(DOWN, buff=0.16)
        self.decision_layer.next_to(self.axes, DOWN, buff=0.55)
        self.add(self.axes)
        self._finish(self.null_layer, self.rejection_layer, self.statistic_layer, self.pvalue_layer, self.decision_layer)

    def show_null(self, run_time: float = 1.2) -> Animation:
        """The sampling distribution of the statistic if H₀ is true."""
        return reveal_layer(self.null_layer, run_time)

    def show_rejection(self, run_time: float = 1.2) -> Animation:
        return reveal_layer(self.rejection_layer, run_time)

    def show_statistic(self, run_time: float = 1.0) -> Animation:
        return reveal_layer(self.statistic_layer, run_time)

    def show_pvalue(self, run_time: float = 1.0) -> Animation:
        return reveal_layer(self.pvalue_layer, run_time)

    def show_decision(self, run_time: float = 1.2) -> Animation:
        return LaggedStart(*[reveal_layer(t, 0.6) for t in self.decision_layer], lag_ratio=0.3, run_time=run_time)
