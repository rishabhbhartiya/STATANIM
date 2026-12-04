"""Simpson's paradox: every group trends one way, the pooled data trends the other."""

from __future__ import annotations

from typing import Optional, Sequence

import numpy as np
from manim import Animation, DOWN, DashedLine, Dot, LaggedStart, Line, ORIGIN, Text, VGroup
from manim import LEFT, RIGHT, UP

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import (
    PALETTE, FlatAxes, as_manim, fmt_num, hide_layer, nice_range, reveal_layer, show_layer,
)

__all__ = ["SimpsonParadox3D"]


class SimpsonParadox3D(VGroup):
    """Scatter plot of several groups with per-group and pooled regression lines.

    >>> sp = SimpsonParadox3D.example()
    >>> scene.play(FadeIn(sp)); scene.play(sp.show_points())
    >>> scene.play(sp.show_pooled())      # slope < 0
    >>> scene.play(sp.show_groups())      # every group slope > 0
    >>> scene.play(sp.show_result())

    Works in ``Scene`` and ``ThreeDScene``; no LaTeX required.
    """

    def __init__(
        self,
        groups: Sequence[tuple[Sequence[float], Sequence[float]]],
        labels: Optional[Sequence[str]] = None,
        x_label: str = "x",
        y_label: str = "y",
        width: float = 7.6,
        height: float = 4.8,
        theme: Optional[ColorTheme] = None,
    ) -> None:
        super().__init__()
        self.theme = theme or DARK_THEME
        self.groups = [(np.asarray(x, float), np.asarray(y, float)) for x, y in groups]
        if len(self.groups) < 2 or any(len(x) < 3 or len(x) != len(y) for x, y in self.groups):
            raise ValueError("need ≥ 2 groups, each with ≥ 3 paired (x, y) observations")
        self.labels = list(labels) if labels else [f"Group {chr(65 + i)}" for i in range(len(self.groups))]

        allx = np.concatenate([g[0] for g in self.groups])
        ally = np.concatenate([g[1] for g in self.groups])
        self.group_slopes = [float(np.polyfit(x, y, 1)[0]) for x, y in self.groups]
        self.pooled_slope, self.pooled_intercept = (float(v) for v in np.polyfit(allx, ally, 1))
        self.pooled_r = float(np.corrcoef(allx, ally)[0, 1])
        self.group_r = [float(np.corrcoef(x, y)[0, 1]) for x, y in self.groups]

        x0, x1, xs = nice_range(allx.min(), allx.max(), 6)
        y0, y1, ys = nice_range(ally.min(), ally.max(), 5)
        self.axes = FlatAxes((x0, x1, xs), (y0, y1, ys), width, height, self.theme, x_label=x_label, y_label=y_label, grid=False)
        col = lambda i: as_manim(PALETTE[i % len(PALETTE)])
        self.scatter = VGroup(*[
            VGroup(*[Dot(self.axes.c2p(a, b), radius=0.06, color=col(i)).set_opacity(0.9) for a, b in zip(x, y)])
            for i, (x, y) in enumerate(self.groups)
        ])
        line = lambda x_a, x_b, m, c, color, w, dashed=False: (DashedLine if dashed else Line)(
            self.axes.c2p(x_a, m * x_a + c), self.axes.c2p(x_b, m * x_b + c)).set_color(as_manim(color)).set_stroke(width=w)
        self.pooled_line = line(allx.min(), allx.max(), self.pooled_slope, self.pooled_intercept, "#FFFFFF", 5, dashed=True)
        self.group_lines = VGroup(*[
            line(x.min(), x.max(), *np.polyfit(x, y, 1), PALETTE[i % len(PALETTE)], 5)
            for i, (x, y) in enumerate(self.groups)
        ])
        verdict = "paradox: signs differ" if self.is_paradox else "no sign reversal"
        rows = [(f"pooled slope  {self.pooled_slope:+.2f}", "#FFFFFF", 22)]
        rows += [(f"{lab}  {s:+.2f}", PALETTE[i % len(PALETTE)], 20) for i, (lab, s) in enumerate(zip(self.labels, self.group_slopes))]
        rows.append((verdict, "#FFC857" if self.is_paradox else "#9CA3AF", 22))
        self.panel = VGroup(*[Text(t, font_size=s, color=as_manim(c)) for t, c, s in rows]).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        self.panel.next_to(self.axes, RIGHT, buff=0.6)

        self._layers = [self.scatter, self.pooled_line, self.group_lines, self.panel]
        self.add(self.axes, self.pooled_line, self.group_lines, self.scatter, self.panel)
        self.move_to(ORIGIN)
        hide_layer(*self._layers)

    @property
    def is_paradox(self) -> bool:
        """True when the pooled slope has the opposite sign of every within-group slope."""
        s = np.sign(self.group_slopes)
        return bool(np.all(s == s[0]) and s[0] != 0 and np.sign(self.pooled_slope) == -s[0])

    @classmethod
    def example(cls, seed: int = 4, n: int = 28, **kwargs) -> "SimpsonParadox3D":
        """The textbook set-up: positive trend inside each group, negative overall."""
        rng = np.random.default_rng(seed)
        groups = []
        for g in range(3):
            cx, cy = 2.0 + 3.2 * g, 11.0 - 3.6 * g
            x = rng.uniform(cx - 1.2, cx + 1.2, n)
            groups.append((x, cy + 0.9 * (x - cx) + rng.normal(0, 0.45, n)))
        return cls(groups, **kwargs)

    # ── staged reveals ─────────────────────────────────────────────────────
    def show_points(self, run_time: float = 1.6) -> Animation:
        return LaggedStart(*[reveal_layer(g, 0.6) for g in self.scatter], lag_ratio=0.5, run_time=run_time)

    def show_pooled(self, run_time: float = 1.0) -> Animation:
        return reveal_layer(self.pooled_line, run_time)

    def show_groups(self, run_time: float = 1.2) -> Animation:
        return LaggedStart(*[reveal_layer(m, 0.6) for m in self.group_lines], lag_ratio=0.4, run_time=run_time)

    def show_result(self, run_time: float = 1.2) -> Animation:
        return LaggedStart(*[reveal_layer(t, 0.6) for t in self.panel], lag_ratio=0.25, run_time=run_time)

    def show_all(self) -> "SimpsonParadox3D":
        show_layer(*self._layers)
        return self
