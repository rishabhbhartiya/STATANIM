"""One-way ANOVA: how between-group and within-group variation make the F statistic."""

from __future__ import annotations

from typing import Optional, Sequence

import numpy as np
from manim import (
    Animation, Arrow, DashedLine, Dot, LaggedStart, Line, Text, VGroup, DOWN, LEFT, ORIGIN, RIGHT, UP,
)
from scipy import stats

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import PALETTE, FlatAxes, as_manim, fmt_num, hide_layer, nice_range, reveal_layer, show_layer
from statanim.core.math_utils import f_test_anova

__all__ = ["ANOVA3D"]


class ANOVA3D(VGroup):
    """Dot-strip ANOVA with staged reveals of the variance decomposition.

    Works in ``Scene`` and ``ThreeDScene``; no LaTeX required.

    >>> a = ANOVA3D([g1, g2, g3], labels=["A", "B", "C"])
    >>> scene.play(FadeIn(a))
    >>> scene.play(a.show_points())
    >>> scene.play(a.show_group_means()); scene.play(a.show_grand_mean())
    >>> scene.play(a.show_between());     scene.play(a.show_within())
    >>> scene.play(a.show_result())

    Attributes
    ----------
    result       : ``HypothesisResult`` from :func:`statanim.core.math_utils.f_test_anova`
    ss_between, ss_within, ss_total
    """

    def __init__(
        self,
        groups: Sequence[Sequence[float]],
        labels: Optional[Sequence[str]] = None,
        alpha: float = 0.05,
        y_label: str = "value",
        width: float = 7.6,
        height: float = 4.8,
        jitter: float = 0.16,
        seed: int = 0,
        theme: Optional[ColorTheme] = None,
    ) -> None:
        super().__init__()
        self.theme = theme or DARK_THEME
        self.groups = [np.asarray(g, dtype=float) for g in groups]
        if len(self.groups) < 2 or any(len(g) < 2 for g in self.groups):
            raise ValueError("ANOVA needs at least 2 groups with at least 2 observations each")
        self.labels = list(labels) if labels else [f"G{i + 1}" for i in range(len(self.groups))]
        if len(self.labels) != len(self.groups):
            raise ValueError("labels must match the number of groups")
        self.alpha = alpha
        self.result = f_test_anova(self.groups)

        allv = np.concatenate(self.groups)
        self.grand_mean = float(allv.mean())
        self.means = [float(g.mean()) for g in self.groups]
        self.ss_between = float(sum(len(g) * (m - self.grand_mean) ** 2 for g, m in zip(self.groups, self.means)))
        self.ss_within = float(sum(((g - m) ** 2).sum() for g, m in zip(self.groups, self.means)))
        self.ss_total = self.ss_between + self.ss_within

        k = len(self.groups)
        self.pairwise = self._tukey()
        self.n_significant_pairs = sum(1 for r in self.pairwise if r["significant"])
        span = float(allv.max() - allv.min()) or 1.0
        top = float(allv.max()) + span * (0.05 + 0.1 * self.n_significant_pairs)
        lo, hi, step = nice_range(allv.min(), top, 5)
        self.axes = FlatAxes((0.4, k + 0.6, 1), (lo, hi, step), width, height, self.theme, y_label=y_label,
                             x_tick_labels={i + 1: self.labels[i] for i in range(k)})
        self.add(self.axes)

        rng = np.random.default_rng(seed)
        self._xs = [i + 1 + rng.uniform(-jitter, jitter, len(g)) for i, g in enumerate(self.groups)]
        col = lambda i: as_manim(PALETTE[i % len(PALETTE)])
        self.dots = VGroup(*[
            VGroup(*[Dot(self.axes.c2p(x, v), radius=0.065, color=col(i)).set_opacity(0.9) for x, v in zip(self._xs[i], g)])
            for i, g in enumerate(self.groups)
        ])
        self.group_means = VGroup(*[
            Line(self.axes.c2p(i + 1 - 0.34, m), self.axes.c2p(i + 1 + 0.34, m), color=col(i), stroke_width=6)
            for i, m in enumerate(self.means)
        ])
        self.mean_labels = VGroup(*[
            Text(fmt_num(m, 2), font_size=16, color=col(i)).next_to(self.axes.c2p(i + 1 + 0.34, m), RIGHT, buff=0.06)
            for i, m in enumerate(self.means)
        ])
        self.grand_line = DashedLine(self.axes.c2p(0.4, self.grand_mean), self.axes.c2p(k + 0.6, self.grand_mean),
                                     color=as_manim("#FFFFFF"), dash_length=0.1, stroke_width=2.5)
        self.grand_label = Text(f"grand mean {fmt_num(self.grand_mean, 2)}", font_size=16, color=as_manim("#FFFFFF"))
        self.grand_label.next_to(self.grand_line, UP, buff=0.05).align_to(self.grand_line, LEFT).shift(RIGHT * 0.1)
        self.between = VGroup(*[
            Arrow(self.axes.c2p(i + 1, self.grand_mean), self.axes.c2p(i + 1, m), buff=0, stroke_width=5,
                  max_tip_length_to_length_ratio=0.25, color=as_manim("#FFC857"))
            for i, m in enumerate(self.means) if abs(m - self.grand_mean) > 1e-9
        ])
        self.within = VGroup(*[
            Line(self.axes.c2p(x, v), self.axes.c2p(x, self.means[i]), color=col(i), stroke_width=1.6, stroke_opacity=0.7)
            for i, g in enumerate(self.groups) for x, v in zip(self._xs[i], g)
        ])
        self.panel = self._make_panel()
        self.posthoc = self._make_posthoc(col)
        self.posthoc_panel = self._make_posthoc_panel()

        # Every layer lives in the group from the start (so shift/scale/move_to move them);
        # the staged ones are hidden until their show_* animation runs.
        self._layers = [self.dots, self.group_means, self.mean_labels, self.grand_line, self.grand_label,
                        self.between, self.within, self.panel, self.posthoc, self.posthoc_panel]
        self.add(self.within, self.dots, self.between, self.group_means, self.mean_labels,
                 self.grand_line, self.grand_label, self.panel, self.posthoc, self.posthoc_panel)
        self.move_to(ORIGIN)
        hide_layer(*self._layers)

    # ── post-hoc (Tukey HSD) ───────────────────────────────────────────────
    def _tukey(self) -> list:
        """All pairwise comparisons with Tukey's HSD (controls the family-wise error rate)."""
        res = stats.tukey_hsd(*self.groups)
        ci = res.confidence_interval(1 - self.alpha)
        out = []
        for i in range(len(self.groups)):
            for j in range(i + 1, len(self.groups)):
                p = float(res.pvalue[i, j])
                out.append({"a": i, "b": j, "diff": float(res.statistic[i, j]), "p": p,
                            "ci_low": float(ci.low[i, j]), "ci_high": float(ci.high[i, j]),
                            "significant": p < self.alpha})
        return out

    @staticmethod
    def _stars(p: float) -> str:
        return "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "n.s."

    def _make_posthoc(self, col) -> VGroup:
        """Significance brackets above the data (only significant pairs; narrowest first)."""
        allv = np.concatenate(self.groups)
        span = float(allv.max() - allv.min()) or 1.0
        sig = sorted((r for r in self.pairwise if r["significant"]), key=lambda r: (r["b"] - r["a"], r["a"]))
        g = VGroup()
        for row, r in enumerate(sig):
            h = float(allv.max()) + span * (0.05 + 0.1 * row)
            tick = span * 0.025
            a, b = r["a"] + 1, r["b"] + 1
            pts = [self.axes.c2p(a, h - tick), self.axes.c2p(a, h), self.axes.c2p(b, h), self.axes.c2p(b, h - tick)]
            g.add(Line(pts[0], pts[1], color=as_manim("#FFFFFF"), stroke_width=2.2),
                  Line(pts[1], pts[2], color=as_manim("#FFFFFF"), stroke_width=2.2),
                  Line(pts[2], pts[3], color=as_manim("#FFFFFF"), stroke_width=2.2),
                  Text(self._stars(r["p"]), font_size=20, color=as_manim("#FFC857")).next_to(
                      self.axes.c2p((a + b) / 2, h), UP, buff=0.02).shift(UP * 0.1))
        return g

    def _make_posthoc_panel(self) -> VGroup:
        rows = [Text("Tukey HSD", font_size=18, color=as_manim("#9CA3AF"))]
        for r in self.pairwise[:6]:
            txt = (f"{self.labels[r['a']]} − {self.labels[r['b']]}   Δ = {fmt_num(r['diff'], 2)}   "
                   f"{'p < 0.001' if r['p'] < 0.001 else 'p = ' + fmt_num(r['p'], 3)} {self._stars(r['p'])}")
            rows.append(Text(txt, font_size=14, color=as_manim("#2DD4A7" if r["significant"] else "#9CA3AF")))
        panel = VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        panel.next_to(self.panel, DOWN, buff=0.35).align_to(self.panel, LEFT)
        return panel

    # ── result panel ───────────────────────────────────────────────────────
    def _make_panel(self) -> VGroup:
        r = self.result
        df1, df2 = r.df
        p = r.p_value
        p_txt = "p < 0.0001" if p < 1e-4 else f"p = {p:.4f}"
        reject = p < self.alpha
        rows = [
            (f"F({df1}, {df2}) = {r.statistic:.2f}", "#FFFFFF", 26),
            (p_txt, "#FFFFFF", 24),
            (f"η² = {r.effect_size:.2f}", "#9CA3AF", 20),
            (f"SS between = {self.ss_between:.1f}", "#FFC857", 20),
            (f"SS within  = {self.ss_within:.1f}", PALETTE[0], 20),
            ("Reject H₀" if reject else "Fail to reject H₀", "#2DD4A7" if reject else "#FF7A59", 24),
        ]
        panel = VGroup(*[Text(t, font_size=s, color=as_manim(c)) for t, c, s in rows]).arrange(DOWN, aligned_edge=RIGHT * -1, buff=0.18)
        panel.next_to(self.axes, RIGHT, buff=0.7)
        return panel

    # ── staged reveals (each returns an Animation) ─────────────────────────
    def show_points(self, run_time: float = 1.6) -> Animation:
        return LaggedStart(*[reveal_layer(g, 0.6) for g in self.dots], lag_ratio=0.5, run_time=run_time)

    def show_group_means(self, run_time: float = 1.0) -> Animation:
        return LaggedStart(*[reveal_layer(m, 0.6) for m in self.group_means],
                           reveal_layer(self.mean_labels, 0.6), lag_ratio=0.3, run_time=run_time)

    def show_grand_mean(self, run_time: float = 1.0) -> Animation:
        return LaggedStart(reveal_layer(self.grand_line, 0.7), reveal_layer(self.grand_label, 0.5),
                           lag_ratio=0.5, run_time=run_time)

    def show_between(self, run_time: float = 1.0) -> Animation:
        """Arrows from the grand mean to each group mean (what SS between measures)."""
        return LaggedStart(*[reveal_layer(a, 0.6) for a in self.between], lag_ratio=0.3, run_time=run_time)

    def show_within(self, run_time: float = 1.2) -> Animation:
        """Whiskers from every point to its own group mean (what SS within measures)."""
        return reveal_layer(self.within, run_time)

    def show_result(self, run_time: float = 1.2) -> Animation:
        return LaggedStart(*[reveal_layer(t, 0.6) for t in self.panel], lag_ratio=0.25, run_time=run_time)

    def show_posthoc(self, run_time: float = 1.4) -> Animation:
        """Tukey HSD: brackets above significantly different pairs + a pairwise table."""
        return LaggedStart(reveal_layer(self.posthoc, run_time * 0.6),
                           *[reveal_layer(t, 0.5) for t in self.posthoc_panel], lag_ratio=0.2, run_time=run_time)

    def show_all(self) -> "ANOVA3D":
        """Reveal every layer immediately (no animation)."""
        show_layer(*self._layers)
        return self
