---
name: statanim
description: Create animated statistics and probability explainer videos (MP4 or GIF) with the statanim + Manim library, from the user's own data or from a standard example. Use this skill whenever the user wants to animate, visualize, teach or explain a statistics idea - ANOVA, chi-square test, t-test / z-test / p-value, Central Limit Theorem, Bayes' theorem or Bayesian updating, maximum likelihood, PCA, ROC curve / AUC, bias-variance trade-off, Simpson's paradox, Monty Hall, ACF / PACF / AR forecast, normal distribution - or asks for a "video", "animation", "explainer", "manim" clip about data or a statistical concept, even if they never name statanim. Not for non-statistics Manim animations or for plain static charts.
---

# statanim: statistics videos

statanim is a Manim extension. Each topic is a ready-made, staged animation (points appear, means are drawn,
the statistic and p-value are revealed, ...). Everything renders without LaTeX. One Python call produces a video.

**Paths.** Commands use `scripts/...` relative to this skill's own folder. In Claude Code run them as
`python3 ${CLAUDE_SKILL_DIR}/scripts/render.py ...` (the placeholder is replaced with the skill folder); in chat on
claude.ai the folder is copied into the sandbox, so use the path relative to this file (`scripts/render.py`).
Python snippets and files you create can live anywhere; read input files by absolute path.

## 0. Environment (once per session)

```bash
bash scripts/setup.sh          # installs manim + a statanim that has `statanim.quick`; 1-3 min the first time
python scripts/check_env.py    # run this first if anything fails
```

`setup.sh` is idempotent (instant when already installed). It tries PyPI, then GitHub, then the wheel bundled in
`assets/wheels/`, so it works even before the newest release is on PyPI. If it cannot reach the network, tell the user
that network access to pypi.org / github.com has to be allowed, or that they need to install Manim themselves.

## 1. Workflow

1. **Pin down the request.** Topic, the user's data (lists, CSV in `/mnt/user-data/uploads`, or "just an example"),
   and the audience. Use the user's numbers exactly. If you make up an example dataset, say so in your final reply.
2. **Pick the video** from the table below; read the topic's entry in `references/topics.md` for inputs, what the
   video shows, and the caveats you must mention. Exact signatures: `references/api-signatures.md`.
3. **Check the numbers independently** with scipy/numpy before rendering (e.g. `scipy.stats.f_oneway` for ANOVA),
   and quote them in the reply. The video computes the same quantities with the library, so a second computation
   catches input mistakes such as percentages passed to chi-square instead of counts.
4. **Write the script** by copying the closest file from `assets/templates/` (`video = quick.<topic>(...)`).
   Add `title="..."` as a question or headline for the audience. Read input files by **absolute path**
   (relative paths resolve against the directory you run `render.py` from, not the script's folder).
5. **Preview the final frame first** and look at it:
   `python scripts/render.py video.py --frame` then open the PNG with the image viewer. Fix clipped curves, wrong
   labels, or an input that looks wrong before spending time on a full render.
6. **Render**: `python scripts/render.py video.py --quality medium` (add `--gif` for a shareable GIF).
   Measured on a small sandbox: low 3-8 s, medium 6-19 s, high 20-46 s for a typical 10-25 s video.
   Use `--quality low` while iterating and `high` only for the final file.
7. **Deliver**: the script prints `OUTPUT: <path>`. Files go to `/mnt/user-data/outputs` when it exists; share them
   with the file-presenting tool if you have one. Then write 3-6 lines: what the video shows, the key numbers, the
   assumptions or caveats (see topics.md), and how to change it (data, title, quality).

## Pick the video

| The user wants to show... | Call | Needs |
|---|---|---|
| do group means differ (+ which pairs) | `quick.anova(g1, g2, g3, labels=[...])` | 2+ lists of numbers |
| counts vs expectation / two categorical variables related | `quick.chi_square(counts)` or `quick.chi_square(table, row_labels=..., labels=...)` | **counts**, not percentages |
| is a sample mean different from a value (p-value, rejection region) | `quick.hypothesis_test(data, mu0=..., test="t")` | list of numbers (or a statistic) |
| why averages look normal (CLT) | `quick.clt("skewed", n=[2, 10, 50])` | nothing (built-in populations) |
| Bayes' theorem as natural frequencies (screening tests) | `quick.bayes_theorem(prevalence, sensitivity, false_positive_rate)` | three probabilities |
| learning from data step by step (coin bias) | `quick.bayes_update(prior=(1, 1), observations=[(s, f), ...])` | successes/failures per batch |
| which parameter value fits best | `quick.mle(data, model="normal"\|"exponential")` | list of numbers |
| principal components (2-D) | `quick.pca(points)` | (n, 2) array |
| classifier quality | `quick.roc(y_true, scores)` | 0/1 labels + scores |
| trend reverses when groups are pooled | `quick.simpson(groups)` or `quick.simpson()` | list of (x, y) per group |
| underfitting vs overfitting | `quick.bias_variance()` | nothing (synthetic sin curve) |
| Monty Hall | `quick.monty_hall(trials=1000)` | nothing |
| autocorrelation, forecasting | `quick.time_series(series, d=0)` | 30+ observations |
| normal curve with a shaded probability | `quick.normal(mu, sigma, shade=(a, b))` | nothing |

Several topics in one video, custom captions, or your own sequencing: read `references/scene-patterns.md` and start
from `assets/templates/custom_story.py`.

## Statistical honesty

- Never present synthetic data as the user's data. Built-in topics (`clt`, `bias_variance`, `monty_hall`,
  default `simpson`) are demonstrations; say so.
- State the assumptions the video does not check. Each topic's caveats are in `references/topics.md`
  (e.g. ANOVA: independence, roughly normal residuals, similar variances; chi-square: expected counts of at least 5).
- Do not write conclusions the numbers do not support. "Fail to reject H0" is not "no effect". A small p-value
  says nothing about effect size; point to the effect-size figures the videos show (eta-squared, Cramer's V, AUC).
- Wrong input fails fast with a `ValueError` that names the problem; fix the input rather than working around it.

## Limits to tell the user about

- Videos have no narration or sound; text on screen comes from `title=` and the built-in labels (English only;
  Devanagari/Hindi text is not supported).
- Dark background only; 16:9 frame (no vertical Shorts layout).
- One-sample tests only (use differences for paired data); PCA is 2-D; time series is AR(p)/ARI(p, d) chosen by
  AIC with no MA or seasonal terms; MLE handles one parameter.
- Formulas appear as Unicode text, not typeset LaTeX (pass `--latex` to `render.py` if LaTeX is installed).

## Files

- `scripts/setup.sh`, `scripts/check_env.py`, `scripts/render.py` (run with `--help`)
- `assets/templates/` one runnable script per topic, `from_csv.py`, `custom_story.py`
- `references/topics.md` what each video shows and what to say about it
- `references/scene-patterns.md` custom scenes, combining topics, captions
- `references/api-signatures.md` exact signatures (generated from the library)
- `references/troubleshooting.md` error messages and fixes
