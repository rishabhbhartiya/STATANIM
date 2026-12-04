"""Bayes' theorem with natural frequencies: "out of 1000 people ..."."""

from __future__ import annotations

from typing import Optional

import numpy as np
from manim import Animation, Circle, DOWN, Dot, LEFT, LaggedStart, RIGHT, UP, Text, VGroup

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import PALETTE, StagedGroup, as_manim, reveal_layer

__all__ = ["NaturalFrequencyGrid", "suggest_population"]


def suggest_population(prevalence: float, sensitivity: float, false_positive_rate: float,
                       candidates=(1000, 2000, 4000, 5000, 8000, 10000), tolerance: float = 0.003) -> int:
    """Smallest candidate population whose rounded counts reproduce Bayes' formula to within ``tolerance``."""
    num = prevalence * sensitivity
    exact = num / (num + (1 - prevalence) * false_positive_rate)
    best, best_err = candidates[-1], float("inf")
    for n in candidates:
        sick = max(1, round(n * prevalence))
        tp = round(sick * sensitivity)
        fp = round((n - sick) * false_positive_rate)
        err = abs(tp / (tp + fp) - exact) if tp + fp else float("inf")
        if err <= tolerance:
            return int(n)
        if err < best_err:
            best, best_err = n, err
    return int(best)


class NaturalFrequencyGrid(StagedGroup):
    """A grid of dots (one per person) that makes P(condition | positive test) tangible.

    >>> g = NaturalFrequencyGrid(prevalence=0.01, sensitivity=0.9, false_positive_rate=0.09)
    >>> scene.play(FadeIn(g))
    >>> for step in (g.show_population, g.show_condition, g.show_test, g.show_posterior):
    ...     scene.play(step())

    ``posterior_frequency`` = TP / (TP + FP) from the counts shown; ``posterior_exact`` is Bayes' formula.
    The counts are rounded to whole people, so with a rare condition a small ``population`` can make the two
    differ noticeably (1 in 200 with 1000 people gives 11.1% instead of 10.7%); use :func:`suggest_population`
    (``quick.bayes_theorem`` does it automatically) to pick a population where they agree.
    Works in ``Scene`` and ``ThreeDScene``; no LaTeX required.
    """

    def __init__(
        self,
        prevalence: float = 0.01,
        sensitivity: float = 0.9,
        false_positive_rate: float = 0.09,
        population: int = 1000,
        columns: Optional[int] = None,
        width: float = 7.2,
        seed: int = 3,
        condition: str = "sick",
        theme: Optional[ColorTheme] = None,
    ) -> None:
        super().__init__()
        for name, v in (("prevalence", prevalence), ("sensitivity", sensitivity), ("false_positive_rate", false_positive_rate)):
            if not 0 < v < 1:
                raise ValueError(f"{name} must be strictly between 0 and 1")
        if population < 50:
            raise ValueError("population must be at least 50")
        if columns is None:                      # keeps the grid about 16:10 (1000 people -> 40 columns)
            columns = max(10, int(round(np.sqrt(population * 1.6))))
        if columns < 5:
            raise ValueError("columns must be at least 5")
        self.theme = theme or DARK_THEME
        self.population, self.condition = int(population), condition
        self.n_sick = max(1, int(round(population * prevalence)))
        self.tp = int(round(self.n_sick * sensitivity))
        self.fn = self.n_sick - self.tp
        self.n_healthy = self.population - self.n_sick
        self.fp = int(round(self.n_healthy * false_positive_rate))
        self.tn = self.n_healthy - self.fp
        self.posterior_frequency = self.tp / (self.tp + self.fp) if (self.tp + self.fp) else float("nan")
        num = prevalence * sensitivity
        self.posterior_exact = num / (num + (1 - prevalence) * false_positive_rate)

        rows = int(np.ceil(population / columns))
        cell = width / columns
        r = cell * 0.36
        origin = np.array([-width / 2 + cell / 2, (rows - 1) * cell / 2, 0.0])
        pos = [origin + np.array([(i % columns) * cell, -(i // columns) * cell, 0.0]) for i in range(population)]
        rng = np.random.default_rng(seed)
        order = rng.permutation(population)
        sick_idx = order[: self.n_sick]
        healthy_idx = order[self.n_sick:]
        tp_idx = rng.permutation(sick_idx)[: self.tp]
        fp_idx = rng.permutation(healthy_idx)[: self.fp]

        base_col = as_manim("#6B7280")
        self.population_layer = VGroup(*[Dot(p, radius=r, color=base_col).set_opacity(0.55) for p in pos])
        big = 1.25 if population <= 1500 else 2.4         # keep the few 'sick' dots visible in large grids
        self.condition_layer = VGroup(*[Dot(pos[i], radius=r * big, color=as_manim(PALETTE[1])) for i in sick_idx])
        ring = lambda i, c: Circle(radius=r * (1.9 if population <= 1500 else 2.8), stroke_color=as_manim(c), stroke_width=2.2, fill_opacity=0).move_to(pos[i])
        self.test_layer = VGroup(*[ring(i, PALETTE[3]) for i in list(tp_idx) + list(fp_idx)])

        font = 20
        cond = condition
        self.condition_text = VGroup(
            Text(f"{self.population} people", font_size=font + 2, color=as_manim("#FFFFFF")),
            Text(f"{self.n_sick} {cond}", font_size=font, color=as_manim(PALETTE[1])),
            Text(f"{self.n_healthy} not {cond}", font_size=font, color=as_manim("#9CA3AF"))).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        self.test_text = VGroup(
            Text(f"{self.tp} of the {self.n_sick} {cond} test positive", font_size=font - 2, color=as_manim(PALETTE[3])),
            Text(f"{self.fp} of the {self.n_healthy} healthy test positive", font_size=font - 2, color=as_manim(PALETTE[3]))).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        self.posterior_text = VGroup(
            Text(f"P({cond} | positive)", font_size=font, color=as_manim("#9CA3AF")),
            Text(f"= {self.tp} / ({self.tp} + {self.fp})", font_size=font + 2, color=as_manim("#FFFFFF")),
            Text(f"= {self.posterior_frequency * 100:.1f}%", font_size=font + 8, color=as_manim("#2DD4A7"))).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        panel = VGroup(self.condition_text, self.test_text, self.posterior_text).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        panel.next_to(self.population_layer, RIGHT, buff=0.7).align_to(self.population_layer, UP)
        self.add(self.population_layer)
        self._finish(self.condition_layer, self.test_layer, self.condition_text, self.test_text, self.posterior_text)
        from statanim.core.flat import hide_layer
        hide_layer(self.population_layer)
        self._layers.insert(0, self.population_layer)

    def show_population(self, run_time: float = 1.5) -> Animation:
        return reveal_layer(self.population_layer, run_time)

    def show_condition(self, run_time: float = 1.5) -> Animation:
        """Colour the people who actually have the condition (the prevalence)."""
        return LaggedStart(reveal_layer(self.condition_layer, run_time), reveal_layer(self.condition_text, 0.8), lag_ratio=0.3,
                           run_time=run_time + 0.6)

    def show_test(self, run_time: float = 1.5) -> Animation:
        """Ring everyone who tests positive: true positives and false positives."""
        return LaggedStart(reveal_layer(self.test_layer, run_time), reveal_layer(self.test_text, 0.8), lag_ratio=0.3,
                           run_time=run_time + 0.6)

    def show_posterior(self, run_time: float = 1.2) -> Animation:
        return reveal_layer(self.posterior_text, run_time)
