"""ROC curve and AUC with a moving decision threshold."""

from __future__ import annotations

from typing import Optional, Sequence

import numpy as np
from manim import Animation, DOWN, Dot, LEFT, Line, RIGHT, UP, Polygon, Rectangle, Text, UpdateFromAlphaFunc, VGroup

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import PALETTE, FlatAxes, StagedGroup, as_manim, fmt_num, nice_range, reveal_layer

__all__ = ["ROCCurve"]


def roc_points(y_true: np.ndarray, scores: np.ndarray):
    """(fpr, tpr, thresholds) for every distinct score, plus the (0, 0) start."""
    order = np.argsort(-scores, kind="mergesort")
    y, s = y_true[order], scores[order]
    distinct = np.where(np.diff(s))[0]
    idx = np.r_[distinct, y.size - 1]
    tps, fps = np.cumsum(y)[idx], np.cumsum(1 - y)[idx]
    return (np.r_[0.0, fps / fps[-1]], np.r_[0.0, tps / tps[-1]], np.r_[s[0] + 1, s[idx]])


class ROCCurve(StagedGroup):
    """Score distributions for the two classes (left) and the ROC curve (right).

    >>> r = ROCCurve(y_true, scores)
    >>> scene.play(FadeIn(r)); scene.play(r.show_scores()); scene.play(r.show_roc())
    >>> scene.play(r.animate_threshold(r.score_range[1], r.score_range[0], run_time=6)); scene.play(r.show_auc())

    ``y_true`` is 0/1 (1 = positive class); a higher score means "more positive".
    Attributes: ``auc``, ``fpr``, ``tpr``, ``thresholds``.
    """

    BINS = 26

    def __init__(self, y_true: Sequence[int], scores: Sequence[float], theme: Optional[ColorTheme] = None) -> None:
        super().__init__()
        y = np.asarray(y_true).astype(int)
        s = np.asarray(scores, dtype=float)
        if y.shape != s.shape or y.ndim != 1:
            raise ValueError("y_true and scores must be 1-D arrays of the same length")
        if set(np.unique(y)) - {0, 1} or y.sum() == 0 or y.sum() == y.size:
            raise ValueError("y_true must contain both classes, coded 0 and 1")
        self.theme = theme or DARK_THEME
        self.y, self.s = y, s
        self.fpr, self.tpr, self.thresholds = roc_points(y, s)
        self.auc = float(np.trapezoid(self.tpr, self.fpr)) if hasattr(np, "trapezoid") else float(np.trapz(self.tpr, self.fpr))
        lo, hi = float(s.min()), float(s.max())
        self.score_range = (lo, hi)
        self.threshold = hi

        # left: class-conditional score histograms
        xa, xb, xs = nice_range(lo, hi, 5)
        edges = np.linspace(xa, xb, self.BINS + 1)
        neg, _ = np.histogram(s[y == 0], bins=edges, density=True)
        pos, _ = np.histogram(s[y == 1], bins=edges, density=True)
        _, yhi, ystep = nice_range(0, max(neg.max(), pos.max()) * 1.2, 3)
        self.left = FlatAxes((xa, xb, xs), (0, yhi, ystep), 5.6, 3.3, self.theme, x_label="score", y_tick_labels=False,
                             grid=False, tick_font_size=14, label_font_size=18)
        self.left.shift(LEFT * 3.4)
        bars = VGroup()
        for i in range(self.BINS):
            for dens, col in ((neg[i], PALETTE[0]), (pos[i], PALETTE[1])):
                if dens > 0:
                    a, b = self.left.c2p(edges[i], 0), self.left.c2p(edges[i + 1], dens)
                    bars.add(Rectangle(width=abs(b[0] - a[0]), height=abs(b[1] - a[1]), stroke_width=0,
                                       fill_color=as_manim(col), fill_opacity=0.55).move_to((a + b) / 2))
        legend = VGroup(Text("negative", font_size=16, color=as_manim(PALETTE[0])), Text("positive", font_size=16, color=as_manim(PALETTE[1]))
                        ).arrange(RIGHT, buff=0.4).next_to(self.left, UP, buff=0.15)
        self.scores_layer = VGroup(bars, legend)
        self.threshold_line = Line(self.left.c2p(hi, 0), self.left.c2p(hi, yhi), color=as_manim("#FFFFFF"), stroke_width=4)
        self.threshold_layer = VGroup(self.threshold_line)

        # right: ROC
        self.right = FlatAxes((0, 1, 0.25), (0, 1, 0.25), 3.6, 3.6, self.theme, x_label="false positive rate", y_label="true positive rate",
                              grid=False, x_decimals=2, y_decimals=2, tick_font_size=13, label_font_size=16)
        self.right.shift(RIGHT * 3.3)
        diag = Line(self.right.c2p(0, 0), self.right.c2p(1, 1), color=as_manim("#6B7280"), stroke_width=2)
        pts = [self.right.c2p(f, t) for f, t in zip(self.fpr, self.tpr)]
        from manim import VMobject
        curve = VMobject(color=as_manim(PALETTE[2]), stroke_width=4)
        curve.set_points_as_corners(pts)
        area = Polygon(self.right.c2p(0, 0), *pts, self.right.c2p(1, 0), stroke_width=0, fill_color=as_manim(PALETTE[2]), fill_opacity=0.18)
        self.roc_layer = VGroup(diag, area, curve)
        self.marker = Dot(self.right.c2p(0, 0), radius=0.1, color=as_manim("#FFFFFF"))
        self.readout = Text("", font_size=18, color=as_manim(self.theme.title))
        self.marker_layer = VGroup(self.marker, self.readout)
        self.auc_layer = VGroup(Text(f"AUC = {self.auc:.3f}", font_size=26, color=as_manim(PALETTE[2])).move_to(self.right.c2p(0.66, 0.2)))
        self.add(self.left, self.right)
        self._finish(self.scores_layer, self.roc_layer, self.threshold_layer, self.marker_layer, self.auc_layer)
        self._set_threshold(hi)

    def rates_at(self, threshold: float) -> tuple[float, float]:
        """(FPR, TPR) when everything with ``score >= threshold`` is called positive."""
        return float((self.s[self.y == 0] >= threshold).mean()), float((self.s[self.y == 1] >= threshold).mean())

    def _set_threshold(self, t: float) -> None:
        self.threshold = float(t)
        fpr, tpr = self.rates_at(t)
        self.threshold_line.put_start_and_end_on(self.left.c2p(t, 0), self.left.c2p(t, self.left.y1))
        self.marker.move_to(self.right.c2p(fpr, tpr))
        new = Text(f"threshold {t:.2f}\nFPR {fpr:.2f}   TPR {tpr:.2f}", font_size=17, color=as_manim(self.theme.title), line_spacing=0.6)
        new.next_to(self.left, DOWN, buff=0.55)
        self.readout.become(new)

    def show_scores(self, run_time: float = 1.2) -> Animation:
        return reveal_layer(self.scores_layer, run_time)

    def show_roc(self, run_time: float = 1.2) -> Animation:
        return reveal_layer(self.roc_layer, run_time)

    def animate_threshold(self, start: float, end: float, run_time: float = 5.0) -> Animation:
        """Slide the decision threshold; the dot traces the ROC curve."""
        def _upd(mob, alpha):
            from statanim.core.flat import show_layer
            if alpha > 0:
                show_layer(self.threshold_layer, self.marker_layer)
            self._set_threshold(start + (end - start) * alpha)
        return UpdateFromAlphaFunc(self, _upd, run_time=run_time)

    def show_auc(self, run_time: float = 1.0) -> Animation:
        return reveal_layer(self.auc_layer, run_time)
