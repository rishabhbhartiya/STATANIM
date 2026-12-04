Directory Structure
===================

.. code-block:: text

   statanim/
   ├── __init__.py        lazy top-level exports (``from statanim import NormalCurve3D``)
   ├── _exports.py        auto-generated name → module map (scripts/gen_exports.py)
   ├── core/              themes, base classes, math/statistics engine, LaTeX fallback
   ├── axes/              3D axes, grids and number planes
   ├── charts/            bar, histogram, box/violin, heat map, scatter, line charts
   ├── distributions/     continuous and discrete distribution visualisers
   ├── probability/       sample spaces, Venn diagrams, probability trees, Bayes boxes
   ├── inference/         hypothesis tests, confidence intervals, sampling distributions
   ├── regression/        regression planes, residuals, correlation
   ├── animations/        reusable animations (CLT demo, sampling, transitions)
   ├── props/             physical props: cards, coins, dice, spinners, urns
   ├── ui/                labels, tickers, panels
   └── scenes/            ready-made demo scenes

   tests/                 pytest suite (``pytest``; ``pytest --run-render`` for real renders)
   scripts/               gen_exports.py, reference.py
   docs/                  Sphinx sources (docs/source) and generated references (docs/reference)
   examples/              runnable example scenes
   notebooks/             Colab quickstart
