"""LaTeX-optional text primitives.

statanim uses ``MathTex`` / ``Tex`` / ``DecimalNumber`` for formulas and live
numbers.  Those need a full LaTeX install (``latex`` + ``dvisvgm``), which is
the single biggest obstacle for new users.

This module exposes drop-in replacements that behave exactly like Manim's when
LaTeX is available and otherwise fall back to Unicode ``Text`` so scenes still
render (formulas look plainer, but nothing crashes).

Controls
--------
* ``STATANIM_NO_LATEX=1``   force the fallback even if LaTeX is installed
* ``STATANIM_NO_LATEX=0``   force LaTeX even if auto-detection says it is missing
* :func:`set_latex_enabled` / :func:`latex_available`  programmatic switch

Example::

    import statanim
    statanim.core.latex.set_latex_enabled(False)
"""

from __future__ import annotations

import os
import re
import shutil
from typing import Optional

from manim import DecimalNumber as _DecimalNumber
from manim import Integer as _Integer
from manim import MathTex as _MathTex
from manim import Tex as _Tex
from manim import Text, VGroup, WHITE

__all__ = [
    "latex_available", "set_latex_enabled", "latex_to_unicode",
    "MathTex", "Tex", "DecimalNumber", "Integer",
]

_override: Optional[bool] = None
_detected: Optional[bool] = None


def set_latex_enabled(flag: Optional[bool]) -> None:
    """Force LaTeX on (``True``), off (``False``) or back to auto-detect (``None``)."""
    global _override
    _override = flag


def latex_available() -> bool:
    """True when formulas should be rendered with real LaTeX."""
    global _detected
    if _override is not None:
        return _override
    env = os.environ.get("STATANIM_NO_LATEX")
    if env is not None and env.strip() != "":
        return env.strip().lower() in ("0", "false", "no")
    if _detected is None:
        _detected = bool(shutil.which("latex") and shutil.which("dvisvgm"))
    return _detected


# ── LaTeX → Unicode (best effort) ──────────────────────────────────────────
_SYMBOLS = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε",
    "varepsilon": "ε", "zeta": "ζ", "eta": "η", "theta": "θ", "iota": "ι",
    "kappa": "κ", "lambda": "λ", "mu": "μ", "nu": "ν", "xi": "ξ", "pi": "π",
    "rho": "ρ", "sigma": "σ", "tau": "τ", "upsilon": "υ", "phi": "φ",
    "varphi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω",
    "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ", "Lambda": "Λ", "Xi": "Ξ",
    "Pi": "Π", "Sigma": "Σ", "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω",
    "cdot": "·", "times": "×", "div": "÷", "pm": "±", "mp": "∓",
    "leq": "≤", "le": "≤", "geq": "≥", "ge": "≥", "neq": "≠", "ne": "≠",
    "approx": "≈", "sim": "∼", "equiv": "≡", "propto": "∝",
    "infty": "∞", "partial": "∂", "nabla": "∇", "sum": "Σ", "prod": "Π",
    "int": "∫", "in": "∈", "notin": "∉", "cap": "∩", "cup": "∪",
    "subset": "⊂", "emptyset": "∅", "forall": "∀", "exists": "∃",
    "to": "→", "rightarrow": "→", "leftarrow": "←", "Rightarrow": "⇒",
    "mid": "|", "ldots": "…", "dots": "…", "cdots": "⋯", "ell": "ℓ",
    "angle": "∠", "degree": "°", "circ": "°", "prime": "′",
}
_SUP = str.maketrans("0123456789+-=()n i", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿ ⁱ")
_SUB = str.maketrans("0123456789+-=()aehijklmnoprstuvx", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ")
_ACCENT = {"bar": "\u0304", "overline": "\u0304", "hat": "\u0302", "tilde": "\u0303", "vec": "\u20d7", "dot": "\u0307"}


def _group(s: str, i: int) -> tuple[str, int]:
    """Return the ``{...}`` group starting at s[i] (or a single char) and the next index."""
    while i < len(s) and s[i] == " ":
        i += 1
    if i >= len(s):
        return "", i
    if s[i] != "{":
        return s[i], i + 1
    depth, j = 0, i
    while j < len(s):
        depth += s[j] == "{"
        depth -= s[j] == "}"
        j += 1
        if depth == 0:
            break
    return s[i + 1:j - 1], j


def latex_to_unicode(tex: str) -> str:
    """Convert a LaTeX math string into a readable Unicode approximation."""
    s = tex
    out: list[str] = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+)", s[i:])
            if m:
                name = m.group(1)
                i += len(m.group(0))
                if name in ("frac", "dfrac", "tfrac"):
                    a, i = _group(s, i)
                    b, i = _group(s, i)
                    a, b = latex_to_unicode(a), latex_to_unicode(b)
                    wrap = lambda t: t if len(t) == 1 or t.isalnum() else f"({t})"
                    out.append(f"{wrap(a)}/{wrap(b)}")
                elif name == "binom":
                    a, i = _group(s, i)
                    b, i = _group(s, i)
                    out.append(f"C({latex_to_unicode(a)},{latex_to_unicode(b)})")
                elif name == "sqrt":
                    a, i = _group(s, i)
                    a = latex_to_unicode(a)
                    out.append("√" + (a if len(a) == 1 else f"({a})"))
                elif name in _ACCENT:
                    a, i = _group(s, i)
                    a = latex_to_unicode(a)
                    out.append((a[:1] + _ACCENT[name] + a[1:]) if a else "")
                elif name in ("mathrm", "text", "textbf", "mathbf", "mathit", "operatorname", "mathcal", "boldsymbol"):
                    a, i = _group(s, i)
                    out.append(latex_to_unicode(a))
                elif name in ("left", "right", "big", "Big", "displaystyle", "limits", "quad", "qquad"):
                    out.append(" " if name in ("quad", "qquad") else "")
                elif name in _SYMBOLS:
                    out.append(_SYMBOLS[name])
                else:  # \log, \sin, \Pr, ... keep the word
                    out.append(name)
                continue
            nxt = s[i + 1:i + 2]
            i += 2
            out.append("\n" if nxt == "\\" else " " if nxt in (",", ";", ":", " ", "!") else nxt)
            continue
        if c in "^_":
            a, i2 = _group(s, i + 1)
            a = latex_to_unicode(a)
            table = _SUP if c == "^" else _SUB
            conv = a.translate(table)
            out.append(conv if all(ch in table.values() or ch in "⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉" or ord(ch) > 127
                                   for ch in conv) else (c + a if len(a) == 1 else f"{c}({a})"))
            i = i2
            continue
        if c in "{}&$":
            i += 1
            continue
        out.append(c)
        i += 1
    return "".join(out).replace("-", "−").strip()


# ── MathTex / Tex ──────────────────────────────────────────────────────────
_TEX_ONLY_KWARGS = (
    "tex_environment", "tex_template", "substrings_to_isolate", "tex_to_color_map",
    "arg_separator", "isolate", "should_center", "stroke_width",
)


def _fallback(strings, **kwargs):
    kwargs = {k: v for k, v in kwargs.items() if k not in _TEX_ONLY_KWARGS}
    kwargs.setdefault("font_size", 36)
    raw = "".join(strings)
    text = Text(latex_to_unicode(raw) or " ", **kwargs)
    text.tex_string = raw  # keep the API surface of MathTex
    return text


class MathTex(_MathTex):
    """``manim.MathTex`` that degrades to Unicode ``Text`` when LaTeX is missing."""

    def __new__(cls, *tex_strings, **kwargs):
        if latex_available():
            return super().__new__(cls)
        return _fallback(tex_strings, **kwargs)


class Tex(_Tex):
    """``manim.Tex`` that degrades to ``Text`` when LaTeX is missing."""

    def __new__(cls, *tex_strings, **kwargs):
        if latex_available():
            return super().__new__(cls)
        return _fallback(tex_strings, **kwargs)


# ── DecimalNumber / Integer ────────────────────────────────────────────────
class _PlainNumber(VGroup):
    """Text-based stand-in for ``DecimalNumber`` (supports ``set_value``/updaters)."""

    def __init__(self, number=0, num_decimal_places=2, include_sign=False,
                 font_size=36, color=WHITE, group_with_commas=True, unit=None,
                 **kwargs):
        super().__init__()
        self._places = int(num_decimal_places)
        self._sign = include_sign
        self._commas = group_with_commas
        self._unit = unit
        self._font_size = font_size
        self._rgb_color = color
        self.number = float(number)
        self._rebuild(center=None)

    def _fmt(self) -> str:
        spec = f"{'+' if self._sign else ''}{',' if self._commas else ''}.{self._places}f"
        s = format(self.number, spec).replace("-", "−")
        return s + (self._unit or "")

    def _rebuild(self, center):
        text = Text(self._fmt(), font_size=self._font_size, color=self._rgb_color)
        self.submobjects = []
        self.add(text)
        if center is not None:
            self.move_to(center)

    def set_value(self, number):
        center = self.get_center()
        self.number = float(number)
        self._rebuild(center)
        return self

    def get_value(self):
        return self.number


class DecimalNumber(_DecimalNumber):
    """``manim.DecimalNumber`` that falls back to a ``Text`` based number."""

    def __new__(cls, *args, **kwargs):
        if latex_available():
            return super().__new__(cls)
        return _PlainNumber(*args, **kwargs)


class Integer(_Integer):
    """``manim.Integer`` that falls back to a ``Text`` based number."""

    def __new__(cls, number=0, **kwargs):
        if latex_available():
            return super().__new__(cls)
        kwargs.setdefault("num_decimal_places", 0)
        return _PlainNumber(number, **kwargs)
