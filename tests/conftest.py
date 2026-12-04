import sys
import warnings
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:  # allow running tests from a source checkout
    sys.path.insert(0, str(ROOT))

warnings.filterwarnings("ignore", category=DeprecationWarning)


def pytest_addoption(parser):
    parser.addoption(
        "--run-render", action="store_true", default=False,
        help="also run slow tests that render real Manim scenes",
    )


def pytest_collection_modifyitems(config, items):
    if config.getoption("--run-render"):
        return
    skip = pytest.mark.skip(reason="render test: pass --run-render to enable")
    for item in items:
        if "render" in item.keywords:
            item.add_marker(skip)
