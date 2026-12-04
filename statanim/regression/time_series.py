"""Time-series diagnostics: the series, ACF, PACF and an AR(p) / ARI(p, d) forecast with a prediction band."""

from __future__ import annotations

from typing import Optional, Sequence

import numpy as np
from manim import Animation, DOWN, DashedLine, Dot, LEFT, Line, ORIGIN, Polygon, RIGHT, UP, Text, VGroup, VMobject

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import PALETTE, FlatAxes, StagedGroup, as_manim, fmt_num, nice_range, reveal_layer

__all__ = ["TimeSeriesDiagnostics", "acf", "pacf", "simulate_ar"]


def acf(x: Sequence[float], max_lag: int) -> np.ndarray:
    """Sample autocorrelation for lags 0..max_lag (biased estimator, as in most statistics packages)."""
    x = np.asarray(x, dtype=float)
    x = x - x.mean()
    denom = float(np.dot(x, x))
    return np.array([np.dot(x[: x.size - k], x[k:]) / denom for k in range(max_lag + 1)])


def pacf(x: Sequence[float], max_lag: int) -> np.ndarray:
    """Partial autocorrelation for lags 0..max_lag via the Durbin–Levinson recursion."""
    r = acf(x, max_lag)
    out = np.zeros(max_lag + 1)
    out[0] = 1.0
    phi = np.zeros((max_lag + 1, max_lag + 1))
    for k in range(1, max_lag + 1):
        if k == 1:
            phi[1, 1] = r[1]
        else:
            phi[k, k] = (r[k] - np.dot(phi[k - 1, 1:k], r[1:k][::-1])) / (1 - np.dot(phi[k - 1, 1:k], r[1:k]))
            phi[k, 1:k] = phi[k - 1, 1:k] - phi[k, k] * phi[k - 1, 1:k][::-1]
        out[k] = phi[k, k]
    return out


def simulate_ar(phi: Sequence[float], n: int, noise: float = 1.0, seed: int = 0, burn: int = 200) -> np.ndarray:
    rng = np.random.default_rng(seed)
    p = len(phi)
    e = rng.normal(0, noise, n + burn)
    x = np.zeros(n + burn)
    for t in range(p, n + burn):
        x[t] = sum(phi[i] * x[t - 1 - i] for i in range(p)) + e[t]
    return x[burn:]


def _fit_ar(x: np.ndarray, p: int):
    """OLS fit of AR(p) with intercept: returns (const, phi, sigma2)."""
    if p == 0:
        return float(x.mean()), np.zeros(0), float(x.var(ddof=1))
    Y = x[p:]
    A = np.column_stack([np.ones(Y.size)] + [x[p - 1 - i: x.size - 1 - i] for i in range(p)])
    beta, *_ = np.linalg.lstsq(A, Y, rcond=None)
    resid = Y - A @ beta
    return float(beta[0]), beta[1:], float(resid @ resid / (Y.size - p - 1))


class TimeSeriesDiagnostics(StagedGroup):
    """Series (top), ACF and PACF with ±1.96/√n bands (bottom), plus an automatic AR forecast.
    With ``d > 0`` the ACF/PACF (and the fit) are of the differenced series, and the axis labels say so.

    ``series=None`` simulates an AR process with coefficients ``phi``.  ``d`` differences the series
    before ACF/PACF/fit (ARI(p, d); there is no MA part).  ``order=None`` picks p by AIC.

    >>> t = TimeSeriesDiagnostics(phi=(0.7,), n=200)
    >>> for step in (t.show_series, t.show_acf, t.show_pacf, t.show_forecast): scene.play(step())

    Attributes: ``acf``, ``pacf``, ``order``, ``phi_hat``, ``forecast``, ``forecast_lower``, ``forecast_upper``.
    """

    def __init__(self, series: Optional[Sequence[float]] = None, phi: Sequence[float] = (0.7,), n: int = 200,
                 noise: float = 1.0, seed: int = 0, d: int = 0, max_lag: int = 20, order: Optional[int] = None,
                 forecast_steps: int = 30, theme: Optional[ColorTheme] = None) -> None:
        super().__init__()
        self.theme = theme or DARK_THEME
        x = simulate_ar(phi, n, noise, seed) if series is None else np.asarray(series, dtype=float)
        if x.ndim != 1 or x.size < 30:
            raise ValueError("series must be 1-D with at least 30 observations")
        if d < 0 or d > 2:
            raise ValueError("d must be 0, 1 or 2")
        self.series, self.d, self.n = x, int(d), x.size
        z = np.diff(x, n=d) if d else x
        max_lag = int(min(max_lag, z.size // 4))
        self.acf, self.pacf = acf(z, max_lag), pacf(z, max_lag)
        self.band = 1.96 / np.sqrt(z.size)

        max_order = min(8, z.size // 5)
        if order is None:
            aic = [z.size * np.log(_fit_ar(z, p)[2]) + 2 * p for p in range(max_order + 1)]
            order = int(np.argmin(aic))
        self.order = int(order)
        self.const, self.phi_hat, self.sigma2 = _fit_ar(z, self.order)

        # Monte-Carlo forecast paths (also gives intervals when d > 0)
        H = int(forecast_steps)
        rng = np.random.default_rng(seed + 1)
        sd = np.sqrt(self.sigma2)
        paths = np.empty((400, H))
        for m in range(400):
            hist = list(z[-max(self.order, 1):])
            diffs = []
            for h in range(H):
                nxt = self.const + sum(self.phi_hat[i] * hist[-1 - i] for i in range(self.order)) + rng.normal(0, sd)
                hist.append(nxt)
                diffs.append(nxt)
            paths[m] = diffs
        point = []
        hist = list(z[-max(self.order, 1):])
        for h in range(H):
            nxt = self.const + sum(self.phi_hat[i] * hist[-1 - i] for i in range(self.order))
            hist.append(nxt)
            point.append(nxt)
        point = np.array(point)
        if d:
            for _ in range(d):
                last = np.diff(x, n=d - 1)[-1] if d > 1 else x[-1]
                point = last + np.cumsum(point)
                paths = last + np.cumsum(paths, axis=1)
                d -= 1
        self.forecast = point
        self.forecast_lower, self.forecast_upper = np.percentile(paths, [2.5, 97.5], axis=0)
        self.forecast_steps = H

        # layout
        ymin = float(min(x.min(), self.forecast_lower.min())); ymax = float(max(x.max(), self.forecast_upper.max()))
        ya, yb, ys = nice_range(ymin, ymax, 4)
        total = self.n + H
        _, xb, xs = nice_range(0, total, 8)
        self.top = FlatAxes((0, xb, xs), (ya, yb, ys), 9.0, 2.3, self.theme, x_label="t", grid=False, x_decimals=0, y_decimals=1,
                            tick_font_size=13, label_font_size=17)
        self.top.shift(UP * 1.75)
        self.series_layer = VGroup(self._line(self.top, np.arange(self.n), x, PALETTE[0], 2.5))
        self.forecast_layer = VGroup(
            Polygon(*([self.top.c2p(self.n + i, float(np.clip(u, ya, yb))) for i, u in enumerate(self.forecast_upper)]
                      + [self.top.c2p(self.n + i, float(np.clip(l, ya, yb))) for i, l in reversed(list(enumerate(self.forecast_lower)))]),
                    stroke_width=0, fill_color=as_manim(PALETTE[1]), fill_opacity=0.3),
            self._line(self.top, self.n + np.arange(H), self.forecast, PALETTE[1], 4),
            Text(f"{'ARI' if self.d else 'AR'}({self.order}{', ' + str(self.d) if self.d else ''}) forecast, 95% band", font_size=16,
                 color=as_manim(PALETTE[1])).next_to(self.top.c2p(self.n, yb), RIGHT, buff=0.1).shift(DOWN * 0.15))
        diff_tag = "" if not self.d else (" (differenced)" if self.d == 1 else f" (differenced x{self.d})")
        self.acf_axes, self.acf_layer = self._stems(self.acf, "ACF" + diff_tag, LEFT * 3.4 + DOWN * 1.65, PALETTE[2])
        self.pacf_axes, self.pacf_layer = self._stems(self.pacf, "PACF" + diff_tag, RIGHT * 3.4 + DOWN * 1.65, PALETTE[3])
        self.add(self.top, self.acf_axes, self.pacf_axes)
        self._finish(self.series_layer, self.acf_layer, self.pacf_layer, self.forecast_layer)

    @staticmethod
    def _line(axes: FlatAxes, xs, ys, color, width) -> VMobject:
        m = VMobject(color=as_manim(color), stroke_width=width)
        m.set_points_as_corners([axes.c2p(float(a), float(np.clip(b, axes.y0, axes.y1))) for a, b in zip(xs, ys)])
        return m

    def _stems(self, values: np.ndarray, title: str, shift, color):
        L = values.size - 1
        axes = FlatAxes((0, L, max(1, L // 5)), (-1, 1, 0.5), 4.6, 2.0, self.theme, x_label=f"{title} lag", grid=False,
                        x_decimals=0, y_decimals=1, tick_font_size=12, label_font_size=16)
        axes.shift(shift)
        g = VGroup()
        for k in range(1, L + 1):
            g.add(Line(axes.c2p(k, 0), axes.c2p(k, float(values[k])), color=as_manim(color), stroke_width=3),
                  Dot(axes.c2p(k, float(values[k])), radius=0.05, color=as_manim(color)))
        for s in (self.band, -self.band):
            g.add(DashedLine(axes.c2p(0, s), axes.c2p(L, s), color=as_manim("#9CA3AF"), dash_length=0.08, stroke_width=1.8))
        return axes, g

    def show_series(self, run_time: float = 1.6) -> Animation:
        return reveal_layer(self.series_layer, run_time)

    def show_acf(self, run_time: float = 1.4) -> Animation:
        return reveal_layer(self.acf_layer, run_time)

    def show_pacf(self, run_time: float = 1.4) -> Animation:
        return reveal_layer(self.pacf_layer, run_time)

    def show_forecast(self, run_time: float = 1.6) -> Animation:
        return reveal_layer(self.forecast_layer, run_time)
