#!/usr/bin/env python3
"""Print what is available for rendering statanim videos (run this first when something fails)."""
import importlib
import shutil
import sys

print(f"python      {sys.version.split()[0]}")
for mod in ("manim", "statanim", "numpy", "scipy"):
    try:
        m = importlib.import_module(mod)
        print(f"{mod:<11} {getattr(m, '__version__', 'ok')}")
    except Exception as exc:
        print(f"{mod:<11} MISSING ({type(exc).__name__}) -> run: bash scripts/setup.sh")
try:
    from statanim import quick  # noqa: F401
    print("quick API   yes")
except Exception:
    print("quick API   NO  -> installed statanim is too old; run: bash scripts/setup.sh")
for tool in ("ffmpeg", "latex", "dvisvgm"):
    print(f"{tool:<11} {'found' if shutil.which(tool) else 'not found'}")
try:
    from statanim.core.latex import latex_available
    print(f"formulas    {'real LaTeX' if latex_available() else 'Unicode text fallback (fine; no LaTeX needed)'}")
except Exception:
    pass
