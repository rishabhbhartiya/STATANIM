# statanim signatures (auto-generated)

Generated from statanim 0.2.0. Regenerate with `scripts/gen_skill_reference.py`; do not edit by hand.

## `statanim.quick` (one-liners returning a `QuickVideo`)

`video.render(quality='low'|'medium'|'high'|'4k', output=None, media_dir=None, preview=False, last_frame=False) -> Path`

### `quick.normal(mu: float = 0.0, sigma: float = 1.0, shade: Optional[tuple[float, float]] = None, title: Optional[str] = None) -> QuickVideo`

Normal curve, optionally with the probability between ``shade=(a, b)`` shaded.

### `quick.anova(*groups: Sequence[float], labels: Optional[Sequence[str]] = None, y_label: str = 'value', title: Optional[str] = None, post_hoc: bool = True) -> QuickVideo`

One-way ANOVA: points → group means → grand mean → SS between / within → F and p

### `quick.chi_square(observed, expected=None, labels: Optional[Sequence[str]] = None, row_labels: Optional[Sequence[str]] = None, title: Optional[str] = None) -> QuickVideo`

χ² goodness of fit (1-D counts) or independence (2-D table).

### `quick.bayes_update(prior: tuple[float, float] = (1, 1), observations: Sequence[tuple[int, int]] = ((7, 3),), y_max: Optional[float] = None, title: Optional[str] = None) -> QuickVideo`

Beta prior → posterior after each ``(successes, failures)`` batch in ``observations``.

### `quick.mle(data: Sequence[float], model: str = 'normal', title: Optional[str] = None) -> QuickVideo`

Slide the parameter across its range and land on the maximum-likelihood estimate.

### `quick.simpson(groups=None, labels: Optional[Sequence[str]] = None, x_label: str = 'x', y_label: str = 'y', title: Optional[str] = None) -> QuickVideo`

Simpson's paradox.  ``groups`` is a list of ``(x, y)`` pairs; default = a textbook example.

### `quick.hypothesis_test(data=None, mu0: float = 0.0, test: str = 't', tail: str = 'two', alpha: float = 0.05, sigma: Optional[float] = None, statistic: Optional[float] = None, df: Optional[float] = None, title: Optional[str] = None) -> QuickVideo`

One-sample z / t test: null distribution → rejection region → statistic → p-value → decision.

### `quick.clt(population: str = 'exponential', n=30, trials: int = 600, seed: int = 0, title: Optional[str] = None) -> QuickVideo`

Central Limit Theorem.  ``n`` may be a list (e.g. ``[2, 10, 50]``) to show the histogram sharpen.

### `quick.bayes_theorem(prevalence: float = 0.01, sensitivity: float = 0.9, false_positive_rate: float = 0.09, population: Optional[int] = None, condition: str = 'sick', title: Optional[str] = None) -> QuickVideo`

"Out of N people ..." — P(condition | positive test) from counts.

### `quick.pca(data, title: Optional[str] = None) -> QuickVideo`

2-D PCA: points → mean → principal axes → projection → explained variance.

### `quick.bias_variance(max_degree: int = 11, n_train: int = 14, noise: float = 0.3, seed: int = 0, title: Optional[str] = None) -> QuickVideo`

Polynomial fits of growing degree; bias², variance and total error.

### `quick.roc(y_true, scores, title: Optional[str] = None) -> QuickVideo`

Score distributions + ROC curve with a sweeping threshold, ending on the AUC.

### `quick.monty_hall(trials: int = 1000, seed: int = 1, title: Optional[str] = None) -> QuickVideo`

Simulate the Monty Hall game: staying wins 1/3, switching wins 2/3.

### `quick.time_series(series=None, phi=(0.7,), n: int = 200, d: int = 0, order: Optional[int] = None, forecast_steps: int = 30, seed: int = 0, title: Optional[str] = None) -> QuickVideo`

Series → ACF → PACF → AR forecast.  ``series=None`` simulates an AR process with coefficients ``phi``.

## Topic classes

Every class below puts all layers in the group from the start (hidden); each `show_*` method returns the Animation that reveals one layer. `show_all()` reveals everything at once (use it for a still frame).

### `BetaBinomialUpdate3D(prior_a: float = 1.0, prior_b: float = 1.0, y_max: float = 6.0, credible: float = 0.95, width: float = 9.0, height: float = 4.6, theme: Optional[ColorTheme] = None, x_label: str = 'θ  (probability of success)', show_prior: bool = True) -> None`

Watch a Beta prior turn into a posterior as coin flips / successes arrive.

Steps: `observe(heads: int = 0, tails: int = 0, run_time: float = 1.5) -> Animation`, `observe_sequence(outcomes: Sequence[int], run_time_each: float = 0.5) -> Animation`

Properties: `credible_interval`, `mean`, `mode`, `posterior`

### `ANOVA3D(groups: Sequence[Sequence[float]], labels: Optional[Sequence[str]] = None, alpha: float = 0.05, y_label: str = 'value', width: float = 7.6, height: float = 4.8, jitter: float = 0.16, seed: int = 0, theme: Optional[ColorTheme] = None) -> None`

Dot-strip ANOVA with staged reveals of the variance decomposition.

Steps: `show_all() -> "'ANOVA3D'"`, `show_between(run_time: float = 1.0) -> Animation`, `show_grand_mean(run_time: float = 1.0) -> Animation`, `show_group_means(run_time: float = 1.0) -> Animation`, `show_points(run_time: float = 1.6) -> Animation`, `show_posthoc(run_time: float = 1.4) -> Animation`, `show_result(run_time: float = 1.2) -> Animation`, `show_within(run_time: float = 1.2) -> Animation`

### `ChiSquareTest3D(observed, expected=None, labels: Optional[Sequence[str]] = None, row_labels: Optional[Sequence[str]] = None, alpha: float = 0.05, theme: Optional[ColorTheme] = None, warn: bool = True) -> None`

Observed vs expected counts, each cell's χ² contribution, and the p-value tail.

Steps: `show_all() -> "'ChiSquareTest3D'"`, `show_contributions(run_time: float = 1.2) -> Animation`, `show_distribution(run_time: float = 1.5) -> Animation`, `show_expected(run_time: float = 1.2) -> Animation`, `show_observed(run_time: float = 1.2) -> Animation`, `show_result(run_time: float = 1.2) -> Animation`

### `MLE3D(data: Sequence[float], model: str = 'normal', sigma: Optional[float] = None, width: float = 8.5, theta_start: Optional[float] = None, theme: Optional[ColorTheme] = None) -> None`

Top panel: the data and the model density for the current parameter θ.

Steps: `animate_theta(start: float, end: float, run_time: float = 3.0) -> Animation`, `show_all() -> "'MLE3D'"`, `show_mle(run_time: float = 1.0) -> Animation`

### `SimpsonParadox3D(groups: Sequence[tuple[Sequence[float], Sequence[float]]], labels: Optional[Sequence[str]] = None, x_label: str = 'x', y_label: str = 'y', width: float = 7.6, height: float = 4.8, theme: Optional[ColorTheme] = None) -> None`

Scatter plot of several groups with per-group and pooled regression lines.

Steps: `show_all() -> "'SimpsonParadox3D'"`, `show_groups(run_time: float = 1.2) -> Animation`, `show_points(run_time: float = 1.6) -> Animation`, `show_pooled(run_time: float = 1.0) -> Animation`, `show_result(run_time: float = 1.2) -> Animation`

Properties: `is_paradox`

### `HypothesisTestPlot(data: Optional[Sequence[float]] = None, mu0: float = 0.0, test: str = 't', tail: str = 'two', alpha: float = 0.05, sigma: Optional[float] = None, statistic: Optional[float] = None, df: Optional[float] = None, width: float = 8.2, height: float = 3.8, theme: Optional[ColorTheme] = None) -> None`

Classic hypothesis-test picture, built step by step.

Steps: `show_all()`, `show_decision(run_time: float = 1.2) -> Animation`, `show_null(run_time: float = 1.2) -> Animation`, `show_pvalue(run_time: float = 1.0) -> Animation`, `show_rejection(run_time: float = 1.2) -> Animation`, `show_statistic(run_time: float = 1.0) -> Animation`

### `CLTPlot(population: str = 'exponential', n: int = 30, trials: int = 600, seed: int = 0, width: float = 8.2, theme: Optional[ColorTheme] = None) -> None`

Population density on top, histogram of sample means below, normal limit overlaid.

Steps: `show_all()`, `show_means(run_time: float = 5.0) -> Animation`, `show_normal(run_time: float = 1.2) -> Animation`, `show_population(run_time: float = 1.2) -> Animation`

### `NaturalFrequencyGrid(prevalence: float = 0.01, sensitivity: float = 0.9, false_positive_rate: float = 0.09, population: int = 1000, columns: Optional[int] = None, width: float = 7.2, seed: int = 3, condition: str = 'sick', theme: Optional[ColorTheme] = None) -> None`

A grid of dots (one per person) that makes P(condition | positive test) tangible.

Steps: `show_all()`, `show_condition(run_time: float = 1.5) -> Animation`, `show_population(run_time: float = 1.5) -> Animation`, `show_posterior(run_time: float = 1.2) -> Animation`, `show_test(run_time: float = 1.5) -> Animation`

### `PCAProjection(data, width: float = 7.2, max_height: float = 4.6, theme: Optional[ColorTheme] = None) -> None`

2-D scatter with principal axes, projection onto PC1 and explained variance.

Steps: `show_all()`, `show_axes(run_time: float = 1.2) -> Animation`, `show_mean(run_time: float = 0.8) -> Animation`, `show_points(run_time: float = 1.4) -> Animation`, `show_projection(run_time: float = 1.4) -> Animation`, `show_variance(run_time: float = 1.0) -> Animation`

### `BiasVarianceTradeoff(max_degree: int = 11, n_train: int = 14, noise: float = 0.3, resamples: int = 80, degree: int = 1, seed: int = 0, show_lines: int = 14, theme: Optional[ColorTheme] = None) -> None`

Left: many polynomial fits to resampled noisy data of sin(2πx). Right: bias², variance and total error vs degree.

Steps: `animate_degree(start: int, end: int, run_time: float = 6.0) -> Animation`, `show_all()`, `show_curves(run_time: float = 1.4) -> Animation`, `show_data(run_time: float = 1.2) -> Animation`, `show_fits(run_time: float = 1.2) -> Animation`

### `ROCCurve(y_true: Sequence[int], scores: Sequence[float], theme: Optional[ColorTheme] = None) -> None`

Score distributions for the two classes (left) and the ROC curve (right).

Steps: `animate_threshold(start: float, end: float, run_time: float = 5.0) -> Animation`, `show_all()`, `show_auc(run_time: float = 1.0) -> Animation`, `show_roc(run_time: float = 1.2) -> Animation`, `show_scores(run_time: float = 1.2) -> Animation`

### `MontyHallSimulation(trials: int = 1000, seed: int = 1, theme: Optional[ColorTheme] = None) -> None`

Doors on the left, cumulative win rate of *stay* vs *switch* on the right.

Steps: `show_all()`, `show_doors(run_time: float = 1.2) -> Animation`, `show_result(run_time: float = 1.0) -> Animation`, `show_simulation(run_time: float = 6.0) -> Animation`, `show_theory(run_time: float = 1.0) -> Animation`

### `TimeSeriesDiagnostics(series: Optional[Sequence[float]] = None, phi: Sequence[float] = (0.7,), n: int = 200, noise: float = 1.0, seed: int = 0, d: int = 0, max_lag: int = 20, order: Optional[int] = None, forecast_steps: int = 30, theme: Optional[ColorTheme] = None) -> None`

Series (top), ACF and PACF with ±1.96/√n bands (bottom), plus an automatic AR forecast.

Steps: `show_acf(run_time: float = 1.4) -> Animation`, `show_all()`, `show_forecast(run_time: float = 1.6) -> Animation`, `show_pacf(run_time: float = 1.4) -> Animation`, `show_series(run_time: float = 1.6) -> Animation`
