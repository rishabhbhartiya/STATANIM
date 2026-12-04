# Configuration file for the Sphinx documentation builder.
#
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import os
import sys

# Make the Statanim package importable by Sphinx.
#
# conf.py lives in:
#     Statistics/docs/source/conf.py
#
# The package lives in:
#     Statistics/statanim/
#
# Therefore we go two levels up.
sys.path.insert(0, os.path.abspath("../.."))


# -- Project information -----------------------------------------------------

project = "Statanim"
copyright = "2026, Rishabh Bhartiya"
author = "Rishabh Bhartiya"
try:
    from importlib.metadata import version as _version
    release = _version("statanim")
except Exception:  # package not installed (e.g. local checkout)
    release = "0.0.0+unknown"
version = ".".join(release.split(".")[:2])


# -- General configuration ---------------------------------------------------

import os, sys
sys.path.insert(0, os.path.abspath("_ext"))

extensions = [
    "safe_docstrings",   # makes free-form docstrings build cleanly (see _ext/safe_docstrings.py)
    # Python API documentation
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.napoleon",

    # Link documentation to source code
    "sphinx.ext.viewcode",

    # Class inheritance diagrams
    "sphinx.ext.inheritance_diagram",

    # Architecture / execution diagrams
    "sphinxcontrib.mermaid",
]


# Automatically generate autosummary pages.
autosummary_generate = True


# Show class inheritance where applicable.
autodoc_default_options = {
    "members": True,
    "show-inheritance": True,
}


# Do not document private implementation details by default.
# Members beginning with "_" will normally be excluded.
def autodoc_skip_member(app, what, name, obj, skip, options):
    if name.startswith("_") and name not in {
        "__init__",
        "__call__",
    }:
        return True

    return skip


def setup(app):
    app.connect("autodoc-skip-member", autodoc_skip_member)


# -- Inheritance diagram styling --------------------------------------------

inheritance_graph_attrs = {
    "rankdir": "LR",
    "ratio": "compress",
    "fontsize": "14",
    "nodesep": "0.5",
    "ranksep": "1.0",
}

inheritance_node_attrs = {
    "shape": "box",
    "fontsize": "11",
}


# -- Templates ---------------------------------------------------------------

templates_path = ["_templates"]

exclude_patterns = []


# -- HTML output --------------------------------------------------------------
html_title = "Statanim Documentation"

html_theme = "sphinx_rtd_theme"
html_logo = "_static/statanim-logo.svg"
html_theme_options = {
    "body_max_width": "none",
}

html_static_path = ["_static"]

html_css_files = [
    "custom.css",
]

# Attributes sections become :ivar: fields (avoids ambiguous cross-references such as ``n``).
napoleon_use_ivar = True
