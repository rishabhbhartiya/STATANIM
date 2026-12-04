#!/usr/bin/env python
"""One-off codemod used to give every duplicate class name a single owner.

For each (module, old, new): renames the class in its defining module and in every file
that imports it from there, and appends a PEP 562 deprecated alias for ``old``.
Kept in the repo as documentation of the rename table (idempotent: re-running does nothing).
"""
from __future__ import annotations

import ast
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RENAMES = [
    ("statanim.core.colors", "StatsTheme", "ColorTheme"),
    ("statanim.core.colors", "ThemeMode", "ColorThemeMode"),
    ("statanim.animations.flip_roll", "Coin3D", "SimpleCoin3D"),
    ("statanim.animations.flip_roll", "Die3D", "SimpleDie3D"),
    ("statanim.ui.labels", "Ticker3D", "CountingLabel3D"),
    ("statanim.ui.labels", "LabelConfig", "LabelCardConfig"),
    ("statanim.regression.residuals", "QQPlot3D", "ResidualQQPlot3D"),
    ("statanim.regression.regression_plane", "PlaneGeometry", "RegressionPlaneGeometry"),
    ("statanim.axes.grid3d", "GridConfig", "FullGridConfig"),
    ("statanim.axes.axes3d", "GridPlane3D", "AxesGridPlane3D"),
    ("statanim.axes.axes3d", "AxisLabel3D", "AxisTitle3D"),
    ("statanim.scenes.demo_clt", "CLTDemo", "CLTDemoScene"),
    ("statanim.scenes.demo_hypothesis", "HypothesisDemo", "HypothesisDemoScene"),
    ("statanim.distributions.base_dist", "BarConfig", "DistBarConfig"),
    ("statanim.distributions.cdf_viz", "ComparisonConfig", "CDFComparisonConfig"),
    ("statanim.core.math_utils", "CorrelationResult", "CorrelationStats"),
    ("statanim.core.math_utils", "ProbTreeNode", "TreeNodeLayout"),
]


def modname(path: Path) -> str:
    parts = list(path.relative_to(ROOT).with_suffix("").parts)
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def resolve(path: Path, node: ast.ImportFrom) -> str:
    if node.level == 0:
        return node.module or ""
    pkg = modname(path).split(".")
    if path.name != "__init__.py":
        pkg = pkg[:-1]
    pkg = pkg[: len(pkg) - (node.level - 1)]
    return ".".join(pkg + ([node.module] if node.module else []))


def main() -> int:
    files = [p for p in (ROOT / "statanim").rglob("*.py")] + [p for p in (ROOT / "examples").rglob("*.py")] \
        + [p for p in (ROOT / "tests").rglob("*.py")]
    texts = {p: p.read_text(encoding="utf-8") for p in files}
    deprecated: dict[str, dict[str, str]] = defaultdict(dict)
    for module, old, new in RENAMES:
        defining = ROOT / (module.replace(".", "/") + ".py")
        targets = {defining}
        for p, src in texts.items():
            if p == defining or old not in src:
                continue
            for node in ast.walk(ast.parse(src)):
                if isinstance(node, ast.ImportFrom) and resolve(p, node) == module and any(a.name == old for a in node.names):
                    targets.add(p)
        for p in targets:
            if re.search(rf"\bclass {old}\b", texts[defining]) or p != defining:
                texts[p] = re.sub(rf"\b{old}\b", new, texts[p])
        deprecated[module][old] = new
    for module, mapping in deprecated.items():
        p = ROOT / (module.replace(".", "/") + ".py")
        if "_DEPRECATED_ALIASES" in texts[p]:
            continue
        texts[p] = texts[p].rstrip("\n") + f'''


# ── deprecated names (renamed so every public class name has exactly one owner) ──
_DEPRECATED_ALIASES = {mapping!r}


def __getattr__(name):
    new = _DEPRECATED_ALIASES.get(name)
    if new is None:
        raise AttributeError(f"module {{__name__!r}} has no attribute {{name!r}}")
    import warnings
    warnings.warn(f"{{__name__}}.{{name}} was renamed to {{new}}; the old name will be removed in a future release.",
                  DeprecationWarning, stacklevel=2)
    return globals()[new]
'''
    for p, src in texts.items():
        p.write_text(src, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
