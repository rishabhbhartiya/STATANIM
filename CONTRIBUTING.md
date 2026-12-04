# Contributing to statanim

Thank you for your interest in contributing!

## Ways to Contribute
- Report bugs via [GitHub Issues](https://github.com/rishabhbhartiya/statanim/issues)
- Request new statistical visualisations
- Submit pull requests for new distributions, charts, or props

## Adding a New Distribution
1. Inherit from `BaseDistribution3D`
2. Implement `pdf`/`pmf`, `cdf`, `mean`, `variance`
3. Add a demo scene in `scenes/demo_distributions.py`
4. Add tests in `tests/`

## Adding a New Prop
1. Inherit from the base prop class
2. Implement built-in animations
3. Add a demo scene

## Pull Request Process
1. Fork the repository
2. Create a branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Run tests: `pytest`
5. Open a PR with a clear description

## Code Style
- Follow PEP 8
- Use type hints
- Docstrings for all public classes and methods

## Questions?
Open a [GitHub Discussion](https://github.com/rishabhbhartiya/statanim/discussions)
or email rishabh.bhartiya.in@gmail.com

## API conventions and checks

- Follow the naming rules in `docs/source/api_conventions.rst` (`x_min`/`x_max`, `start`/`end`, `ci_lower`/`ci_upper`).
  When you rename something public, keep the old name working with `statanim.core.compat.renamed_kwargs`
  (keywords) or a module-level `__getattr__` alias (classes) so users get a `DeprecationWarning`, not an error.
- Every public class name must be unique (`tests/test_naming.py`). After adding public classes run
  `python scripts/gen_exports.py`.
- New topic classes should build on `statanim.core.flat.StagedGroup` / `FlatAxes` (flat, LaTeX-free, layers stay attached).
- Run `pytest` (add `--run-render` for real renders) and `sphinx-build -W -b html docs/source docs/_build/html`.
- Gallery GIFs: `python scripts/make_gifs.py`.
