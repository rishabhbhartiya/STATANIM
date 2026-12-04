"""Bound-parameter naming is consistent; the old keyword names still work (with a warning)."""
import inspect
import warnings

import pytest

import statanim
from statanim.core.compat import renamed_kwargs
from statanim.distributions.base_dist import ShadeRegionConfig

NEW_NAMES = [
    ("BaseDistribution3D", "shade_region", ("x_min", "x_max"), ("lo", "hi")),
    ("PDFVisualizer3D", "shade_region", ("x_min", "x_max"), ("x_lo", "x_hi")),
    ("NormalCurve3D", "shade_region", ("x_min", "x_max"), ("x_lo", "x_hi")),
    ("CDFLine3D", "shade_between", ("x_min", "x_max"), ("x_lo", "x_hi")),
    ("LineSeries3D", "highlight_range", ("x_min", "x_max"), ("x_lo", "x_hi")),
    ("TimeSeriesPlot3D", "add_rolling_window", ("x_min", "x_max"), ("x_lo", "x_hi")),
    ("StepFunction3D", "__init__", ("x_min", "x_max"), ("x_lo", "x_hi")),
    ("StatsAxes3D", "add_span", ("start", "end"), ("lo", "hi")),
    ("ReferenceLineSystem", "add_span", ("start", "end"), ("lo", "hi")),
    ("ReferenceLineSystem", "add_bracket", ("start", "end"), ("lo", "hi")),
    ("CorrelationTicker3D", "show_ci_annotation", ("ci_lower", "ci_upper"), ("lo", "hi")),
]


@pytest.mark.parametrize("cls,method,new,old", NEW_NAMES)
def test_signature_uses_standard_names(cls, method, new, old):
    params = inspect.signature(getattr(getattr(statanim, cls), method)).parameters
    for n in new:
        assert n in params, f"{cls}.{method} should take {n}"
    for o in old:
        assert o not in params, f"{cls}.{method} still exposes {o}"


@pytest.mark.parametrize("cls,method,new,old", [r for r in NEW_NAMES if r[2][0] != "x_min" or r[0] != "NormalCurve3D"])
def test_old_keywords_are_declared_as_deprecated(cls, method, new, old):
    fn = getattr(getattr(statanim, cls), method)
    assert set(fn.__deprecated_kwargs__) == set(old)
    assert tuple(fn.__deprecated_kwargs__.values()) == tuple(new)


def test_renamed_kwargs_decorator():
    @renamed_kwargs(lo="x_min", hi="x_max")
    def f(x_min, x_max=10):
        return x_min, x_max

    assert f(1, 2) == (1, 2) and f(x_min=1) == (1, 10)
    with pytest.warns(DeprecationWarning, match="renamed to 'x_min'"):
        assert f(lo=3, hi=4) == (3, 4)
    with pytest.raises(TypeError, match="both"):
        f(lo=1, x_min=2)


def test_shade_region_config_backwards_compatible():
    with pytest.warns(DeprecationWarning):
        old = ShadeRegionConfig(lo=1.0, hi=2.0)
    new = ShadeRegionConfig(x_min=1.0, x_max=2.0)
    assert (old.x_min, old.x_max) == (new.x_min, new.x_max) == (1.0, 2.0)
    assert (new.lo, new.hi) == (1.0, 2.0)          # read access to the old attribute names
    new.lo = 0.5
    assert new.x_min == 0.5


def test_library_does_not_use_its_own_deprecated_names():
    """Internal callers must use the new names (DeprecationWarning from statanim code = failure)."""
    import importlib, pkgutil
    with warnings.catch_warnings():
        warnings.filterwarnings("error", category=DeprecationWarning, module=r"statanim")
        for info in pkgutil.walk_packages(statanim.__path__, "statanim."):
            importlib.import_module(info.name)
