#!/usr/bin/env python
"""Smoke-test an INSTALLED statanim (from TestPyPI, PyPI or a local wheel) in a clean environment.

    pip install statanim==0.2.0          # or the TestPyPI / wheel command from docs/RELEASING.md
    python scripts/smoke_test.py

It uses only what pip installed (no source checkout) and renders a few real videos at low quality without LaTeX.
Exit code 0 = everything works.
"""
from __future__ import annotations

import os
import sys
import tempfile
import warnings
from importlib.metadata import metadata, version
from pathlib import Path

os.environ.setdefault("STATANIM_NO_LATEX", "1")
warnings.simplefilter("ignore")


def step(name):
    print(f"  - {name} ...", end=" ", flush=True)


def ok(extra=""):
    print("ok" + (f" ({extra})" if extra else ""))


def main() -> int:
    print(f"python {sys.version.split()[0]}")
    step("package metadata")
    meta = metadata("statanim")
    ok(f"statanim {version('statanim')}, {meta['License-Expression'] if 'License-Expression' in meta else meta.get('License', '?')}, "
       f"{meta['Author-email']}")

    step("import + top-level exports")
    import statanim
    assert len(statanim.__all__) > 400, len(statanim.__all__)
    from statanim import ANOVA3D, NormalCurve3D, StatsTheme, quick  # noqa: F401
    assert not str(Path(statanim.__file__).resolve()).startswith(str(Path.cwd() / "statanim")), "importing the source checkout, not the install"
    ok(f"{len(statanim.__all__)} names from {Path(statanim.__file__).parent}")

    step("input validation")
    try:
        quick.anova([1, 2, 3])
    except ValueError:
        ok()
    else:
        raise AssertionError("quick.anova accepted a single group")

    import numpy as np
    rng = np.random.default_rng(0)
    y = np.r_[np.zeros(60), np.ones(50)].astype(int)
    s = np.r_[rng.normal(0, 1, 60), rng.normal(1, 1, 50)]
    videos = {
        "anova (+Tukey)": quick.anova(rng.normal(5, 1, 10), rng.normal(6, 1, 10), rng.normal(8, 1, 10), labels=list("ABC")),
        "chi-square table": quick.chi_square([[30, 10], [20, 40]], labels=["Yes", "No"], row_labels=["M", "F"]),
        "bayes theorem": quick.bayes_theorem(prevalence=0.005, sensitivity=0.95, false_positive_rate=0.04),
        "hypothesis test": quick.hypothesis_test(rng.normal(104, 10, 30), mu0=100),
        "ROC": quick.roc(y, s),
        "normal curve (3-D)": quick.normal(0, 1, shade=(-1, 1)),
    }
    with tempfile.TemporaryDirectory() as tmp:
        for name, video in videos.items():
            step(f"render {name}")
            png = video.render("low", last_frame=True, media_dir=tmp)
            assert png.exists() and png.stat().st_size > 1000, png
            ok(f"{png.stat().st_size // 1024} KB")
        step("one full (animated) video")
        mp4 = quick.monty_hall(trials=200).render("low", media_dir=tmp)
        assert mp4.exists() and mp4.stat().st_size > 10_000
        ok(f"{mp4.stat().st_size // 1024} KB")

    step("no stray media/ folder in the working directory")
    assert not (Path.cwd() / "media").exists()
    ok()
    print("SMOKE TEST PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
