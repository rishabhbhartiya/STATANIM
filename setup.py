from setuptools import setup

# This shim exists only to force setuptools to emit the legacy
# `Home-page:` and `Author:` core-metadata fields on PyPI.
# Pure PEP 621 (pyproject.toml-only) builds omit these fields in
# recent setuptools, which breaks scrapers/sites (e.g.
# plugins.manim.community) that still read the legacy fields
# instead of `Project-URL` / `Author-email`.
# Everything else (deps, packages, classifiers, etc.) still comes
# from pyproject.toml as normal.
setup(
    author="Rishabh Bhartiya",
    url="https://github.com/rishabhbhartiya/statanim",
)