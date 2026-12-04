"""Cross-check the statistics engine against SciPy / NumPy reference values."""
import math

import numpy as np
import pytest
from scipy import stats

from statanim.core import math_utils as mu

RNG = np.random.default_rng(42)
X = RNG.normal(10, 2, 60)
Y = 0.6 * X + RNG.normal(0, 1, 60)


# ── distributions ──────────────────────────────────────────────────────────
CONTINUOUS = [
    ("normal", dict(mu=1.5, sigma=2.0), stats.norm(1.5, 2.0)),
    ("student_t", dict(df=7), stats.t(7)),
    ("chi_squared", dict(df=4), stats.chi2(4)),
    ("f_distribution", dict(dfn=5, dfd=12), stats.f(5, 12)),
    ("exponential", dict(lam=2.0), stats.expon(scale=1 / 2.0)),
    ("beta", dict(a=2, b=5), stats.beta(2, 5)),
    ("uniform_continuous", dict(lo=1, hi=4), stats.uniform(1, 3)),
]
DISCRETE = [
    ("binomial", dict(n=12, p=0.3), stats.binom(12, 0.3)),
    ("poisson", dict(lam=3.5), stats.poisson(3.5)),
    ("geometric", dict(p=0.25), stats.geom(0.25)),
]


@pytest.mark.parametrize("name,kwargs,ref", CONTINUOUS)
def test_continuous_distribution_matches_scipy(name, kwargs, ref):
    d = getattr(mu.DistributionFunction, name)(**kwargs)
    xs = np.linspace(ref.ppf(0.01), ref.ppf(0.99), 25)
    np.testing.assert_allclose(d.pdf(xs), ref.pdf(xs), rtol=1e-9)
    np.testing.assert_allclose(d.cdf(xs), ref.cdf(xs), rtol=1e-9)
    np.testing.assert_allclose(d.sf(xs), ref.sf(xs), rtol=1e-9, atol=1e-12)
    ps = np.array([0.05, 0.5, 0.95])
    np.testing.assert_allclose(d.ppf(ps), ref.ppf(ps), rtol=1e-9)
    r = d.evaluate(xs)
    assert r.mean == pytest.approx(ref.mean())
    assert r.variance == pytest.approx(ref.var())


@pytest.mark.parametrize("name,kwargs,ref", DISCRETE)
def test_discrete_distribution_matches_scipy(name, kwargs, ref):
    d = getattr(mu.DistributionFunction, name)(**kwargs)
    ks = np.arange(1, 10)
    np.testing.assert_allclose(d.pdf(ks), ref.pmf(ks), rtol=1e-9)
    np.testing.assert_allclose(d.cdf(ks), ref.cdf(ks), rtol=1e-9)
    r = d.evaluate(ks)
    assert r.mean == pytest.approx(ref.mean())
    assert r.variance == pytest.approx(ref.var())


def test_pdf_integrates_to_one():
    from scipy.integrate import trapezoid
    d = mu.DistributionFunction.gamma(alpha=3, beta=2)
    xs = np.linspace(0, 30, 20001)
    assert trapezoid(d.pdf(xs), xs) == pytest.approx(1.0, abs=1e-4)


# ── descriptive ────────────────────────────────────────────────────────────
def test_descriptive_stats():
    s = mu.compute_descriptive(X)
    assert s.n == len(X)
    assert s.mean == pytest.approx(X.mean())
    assert s.median == pytest.approx(np.median(X))
    assert s.std_sample == pytest.approx(X.std(ddof=1))
    assert s.variance_pop == pytest.approx(X.var())
    assert s.skewness == pytest.approx(stats.skew(X))
    assert s.kurtosis == pytest.approx(stats.kurtosis(X))
    assert s.iqr == pytest.approx(stats.iqr(X))
    assert (s.q0, s.q4) == (X.min(), X.max())


def test_descriptive_rejects_empty():
    with pytest.raises(ValueError):
        mu.compute_descriptive([np.nan, np.inf])


# ── hypothesis tests ───────────────────────────────────────────────────────
@pytest.mark.parametrize("tail,alt", [("two", "two-sided"), ("left", "less"), ("right", "greater")])
def test_t_test_one_sample(tail, alt):
    r = mu.t_test_one_sample(X, 9.5, tail=tail)
    ref = stats.ttest_1samp(X, 9.5, alternative=alt)
    assert r.statistic == pytest.approx(ref.statistic)
    assert r.p_value == pytest.approx(ref.pvalue)
    assert r.df == len(X) - 1


@pytest.mark.parametrize("tail,alt", [("two", "two-sided"), ("left", "less"), ("right", "greater")])
@pytest.mark.parametrize("equal_var", [True, False])
def test_t_test_two_sample(tail, alt, equal_var):
    r = mu.t_test_two_sample(X, Y, equal_var=equal_var, tail=tail)
    ref = stats.ttest_ind(X, Y, equal_var=equal_var, alternative=alt)
    assert r.statistic == pytest.approx(ref.statistic)
    assert r.p_value == pytest.approx(ref.pvalue)


def test_z_test_one_sample():
    r = mu.z_test_one_sample(X, 9.5, sigma=2.0)
    z = (X.mean() - 9.5) / (2.0 / math.sqrt(len(X)))
    assert r.statistic == pytest.approx(z)
    assert r.p_value == pytest.approx(2 * stats.norm.sf(abs(z)))


def test_chi_square_tests():
    obs = [18, 22, 20, 25, 15]
    r = mu.chi_square_gof(obs)
    ref = stats.chisquare(obs)
    assert r.statistic == pytest.approx(ref.statistic) and r.p_value == pytest.approx(ref.pvalue)
    table = [[30, 10], [20, 40]]
    r = mu.chi_square_independence(table)
    chi2, p, dof, _ = stats.chi2_contingency(table)
    assert r.statistic == pytest.approx(chi2) and r.p_value == pytest.approx(p) and r.df == dof


def test_anova():
    groups = [RNG.normal(m, 1, 20) for m in (0, 0.5, 1.5)]
    r = mu.f_test_anova(groups)
    ref = stats.f_oneway(*groups)
    assert r.statistic == pytest.approx(ref.statistic)
    assert r.p_value == pytest.approx(ref.pvalue)
    assert r.df == (2, 57)
    assert 0 <= r.effect_size <= 1


# ── correlation / regression ───────────────────────────────────────────────
def test_pearson_spearman_kendall():
    p = mu.pearson_correlation(X, Y)
    assert p.r == pytest.approx(stats.pearsonr(X, Y)[0])
    assert p.p_value == pytest.approx(stats.pearsonr(X, Y)[1])
    assert p.ci_lower < p.r < p.ci_upper
    assert mu.spearman_correlation(X, Y).r == pytest.approx(stats.spearmanr(X, Y)[0])
    assert mu.kendall_tau(X, Y).r == pytest.approx(stats.kendalltau(X, Y)[0])


def test_ols_simple_regression_matches_linregress():
    res = mu.compute_ols(X, Y)
    ref = stats.linregress(X, Y)
    assert res.intercept == pytest.approx(ref.intercept)
    assert float(np.ravel(res.slopes)[0]) == pytest.approx(ref.slope)
    assert res.r_squared == pytest.approx(ref.rvalue ** 2)
    assert float(res.coef_p_values[1]) == pytest.approx(ref.pvalue)
    n = len(X)
    assert res.adj_r_squared == pytest.approx(1 - (1 - res.r_squared) * (n - 1) / (n - 2))
    np.testing.assert_allclose(res.fitted + res.residuals, Y)


def test_ols_leverage_sums_to_number_of_parameters():
    res = mu.compute_ols(X, Y)
    assert res.leverage.sum() == pytest.approx(2.0)   # intercept + 1 slope
    assert (res.cooks_distance >= 0).all()


# ── probability helpers ────────────────────────────────────────────────────
def test_bayes_update_normalises_and_matches_hand_calc():
    post = mu.bayes_update([0.01, 0.99], [0.95, 0.05])  # disease prior 1%, 95% sensitivity, 5% FPR
    assert post.sum() == pytest.approx(1.0)
    assert post[0] == pytest.approx(0.01 * 0.95 / (0.01 * 0.95 + 0.99 * 0.05))


@pytest.mark.parametrize("ordered,repl,expected", [
    (True, False, 60), (False, False, 10), (True, True, 125), (False, True, 35),
])
def test_combinatorics(ordered, repl, expected):
    assert mu.combinatorics(5, 3, with_replacement=repl, ordered=ordered) == expected


def test_information_measures():
    p, q = np.array([0.5, 0.5]), np.array([0.9, 0.1])
    assert mu.entropy(p, base=2) == pytest.approx(1.0)
    assert mu.kl_divergence(p, q) == pytest.approx(stats.entropy(p, q))
    assert mu.kl_divergence(p, p) == pytest.approx(0.0)
