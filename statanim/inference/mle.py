"""Maximum likelihood estimation: slide a parameter and watch the likelihood peak."""

from __future__ import annotations

from typing import Optional, Sequence

import numpy as np
from manim import (
    Animation, AnimationGroup, DOWN, Dot, Line, ORIGIN, RIGHT, Text, UP, UpdateFromAlphaFunc, VGroup, VMobject,
)
from scipy import stats

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import (
    PALETTE, FlatAxes, as_manim, fmt_num, hide_layer, nice_range, reveal_layer, show_layer,
)

__all__ = ["MLE3D"]


class MLE3D(VGroup):
    """Top panel: the data and the model density for the current parameter θ.
    Bottom panel: the log-likelihood ℓ(θ) with a marker that follows θ.

    ``model="normal"``      estimates the mean μ (σ fixed at ``sigma``, default = sample sd)
    ``model="exponential"`` estimates the rate λ

    >>> m = MLE3D(data, model="normal")
    >>> scene.play(FadeIn(m))
    >>> scene.play(m.animate_theta(m.theta_range[0], m.mle, run_time=4))
    >>> scene.play(m.show_mle())

    Works in ``Scene`` and ``ThreeDScene``; no LaTeX required.
    """

    def __init__(
        self,
        data: Sequence[float],
        model: str = "normal",
        sigma: Optional[float] = None,
        width: float = 8.5,
        theta_start: Optional[float] = None,
        theme: Optional[ColorTheme] = None,
    ) -> None:
        super().__init__()
        if model not in ("normal", "exponential"):
            raise ValueError("model must be 'normal' or 'exponential'")
        self.theme = theme or DARK_THEME
        self.model = model
        self.data = np.asarray(data, dtype=float)
        if self.data.size < 2:
            raise ValueError("need at least 2 observations")
        if model == "exponential" and (self.data < 0).any():
            raise ValueError("exponential data must be non-negative")
        mean, sd = float(self.data.mean()), float(self.data.std(ddof=0) or 1.0)
        self.sigma = float(sigma) if sigma else sd

        if model == "normal":
            self.mle = mean
            self.theta_range = (mean - 2.2 * sd, mean + 2.2 * sd)
            self.theta_symbol = "μ"
            self._pdf = lambda x, t: stats.norm.pdf(x, t, self.sigma)
            self._ll = lambda t: float(stats.norm.logpdf(self.data, t, self.sigma).sum())
            x_lo, x_hi = float(self.data.min() - sd), float(self.data.max() + sd)
            ymax = 1.2 / (self.sigma * np.sqrt(2 * np.pi))
        else:
            self.mle = 1.0 / mean
            self.theta_range = (0.25 * self.mle, 2.6 * self.mle)
            self.theta_symbol = "λ"
            self._pdf = lambda x, t: t * np.exp(-t * np.asarray(x))
            self._ll = lambda t: float(self.data.size * np.log(t) - t * self.data.sum())
            x_lo, x_hi = 0.0, float(self.data.max() * 1.25)
            ymax = self.theta_range[1] * 1.05
        self.theta = float(theta_start if theta_start is not None else self.theta_range[0])

        x0, x1, xs = nice_range(x_lo, x_hi, 6)
        _, y1, ys = nice_range(0, ymax, 3)
        self.top = FlatAxes((x0, x1, xs), (0, y1, ys), width, 2.5, self.theme, x_label="x", y_label="density",
                            y_decimals=2, grid=False, tick_font_size=14, label_font_size=18)
        tg = np.linspace(*self.theta_range, 160)
        lls = np.array([self._ll(t) for t in tg])
        ll_lo, ll_hi, ll_step = nice_range(max(lls.min(), lls.max() - 4 * (lls.max() - np.median(lls)) - 1e-9), lls.max() + 0.02 * abs(lls.max()), 4)
        t0, t1, ts = nice_range(*self.theta_range, 6)
        self.bottom = FlatAxes((t0, t1, ts), (ll_lo, ll_hi, ll_step), width, 2.1, self.theme, x_label=self.theta_symbol,
                               y_label="log-likelihood", y_decimals=0, grid=False, tick_font_size=14, label_font_size=18)
        self.top.shift(UP * 1.75)
        self.bottom.shift(DOWN * 1.95)
        self.top.x_label_mob.shift(UP * 0.02)

        self.rug = VGroup(*[Dot(self.top.c2p(x, 0), radius=0.06, color=as_manim(PALETTE[3])) for x in self.data])
        self.stems = VGroup(*[Line(ORIGIN, UP, color=as_manim(PALETTE[3]), stroke_width=2, stroke_opacity=0.8) for _ in self.data])
        self.pdf_curve = VMobject(color=as_manim(PALETTE[0]), stroke_width=4)
        self.ll_curve = self.bottom.plot(self._ll, x_range=self.theta_range, color=as_manim(PALETTE[2]), stroke_width=3.5)
        self.marker = Dot(radius=0.1, color=as_manim("#FFFFFF"))
        self.readout = Text("", font_size=20, color=as_manim(self.theme.title))
        self.mle_marker = VGroup(
            Dot(self.bottom.c2p(self.mle, self._ll(self.mle)), radius=0.13, color=as_manim(PALETTE[1])),
            self.bottom.vline(self.mle, color=PALETTE[1], y_to=self._ll(self.mle)),
        )
        self.mle_label = Text(f"MLE  {self.theta_symbol}̂ = {fmt_num(self.mle, 3)}", font_size=22, color=as_manim(PALETTE[1]))
        self.mle_label.next_to(self.bottom.c2p(self.mle, self._ll(self.mle)), UP + RIGHT, buff=0.12)

        self._xgrid = np.linspace(x0, x1, 260)
        self.add(self.top, self.bottom, self.ll_curve, self.stems, self.pdf_curve, self.rug, self.marker, self.readout,
                 self.mle_marker, self.mle_label)
        self._set_theta(self.theta)
        self.move_to(ORIGIN)
        self._set_theta(self.theta)           # re-sync after the move (c2p follows the axes)
        self._layers = [self.mle_marker, self.mle_label]
        hide_layer(*self._layers)

    # ── internals ──────────────────────────────────────────────────────────
    def _set_theta(self, theta: float) -> None:
        self.theta = float(theta)
        ys = np.clip(self._pdf(self._xgrid, theta), 0, self.top.y1)
        self.pdf_curve.set_points_as_corners([self.top.c2p(x, y) for x, y in zip(self._xgrid, ys)])
        for stem, x in zip(self.stems, self.data):
            h = float(np.clip(self._pdf(x, theta), 0, self.top.y1))
            stem.put_start_and_end_on(self.top.c2p(x, 0), self.top.c2p(x, h))
        ll = self.log_likelihood(theta)
        ll_c = float(np.clip(ll, self.bottom.y0, self.bottom.y1))
        self.marker.move_to(self.bottom.c2p(theta, ll_c))
        new = Text(f"{self.theta_symbol} = {fmt_num(theta, 3)}     log-likelihood = {fmt_num(ll, 2)}",
                   font_size=20, color=as_manim(self.theme.title))
        new.move_to(self.top.c2p((self.top.x0 + self.top.x1) / 2, self.top.y1) + UP * 0.45)
        self.readout.become(new)

    def log_likelihood(self, theta: float) -> float:
        return self._ll(theta)

    # ── animations ─────────────────────────────────────────────────────────
    def animate_theta(self, start: float, end: float, run_time: float = 3.0) -> Animation:
        """Slide θ from ``start`` to ``end``; density, stems and the ℓ(θ) marker follow."""
        def _upd(_mob, alpha):
            self._set_theta(start + (end - start) * alpha)
        return UpdateFromAlphaFunc(self, _upd, run_time=run_time)

    def show_mle(self, run_time: float = 1.0) -> Animation:
        """Reveal the maximum-likelihood point on ℓ(θ)."""
        return AnimationGroup(reveal_layer(self.mle_marker, run_time), reveal_layer(self.mle_label, run_time))

    def show_all(self) -> "MLE3D":
        show_layer(*self._layers)
        return self

