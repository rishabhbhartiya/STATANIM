"""statanim — animated statistical visualisations for Manim.

The most useful classes are available straight from the top level::

    from statanim import NormalCurve3D, Deck3D, ProbabilityTree3D, DARK_THEME

Names are loaded lazily (PEP 562), so ``import statanim`` stays cheap and only
the sub-modules you actually use are imported. ``from statanim import *`` pulls
in everything listed in ``statanim.__all__``.
"""

from __future__ import annotations

import importlib
from importlib.metadata import PackageNotFoundError, version

from ._exports import EXPORTS as _EXPORTS

try:
    __version__ = version("statanim")
except PackageNotFoundError:  # running from a source checkout that isn't installed
    __version__ = "0.0.0+unknown"

_SUBPACKAGES = (
    "animations", "axes", "charts", "core", "distributions", "inference",
    "probability", "props", "quick", "regression", "scenes", "ui",
)

__all__ = sorted(_EXPORTS)


def __getattr__(name: str):
    if name in _EXPORTS:
        value = getattr(importlib.import_module(_EXPORTS[name]), name)
        globals()[name] = value  # cache so __getattr__ runs only once per name
        return value
    if name in _SUBPACKAGES:
        return importlib.import_module(f"{__name__}.{name}")
    raise AttributeError(f"module 'statanim' has no attribute {name!r}")


def __dir__():
    return sorted(set(globals()) | set(_EXPORTS) | set(_SUBPACKAGES))
