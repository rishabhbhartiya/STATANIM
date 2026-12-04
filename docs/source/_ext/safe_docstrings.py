"""Sphinx extension: make free-form docstrings build without reST warnings.

statanim's older docstrings are written for humans reading the source (aligned bullet
lists, ``***`` for star ratings, ``|x|`` for absolute value, indented pseudo-headings).
Those are valid text but not valid reStructuredText, so they used to produce hundreds of
warnings.  This hook runs *after* napoleon and, per docstring:

1. parses it with docutils; if it is clean, nothing is changed;
2. otherwise applies mechanical repairs (escape ``|`` / stray ``*``, blank lines around
   indented blocks, indented headings -> bold) and re-checks;
3. if it still does not parse, renders the docstring verbatim as a ``text`` code block.

The source files are never modified.
"""
from __future__ import annotations

import io
import re

from docutils.core import publish_doctree
from docutils.utils import Reporter

PROBLEMS = re.compile(
    r"Unexpected indentation|Block quote ends|Definition list ends|Unexpected section title|"
    r"Inline (strong|emphasis|literal|interpreted text) start-string|Undefined substitution|"
    r"Title underline|Bullet list ends|Enumerated list ends|Explicit markup ends|"
    r"Literal block expected|Field list ends|Malformed table|Substitution definition",
    re.I,
)
ROLE = re.compile(r":[A-Za-z_]+(?::[A-Za-z_]+)?:`([^`]*)`")
CODE_SPAN = re.compile(r"(``[^`]*``)")


def _problems(text: str) -> list[str]:
    probe = ROLE.sub(r"\1", text)                       # Sphinx roles are unknown to plain docutils
    stream = io.StringIO()
    try:
        publish_doctree(probe, settings_overrides={"warning_stream": stream, "report_level": Reporter.WARNING_LEVEL,
                                                   "halt_level": 5, "file_insertion_enabled": False, "raw_enabled": False})
    except Exception as exc:  # pragma: no cover - defensive
        return [str(exc)]
    return [ln for ln in stream.getvalue().splitlines() if PROBLEMS.search(ln)]


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _escape(text: str) -> str:
    parts = CODE_SPAN.split(text)
    for i in range(0, len(parts), 2):                  # only outside ``code spans``
        seg = parts[i]
        seg = seg.replace("|", r"\|")
        seg = re.sub(r"(?<![\\\w*])\*{1,3}(?![\w*])", lambda m: "\\" + "\\".join(m.group(0)), seg)
        parts[i] = seg
    return "".join(parts)


def _sanitize(text: str) -> str:
    lines = _escape(text).split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        # indented pseudo-heading with an underline -> bold paragraph
        if line.strip() and re.fullmatch(r"\s*[-=~^]{3,}\s*", nxt) and not re.fullmatch(r"\s*[-=~^]{3,}\s*", line):
            if out and out[-1].strip():
                out.append("")
            out.append(f"**{line.strip()}**")
            out.append("")
            i += 2
            continue
        prev = next((l for l in reversed(out) if l.strip()), None)
        if line.strip() and out and out[-1].strip() and prev is not None:
            pi, ci = _indent(prev), _indent(line)
            starts_item = bool(re.match(r"\s*([-*•+]|\d+[.)]|[A-Za-z][.)]) ", line))
            if (ci > pi and not prev.rstrip().endswith("::") and not prev.lstrip().startswith(":")
                    and not prev.lstrip().startswith("..")) or (ci < pi and not starts_item or (ci < pi and starts_item)):
                out.append("")
        out.append(line)
        i += 1
    return "\n".join(out)


def _literal(lines: list[str]) -> list[str]:
    return [".. code-block:: text", ""] + ["   " + l for l in lines]


def process(app, what, name, obj, options, lines):
    text = "\n".join(lines)
    if not text.strip() or not _problems(text):
        return
    fixed = _sanitize(text)
    if not _problems(fixed):
        lines[:] = fixed.split("\n")
    else:
        lines[:] = _literal(lines)


def setup(app):
    app.setup_extension("sphinx.ext.autodoc")
    app.setup_extension("sphinx.ext.napoleon")
    app.connect("autodoc-process-docstring", process, priority=900)   # after napoleon (500)
    return {"version": "1.0", "parallel_read_safe": True}
