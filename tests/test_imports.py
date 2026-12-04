"""Packaging / import hygiene: every module imports, the public API resolves."""
import importlib
import pkgutil
import subprocess
import sys
import warnings
from pathlib import Path

import pytest

import statanim

ROOT = Path(__file__).resolve().parents[1]
MODULES = [m.name for m in pkgutil.walk_packages(statanim.__path__, "statanim.")]


def test_version_is_a_string():
    assert isinstance(statanim.__version__, str) and statanim.__version__


@pytest.mark.parametrize("name", MODULES)
def test_module_imports(name):
    importlib.import_module(name)


def test_no_syntax_warnings():
    """Invalid escape sequences etc. become errors in future Python versions."""
    for path in sorted((ROOT / "statanim").rglob("*.py")):
        with warnings.catch_warnings():
            warnings.simplefilter("error", SyntaxWarning)
            compile(path.read_text(encoding="utf-8"), str(path), "exec")


def test_all_exports_resolve():
    assert len(statanim.__all__) > 300
    for name in statanim.__all__:
        assert getattr(statanim, name) is not None, name


def test_star_import():
    ns: dict = {}
    exec("from manim import *\nfrom statanim import *", ns)
    for name in ("NormalCurve3D", "Deck3D", "ProbabilityTree3D", "CLTDemo", "DARK_THEME"):
        assert name in ns, name


def test_top_level_names_are_canonical():
    from statanim.animations.clt_demo import CLTDemo
    from statanim.props.card import Deck3D
    assert statanim.CLTDemo is CLTDemo
    assert statanim.Deck3D is Deck3D


def test_unknown_attribute_raises():
    with pytest.raises(AttributeError):
        statanim.DoesNotExist  # noqa: B018


def test_subpackages_lazy_attribute():
    assert statanim.distributions.__name__ == "statanim.distributions"


def test_exports_are_up_to_date():
    """If this fails run:  python scripts/gen_exports.py"""
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "gen_exports.py"), "--check"],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
