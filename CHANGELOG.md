# Changelog

All notable changes to statanim will be documented here.

## [0.2.0] - 2026-12-04
### Added
- Top-level exports: `from statanim import NormalCurve3D, Deck3D, ProbabilityTree3D, CLTDemo, DARK_THEME, ...`
  (lazy-loaded, ~400 names, `from statanim import *` supported, type stubs included).
  `scripts/gen_exports.py` regenerates the list.
- LaTeX is now optional: `MathTex`, `Tex`, `DecimalNumber` and `Integer` fall back to Unicode text when
  `latex`/`dvisvgm` are missing. Control with `STATANIM_NO_LATEX=0|1` or `statanim.core.latex.set_latex_enabled()`.
- Test suite (`tests/`), GitHub Actions CI, `py.typed`, Dockerfile, Colab quickstart notebook.
- Docs: example gallery, directory structure page, version read from the installed package.

- New topics: `BetaBinomialUpdate3D`, `ANOVA3D`, `ChiSquareTest3D` (goodness of fit + independence), `MLE3D`
  (normal / exponential), `SimpsonParadox3D`; shared `FlatAxes` helper (LaTeX-free axes). They work in `Scene` and
  `ThreeDScene`, and staged layers stay attached under `shift` / `scale`.
- `statanim.quick`: one-liner videos (`quick.anova(...)`, `quick.chi_square(...)`, `quick.bayes_update(...)`,
  `quick.mle(...)`, `quick.simpson()`, `quick.normal(...)`) returning a renderable `QuickVideo`.
- `examples/topics_quickstart.py` and API docs for all of the above.

- Eight more topics, all flat / LaTeX-free: `HypothesisTestPlot` (z/t test), `CLTPlot`, `NaturalFrequencyGrid`
  (Bayes with natural frequencies), `PCAProjection`, `BiasVarianceTradeoff`, `ROCCurve`, `MontyHallSimulation`,
  `TimeSeriesDiagnostics` (ACF/PACF + AIC-selected AR/ARI forecast; no MA terms), each with a matching
  `quick.*` one-liner (`hypothesis_test`, `clt`, `bayes_theorem`, `pca`, `bias_variance`, `roc`, `monty_hall`, `time_series`).
- `ANOVA3D`: Tukey HSD post-hoc (significance brackets + pairwise table, `.pairwise`).
- `ChiSquareTest3D`: warns (and shows ⚠ in the panel) when expected counts are < 5 (`assumptions_ok`, `low_expected_cells`).
- `quick` videos now get unique default file names (`<kind>_<shape>_<data hash>`), exposed as `QuickVideo.slug`.
- 14 gallery GIFs (`scripts/make_gifs.py`), README/docs gallery, API conventions page.
- Docs build with zero warnings (`sphinx-build -W` is now a CI job); a Sphinx extension (`docs/source/_ext`) repairs
  free-form docstrings at build time without touching the source.

- **Claude skill** (`skills/statanim/`, build with `scripts/build_skill.py`): SKILL.md workflow, setup/render/check scripts,
  16 runnable templates, topic reference and 3 eval cases. `release.yml` builds and attaches `statanim.skill` to releases.
- `docs/RELEASING.md` (where and how to publish), `scripts/gen_skill_reference.py`.

### Changed
- Packaging: SPDX `license = "MIT"` (the old table form is deprecated and stops building in 2027), author email corrected
  to rishabh.bhartiya.in@gmail.com, `setuptools>=77`.
- **Every public class name now has exactly one owner.** Duplicates were distinct classes sharing a name, so they were
  renamed (old names still import, with a `DeprecationWarning`): `core.colors.StatsTheme` → `ColorTheme`,
  `core.colors.ThemeMode` → `ColorThemeMode`, `flip_roll.Coin3D/Die3D` → `SimpleCoin3D/SimpleDie3D`,
  `ui.labels.Ticker3D` → `CountingLabel3D`, `ui.labels.LabelConfig` → `LabelCardConfig`, `residuals.QQPlot3D` →
  `ResidualQQPlot3D`, `regression_plane.PlaneGeometry` → `RegressionPlaneGeometry`, `grid3d.GridConfig` → `FullGridConfig`,
  `axes3d.GridPlane3D` → `AxesGridPlane3D`, `axes3d.AxisLabel3D` → `AxisTitle3D`, `scenes.demo_clt.CLTDemo` → `CLTDemoScene`,
  `scenes.demo_hypothesis.HypothesisDemo` → `HypothesisDemoScene`, `base_dist.BarConfig` → `DistBarConfig`,
  `cdf_viz.ComparisonConfig` → `CDFComparisonConfig`, `math_utils.CorrelationResult` → `CorrelationStats`,
  `math_utils.ProbTreeNode` → `TreeNodeLayout`. At the top level `statanim.StatsTheme` / `ThemeMode` are the global
  registry from `core.base`; the dataclass themes are `ColorTheme` / `ColorThemeMode` (`DARK_THEME` etc. are `ColorTheme`s).
- **Bound parameters follow one convention** (see the API conventions page): `x_min`/`x_max` for regions along x,
  `start`/`end` for spans and brackets, `ci_lower`/`ci_upper` for confidence-interval bounds. The old keyword names
  (`lo`, `hi`, `x_lo`, `x_hi`) still work and emit a `DeprecationWarning`.

### Fixed
- **`import statanim` failed on Python 3.10 and 3.11**: `core/tex_utils.py` used backslashes inside f-string
  expressions (only legal from Python 3.12). Fixed (outputs verified identical to the old code for all 154 functions /
  32 registered formulas); the test suite now passes on Python 3.10 (Manim 0.19), 3.11 and 3.12 (Manim 0.22).
- `StatsAxes3D()` and `NumberPlane3D()` crashed by default: `Arrow3D` was given the non-existent
  `tip_length` / `tip_base_radius` arguments (also fixed in 8 other classes).
- `t_test_two_sample` always raised `ValueError` (tail was passed to SciPy as `"two"`/`"left"`/`"right"`).
- `SamplingDistribution3D()` crashed with `AttributeError: _hist_panel_w`.
- `import statanim` from an uninstalled source checkout raised `PackageNotFoundError`.
- Invalid escape sequences in four docstrings (`SyntaxWarning`).
- README quick start: wrong `shade_region` keywords, flat render in a plain `Scene`, wrong class names.

### Changed
- Generated reference files moved from the repository root to `docs/reference/`;
  `reference.py` is now `scripts/reference.py`, `statanim_intro.py` moved to `examples/`.

_Release notes for 0.1.3 – 0.1.9 were not recorded._

## [0.1.2] - 2026-06-02
### Fixed
- Bug fixes and stability improvements

## [0.1.1] - 2026-06-02
### Added
- Additional distribution visualisers

## [0.1.0] - 2026-06-01
### Added
- Initial release
- Distributions: Normal, Binomial, Poisson, Hypergeometric, Beta, Gamma, Chi-squared, Student-t, F
- Charts: BarChart3D, Histogram3D, BoxPlot3D, ViolinPlot3D, HeatMap3D, ScatterPlot3D, LinePlot3D
- Probability: SampleSpace3D, VennDiagram3D, ProbabilityTree3D, BayesBox3D
- Inference: HypothesisRegion3D, ConfidenceInterval3D, SamplingDistribution3D
- Regression: RegressionPlane3D, ScatterCloud3D
- Props: Card3D, Deck3D, Coin3D, Die3D, Spinner3D, Urn3D
- 6 built-in themes