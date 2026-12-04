"""Bayesian updating, animated: Beta prior + Binomial data → Beta posterior."""

from __future__ import annotations

from typing import Optional, Sequence

import numpy as np
from manim import (
    Animation, AnimationGroup, Dot, Line, ManimColor, Succession, Text, Transform, UP, VGroup, DOWN,
)
from scipy import stats

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import PALETTE, FlatAxes, as_manim

__all__ = ["BetaBinomialUpdate3D"]


class BetaBinomialUpdate3D(VGroup):
    """Watch a Beta prior turn into a posterior as coin flips / successes arrive.

    Works in ``Scene`` and ``ThreeDScene``; no LaTeX required.

    Example
    -------
    >>> bb = BetaBinomialUpdate3D(prior_a=1, prior_b=1)
    >>> scene.play(FadeIn(bb))
    >>> scene.play(bb.observe(heads=7, tails=3))      # posterior Beta(8, 4)
    >>> scene.play(bb.observe(heads=14, tails=6))

    Parameters
    ----------
    prior_a, prior_b : Beta prior shape parameters (1, 1 = uniform)
    y_max            : top of the density axis (curves are clipped to it)
    credible         : mass of the equal-tailed credible interval that is drawn
    """

    def __init__(
        self,
        prior_a: float = 1.0,
        prior_b: float = 1.0,
        y_max: float = 6.0,
        credible: float = 0.95,
        width: float = 9.0,
        height: float = 4.6,
        theme: Optional[ColorTheme] = None,
        x_label: str = "θ  (probability of success)",
        show_prior: bool = True,
    ) -> None:
        super().__init__()
        if prior_a <= 0 or prior_b <= 0:
            raise ValueError("prior_a and prior_b must be positive")
        self.theme = theme or DARK_THEME
        self.prior_a, self.prior_b = float(prior_a), float(prior_b)
        self.a, self.b = self.prior_a, self.prior_b
        self.credible = credible
        self.y_max = float(y_max)
        self.successes = self.failures = 0

        self.axes = FlatAxes((0, 1, 0.2), (0, y_max, 1 if y_max <= 8 else 2), width, height, self.theme,
                             x_label=x_label, y_label="density", x_decimals=1, y_decimals=0)
        self.add(self.axes)
        if show_prior:
            self.prior_curve = self.axes.plot(stats.beta(self.a, self.b).pdf, color="#9CA3AF", stroke_width=2)
            self.prior_curve.set_stroke(opacity=0.8)
            self.prior_label = Text("prior", font_size=18, color=ManimColor("#9CA3AF"))
            ys = stats.beta(self.a, self.b).pdf(np.linspace(0.001, 0.999, 400))
            anchor = 0.88 if ys.max() < 3 else 0.5
            self.prior_label.move_to(self.axes.c2p(anchor, min(stats.beta(self.a, self.b).pdf(anchor), self.y_max)) + UP * 0.22)
            self.add(self.prior_curve, self.prior_label)
        parts = self._make(self.a, self.b)
        self.curve, self.fill, self.interval, self.readout = (parts[k] for k in ("curve", "fill", "interval", "readout"))
        self.add(self.fill, self.curve, self.interval, self.readout)

    # ── statistics ─────────────────────────────────────────────────────────
    @property
    def posterior(self):
        return stats.beta(self.a, self.b)

    @property
    def mean(self) -> float:
        return self.a / (self.a + self.b)

    @property
    def mode(self) -> Optional[float]:
        return (self.a - 1) / (self.a + self.b - 2) if self.a > 1 and self.b > 1 else None

    @property
    def credible_interval(self) -> tuple[float, float]:
        lo, hi = self.posterior.interval(self.credible)
        return float(lo), float(hi)

    # ── construction helpers ───────────────────────────────────────────────
    def _label_anchor(self, a, b, dx=0.0, dy=0.0):
        xs = np.linspace(0.001, 0.999, 400)
        i = int(np.argmax(stats.beta(a, b).pdf(xs)))
        y = min(stats.beta(a, b).pdf(xs[i]), self.y_max)
        return self.axes.c2p(xs[i], y) + np.array([dx, dy, 0.0])

    def _make(self, a: float, b: float) -> dict:
        dist = stats.beta(a, b)
        color = PALETTE[0]
        curve = self.axes.plot(dist.pdf, color=color, stroke_width=4)
        fill = self.axes.area(dist.pdf, color=color, opacity=0.28)
        lo, hi = (float(v) for v in dist.interval(self.credible))
        p_lo, p_hi = self.axes.c2p(lo, 0), self.axes.c2p(hi, 0)
        bar = Line(p_lo, p_hi, color=ManimColor(PALETTE[3]), stroke_width=9)
        caps = VGroup(*[Line(p + UP * 0.12, p + DOWN * 0.12, color=ManimColor(PALETTE[3]), stroke_width=4) for p in (p_lo, p_hi)])
        mean_dot = Dot(self.axes.c2p(a / (a + b), 0), radius=0.09, color=ManimColor("#FFFFFF"))
        interval = VGroup(bar, caps, mean_dot)
        text = (f"Beta({a:g}, {b:g})    mean = {a / (a + b):.3f}    "
                f"{int(round(self.credible * 100))}% interval [{lo:.3f}, {hi:.3f}]")
        readout = Text(text, font_size=22, color=as_manim(self.theme.title))
        readout.move_to(self.axes.c2p(0.5, self.y_max) + UP * 0.8)
        return {"curve": curve, "fill": fill, "interval": interval, "readout": readout}

    # ── animations ─────────────────────────────────────────────────────────
    def observe(self, heads: int = 0, tails: int = 0, run_time: float = 1.5) -> Animation:
        """Update the posterior with ``heads`` successes and ``tails`` failures."""
        if heads < 0 or tails < 0:
            raise ValueError("heads and tails must be non-negative")
        self.a += heads
        self.b += tails
        self.successes += heads
        self.failures += tails
        new = self._make(self.a, self.b)
        return AnimationGroup(
            Transform(self.curve, new["curve"]), Transform(self.fill, new["fill"]),
            Transform(self.interval, new["interval"]), Transform(self.readout, new["readout"]),
            run_time=run_time,
        )

    def observe_sequence(self, outcomes: Sequence[int], run_time_each: float = 0.5) -> Animation:
        """Feed outcomes one at a time (``1`` = success, ``0`` = failure)."""
        return Succession(*[self.observe(int(o == 1), int(o != 1), run_time=run_time_each) for o in outcomes])
