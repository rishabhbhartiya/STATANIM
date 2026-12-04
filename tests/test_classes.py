"""Smoke tests: every exported class that can be built with defaults, is."""
import inspect

import pytest

import statanim
from statanim.core import latex


def _default_constructible():
    out = []
    for name in statanim.__all__:
        obj = getattr(statanim, name)
        if not inspect.isclass(obj) or inspect.isabstract(obj) or issubclass(obj, __import__("enum").Enum):
            continue
        try:
            sig = inspect.signature(obj)
        except (TypeError, ValueError):
            continue
        required = [p for p in sig.parameters.values()
                    if p.default is p.empty and p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)]
        if not required:
            out.append(name)
    return out


NAMES = _default_constructible()


def test_there_are_many_default_constructible_classes():
    assert len(NAMES) > 100


@pytest.mark.parametrize("name", NAMES)
def test_default_construction(name):
    latex.set_latex_enabled(False)   # keep the suite independent of a LaTeX install
    try:
        try:
            getattr(statanim, name)()
        except TypeError as e:
            if "abstract" in str(e) or "required" in str(e):
                pytest.skip(str(e))
            raise
        except ValueError as e:      # classes that validate their input instead of having a default
            if any(w in str(e).lower() for w in ("provide", "need", "requires")):
                pytest.skip(f"needs input: {e}")
            raise
    finally:
        latex.set_latex_enabled(None)


def test_normal_curve_shade_region_signature():
    from manim import ThreeDScene
    curve = statanim.NormalCurve3D(mu=0, sigma=1)
    assert curve.shade_region(x_min=-1, x_max=1, scene=ThreeDScene()) is not None
