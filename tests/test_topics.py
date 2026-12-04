"""Tests for the newer topic classes (ANOVA, chi-square, Bayes update, MLE, Simpson) and FlatAxes."""
import numpy as np
import pytest
from scipy import stats

from statanim import (ANOVA3D, BetaBinomialUpdate3D, ChiSquareTest3D, FlatAxes, MLE3D,
                      SimpsonParadox3D, quick)
from statanim.core.flat import nice_range

RNG = np.random.default_rng(7)


def _opacity(mob):
    from manim import VMobject
    return max((m.get_stroke_opacity() + m.get_fill_opacity() for m in mob.get_family() if isinstance(m, VMobject)), default=0)


# ── FlatAxes ───────────────────────────────────────────────────────────────
def test_flat_axes_roundtrip_and_transforms():
    ax = FlatAxes((0, 10, 2), (0, 5, 1), 6, 3)
    for x, y in [(0, 0), (10, 5), (3.3, 1.7)]:
        np.testing.assert_allclose(ax.p2c(ax.c2p(x, y)), (x, y), atol=1e-9)
    before = ax.c2p(4, 2).copy()
    ax.shift([1, 2, 0]).scale(1.5)
    after = ax.c2p(4, 2)
    assert not np.allclose(before, after)
    np.testing.assert_allclose(ax.p2c(after), (4, 2), atol=1e-9)   # mapping stays valid after shift/scale


@pytest.mark.parametrize("lo,hi", [(0, 1), (-3.2, 7.9), (100, 100.5), (0, 12345)])
def test_nice_range_contains_data(lo, hi):
    a, b, step = nice_range(lo, hi)
    assert a <= lo and b >= hi and step > 0


# ── ANOVA ──────────────────────────────────────────────────────────────────
def test_anova_matches_scipy_and_decomposes():
    gs = [RNG.normal(m, 1, 12) for m in (0, 0.4, 1.5)]
    a = ANOVA3D(gs)
    ref = stats.f_oneway(*gs)
    assert a.result.statistic == pytest.approx(ref.statistic)
    assert a.result.p_value == pytest.approx(ref.pvalue)
    assert a.ss_between + a.ss_within == pytest.approx(a.ss_total)
    assert a.ss_total == pytest.approx(((np.concatenate(gs) - np.concatenate(gs).mean()) ** 2).sum())


def test_anova_layers_follow_shift_and_start_hidden():
    a = ANOVA3D([[1, 2, 3, 2], [4, 5, 6, 5]])
    assert _opacity(a.dots) == 0 and _opacity(a.panel) == 0 and _opacity(a.axes) > 0
    a.shift([2, -1, 0])
    mean_line_y = a.group_means[0].get_center()[1]
    assert mean_line_y == pytest.approx(a.axes.c2p(1, a.means[0])[1])     # layers moved with the axes
    a.show_all()
    assert _opacity(a.dots) > 0 and _opacity(a.panel) > 0


@pytest.mark.parametrize("bad", [[[1, 2, 3]], [[1], [2, 3]], [[1, 2], [3, 4]][:1]])
def test_anova_validation(bad):
    with pytest.raises(ValueError):
        ANOVA3D(bad)
    with pytest.raises(ValueError):
        ANOVA3D([[1, 2], [3, 4]], labels=["only one"])


# ── chi-square ─────────────────────────────────────────────────────────────
def test_chi_square_gof_matches_scipy():
    obs = [18, 22, 20, 25, 15, 40]
    t = ChiSquareTest3D(obs)
    ref = stats.chisquare(obs)
    assert t.kind == "gof" and t.df == 5
    assert t.statistic == pytest.approx(ref.statistic) and t.p_value == pytest.approx(ref.pvalue)
    assert t.contributions.sum() == pytest.approx(t.statistic)


def test_chi_square_gof_expected_as_probabilities():
    obs = [50, 30, 20]
    t = ChiSquareTest3D(obs, expected=[0.5, 0.3, 0.2])
    assert t.statistic == pytest.approx(0.0)
    assert t.expected.sum() == pytest.approx(100)


def test_chi_square_independence_matches_scipy():
    table = [[30, 10, 12], [20, 40, 25]]
    t = ChiSquareTest3D(table)
    chi2, p, dof, _ = stats.chi2_contingency(table, correction=False)
    assert t.kind == "independence" and t.df == dof == 2
    assert t.statistic == pytest.approx(chi2) and t.p_value == pytest.approx(p)
    assert 0 < t.cramers_v < 1


def test_chi_square_validation():
    with pytest.raises(ValueError):
        ChiSquareTest3D([-1, 5, 5])
    with pytest.raises(ValueError):
        ChiSquareTest3D([5, 5, 5], expected=[1, 2])
    with pytest.raises(ValueError):
        ChiSquareTest3D(np.zeros((2, 2, 2)))


# ── Bayes update ───────────────────────────────────────────────────────────
def test_bayes_update_conjugacy():
    bb = BetaBinomialUpdate3D(prior_a=2, prior_b=3)
    bb.observe(7, 3)
    assert (bb.a, bb.b) == (9, 6)
    assert bb.mean == pytest.approx(9 / 15)
    lo, hi = bb.credible_interval
    ref = stats.beta(9, 6).interval(0.95)
    assert (lo, hi) == pytest.approx(ref)
    assert bb.mode == pytest.approx(8 / 13)


def test_bayes_update_sequence_equals_batch():
    a, b = BetaBinomialUpdate3D(), BetaBinomialUpdate3D()
    a.observe_sequence([1, 1, 0, 1, 0, 0, 1])
    b.observe(4, 3)
    assert (a.a, a.b) == (b.a, b.b)


def test_bayes_update_validation():
    with pytest.raises(ValueError):
        BetaBinomialUpdate3D(prior_a=0)
    with pytest.raises(ValueError):
        BetaBinomialUpdate3D().observe(-1, 0)


# ── MLE ────────────────────────────────────────────────────────────────────
def test_mle_normal_and_exponential_estimates():
    x = RNG.normal(5, 1.5, 40)
    m = MLE3D(x, model="normal")
    assert m.mle == pytest.approx(x.mean())
    assert m.log_likelihood(m.mle) >= m.log_likelihood(m.mle + 0.1)
    assert m.log_likelihood(m.mle) >= m.log_likelihood(m.mle - 0.1)
    y = RNG.exponential(2.0, 50)
    e = MLE3D(y, model="exponential")
    assert e.mle == pytest.approx(1 / y.mean())
    assert e.log_likelihood(e.mle) > e.log_likelihood(e.mle * 1.2)
    assert e.log_likelihood(e.mle) > e.log_likelihood(e.mle * 0.8)


def test_mle_theta_sweep_updates_state():
    m = MLE3D(RNG.normal(0, 1, 10))
    anim = m.animate_theta(m.theta_range[0], m.mle, run_time=1)
    anim.begin()
    anim.interpolate(1.0)
    anim.clean_up_from_scene = lambda *a, **k: None
    assert m.theta == pytest.approx(m.mle)


def test_mle_validation():
    with pytest.raises(ValueError):
        MLE3D([1.0], model="normal")
    with pytest.raises(ValueError):
        MLE3D([1, 2, 3], model="weibull")
    with pytest.raises(ValueError):
        MLE3D([-1, 2, 3], model="exponential")


# ── Simpson ────────────────────────────────────────────────────────────────
def test_simpson_example_is_a_paradox():
    sp = SimpsonParadox3D.example()
    assert sp.is_paradox
    assert sp.pooled_slope < 0 < min(sp.group_slopes)
    x, y = sp.groups[0]
    assert sp.group_slopes[0] == pytest.approx(np.polyfit(x, y, 1)[0])


def test_simpson_no_paradox_when_signs_agree():
    x = np.linspace(0, 1, 10)
    sp = SimpsonParadox3D([(x, x), (x + 2, x + 2.1)])
    assert not sp.is_paradox


def test_simpson_validation():
    with pytest.raises(ValueError):
        SimpsonParadox3D([([1, 2, 3], [1, 2, 3])])
    with pytest.raises(ValueError):
        SimpsonParadox3D([([1, 2], [1, 2]), ([1, 2, 3], [1, 2, 3])])


# ── quick API ──────────────────────────────────────────────────────────────
def test_quick_builders_validate_eagerly():
    with pytest.raises(ValueError):
        quick.normal(sigma=-1)
    with pytest.raises(ValueError):
        quick.bayes_update(observations=[])
    with pytest.raises(ValueError):
        quick.anova([1, 2, 3])
    with pytest.raises(ValueError):
        quick.mle([1, 2, 3], model="nope")
    with pytest.raises(ValueError):
        quick.chi_square([1, -2, 3])
    with pytest.raises(ValueError):
        quick.bayes_update().render(quality="ultra")


@pytest.mark.parametrize("builder", [
    lambda: quick.bayes_update((1, 1), [(7, 3)]),
    lambda: quick.simpson(),
    lambda: quick.chi_square([10, 20, 30]),
    lambda: quick.anova([1, 2, 3, 2], [4, 5, 6, 5]),
    lambda: quick.mle(list(np.random.default_rng(1).normal(0, 1, 10))),
])
def test_quick_last_frame_renders(builder, tmp_path):
    from statanim.core import latex
    latex.set_latex_enabled(False)
    try:
        png = builder().render("low", last_frame=True, media_dir=str(tmp_path))
    finally:
        latex.set_latex_enabled(None)
    assert png.exists() and png.suffix == ".png" and png.stat().st_size > 1000
