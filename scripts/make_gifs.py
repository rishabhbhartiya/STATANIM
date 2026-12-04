#!/usr/bin/env python
"""Render the gallery GIFs into ``videos/`` (480p, 15 fps; LaTeX not required).

    python scripts/make_gifs.py                 # everything listed below
    python scripts/make_gifs.py BayesScene ROC  # only scenes whose name contains one of the words
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENES = [  # (example file, scene class) -> videos/<scene class>.gif
    ("topics_quickstart.py", s) for s in ("BayesScene", "AnovaScene", "ChiSquareScene", "ChiSquareTableScene", "MLEScene", "SimpsonScene")
] + [
    ("topics_more.py", s) for s in ("HypothesisScene", "CLTScene", "NaturalFrequencyScene", "PCAScene", "BiasVarianceScene",
                                    "ROCScene", "MontyHallScene", "TimeSeriesScene")
]


def main(words: list[str]) -> int:
    env = dict(os.environ, PYTHONPATH=str(ROOT), STATANIM_NO_LATEX="1")
    out = ROOT / "videos"
    out.mkdir(exist_ok=True)
    for file, scene in SCENES:
        if words and not any(w.lower() in scene.lower() for w in words):
            continue
        with tempfile.TemporaryDirectory() as tmp:
            cmd = [sys.executable, "-m", "manim", "-ql", "--format", "gif", "--disable_caching", "--media_dir", tmp,
                   str(ROOT / "examples" / file), scene]
            r = subprocess.run(cmd, env=env, capture_output=True, text=True)
            gifs = list(Path(tmp).rglob(f"{scene}*.gif"))
            if r.returncode or not gifs:
                print(f"FAILED {scene}\n{r.stdout[-800:]}{r.stderr[-800:]}")
                return 1
            shutil.copy(gifs[0], out / f"{scene}.gif")
            print(f"{scene}.gif  {gifs[0].stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
