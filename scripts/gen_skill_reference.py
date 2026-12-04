#!/usr/bin/env python
"""Generate the exact-signature reference used by the Claude skill (``references/api-signatures.md``).

    python scripts/gen_skill_reference.py path/to/statanim-skill/references/api-signatures.md

Reading signatures from the code (instead of writing them by hand) keeps the skill in sync with the library.
"""
from __future__ import annotations

import inspect
import re
import sys
import warnings
from pathlib import Path

warnings.simplefilter("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import statanim  # noqa: E402

VERSION = re.search(r'^version\s*=\s*"([^"]+)"', (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(), re.M).group(1)
from statanim import quick  # noqa: E402

TOPIC_CLASSES = [
    "BetaBinomialUpdate3D", "ANOVA3D", "ChiSquareTest3D", "MLE3D", "SimpsonParadox3D", "HypothesisTestPlot", "CLTPlot",
    "NaturalFrequencyGrid", "PCAProjection", "BiasVarianceTradeoff", "ROCCurve", "MontyHallSimulation", "TimeSeriesDiagnostics",
]
QUICK = ["normal", "anova", "chi_square", "bayes_update", "mle", "simpson", "hypothesis_test", "clt", "bayes_theorem", "pca",
         "bias_variance", "roc", "monty_hall", "time_series"]


def sig(fn) -> str:
    """Signature text with the quotes that ``from __future__ import annotations`` puts around annotations removed
    (string *defaults* keep theirs)."""
    s = str(inspect.signature(fn)).replace("self, ", "").replace("(self)", "()")
    return re.sub(r"(?<=: )'([^']*)'|(?<=-> )'([^']*)'", lambda m: m.group(1) or m.group(2), s)


def first_line(obj) -> str:
    doc = inspect.getdoc(obj) or ""
    return doc.split("\n")[0].strip()


def main(out: Path) -> None:
    L = ["# statanim signatures (auto-generated)", "",
         f"Generated from statanim {VERSION}. Regenerate with `scripts/gen_skill_reference.py`; do not edit by hand.", "",
         "## `statanim.quick` (one-liners returning a `QuickVideo`)", "",
         "`video.render(quality='low'|'medium'|'high'|'4k', output=None, media_dir=None, preview=False, last_frame=False) -> Path`", ""]
    for name in QUICK:
        fn = getattr(quick, name)
        L += [f"### `quick.{name}{sig(fn)}`", "", first_line(fn), ""]
    L += ["## Topic classes", "",
          "Every class below puts all layers in the group from the start (hidden); each `show_*` method returns the Animation that reveals one layer. "
          "`show_all()` reveals everything at once (use it for a still frame).", ""]
    for name in TOPIC_CLASSES:
        cls = getattr(statanim, name)
        steps = [m for m, v in inspect.getmembers(cls, inspect.isfunction) if m.startswith(("show_", "animate_", "observe"))]
        L += [f"### `{name}{sig(cls.__init__)}`", "", first_line(cls), "", "Steps: " + ", ".join(f"`{m}{sig(getattr(cls, m))}`" for m in steps), ""]
        # only properties defined by statanim classes (inherited Manim properties differ between Manim versions)
        props = sorted({m for base in cls.__mro__ if base.__module__.startswith("statanim")
                        for m, v in vars(base).items() if isinstance(v, property)})
        if props:
            L += ["Properties: " + ", ".join(f"`{p}`" for p in props), ""]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {out} ({len(L)} lines)")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "api-signatures.md"))
