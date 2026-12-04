"""Hypothesis test, CLT, natural frequencies, PCA, ROC, bias-variance, Monty Hall, time series."""
import numpy as np
import pytest
from scipy import stats

from statanim import (BiasVarianceTradeoff, CLTPlot, HypothesisTestPlot, MontyHallSimulation, NaturalFrequencyGrid,
                      PCAProjection, ROCCurve, TimeSeriesDiagnostics, quick)
from statanim.regression.time_series import _fit_ar, acf, pacf, simulate_ar

RNG = np.random.default_rng(11)


def _opacity(mob):
    from manim import VMobject
    return max((m.get_stroke_opacity() + m.get_fill_opacity() for m in mob.get_family() if isinstance(m, VMobject)), default=0)


# ── hypothesis test ────────────────────────────────────────────────────────
@pytest.mark.parametrize("tail,alt", [("two", "two-sided"), ("left", "less"), ("right", "greater")])
def test_t_test_matches_scipy(tail, alt):
    x = RNG.normal(103, 10, 30)
    h = HypothesisTestPlot(data=x, mu0=100, test="t", tail=tail)
    ref = stats.ttest_1samp(x, 100, alternative=alt)
    assert h.statistic == pytest.approx(ref.statistic) and h.p_value == pytest.approx(ref.pvalue)
    assert h.df == 29 and h.reject == (ref.pvalue < 0.05)


def test_z_test_and_statistic_only():
    x = RNG.normal(5, 2, 40)
    h = HypothesisTestPlot(data=x, mu0=4.5, test="z", sigma=2.0)
    z = (x.mean() - 4.5) / (2.0 / np.sqrt(40))
    assert h.statistic == pytest.approx(z) and h.p_value == pytest.approx(2 * stats.norm.sf(abs(z)))
    s = HypothesisTestPlot(statistic=2.1, test="t", df=15, tail="right")
    assert s.p_value == pytest.approx(stats.t(15).sf(2.1))
    lo, hi = HypothesisTestPlot(statistic=0.0, test="z", alpha=0.05).critical
    assert (lo, hi) == pytest.approx((-1.959964, 1.959964), abs=1e-5)


def test_hypothesis_layers_hidden_then_shown():
    h = HypothesisTestPlot(statistic=2.5, test="z")
    assert _opacity(h.null_layer) == 0 and _opacity(h.axes) > 0
    h.show_all()
    assert _opacity(h.null_layer) > 0 and _opacity(h.decision_layer) > 0


@pytest.mark.parametrize("kw", [dict(test="chi"), dict(tail="both"), dict(alpha=1.5), dict(data=None, statistic=None),
                                dict(data=[1.0], mu0=0), dict(data=[1.0, 2.0, 3.0], test="z"), dict(statistic=1.0, test="t")])
def test_hypothesis_validation(kw):
    kw.setdefault("data", [1.0, 2.0, 3.0]) if "statistic" not in kw and "data" not in kw else None
    with pytest.raises(ValueError):
        HypothesisTestPlot(**kw)


# ── CLT ────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("pop", ["exponential", "uniform", "skewed", "bimodal"])
def test_clt_sample_means_follow_theory(pop):
    c = CLTPlot(pop, n=30, trials=2000, seed=1)
    assert c.sample_means.mean() == pytest.approx(c.mu, abs=4 * c.se / np.sqrt(2000) + 1e-3)
    assert c.sample_means.std(ddof=1) == pytest.approx(c.se, rel=0.1)


def test_clt_histogram_is_a_density_and_validation():
    c = CLTPlot("uniform", n=10, trials=500).show_all()
    inside = ((c.sample_means >= c.edges[0]) & (c.sample_means <= c.edges[-1])).mean()
    counts, _ = np.histogram(c.sample_means, bins=c.edges)
    assert (counts / (c.trials * c.bin_w)).sum() * c.bin_w == pytest.approx(inside)
    with pytest.raises(ValueError):
        CLTPlot("cauchy")
    with pytest.raises(ValueError):
        CLTPlot(n=0)


# ── natural frequencies ────────────────────────────────────────────────────
def test_natural_frequency_counts_and_posterior():
    g = NaturalFrequencyGrid(prevalence=0.01, sensitivity=0.9, false_positive_rate=0.09, population=1000)
    assert g.tp + g.fn == g.n_sick == 10 and g.fp + g.tn == g.n_healthy == 990
    assert g.posterior_frequency == pytest.approx(g.tp / (g.tp + g.fp))
    assert g.posterior_exact == pytest.approx(0.01 * 0.9 / (0.01 * 0.9 + 0.99 * 0.09))
    assert abs(g.posterior_frequency - g.posterior_exact) < 0.01
    assert len(g.population_layer) == 1000 and len(g.condition_layer) == g.n_sick and len(g.test_layer) == g.tp + g.fp


@pytest.mark.parametrize("kw", [dict(prevalence=0), dict(sensitivity=1.0), dict(false_positive_rate=-0.1), dict(population=10)])
def test_natural_frequency_validation(kw):
    with pytest.raises(ValueError):
        NaturalFrequencyGrid(**kw)


# ── PCA ────────────────────────────────────────────────────────────────────
def test_pca_matches_numpy_and_preserves_variance():
    X = RNG.multivariate_normal([2, 1], [[3, 2], [2, 2]], 200)
    p = PCAProjection(X)
    cov = np.cov(X, rowvar=False)
    assert p.explained_variance.sum() == pytest.approx(np.trace(cov))
    assert p.explained_variance == pytest.approx(np.sort(np.linalg.eigvalsh(cov))[::-1])
    np.testing.assert_allclose(p.components @ p.components.T, np.eye(2), atol=1e-9)
    assert p.explained_variance_ratio.sum() == pytest.approx(1.0)
    # mean squared distance to the PC1 line equals the discarded variance (up to the n/(n-1) factor)
    assert p.reconstruction_error == pytest.approx(p.explained_variance[1] * (len(X) - 1) / len(X))


def test_pca_axis_aligned_data_and_validation():
    X = np.column_stack([RNG.normal(0, 5, 300), RNG.normal(0, 0.5, 300)])
    assert abs(PCAProjection(X).components[0][0]) > 0.99
    for bad in (np.zeros((2, 2)), np.zeros((10, 3)), np.zeros(10)):
        with pytest.raises(ValueError):
            PCAProjection(bad)


# ── ROC ────────────────────────────────────────────────────────────────────
def test_roc_auc_equals_mann_whitney():
    y = np.r_[np.zeros(120), np.ones(90)].astype(int)
    s = np.r_[RNG.normal(0, 1, 120), RNG.normal(1.0, 1, 90)]
    r = ROCCurve(y, s)
    u = stats.mannwhitneyu(s[y == 1], s[y == 0]).statistic / (90 * 120)
    assert r.auc == pytest.approx(u)
    assert r.fpr[0] == r.tpr[0] == 0 and r.fpr[-1] == r.tpr[-1] == 1
    assert np.all(np.diff(r.fpr) >= 0) and np.all(np.diff(r.tpr) >= 0)
    fpr, tpr = r.rates_at(0.5)
    assert fpr == pytest.approx((s[y == 0] >= 0.5).mean()) and tpr == pytest.approx((s[y == 1] >= 0.5).mean())


def test_roc_extremes_and_validation():
    y = np.r_[np.zeros(50), np.ones(50)].astype(int)
    assert ROCCurve(y, np.r_[np.zeros(50), np.ones(50)] + RNG.normal(0, 1e-3, 100)).auc == pytest.approx(1.0)
    assert ROCCurve(y, -(np.r_[np.zeros(50), np.ones(50)] + RNG.normal(0, 1e-3, 100))).auc == pytest.approx(0.0)
    for bad_y, bad_s in ((y, np.zeros(10)), (np.zeros(10, int), np.arange(10.0)), (np.arange(10), np.arange(10.0))):
        with pytest.raises(ValueError):
            ROCCurve(bad_y, bad_s)


# ── bias–variance ──────────────────────────────────────────────────────────
def test_bias_variance_decomposition():
    b = BiasVarianceTradeoff(max_degree=8, n_train=14, noise=0.3, resamples=60)
    np.testing.assert_allclose(b.total_error, b.bias_squared + b.variance + 0.3 ** 2)
    assert b.bias_squared[0] > 10 * b.bias_squared[3]                 # underfitting has large bias
    assert b.variance[-1] > b.variance[0]                             # flexible models vary more
    assert 2 <= b.best_degree <= 5                                    # sin(2πx) is well fit by a cubic
    b._set_degree(5)
    assert b.degree == 5


@pytest.mark.parametrize("kw", [dict(max_degree=1), dict(n_train=5, max_degree=8), dict(noise=0), dict(degree=99)])
def test_bias_variance_validation(kw):
    with pytest.raises(ValueError):
        BiasVarianceTradeoff(**kw)


# ── Monty Hall ─────────────────────────────────────────────────────────────
def test_monty_hall_rates():
    m = MontyHallSimulation(trials=4000, seed=3)
    assert m.stay_rate == pytest.approx(1 / 3, abs=0.03) and m.switch_rate == pytest.approx(2 / 3, abs=0.03)
    np.testing.assert_allclose(m.stay_curve + m.switch_curve, 1.0)    # in every game exactly one strategy wins
    with pytest.raises(ValueError):
        MontyHallSimulation(trials=5)


# ── time series ────────────────────────────────────────────────────────────
def test_acf_pacf_basics():
    x = simulate_ar((0.7,), 600, seed=2)
    r = acf(x, 10)
    assert r[0] == pytest.approx(1.0) and abs(r[1] - 0.7) < 0.1
    xc = x - x.mean()
    assert r[3] == pytest.approx((xc[:-3] * xc[3:]).sum() / (xc ** 2).sum())
    p = pacf(x, 5)
    assert abs(p[1] - 0.7) < 0.1 and abs(p[2]) < 0.12 and p[1] == pytest.approx(r[1])
    z = simulate_ar((0.6, -0.3), 800, seed=5)
    assert pacf(z, 3)[2] == pytest.approx(_fit_ar(z, 2)[1][1], abs=0.02)   # PACF(2) is the last AR(2) coefficient


def test_time_series_model_selection_and_forecast():
    t = TimeSeriesDiagnostics(phi=(0.5, 0.3), n=500, seed=2, forecast_steps=15)
    assert t.order == 2 and t.phi_hat == pytest.approx([0.5, 0.3], abs=0.1)
    assert len(t.forecast) == len(t.forecast_lower) == len(t.forecast_upper) == 15
    assert np.all(t.forecast_lower < t.forecast_upper)
    assert np.all((t.forecast >= t.forecast_lower - 0.5) & (t.forecast <= t.forecast_upper + 0.5))
    walk = np.cumsum(RNG.normal(size=200))
    w = TimeSeriesDiagnostics(walk, d=1, forecast_steps=10)
    assert abs(w.forecast[0] - walk[-1]) < 3 and np.all(np.diff(w.forecast_upper - w.forecast_lower) >= -0.5)


@pytest.mark.parametrize("kw", [dict(series=np.arange(10.0)), dict(d=3), dict(series=np.ones((40, 2)))])
def test_time_series_validation(kw):
    with pytest.raises(ValueError):
        TimeSeriesDiagnostics(**kw)


# ── quick API for the new topics ───────────────────────────────────────────
def _quick_builders():
    rng = np.random.default_rng(0)
    y = np.r_[np.zeros(60), np.ones(50)].astype(int)
    s = np.r_[rng.normal(0, 1, 60), rng.normal(1, 1, 50)]
    return {
        "hypothesis": lambda: quick.hypothesis_test(rng.normal(5, 2, 25), mu0=4),
        "clt": lambda: quick.clt("uniform", [2, 20], trials=100),
        "bayes_theorem": lambda: quick.bayes_theorem(),
        "pca": lambda: quick.pca(rng.multivariate_normal([0, 0], [[2, 1], [1, 1]], 60)),
        "bias_variance": lambda: quick.bias_variance(max_degree=6, n_train=10),
        "roc": lambda: quick.roc(y, s),
        "monty": lambda: quick.monty_hall(100),
        "time_series": lambda: quick.time_series(n=120),
    }


@pytest.mark.parametrize("name", list(_quick_builders()))
def test_new_quick_builders_render_last_frame(name, tmp_path):
    from statanim.core import latex
    latex.set_latex_enabled(False)
    try:
        v = _quick_builders()[name]()
        png = v.render("low", last_frame=True, media_dir=str(tmp_path))
    finally:
        latex.set_latex_enabled(None)
    assert png.exists() and png.stat().st_size > 1000 and v.slug in png.name


def test_quick_validates_new_inputs_eagerly():
    with pytest.raises(ValueError):
        quick.hypothesis_test(test="nope", statistic=1.0)
    with pytest.raises(ValueError):
        quick.roc([0, 0, 0], [1.0, 2.0, 3.0])
    with pytest.raises(ValueError):
        quick.pca(np.zeros((5, 3)))
    with pytest.raises(ValueError):
        quick.clt("weird")


# ── quick: titles and automatic y_max ──────────────────────────────────────
def test_every_quick_function_accepts_a_title():
    import inspect
    for name in quick.__all__:
        fn = getattr(quick, name)
        if name != "QuickVideo":
            assert "title" in inspect.signature(fn).parameters, name


def test_auto_y_max_fits_every_posterior():
    from statanim.quick import _auto_y_max
    for prior, obs in [((1, 1), [(7, 3)]), ((1, 1), [(70, 30), (140, 60)]), ((2, 2), [(700, 300)])]:
        y = _auto_y_max(prior, obs)
        a, b = prior
        peak = 0.0
        xs = np.linspace(0.0005, 0.9995, 4000)
        peak = max(stats.beta(a, b).pdf(xs).max(), stats.beta(a + sum(h for h, _ in obs), b + sum(t for _, t in obs)).pdf(xs).max())
        assert y >= peak and y >= 4.0
    assert _auto_y_max((1, 1), [(7, 3)]) < _auto_y_max((1, 1), [(700, 300)])


# ── population auto-selection and differenced labels (found by running the skill's eval cases) ─────────────
def test_suggest_population_makes_counts_agree_with_bayes():
    from statanim.probability.natural_frequency import suggest_population
    for prev, sens, fpr in [(0.01, 0.9, 0.09), (0.005, 0.95, 0.04), (0.1, 0.8, 0.1), (0.002, 0.9, 0.05)]:
        n = suggest_population(prev, sens, fpr)
        g = NaturalFrequencyGrid(prev, sens, fpr, population=n)
        assert abs(g.posterior_frequency - g.posterior_exact) <= 0.003 or n == 10000
    assert suggest_population(0.005, 0.95, 0.04) > 1000            # 1 in 200 needs more than 1000 people
    assert abs(NaturalFrequencyGrid(0.005, 0.95, 0.04).posterior_frequency - 0.1066) > 0.003   # the 1000-person default is off


def test_grid_columns_scale_with_population():
    small, large = NaturalFrequencyGrid(population=1000), NaturalFrequencyGrid(population=4000)
    assert len(small.population_layer) == 1000 and len(large.population_layer) == 4000
    width = lambda g: g.population_layer.width
    assert width(small) == pytest.approx(width(large), rel=0.05) and large.population_layer.height < 6


def test_quick_bayes_theorem_chooses_population_and_validates():
    v = quick.bayes_theorem(0.005, 0.95, 0.04)
    assert v.slug.startswith("bayes_theorem_")
    with pytest.raises(ValueError):
        quick.bayes_theorem(prevalence=0)


def test_time_series_labels_say_when_differenced():
    from manim import Text
    labels = lambda t: [m.text for m in t.acf_axes.get_family() if isinstance(m, Text)]
    walk = np.cumsum(RNG.normal(size=150))
    assert any("differenced" in x for x in labels(TimeSeriesDiagnostics(walk, d=1)))
    assert not any("differenced" in x for x in labels(TimeSeriesDiagnostics(phi=(0.5,), n=100)))


def test_building_quick_videos_does_not_write_a_media_folder(tmp_path, monkeypatch):
    """Validating inputs must not drop Manim's media/ cache into the user's working directory."""
    monkeypatch.chdir(tmp_path)
    rng = np.random.default_rng(0)
    quick.anova([1, 2, 3, 2], [4, 5, 6, 5])
    quick.chi_square([10, 20, 30])
    quick.bayes_update((1, 1), [(3, 2)])
    quick.mle([1.0, 2.0, 3.0, 2.5])
    quick.simpson()
    quick.clt("uniform", [2, 5], trials=50)
    quick.bayes_theorem()
    quick.pca(rng.normal(size=(20, 2)))
    quick.roc([0, 1, 0, 1, 1, 0], [0.1, 0.8, 0.3, 0.7, 0.9, 0.2])
    quick.monty_hall(50)
    quick.time_series(n=60)
    quick.hypothesis_test([1.0, 2.0, 3.0, 4.0], mu0=1)
    quick.bias_variance(max_degree=4, n_train=8)
    assert not (tmp_path / "media").exists(), list(tmp_path.iterdir())
