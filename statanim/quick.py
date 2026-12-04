"""One-liner videos.

Each function validates its input, builds a complete scene and returns a
:class:`QuickVideo` you can render right away::

    from statanim import quick

    quick.bayes_update(prior=(1, 1), observations=[(7, 3), (14, 6)]).render()
    quick.anova([5, 6, 4, 5], [7, 8, 6, 7], [9, 8, 10, 9], labels=["A", "B", "C"]).render("high")
    quick.chi_square([18, 22, 20, 25, 15, 40]).render(output="chi.mp4")

A :class:`QuickVideo` also exposes ``.scene_class`` so the very same scene can
be rendered by the normal ``manim`` command line, extended, or subclassed.
LaTeX is not required.
"""

from __future__ import annotations

import hashlib
import tempfile
from pathlib import Path
from typing import Optional, Sequence

import numpy as np
from manim import (
    DEGREES, DOWN, UP, Create, FadeIn, FadeOut, Scene, Text, ThreeDScene, tempconfig,
)

__all__ = ["QuickVideo", "normal", "anova", "chi_square", "bayes_update", "mle", "simpson", "hypothesis_test", "clt",
           "bayes_theorem", "pca", "bias_variance", "roc", "monty_hall", "time_series"]

_QUALITY = {
    "low": "low_quality", "medium": "medium_quality", "high": "high_quality", "4k": "fourk_quality",
    "low_quality": "low_quality", "medium_quality": "medium_quality", "high_quality": "high_quality",
    "fourk_quality": "fourk_quality", "l": "low_quality", "m": "medium_quality", "h": "high_quality",
}


def _digest(*objs) -> str:
    """Short stable hash of the inputs, so different data never share an output file name."""
    h = hashlib.sha1()
    for o in objs:
        try:
            h.update(np.asarray(o, dtype=float).tobytes())
        except (TypeError, ValueError):
            h.update(repr(o).encode())
    return h.hexdigest()[:6]


class QuickVideo:
    """A ready-to-render scene.  ``render()`` returns the path of the video (or PNG).

    ``slug`` is the default output file name, e.g. ``chi_square_6cells_3fa2b1``: it encodes the
    kind of video and a hash of the data, so two different quick videos never overwrite each other.
    """

    def __init__(self, scene_class: type, description: str = "", slug: Optional[str] = None) -> None:
        self.scene_class = scene_class
        self.description = description
        self.slug = slug or scene_class.__name__

    def render(
        self,
        quality: str = "medium",
        output: Optional[str] = None,
        media_dir: Optional[str] = None,
        preview: bool = False,
        last_frame: bool = False,
    ) -> Path:
        """Render the scene.

        quality    : ``"low"`` (480p) | ``"medium"`` (720p) | ``"high"`` (1080p) | ``"4k"``
        output     : output file name (default = scene name)
        last_frame : only save the final frame as a PNG (fast preview)
        """
        if quality not in _QUALITY:
            raise ValueError(f"quality must be one of {sorted(set(_QUALITY) - {'l', 'm', 'h'})}")
        cfg = {"quality": _QUALITY[quality], "verbosity": "WARNING", "disable_caching": True,
               "preview": preview, "save_last_frame": last_frame, "progress_bar": "none"}
        cfg["output_file"] = output or self.slug
        if media_dir:
            cfg["media_dir"] = str(media_dir)
        with tempconfig(cfg):
            scene = self.scene_class()
            scene.render()
            writer = scene.renderer.file_writer
            path = writer.image_file_path if last_frame else writer.movie_file_path
        return Path(path)

    def __repr__(self) -> str:
        return f"<QuickVideo {self.scene_class.__name__}: {self.description}>"


def _validate(factory) -> None:
    """Build the object once to check the inputs, without leaving Manim's ``media/`` cache in the current directory."""
    with tempfile.TemporaryDirectory() as tmp, tempconfig({"media_dir": tmp, "verbosity": "ERROR"}):
        factory()


def _make(name: str, base: type, construct, description: str, slug: Optional[str] = None) -> QuickVideo:
    return QuickVideo(type(name, (base,), {"construct": construct}), description, slug)


def _place(obj, title: Optional[str]):
    """Leave room for a title: shrink the object slightly and move it down (layers stay attached to the group)."""
    if title:
        obj.scale(0.9).shift(DOWN * 0.3)
    return obj


def _auto_y_max(prior, observations) -> float:
    """Top of the density axis that fits the prior and every posterior (rounded up to a tidy value)."""
    from scipy import stats
    a, b = float(prior[0]), float(prior[1])
    xs = np.linspace(0.0005, 0.9995, 2000)
    peak = float(stats.beta(a, b).pdf(xs).max())
    for h, t in observations:
        a, b = a + h, b + t
        peak = max(peak, float(stats.beta(a, b).pdf(xs).max()))
    peak = min(peak, 1e3)
    step = 1 if peak <= 8 else 2 if peak <= 16 else 5 if peak <= 40 else 10
    return float(max(4.0, np.ceil(peak * 1.15 / step) * step))


def _title(scene, title: Optional[str]) -> None:
    if title:
        t = Text(title, font_size=32).to_edge(UP, buff=0.3)
        scene.add_fixed_in_frame_mobjects(t) if isinstance(scene, ThreeDScene) else None
        scene.play(FadeIn(t, shift=UP * 0.2), run_time=0.6)


# ── normal distribution ────────────────────────────────────────────────────
def normal(mu: float = 0.0, sigma: float = 1.0, shade: Optional[tuple[float, float]] = None,
           title: Optional[str] = None) -> QuickVideo:
    """Normal curve, optionally with the probability between ``shade=(a, b)`` shaded."""
    if sigma <= 0:
        raise ValueError("sigma must be positive")
    from statanim.distributions.normal3d import NormalCurve3D

    def construct(self):
        self.set_camera_orientation(phi=70 * DEGREES, theta=-45 * DEGREES)
        _title(self, title)
        curve = NormalCurve3D(mu=mu, sigma=sigma)
        self.play(Create(curve), run_time=2)
        if shade is not None:
            self.play(FadeIn(curve.shade_region(x_min=shade[0], x_max=shade[1], scene=self)))
        self.wait(2)

    return _make("NormalQuick", ThreeDScene, construct, f"Normal(mu={mu}, sigma={sigma})",
                 f"normal_mu{mu:g}_sigma{sigma:g}_{_digest(mu, sigma, shade or ())}")


# ── ANOVA ──────────────────────────────────────────────────────────────────
def anova(*groups: Sequence[float], labels: Optional[Sequence[str]] = None, y_label: str = "value",
          title: Optional[str] = None, post_hoc: bool = True) -> QuickVideo:
    """One-way ANOVA: points → group means → grand mean → SS between / within → F and p
    (→ Tukey HSD brackets when ``post_hoc`` and there are ≥ 3 groups)."""
    if len(groups) == 1 and isinstance(groups[0], (list, tuple)) and groups[0] and isinstance(groups[0][0], (list, tuple, np.ndarray)):
        groups = tuple(groups[0])
    from statanim.inference.anova import ANOVA3D
    _validate(lambda: ANOVA3D(groups, labels=labels))

    def construct(self):
        a = _place(ANOVA3D(groups, labels=labels, y_label=y_label), title)
        self.add(a)
        _title(self, title)
        steps = [a.show_points, a.show_group_means, a.show_grand_mean, a.show_between, a.show_within, a.show_result]
        if post_hoc and len(groups) >= 3:
            steps.append(a.show_posthoc)
        for step in steps:
            self.play(step())
            self.wait(0.5)
        self.wait(2)

    return _make("ANOVAQuick", Scene, construct, f"one-way ANOVA, {len(groups)} groups",
                 f"anova_{len(groups)}groups_{_digest(*groups)}")


# ── chi-square ─────────────────────────────────────────────────────────────
def chi_square(observed, expected=None, labels: Optional[Sequence[str]] = None,
               row_labels: Optional[Sequence[str]] = None, title: Optional[str] = None) -> QuickVideo:
    """χ² goodness of fit (1-D counts) or independence (2-D table)."""
    from statanim.inference.chi_square import ChiSquareTest3D
    _validate(lambda: ChiSquareTest3D(observed, expected, labels=labels, row_labels=row_labels))

    def construct(self):
        t = _place(ChiSquareTest3D(observed, expected, labels=labels, row_labels=row_labels), title)
        self.add(t)
        _title(self, title)
        for step in (t.show_observed, t.show_expected, t.show_contributions, t.show_distribution, t.show_result):
            self.play(step())
            self.wait(0.5)
        self.wait(2)

    shape = np.asarray(observed).shape
    return _make("ChiSquareQuick", Scene, construct, "chi-square test",
                 f"chi_square_{'x'.join(map(str, shape))}_{_digest(observed)}")


# ── Bayesian updating ──────────────────────────────────────────────────────
def bayes_update(prior: tuple[float, float] = (1, 1), observations: Sequence[tuple[int, int]] = ((7, 3),),
                 y_max: Optional[float] = None, title: Optional[str] = None) -> QuickVideo:
    """Beta prior → posterior after each ``(successes, failures)`` batch in ``observations``.

    ``y_max=None`` picks the density-axis height automatically so that sharp posteriors are not clipped."""
    from statanim.probability.bayes_update import BetaBinomialUpdate3D
    _validate(lambda: BetaBinomialUpdate3D(*prior))
    if not observations:
        raise ValueError("observations must contain at least one (successes, failures) pair")

    ymax = float(y_max) if y_max is not None else _auto_y_max(prior, observations)

    def construct(self):
        bb = _place(BetaBinomialUpdate3D(prior_a=prior[0], prior_b=prior[1], y_max=ymax), title)
        _title(self, title)
        self.play(FadeIn(bb))
        self.wait(0.5)
        for heads, tails in observations:
            self.play(bb.observe(heads, tails, run_time=2))
            self.wait(1)
        self.wait(1.5)

    return _make("BayesUpdateQuick", Scene, construct, f"Beta{tuple(prior)} prior, {len(observations)} update(s)",
                 f"bayes_update_{len(observations)}updates_{_digest(prior, observations)}")


# ── maximum likelihood ─────────────────────────────────────────────────────
def mle(data: Sequence[float], model: str = "normal", title: Optional[str] = None) -> QuickVideo:
    """Slide the parameter across its range and land on the maximum-likelihood estimate."""
    from statanim.inference.mle import MLE3D
    _validate(lambda: MLE3D(data, model=model))

    def construct(self):
        m = _place(MLE3D(data, model=model), title)
        self.add(m)
        _title(self, title)
        self.wait(0.5)
        self.play(m.animate_theta(m.theta_range[0], m.theta_range[1], run_time=4))
        self.play(m.animate_theta(m.theta_range[1], m.mle, run_time=2.5))
        self.play(m.show_mle())
        self.wait(2)

    return _make("MLEQuick", Scene, construct, f"MLE, {model} model", f"mle_{model}_n{len(data)}_{_digest(data)}")


# ── Simpson's paradox ──────────────────────────────────────────────────────
def simpson(groups=None, labels: Optional[Sequence[str]] = None, x_label: str = "x", y_label: str = "y",
            title: Optional[str] = None) -> QuickVideo:
    """Simpson's paradox.  ``groups`` is a list of ``(x, y)`` pairs; default = a textbook example."""
    from statanim.regression.simpson import SimpsonParadox3D
    make = (lambda: SimpsonParadox3D.example(x_label=x_label, y_label=y_label)) if groups is None else \
           (lambda: SimpsonParadox3D(groups, labels=labels, x_label=x_label, y_label=y_label))
    _validate(make)

    def construct(self):
        sp = _place(make(), title)
        self.add(sp)
        _title(self, title)
        for step in (sp.show_points, sp.show_pooled, sp.show_groups, sp.show_result):
            self.play(step())
            self.wait(0.7)
        self.wait(2)

    return _make("SimpsonQuick", Scene, construct, "Simpson's paradox",
                 f"simpson_{_digest(*(g for pair in (groups or []) for g in pair)) if groups else 'example'}")


def _staged(name: str, make, steps_of, description: str, slug: str, hold: float = 2.0, pause: float = 0.5,
            title: Optional[str] = None) -> QuickVideo:
    """Scene that adds ``make()`` and plays each ``show_*`` step in order (the common pattern)."""
    _validate(make)

    def construct(self):
        obj = _place(make(), title)
        self.add(obj)
        _title(self, title)
        for step in steps_of(obj):
            self.play(step())
            self.wait(pause)
        self.wait(hold)

    return _make(name, Scene, construct, description, slug)


# ── hypothesis test ────────────────────────────────────────────────────────
def hypothesis_test(data=None, mu0: float = 0.0, test: str = "t", tail: str = "two", alpha: float = 0.05,
                    sigma: Optional[float] = None, statistic: Optional[float] = None, df: Optional[float] = None,
                    title: Optional[str] = None) -> QuickVideo:
    """One-sample z / t test: null distribution → rejection region → statistic → p-value → decision."""
    from statanim.inference.hypothesis_plot import HypothesisTestPlot
    mk = lambda: HypothesisTestPlot(data=data, mu0=mu0, test=test, tail=tail, alpha=alpha, sigma=sigma, statistic=statistic, df=df)
    return _staged("HypothesisQuick", mk, lambda o: (o.show_null, o.show_rejection, o.show_statistic, o.show_pvalue, o.show_decision),
                   f"{test}-test, {tail}-tailed", f"hypothesis_{test}_{tail}_{_digest(data if data is not None else [], mu0, statistic or 0)}", title=title)


# ── central limit theorem ──────────────────────────────────────────────────
def clt(population: str = "exponential", n=30, trials: int = 600, seed: int = 0, title: Optional[str] = None) -> QuickVideo:
    """Central Limit Theorem.  ``n`` may be a list (e.g. ``[2, 10, 50]``) to show the histogram sharpen."""
    from statanim.inference.clt_plot import CLTPlot
    sizes = [n] if isinstance(n, int) else list(n)
    for k in sizes:
        _validate(lambda k=k: CLTPlot(population, n=k, trials=trials, seed=seed))

    def construct(self):
        prev = None
        for k in sizes:
            c = _place(CLTPlot(population, n=k, trials=trials, seed=seed), title)
            if prev is None:
                _title(self, title)
            if prev is not None:
                self.play(FadeOut(prev), run_time=0.5)
            self.add(c)
            if prev is None:
                self.play(c.show_population())
            self.play(c.show_means(run_time=5))
            self.play(c.show_normal())
            self.wait(1.5)
            prev = c
        self.wait(1)

    return _make("CLTQuick", Scene, construct, f"CLT, {population}, n={sizes}", f"clt_{population}_n{'-'.join(map(str, sizes))}_{trials}")


# ── Bayes' theorem with natural frequencies ────────────────────────────────
def bayes_theorem(prevalence: float = 0.01, sensitivity: float = 0.9, false_positive_rate: float = 0.09,
                  population: Optional[int] = None, condition: str = "sick", title: Optional[str] = None) -> QuickVideo:
    """"Out of N people ..." — P(condition | positive test) from counts.

    ``population=None`` picks N (1000 up to 10000) so that the whole-number counts reproduce Bayes' formula to
    within 0.3 percentage points; pass an int to force a size."""
    from statanim.probability.natural_frequency import NaturalFrequencyGrid, suggest_population
    for name, v in (("prevalence", prevalence), ("sensitivity", sensitivity), ("false_positive_rate", false_positive_rate)):
        if not 0 < v < 1:
            raise ValueError(f"{name} must be strictly between 0 and 1")
    if population is None:
        population = suggest_population(prevalence, sensitivity, false_positive_rate)
    mk = lambda: NaturalFrequencyGrid(prevalence, sensitivity, false_positive_rate, population, condition=condition)
    return _staged("BayesTheoremQuick", mk, lambda o: (o.show_population, o.show_condition, o.show_test, o.show_posterior),
                   "Bayes' theorem, natural frequencies", f"bayes_theorem_{_digest(prevalence, sensitivity, false_positive_rate, population)}", title=title)


# ── PCA ────────────────────────────────────────────────────────────────────
def pca(data, title: Optional[str] = None) -> QuickVideo:
    """2-D PCA: points → mean → principal axes → projection → explained variance."""
    from statanim.regression.pca import PCAProjection
    return _staged("PCAQuick", lambda: PCAProjection(data), lambda o: (o.show_points, o.show_mean, o.show_axes, o.show_projection, o.show_variance),
                   "PCA (2-D)", f"pca_{_digest(data)}", title=title)


# ── bias–variance ──────────────────────────────────────────────────────────
def bias_variance(max_degree: int = 11, n_train: int = 14, noise: float = 0.3, seed: int = 0,
                  title: Optional[str] = None) -> QuickVideo:
    """Polynomial fits of growing degree; bias², variance and total error."""
    from statanim.regression.bias_variance import BiasVarianceTradeoff
    _validate(lambda: BiasVarianceTradeoff(max_degree=max_degree, n_train=n_train, noise=noise, seed=seed))

    def construct(self):
        b = _place(BiasVarianceTradeoff(max_degree=max_degree, n_train=n_train, noise=noise, seed=seed), title)
        self.add(b)
        _title(self, title)
        for step in (b.show_data, b.show_fits, b.show_curves):
            self.play(step())
            self.wait(0.5)
        self.play(b.animate_degree(1, max_degree, run_time=9))
        self.play(b.animate_degree(max_degree, b.best_degree, run_time=3))
        self.wait(2)

    return _make("BiasVarianceQuick", Scene, construct, "bias–variance trade-off", f"bias_variance_d{max_degree}_n{n_train}_{_digest(noise, seed)}")


# ── ROC / AUC ──────────────────────────────────────────────────────────────
def roc(y_true, scores, title: Optional[str] = None) -> QuickVideo:
    """Score distributions + ROC curve with a sweeping threshold, ending on the AUC."""
    from statanim.inference.roc_curve import ROCCurve
    _validate(lambda: ROCCurve(y_true, scores))

    def construct(self):
        r = _place(ROCCurve(y_true, scores), title)
        self.add(r)
        _title(self, title)
        self.play(r.show_scores())
        self.play(r.show_roc())
        self.play(r.animate_threshold(r.score_range[1], r.score_range[0], run_time=7))
        self.play(r.show_auc())
        self.wait(2)

    return _make("ROCQuick", Scene, construct, "ROC curve", f"roc_{_digest(y_true, scores)}")


# ── Monty Hall ─────────────────────────────────────────────────────────────
def monty_hall(trials: int = 1000, seed: int = 1, title: Optional[str] = None) -> QuickVideo:
    """Simulate the Monty Hall game: staying wins 1/3, switching wins 2/3."""
    from statanim.probability.monty_hall import MontyHallSimulation
    mk = lambda: MontyHallSimulation(trials=trials, seed=seed)

    def construct(self):
        m = _place(mk(), title)
        self.add(m)
        _title(self, title)
        self.play(m.show_doors())
        self.play(m.show_theory())
        self.play(m.show_simulation(run_time=8))
        self.play(m.show_result())
        self.wait(2)

    _validate(mk)
    return _make("MontyHallQuick", Scene, construct, "Monty Hall simulation", f"monty_hall_{trials}_{seed}")


# ── time series ────────────────────────────────────────────────────────────
def time_series(series=None, phi=(0.7,), n: int = 200, d: int = 0, order: Optional[int] = None, forecast_steps: int = 30,
                seed: int = 0, title: Optional[str] = None) -> QuickVideo:
    """Series → ACF → PACF → AR forecast.  ``series=None`` simulates an AR process with coefficients ``phi``."""
    from statanim.regression.time_series import TimeSeriesDiagnostics
    mk = lambda: TimeSeriesDiagnostics(series, phi=phi, n=n, d=d, order=order, forecast_steps=forecast_steps, seed=seed)
    return _staged("TimeSeriesQuick", mk, lambda o: (o.show_series, o.show_acf, o.show_pacf, o.show_forecast),
                   "time-series diagnostics", f"time_series_{_digest(series if series is not None else phi, n, d, seed)}", title=title)
