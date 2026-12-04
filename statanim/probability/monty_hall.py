"""Monty Hall: simulate staying vs switching and watch the win rates converge to 1/3 and 2/3."""

from __future__ import annotations

from typing import Optional

import numpy as np
from manim import (
    Animation, DOWN, DashedLine, LEFT, ORIGIN, RIGHT, UP, RoundedRectangle, Text, UpdateFromAlphaFunc, VGroup, VMobject,
)

from statanim.core.colors import DARK_THEME, ColorTheme
from statanim.core.flat import PALETTE, FlatAxes, StagedGroup, as_manim, hide_layer, reveal_layer, show_layer

__all__ = ["MontyHallSimulation"]


class MontyHallSimulation(StagedGroup):
    """Doors on the left, cumulative win rate of *stay* vs *switch* on the right.

    The simulation plays the real game: random car, random pick, the host opens a goat door that
    is neither the pick nor the car, then the player stays or switches to the remaining door.

    >>> m = MontyHallSimulation(trials=1000)
    >>> scene.play(FadeIn(m)); scene.play(m.show_doors()); scene.play(m.show_theory())
    >>> scene.play(m.show_simulation(run_time=8)); scene.play(m.show_result())
    """

    def __init__(self, trials: int = 1000, seed: int = 1, theme: Optional[ColorTheme] = None) -> None:
        super().__init__()
        if trials < 20:
            raise ValueError("trials must be >= 20")
        self.theme = theme or DARK_THEME
        self.trials = int(trials)
        rng = np.random.default_rng(seed)
        stay = np.zeros(self.trials, dtype=bool)
        switch = np.zeros(self.trials, dtype=bool)
        for t in range(self.trials):
            car, pick = rng.integers(0, 3), rng.integers(0, 3)
            opened = rng.choice([d for d in range(3) if d != pick and d != car])
            other = next(d for d in range(3) if d != pick and d != opened)
            stay[t], switch[t] = pick == car, other == car
        n = np.arange(1, self.trials + 1)
        self.stay_curve, self.switch_curve = np.cumsum(stay) / n, np.cumsum(switch) / n
        self.stay_rate, self.switch_rate = float(self.stay_curve[-1]), float(self.switch_curve[-1])

        # doors
        doors = VGroup()
        for i in range(3):
            door = RoundedRectangle(corner_radius=0.08, width=1.05, height=1.7, stroke_width=3,
                                    stroke_color=as_manim(PALETTE[3] if i == 0 else "#9CA3AF"),
                                    fill_color=as_manim("#1F2937" if i != 2 else "#111827"), fill_opacity=1)
            label = Text(["1", "?", "GOAT"][i], font_size=34 if i < 2 else 20, color=as_manim("#FFFFFF" if i < 2 else "#FF7A59"))
            sub = Text(["your pick", "", "host opens"][i], font_size=14, color=as_manim(PALETTE[3] if i == 0 else "#9CA3AF"))
            doors.add(VGroup(door, label, sub.next_to(door, DOWN, buff=0.12)))
            label.move_to(door)
        doors.arrange(RIGHT, buff=0.35)
        caption = Text("switch to door 2?", font_size=22, color=as_manim(self.theme.title)).next_to(doors, DOWN, buff=0.6)
        self.doors_layer = VGroup(doors, caption)
        self.doors_layer.shift(LEFT * 4.2)

        # chart
        self.axes = FlatAxes((0, self.trials, self.trials / 4), (0, 1, 0.25), 6.4, 3.9, self.theme, x_label="games played",
                             y_label="win rate", x_decimals=0, y_decimals=2, grid=False, tick_font_size=13, label_font_size=17)
        self.axes.shift(RIGHT * 2.4)
        th = VGroup()
        for v, lab, col in ((1 / 3, "1/3", PALETTE[1]), (2 / 3, "2/3", PALETTE[0])):
            th.add(DashedLine(self.axes.c2p(0, v), self.axes.c2p(self.trials, v), color=as_manim(col), dash_length=0.1, stroke_width=2),
                   Text(lab, font_size=18, color=as_manim(col)).next_to(self.axes.c2p(self.trials, v), RIGHT, buff=0.1))
        self.theory_layer = th
        self.stay_line = VMobject(color=as_manim(PALETTE[1]), stroke_width=4)
        self.switch_line = VMobject(color=as_manim(PALETTE[0]), stroke_width=4)
        legend = VGroup(Text("switch", font_size=18, color=as_manim(PALETTE[0])), Text("stay", font_size=18, color=as_manim(PALETTE[1]))
                        ).arrange(RIGHT, buff=0.4).next_to(self.axes, UP, buff=0.12)
        self.sim_layer = VGroup(self.stay_line, self.switch_line, legend)
        self.result_layer = VGroup(
            Text(f"stay {self.stay_rate * 100:.1f}%", font_size=24, color=as_manim(PALETTE[1])),
            Text(f"switch {self.switch_rate * 100:.1f}%", font_size=24, color=as_manim(PALETTE[0]))).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        self.result_layer.next_to(self.doors_layer, DOWN, buff=0.7)
        self.add(self.axes)
        self._finish(self.doors_layer, self.theory_layer, self.sim_layer, self.result_layer)
        self._sim_hidden = True
        self._draw(self.trials)

    def _draw(self, k: int) -> None:
        k = max(2, int(k))
        idx = np.unique(np.linspace(1, k, min(k, 320)).astype(int))
        for line, curve in ((self.stay_line, self.stay_curve), (self.switch_line, self.switch_curve)):
            line.set_points_as_corners([self.axes.c2p(int(i), float(curve[i - 1])) for i in idx])

    def show_doors(self, run_time: float = 1.2) -> Animation:
        return reveal_layer(self.doors_layer, run_time)

    def show_theory(self, run_time: float = 1.0) -> Animation:
        """The theoretical win rates: staying wins 1/3 of the time, switching 2/3."""
        return reveal_layer(self.theory_layer, run_time)

    def show_simulation(self, run_time: float = 6.0) -> Animation:
        def _upd(_m, alpha):
            show_layer(self.sim_layer)
            self._draw(int(round(alpha * self.trials)) or 2)
        return UpdateFromAlphaFunc(self, _upd, run_time=run_time, rate_func=lambda t: t ** 1.5)

    def show_result(self, run_time: float = 1.0) -> Animation:
        return reveal_layer(self.result_layer, run_time)
