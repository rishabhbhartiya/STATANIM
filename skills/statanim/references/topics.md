# Topics: what each video shows and what to say about it

Contents: normal, anova, chi_square, hypothesis_test, clt, bayes_theorem, bayes_update, mle, pca, roc, simpson,
bias_variance, monty_hall, time_series. Every entry lists inputs, the sequence of the video, numbers you can quote
(read them from the same input with scipy first), and caveats to mention in the reply.

All `quick.*` functions accept `title=` and return a `QuickVideo`; build the same visuals in your own scene with the
classes named below (steps are `show_*` methods; `show_all()` reveals everything for a still).

## normal  (`quick.normal`, class `NormalCurve3D`, ThreeDScene)
- Inputs: `mu`, `sigma > 0`, optional `shade=(a, b)`.
- Shows: the bell curve drawn, then the shaded region with its probability.
- Quote: P(a < X < b) = Phi((b-mu)/sigma) - Phi((a-mu)/sigma), e.g. 68.3% within one sd, 95.4% within two.
- Note: this is a 3-D object; `quick.normal` handles the camera. In a custom scene use `ThreeDScene` and
  `set_camera_orientation(phi=70*DEGREES, theta=-45*DEGREES)`, otherwise the curve collapses to a line.

## anova  (`quick.anova`, class `ANOVA3D`)
- Inputs: 2+ groups, each with 2+ numbers; `labels`; `post_hoc=True` adds Tukey HSD when there are 3+ groups.
- Shows: points, group means, grand mean, between-group arrows (SS between), within-group whiskers (SS within),
  F(df1, df2), p, eta-squared, Reject/Fail to reject at alpha 0.05, then Tukey brackets and a pairwise table.
- Quote: F, df, p, eta-squared, which Tukey pairs are significant. Cross-check: `scipy.stats.f_oneway`, `tukey_hsd`.
- Caveats: assumes independent observations, roughly normal residuals, similar group variances (not tested by
  the video; mention it, or check with `scipy.stats.levene` / `shapiro`). For two groups a t-test is the usual choice.
  ANOVA says that some means differ; Tukey says which pairs.

## chi_square  (`quick.chi_square`, class `ChiSquareTest3D`)
- Inputs: 1-D counts (goodness of fit; `expected` optional as counts or probabilities, default equal) or a 2-D table
  of counts (independence; `labels` = column names, `row_labels` = row names). Counts, never percentages.
- Shows: observed bars/tiles, expected, per-cell (O-E)^2/E, the chi-square distribution with the p-value tail, verdict
  (and Cramer's V for tables).
- Quote: chi-square, df, p. Cross-check: `scipy.stats.chisquare`, `chi2_contingency(table, correction=False)`.
- Caveats: needs expected counts of at least 5 in about 80% of cells (the library warns and shows a warning sign
  otherwise); no continuity correction; association is not causation.

## hypothesis_test  (`quick.hypothesis_test`, class `HypothesisTestPlot`)
- Inputs: `data` + `mu0`, `test="t"` (default) or `"z"` (needs `sigma`), `tail="two"|"left"|"right"`, `alpha`;
  or only `statistic=` (+ `df=` for t).
- Shows: null distribution, rejection region, the observed statistic, shaded p-value, H0/H1 and the decision.
- Quote: statistic, df, p. Cross-check: `scipy.stats.ttest_1samp(data, mu0, alternative=...)`.
- Caveats: one-sample mean only. For paired data pass the differences with `mu0=0`. For two independent samples use
  `quick.anova(g1, g2)`. Assumes roughly normal data or a reasonable sample size.

## clt  (`quick.clt`, class `CLTPlot`)
- Inputs: `population` in exponential | uniform | skewed | bimodal; `n` an int or a list (e.g. `[2, 10, 50]`
  plays one histogram per sample size); `trials` (default 600).
- Shows: the population density, the histogram of sample means building up, the normal limit N(mu, sigma/sqrt(n)),
  and the measured mean/sd of the means next to the theory.
- Caveats: built-in populations only (not the user's data). The approximation is slow for heavy skew and small n;
  that is the point of showing several n.

## bayes_theorem  (`quick.bayes_theorem`, class `NaturalFrequencyGrid`)
- Inputs: `prevalence`, `sensitivity`, `false_positive_rate` (each strictly between 0 and 1), `population`
  (default: chosen automatically, 1000 up to 10000, so the whole-number counts match Bayes' formula to within 0.3
  points; for a rare condition like 1 in 200 it picks 4000), `condition` (word used in the labels).
- Shows: a grid of people, who has the condition, who tests positive (true and false positives), and
  P(condition | positive) = TP / (TP + FP).
- Quote: the counts shown on screen, and the exact Bayes value `prev*sens / (prev*sens + (1-prev)*fpr)`; they agree
  to about a tenth of a percentage point when `population` is automatic. A forced small `population` with a rare
  condition rounds badly (1 in 200 with 1000 people shows 11.1% instead of 10.7%).
- Caveat: sensitivity = P(positive | condition); false positive rate = P(positive | no condition). Users often mix
  them up; state which you used.

## bayes_update  (`quick.bayes_update`, class `BetaBinomialUpdate3D`)
- Inputs: `prior=(a, b)` (1, 1 = uniform), `observations=[(successes, failures), ...]`; `y_max` is automatic.
- Shows: prior (grey), the posterior morphing after each batch, mean and 95% equal-tailed credible interval.
- Quote: final Beta(a + S, b + F), posterior mean, interval. Cross-check: `scipy.stats.beta`.
- Caveat: conjugate Beta-Binomial model only; the prior matters most with little data.

## mle  (`quick.mle`, class `MLE3D`)
- Inputs: `data` (2+ numbers), `model="normal"` (estimates the mean, sigma fixed at the sample sd) or
  `"exponential"` (estimates the rate; data must be non-negative).
- Shows: the density for the current parameter with per-point likelihood stems, the log-likelihood curve, the
  parameter sweeping to the maximum.
- Quote: the MLE (normal: sample mean; exponential: 1 / sample mean).
- Caveat: one parameter at a time.

## pca  (`quick.pca`, class `PCAProjection`)
- Inputs: `(n, 2)` array, n >= 3.
- Shows: points, mean, principal axes (+/- 2 sd), projection onto PC1, explained variance.
- Quote: explained variance ratios, e.g. `PCAProjection(X).explained_variance_ratio`.
- Caveats: 2-D only; data is centred but not standardised, so the units of each variable matter (standardise first
  if they differ); component signs are arbitrary.

## roc  (`quick.roc`, class `ROCCurve`)
- Inputs: `y_true` coded 0/1 (both present) and `scores` (higher = more positive).
- Shows: score histograms per class with a threshold line, the ROC curve with a dot following the threshold, AUC.
- Quote: AUC (equals the Mann-Whitney U / (n_pos * n_neg)); cross-check `scipy.stats.mannwhitneyu`.
- Caveat: AUC ignores class balance and calibration; the optimal threshold depends on costs.

## simpson  (`quick.simpson`, class `SimpsonParadox3D`)
- Inputs: `groups=[(x1, y1), (x2, y2), ...]` (each 3+ points) or nothing for a textbook example (synthetic: say so).
- Shows: scatter by group, the pooled regression line, the per-group lines, all slopes and whether the signs reverse.
- Quote: pooled slope vs group slopes (`np.polyfit`).
- Caveat: a reversal only means the grouping variable confounds the relationship; deciding which view is right needs
  causal reasoning, not the statistic.

## bias_variance  (`quick.bias_variance`, class `BiasVarianceTradeoff`)
- Inputs: `max_degree`, `n_train`, `noise` (synthetic data from sin(2*pi*x), fixed design, 80 resamples).
- Shows: many fits at each degree, bias^2 / variance / total error curves, the best degree (often 3).
- Caveat: a demonstration with synthetic data; it cannot take the user's dataset.

## monty_hall  (`quick.monty_hall`, class `MontyHallSimulation`)
- Inputs: `trials` (>= 20), `seed`.
- Shows: the doors, the 1/3 and 2/3 theory lines, the simulated win rates of staying and switching converging.
- Quote: the simulated rates and 1/3, 2/3. The simulation plays the real game (host always opens a goat door).

## time_series  (`quick.time_series`, class `TimeSeriesDiagnostics`)
- Inputs: `series` (30+ numbers) or `None` to simulate AR with `phi`; `d` = 0/1/2 differences; `order=None` picks p
  by AIC (max 8); `forecast_steps`.
- Shows: the series, ACF and PACF with +/- 1.96/sqrt(n) bands (of the differenced series when `d > 0`; the axis
  labels say "differenced"), an AR(p)/ARI(p, d) forecast with a 95% Monte-Carlo band.
- Quote: chosen order and fitted coefficients (`TimeSeriesDiagnostics(...).order`, `.phi_hat`).
- Caveats: no moving-average or seasonal terms; trending series need `d=1`; the band assumes normal errors.
