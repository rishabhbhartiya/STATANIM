"""Every public class name has exactly one owner; renamed classes keep working (with a warning)."""
import collections
import importlib
import inspect
import pkgutil
import warnings

import pytest

import statanim

RENAMED = [
    ("statanim.core.colors", "StatsTheme", "ColorTheme"),
    ("statanim.core.colors", "ThemeMode", "ColorThemeMode"),
    ("statanim.animations.flip_roll", "Coin3D", "SimpleCoin3D"),
    ("statanim.animations.flip_roll", "Die3D", "SimpleDie3D"),
    ("statanim.ui.labels", "Ticker3D", "CountingLabel3D"),
    ("statanim.ui.labels", "LabelConfig", "LabelCardConfig"),
    ("statanim.regression.residuals", "QQPlot3D", "ResidualQQPlot3D"),
    ("statanim.axes.grid3d", "GridConfig", "FullGridConfig"),
    ("statanim.axes.axes3d", "GridPlane3D", "AxesGridPlane3D"),
    ("statanim.axes.axes3d", "AxisLabel3D", "AxisTitle3D"),
    ("statanim.scenes.demo_clt", "CLTDemo", "CLTDemoScene"),
    ("statanim.scenes.demo_hypothesis", "HypothesisDemo", "HypothesisDemoScene"),
    ("statanim.distributions.base_dist", "BarConfig", "DistBarConfig"),
    ("statanim.distributions.cdf_viz", "ComparisonConfig", "CDFComparisonConfig"),
    ("statanim.core.math_utils", "CorrelationResult", "CorrelationStats"),
    ("statanim.core.math_utils", "ProbTreeNode", "TreeNodeLayout"),
    ("statanim.regression.regression_plane", "PlaneGeometry", "RegressionPlaneGeometry"),
]


def test_no_class_name_is_defined_twice():
    owners = collections.defaultdict(list)
    for info in pkgutil.walk_packages(statanim.__path__, "statanim."):
        if info.ispkg:
            continue
        mod = importlib.import_module(info.name)
        for name, obj in vars(mod).items():
            if inspect.isclass(obj) and obj.__module__ == info.name and not name.startswith("_"):
                owners[name].append(info.name)
    dupes = {k: v for k, v in owners.items() if len(v) > 1}
    assert not dupes, f"duplicate public class names: {dupes}"


@pytest.mark.parametrize("module,old,new", RENAMED)
def test_old_name_still_importable_but_warns(module, old, new):
    mod = importlib.import_module(module)
    with pytest.warns(DeprecationWarning, match=new):
        old_obj = getattr(mod, old)
    assert old_obj is getattr(mod, new)


def test_old_name_not_silently_present():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert "Ticker3D" not in vars(importlib.import_module("statanim.ui.labels"))


def test_top_level_theme_is_the_global_registry():
    assert hasattr(statanim.StatsTheme, "set") and hasattr(statanim.StatsTheme, "current")
    assert statanim.ThemeMode.__module__ == "statanim.core.base"
    assert statanim.DARK_THEME.__class__ is statanim.ColorTheme


def test_top_level_canonical_owners():
    from statanim.props.coin import Coin3D
    from statanim.ui.ticker import Ticker3D
    from statanim.axes.grid3d import GridPlane3D
    assert statanim.Coin3D is Coin3D and statanim.Ticker3D is Ticker3D and statanim.GridPlane3D is GridPlane3D
