"""statanim must work (with plainer formulas) when LaTeX is not installed."""
import pytest
from manim import Text

from statanim.core import latex as L


@pytest.fixture
def no_latex():
    L.set_latex_enabled(False)
    yield
    L.set_latex_enabled(None)


@pytest.mark.parametrize("tex,expected", [
    (r"1-\beta", "1−β"),
    (r"\sigma^2", "σ²"),
    (r"\bar{x}", "x̄"),
    (r"\frac{a+b}{2}", "(a+b)/2"),
    (r"\mathrm{SE} = \sigma/\sqrt{n}", "SE = σ/√n"),
    (r"H_0: \mu = \mu_0", "H₀: μ = μ₀"),
    (r"\binom{n}{k}", "C(n,k)"),
])
def test_latex_to_unicode(tex, expected):
    assert L.latex_to_unicode(tex) == expected


def test_mathtex_falls_back_to_text(no_latex):
    m = L.MathTex(r"\sigma^2", font_size=30)
    assert isinstance(m, Text) and m.tex_string == r"\sigma^2"


def test_decimal_number_fallback_supports_set_value(no_latex):
    d = L.DecimalNumber(3.14159, num_decimal_places=2, font_size=24)
    assert d.get_value() == pytest.approx(3.14159)
    d.move_to([2, 1, 0])
    d.set_value(-2.5)
    assert d.get_value() == -2.5
    assert abs(d.get_center()[0] - 2) < 1e-6   # position preserved on update


def test_integer_fallback(no_latex):
    assert L.Integer(7).get_value() == 7


def test_env_var_controls_detection(monkeypatch):
    L.set_latex_enabled(None)
    monkeypatch.setenv("STATANIM_NO_LATEX", "1")
    assert L.latex_available() is False
    monkeypatch.setenv("STATANIM_NO_LATEX", "0")
    assert L.latex_available() is True


def test_library_classes_build_without_latex(no_latex):
    from statanim import (BayesFormulaBanner, SampleSpace3D, Ticker3D, StatsAxes3D,
                          NumberPlane3D, SamplingDistribution3D)
    for cls in (BayesFormulaBanner, SampleSpace3D, Ticker3D, StatsAxes3D,
                NumberPlane3D, SamplingDistribution3D):
        cls()
