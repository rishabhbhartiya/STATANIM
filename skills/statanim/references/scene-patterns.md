# Custom scenes

Use a custom `Scene` when you need several topics in one video, your own captions, or a different order of steps.
Render it with `python scripts/render.py my_scene.py --scene MyScene` (the `--scene` flag is optional when the
file has one Scene class).

## The staged-object pattern

Every topic class puts all of its layers into the group from the start, hidden. A `show_*` method returns the
animation that reveals one layer:

```python
from manim import *
from statanim import ANOVA3D

class Demo(Scene):
    def construct(self):
        a = ANOVA3D([g1, g2, g3], labels=["A", "B", "C"])
        self.add(a)                      # axes are visible, the rest is hidden
        self.play(a.show_points())
        self.play(a.show_group_means())
        self.play(a.show_result())
```

- `self.add(obj)` (not `FadeIn`) is the normal way to start; `FadeIn(obj)` would fade the axes only.
- `obj.show_all()` reveals everything instantly: use it for a still frame or to skip an explanation.
- Because the layers always belong to the group, `obj.scale(0.9).shift(UP * 0.3)` or `move_to(...)` keeps them
  aligned. Do the transform before playing the steps.
- The `animate_*` methods (`MLE3D.animate_theta`, `ROCCurve.animate_threshold`, `BiasVarianceTradeoff.animate_degree`)
  and `show_means` / `show_simulation` are longer animations driven by a parameter; give them 4-9 s (`run_time=`).

## Titles and captions

```python
title = Text("Do the drugs differ?", font_size=34).to_edge(UP, buff=0.3)
cap = Text("Between-group spread", font_size=26).to_edge(DOWN, buff=0.35)
self.play(FadeIn(title), run_time=0.6)
self.play(step(), FadeIn(cap))             # later: Transform(cap, Text("next caption", font_size=26).to_edge(DOWN, buff=0.35))
```

Use `Text` (never `MathTex` unless LaTeX is installed and `--latex` is used). Unicode works: `mu`, `sigma`, `chi-square`
symbols such as "χ²", "σ²", "≠". Content is about 6 units tall; with a title shrink the object with `scale(0.9)`
and `shift(DOWN * 0.3)` (this is what `quick` does).

## Combining topics

Build the first object, play its steps, then `self.play(FadeOut(obj), FadeOut(caption))` and build the next one
(see `assets/templates/custom_story.py`). Keep each object in its own variable so you can remove it.

## 3-D classes

`NormalCurve3D` and the older classes in `statanim.distributions`, `statanim.charts`, `statanim.axes` live in 3-D
space: use `ThreeDScene` and `self.set_camera_orientation(phi=70 * DEGREES, theta=-45 * DEGREES)`. The newer topic
classes in `topics.md` are flat and work in `Scene`. For the older classes see the repository README
(https://github.com/rishabhbhartiya/STATANIM) and `docs/reference/API_REFERENCE.md` there.

## Rules that save debugging time

- Anything that uses `axes.c2p(...)` must be built after the axes have been moved to their final place; the topic
  classes already do this, but your own helper mobjects must too.
- Do not name your own attributes `points`, `submobjects` or `color` on a Manim group: they clash with Manim internals.
- Staged layers are hidden with opacity, so `FadeIn(obj.some_layer)` does nothing useful; use the `show_*` methods.
- Reuse `from statanim import ...`: every public class is available at the top level (`import statanim; dir(statanim)`).
