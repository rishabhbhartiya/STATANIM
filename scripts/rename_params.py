#!/usr/bin/env python
"""One-off codemod: standardise bound-parameter names (see docs/source/api_conventions.rst).

Rewrites the parameter (and every use of it inside the function body) and adds a
``@renamed_kwargs`` decorator so the old keyword names keep working with a DeprecationWarning.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# (file, class, function, {old: new})
TARGETS = [
    ("statanim/distributions/base_dist.py", "BaseDistribution3D", "shade_region", {"lo": "x_min", "hi": "x_max"}),
    ("statanim/distributions/pdf_viz.py", "PDFVisualizer3D", "shade_region", {"x_lo": "x_min", "x_hi": "x_max"}),
    ("statanim/charts/line_plot3d.py", "CDFLine3D", "shade_between", {"x_lo": "x_min", "x_hi": "x_max"}),
    ("statanim/charts/line_plot3d.py", "LineSeries3D", "highlight_range", {"x_lo": "x_min", "x_hi": "x_max"}),
    ("statanim/charts/line_plot3d.py", "TimeSeriesPlot3D", "add_rolling_window", {"x_lo": "x_min", "x_hi": "x_max"}),
    ("statanim/distributions/cdf_viz.py", "StepFunction3D", "__init__", {"x_lo": "x_min", "x_hi": "x_max"}),
    ("statanim/axes/axes3d.py", "StatsAxes3D", "add_span", {"lo": "start", "hi": "end"}),
    ("statanim/axes/axes3d.py", "ReferenceLineSystem", "add_span", {"lo": "start", "hi": "end"}),
    ("statanim/axes/axes3d.py", "ReferenceLineSystem", "add_bracket", {"lo": "start", "hi": "end"}),
    ("statanim/ui/ticker.py", "CorrelationTicker3D", "show_ci_annotation", {"lo": "ci_lower", "hi": "ci_upper"}),
]


def find(tree, cls, func):
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == cls:
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name == func:
                    return item
    raise SystemExit(f"{cls}.{func} not found")


def main() -> int:
    by_file: dict[str, list] = {}
    for t in TARGETS:
        by_file.setdefault(t[0], []).append(t)
    for rel, items in by_file.items():
        path = ROOT / rel
        src = path.read_text(encoding="utf-8")
        if "renamed_kwargs" in src:
            continue
        tree = ast.parse(src)
        lines = src.split("\n")
        edits = []  # (start_line0, end_line0, mapping, indent)
        for _, cls, func, mapping in items:
            fn = find(tree, cls, func)
            start = fn.lineno - 1
            if fn.decorator_list:
                start = min(d.lineno for d in fn.decorator_list) - 1
            edits.append((fn.lineno - 1, fn.end_lineno, mapping, fn.col_offset, start))
        for def_line, end, mapping, indent, _ in sorted(edits, reverse=True):
            body = "\n".join(lines[def_line:end])
            for new in mapping.values():
                if re.search(rf"\b{new}\b", body):
                    raise SystemExit(f"{rel}: '{new}' already used near line {def_line + 1}; resolve manually")
            for old, new in mapping.items():
                body = re.sub(rf"\b{old}\b", new, body)
            lines[def_line:end] = body.split("\n")
            deco = ", ".join(f'{o}="{n}"' for o, n in mapping.items())
            lines.insert(def_line, " " * indent + f"@renamed_kwargs({deco})")
        text = "\n".join(lines)
        tree = ast.parse(text)
        last = max((n.end_lineno for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))), default=0)
        tl = text.split("\n")
        tl.insert(last, "from statanim.core.compat import renamed_kwargs")
        path.write_text("\n".join(tl), encoding="utf-8")
        print("updated", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
