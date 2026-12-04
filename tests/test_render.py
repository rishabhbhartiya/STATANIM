"""Slow end-to-end renders.  Run with:  pytest --run-render"""
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

SCENES = {
    "normal": """
        from manim import *
        from statanim import NormalCurve3D

        class S(ThreeDScene):
            def construct(self):
                self.set_camera_orientation(phi=70 * DEGREES, theta=-45 * DEGREES)
                curve = NormalCurve3D(mu=0, sigma=1)
                self.play(Create(curve))
                self.play(FadeIn(curve.shade_region(x_min=-1, x_max=1, scene=self)))
    """,
    "cards": """
        from manim import *
        from statanim import Deck3D, CardFacing, standard_deck

        class S(Scene):
            def construct(self):
                deck = Deck3D(cards=standard_deck(shuffle=True, seed=0),
                              initial_facing=CardFacing.FACE_DOWN)
                deck.move_to(LEFT * 3)
                self.play(FadeIn(deck))
                self.play(deck.deal_one(target=RIGHT * 2, flip=True))
    """,
}


@pytest.mark.render
@pytest.mark.parametrize("no_latex", [True, False], ids=["no-latex", "latex"])
@pytest.mark.parametrize("name", sorted(SCENES))
def test_scene_renders(tmp_path, name, no_latex):
    if not no_latex:
        import shutil
        if not (shutil.which("latex") and shutil.which("dvisvgm")):
            pytest.skip("LaTeX not installed")
    f = tmp_path / f"{name}.py"
    f.write_text(textwrap.dedent(SCENES[name]))
    env = dict(os.environ, PYTHONPATH=str(ROOT), STATANIM_NO_LATEX="1" if no_latex else "0")
    r = subprocess.run(
        [sys.executable, "-m", "manim", "-ql", "-s", "--media_dir", str(tmp_path / "media"), str(f), "S"],
        capture_output=True, text=True, env=env, timeout=600,
    )
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    assert list((tmp_path / "media").rglob("*.png"))


TOPIC_SCENES = [("topics_quickstart.py", n) for n in ("BayesScene", "AnovaScene", "ChiSquareScene", "ChiSquareTableScene", "MLEScene", "SimpsonScene")] + [
    ("topics_more.py", n) for n in ("HypothesisScene", "CLTScene", "NaturalFrequencyScene", "PCAScene", "BiasVarianceScene",
                                    "ROCScene", "MontyHallScene", "TimeSeriesScene")]


@pytest.mark.render
@pytest.mark.parametrize("file,scene", TOPIC_SCENES)
def test_topic_example_scene_renders_without_latex(tmp_path, file, scene):
    env = dict(os.environ, PYTHONPATH=str(ROOT), STATANIM_NO_LATEX="1")
    r = subprocess.run(
        [sys.executable, "-m", "manim", "-ql", "--disable_caching", "--media_dir", str(tmp_path / "media"),
         str(ROOT / "examples" / file), scene],
        capture_output=True, text=True, env=env, timeout=900,
    )
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    assert list((tmp_path / "media").rglob(f"{scene}.mp4"))
