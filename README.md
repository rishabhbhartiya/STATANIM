<div align="center">
<img src="https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/banner.svg" alt="STATANIM — Statistical Animation for Manim" width="680"/>
</div>

<div align="center">

[![PyPI version](https://img.shields.io/pypi/v/statanim.svg?color=534AB7&labelColor=0C0C18)](https://pypi.org/project/statanim/)
[![PyPI Downloads](https://static.pepy.tech/badge/statanim)](https://pepy.tech/projects/statanim)
[![Docs](https://readthedocs.org/projects/statanim/badge/?version=latest)](https://statanim.readthedocs.io/en/latest/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-534AB7.svg?labelColor=0C0C18)](https://www.python.org/downloads/)
[![Manim Community](https://img.shields.io/badge/manim-community-1D9D74.svg?labelColor=0C0C18)](https://www.manim.community/)
[![License: MIT](https://img.shields.io/badge/license-MIT-888888.svg?labelColor=0C0C18)](./LICENSE)

**Animated statistics for [Manim](https://www.manim.community/).**
One line of Python turns your data into an explainer video: ANOVA, chi-square, t-tests, Bayes' theorem, CLT, PCA, ROC and more.

![ANOVA](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/AnovaScene.gif) ![Monty Hall](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/MontyHallScene.gif) ![t test](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/HypothesisScene.gif)

</div>

---

## Why statanim?

Manim is extraordinary at animating mathematics, but statistics is another story: a shaded normal tail, a probability tree that builds itself, or the moment an ANOVA's between-group spread is compared with its within-group spread each take hundreds of lines of low-level geometry before you even reach the idea you want to teach.

statanim gives statistics the same treatment Manim gives maths: objects that *understand* what they represent, animations that carry statistical meaning, and numbers computed by the library itself (so the video and the statistic always agree).

- **One-liner videos**: `quick.anova(...)`, `quick.chi_square(...)`, `quick.bayes_theorem(...)` return a ready-to-render video.
- **Staged objects** for your own scenes: every piece of a figure (points, means, the p-value...) is revealed by a `show_*` step you place in your story.
- **No LaTeX needed**: formulas fall back to plain Unicode text; install LaTeX only if you want typeset maths.
- **Your data or a built-in example**: lists, NumPy arrays, CSV columns.
- **An [Agent Skill](#claude-skill)** so Claude can make these videos for you.

---

## Installation

```bash
pip install statanim
```

statanim installs Manim for you. Manim itself needs FFmpeg and the Cairo/Pango libraries
(see the [Manim install guide](https://docs.manim.community/en/stable/installation.html)). Requires Python 3.10+.
The one-liners and the 13 newer topics need statanim 0.2.0 or later.

<details>
<summary><b>LaTeX (optional)</b>, <b>Docker</b>, <b>Colab</b>, <b>from source</b></summary>

**LaTeX is optional.** With it, formulas render as typeset maths. Without it, statanim falls back to Unicode text
(`σ²`, `μ₀`, `(a+b)/2`) and every scene still renders.

```bash
brew install mactex-no-gui                      # macOS
sudo apt-get install texlive-latex-base texlive-latex-extra texlive-fonts-recommended texlive-science dvisvgm   # Debian/Ubuntu
# Windows: install MiKTeX from https://miktex.org/

STATANIM_NO_LATEX=1 manim -ql scene.py MyScene  # force the Unicode fallback
STATANIM_NO_LATEX=0 manim -ql scene.py MyScene  # force LaTeX
```

In code: `from statanim.core.latex import set_latex_enabled; set_latex_enabled(False)`.

**Docker**

```bash
docker build -t statanim .                              # small image, no LaTeX
docker build -t statanim --build-arg WITH_LATEX=1 .     # with LaTeX
docker run --rm -v "$PWD":/workspace statanim -ql examples/card_probability_scene.py SampleSpaceScene
```

**Colab**: [open the quickstart notebook](https://colab.research.google.com/github/rishabhbhartiya/STATANIM/blob/main/notebooks/statanim_quickstart.ipynb).

**From source**

```bash
git clone https://github.com/rishabhbhartiya/STATANIM.git
cd STATANIM
pip install -e ".[dev]"
```

</details>

---

## Quick start

### 1. A video in one line

```python
from statanim import quick

video = quick.anova([5.1, 4.8, 5.6, 5.0], [6.0, 6.4, 5.8, 6.9], [7.9, 8.4, 7.5, 8.8],
                    labels=["Control", "Drug A", "Drug B"], title="Do the three groups differ?")
video.render("medium")        # writes an .mp4 and returns its path
```

Every call checks its input (counts must be non-negative, ROC labels must contain both classes, ...) and raises a
clear `ValueError` before rendering. `render()` takes `quality="low|medium|high|4k"`, `output=`, `last_frame=True`
(a fast PNG preview) and `media_dir=`; `video.scene_class` is a normal Manim scene you can extend or render with the
`manim` command. Default file names encode the topic and a hash of the data, so videos never overwrite each other.

### 2. Your own scene

Each topic class puts all its layers in the group from the start, hidden; a `show_*` method returns the animation that
reveals one layer. You decide the order, the pauses and the captions.

```python
import numpy as np
from manim import *
from statanim import ANOVA3D

class Compare(Scene):
    def construct(self):
        rng = np.random.default_rng(1)
        groups = [rng.normal(m, 1.0, 12) for m in (5, 6.2, 8.0)]
        anova = ANOVA3D(groups, labels=["Control", "Drug A", "Drug B"], y_label="response")
        self.add(anova)
        for step in (anova.show_points, anova.show_group_means, anova.show_grand_mean,
                     anova.show_between, anova.show_within, anova.show_result, anova.show_posthoc):
            self.play(step())
            self.wait(0.5)
```

```bash
manim -ql scene.py Compare
```

The newer classes are flat, work in `Scene` and `ThreeDScene`, and stay aligned when you `shift`, `scale` or `move_to` them.

### 3. The classic 3-D objects

The original statanim objects (`NormalCurve3D`, charts, regression planes, cards, dice, ...) live in 3-D space and need a
`ThreeDScene` with a camera orientation, otherwise they collapse into a flat line.

```python
from manim import *
from statanim import NormalCurve3D

class NormalDemo(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=70 * DEGREES, theta=-45 * DEGREES)
        curve = NormalCurve3D(mu=0, sigma=1)
        self.play(Create(curve))
        self.play(FadeIn(curve.shade_region(x_min=-1, x_max=1, scene=self)))
        self.wait(2)
```

```python
from manim import *
from statanim import Deck3D, CardFacing, standard_deck

class CardDraw(Scene):
    def construct(self):
        deck = Deck3D(cards=standard_deck(shuffle=True, seed=0), initial_facing=CardFacing.FACE_DOWN)
        deck.move_to(LEFT * 3)
        self.play(FadeIn(deck))
        self.play(deck.deal_one(target=RIGHT * 2, flip=True))
        self.wait(2)
```

---

## What you can make

| Topic | One-liner | Class (own scenes) |
|---|---|---|
| Bayesian updating (Beta prior to posterior) | `quick.bayes_update` | `BetaBinomialUpdate3D` |
| Bayes' theorem with natural frequencies | `quick.bayes_theorem` | `NaturalFrequencyGrid` |
| One-way ANOVA + Tukey HSD | `quick.anova` | `ANOVA3D` |
| Chi-square: goodness of fit and independence | `quick.chi_square` | `ChiSquareTest3D` |
| One-sample z / t test | `quick.hypothesis_test` | `HypothesisTestPlot` |
| Central Limit Theorem | `quick.clt` | `CLTPlot` |
| Maximum likelihood estimation | `quick.mle` | `MLE3D` |
| PCA in 2-D | `quick.pca` | `PCAProjection` |
| ROC curve and AUC | `quick.roc` | `ROCCurve` |
| Bias-variance trade-off | `quick.bias_variance` | `BiasVarianceTradeoff` |
| Simpson's paradox | `quick.simpson` | `SimpsonParadox3D` |
| Monty Hall | `quick.monty_hall` | `MontyHallSimulation` |
| ACF / PACF and an AR / ARI forecast | `quick.time_series` | `TimeSeriesDiagnostics` |
| Normal curve with a shaded probability | `quick.normal` | `NormalCurve3D` |

What each video shows, its inputs and the assumptions it does not check are listed in
[`skills/statanim/references/topics.md`](skills/statanim/references/topics.md); exact signatures are in the
[API docs](https://statanim.readthedocs.io/en/latest/api/index.html).

<details>
<summary><b>Gallery</b> (14 videos)</summary>

| | | |
|:--:|:--:|:--:|
| ![Bayesian updating](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/BayesScene.gif)<br>Bayesian updating | ![ANOVA + Tukey HSD](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/AnovaScene.gif)<br>ANOVA + Tukey HSD | ![Chi-square goodness of fit](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/ChiSquareScene.gif)<br>Chi-square goodness of fit |
| ![Chi-square independence](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/ChiSquareTableScene.gif)<br>Chi-square independence | ![Maximum likelihood](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/MLEScene.gif)<br>Maximum likelihood | ![Simpson's paradox](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/SimpsonScene.gif)<br>Simpson's paradox |
| ![t test](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/HypothesisScene.gif)<br>t test | ![Central Limit Theorem](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/CLTScene.gif)<br>Central Limit Theorem | ![Bayes, natural frequencies](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/NaturalFrequencyScene.gif)<br>Bayes, natural frequencies |
| ![PCA](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/PCAScene.gif)<br>PCA | ![Bias–variance](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/BiasVarianceScene.gif)<br>Bias–variance | ![ROC / AUC](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/ROCScene.gif)<br>ROC / AUC |
| ![Monty Hall](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/MontyHallScene.gif)<br>Monty Hall | ![ACF / PACF / forecast](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/TimeSeriesScene.gif)<br>ACF / PACF / forecast |  |

Regenerate with `python scripts/make_gifs.py`. Scene code: [`examples/topics_quickstart.py`](examples/topics_quickstart.py), [`examples/topics_more.py`](examples/topics_more.py).

**Original demos**

![Sample space](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/SampleSpaceScene.gif)  
![Classical probability](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/ClassicalProbabilityScene.gif)  
![Conditional probability](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/ConditionalProbabilityScene.gif)  
![Hypergeometric distribution](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/HypergeometricScene.gif)  
![Birthday paradox](https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/BirthdayParadoxScene.gif)  

</details>

---

## What's inside

| Module | What it gives you |
|---|---|
| `distributions` | Normal, Binomial, Poisson, Hypergeometric, Beta, Gamma, Chi-squared, Student-t, F, each with PDF/PMF/CDF visualisers and shadeable regions |
| `charts` | `BarChart3D`, `Histogram3D`, `BoxPlot3D`, `ViolinPlot3D`, `HeatMap3D`, `ScatterPlot3D`, `LineSeries3D`, `MultiLinePlot3D` |
| `probability` | `SampleSpace3D`, `VennDiagram3D`, `ProbabilityTree3D`, `BayesBox3D`, plus `BetaBinomialUpdate3D`, `NaturalFrequencyGrid`, `MontyHallSimulation` |
| `inference` | `HypothesisTest3D`, `ConfidenceInterval3D`, `SamplingDistribution3D`, plus `ANOVA3D`, `ChiSquareTest3D`, `HypothesisTestPlot`, `CLTPlot`, `MLE3D`, `ROCCurve` |
| `regression` | `RegressionPlane3D`, `ScatterCloud3D`, residual diagnostics, correlation matrices, plus `PCAProjection`, `BiasVarianceTradeoff`, `SimpsonParadox3D`, `TimeSeriesDiagnostics` |
| `props` | `Card3D`, `Deck3D`, `Coin3D`, `Die3D` (D4, D6, D8, D12, D20), `Spinner3D`, `Urn3D`: physical probability objects with built-in logic |
| `animations` | `CLTDemo`, `DistMorph3D`, `ParameterSweep3D`, `BootstrapSampling3D`, `ScatterToRegression3D` |
| `ui` | `Ticker3D`, `PValueTicker3D`, `FormulaPanel3D`, `DataTable3D`, `AnnotationArrow3D` |
| `core` | Themes (`DARK_THEME`, `LIGHT_THEME`, `PAPER_THEME`, ...), `FlatAxes`, the statistics engine in `math_utils` (tests, OLS, correlations), the LaTeX fallback |
| `quick` | The one-liner videos |

Every public class is importable from the top level (`from statanim import ANOVA3D`); the deep paths
(`statanim.inference.anova`) keep working. Naming rules and the list of renamed classes and keywords are in
[API conventions](https://statanim.readthedocs.io/en/latest/api_conventions.html).

**Camera orientations for the 3-D objects** (`self.set_camera_orientation(phi=..., theta=...)`)

| Scene | phi | theta |
|---|---|---|
| 3D bar chart | 65° | -55° |
| Regression plane | 70° | -45° |
| Scatter cloud | 70° | -60° |
| Card grid (table-top) | 60° | -45° |
| Bivariate normal surface | 68° | -45° |

---

## Claude skill

`skills/statanim/` is an [Agent Skill](https://agentskills.io): it lets Claude (and other agents that support the format)
turn a request such as "animate whether these three groups differ" into a rendered statistics video. It checks the numbers
independently, previews the final frame, and reports the statistics and the assumptions behind them.

- **claude.ai**: download `statanim.skill` from the [latest release](https://github.com/rishabhbhartiya/STATANIM/releases/latest),
  then Customize → Skills → upload.
- **Claude Code**: copy `skills/statanim/` to `~/.claude/skills/statanim/`.

The skill installs statanim and Manim on first use, so its sandbox needs access to PyPI. Details: [`docs/RELEASING.md`](docs/RELEASING.md).

---

## Documentation

- Docs: <https://statanim.readthedocs.io/en/latest/> (getting started, example gallery, API reference, API conventions)
- [`docs/reference/API_REFERENCE.md`](docs/reference/API_REFERENCE.md): full class and parameter reference for the classic objects
- [`CHANGELOG.md`](CHANGELOG.md), [`CONTRIBUTING.md`](CONTRIBUTING.md), [`docs/RELEASING.md`](docs/RELEASING.md)

---

## Contributing

Issues and pull requests are welcome at [github.com/rishabhbhartiya/STATANIM](https://github.com/rishabhbhartiya/STATANIM).

```bash
git clone https://github.com/rishabhbhartiya/STATANIM.git && cd STATANIM
python -m venv .venv && source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                    # add --run-render for real renders
```

New topic classes should build on `statanim.core.flat.StagedGroup` / `FlatAxes` and use the naming rules in
[CONTRIBUTING.md](CONTRIBUTING.md). After adding public classes run `python scripts/gen_exports.py`.

---

## Acknowledgements

Built on [Manim Community](https://www.manim.community/). Statistical algorithms from [SciPy](https://scipy.org/) and
[NumPy](https://numpy.org/). Inspired by the mathematical animation work of 3Blue1Brown.

## License

MIT License. See [LICENSE](./LICENSE).

**Author:** Rishabh Bhartiya — [rishabh.bhartiya.in@gmail.com](mailto:rishabh.bhartiya.in@gmail.com)
