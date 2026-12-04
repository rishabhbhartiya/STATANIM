Getting Started
===============

Installation
------------

.. code-block:: bash

   pip install statanim

Or install the development version:

.. code-block:: bash

   git clone https://github.com/rishabhbhartiya/statanim.git
   cd statanim
   pip install -e ".[dev]"

statanim installs Manim for you; you only need FFmpeg and the Cairo/Pango
libraries that Manim itself requires.

LaTeX (optional)
----------------

With LaTeX installed, formulas are typeset. Without it, statanim falls back to
plain Unicode text (``σ²``, ``μ₀``, ``(a+b)/2``) and every scene still renders.

.. code-block:: bash

   STATANIM_NO_LATEX=1 manim -ql scene.py MyScene   # force the fallback
   STATANIM_NO_LATEX=0 manim -ql scene.py MyScene   # force LaTeX

In code::

   from statanim.core.latex import set_latex_enabled
   set_latex_enabled(False)

Basic Usage
-----------

Everything public is importable from the top level::

   from manim import *
   from statanim import NormalCurve3D, Deck3D, ProbabilityTree3D, DARK_THEME

or ``from statanim import *``. Deep imports such as
``from statanim.distributions.normal3d import NormalCurve3D`` keep working.

Most statanim objects live in 3D space, so build scenes on ``ThreeDScene`` and
set the camera orientation::

   class Demo(ThreeDScene):
       def construct(self):
           self.set_camera_orientation(phi=70 * DEGREES, theta=-45 * DEGREES)
           curve = NormalCurve3D(mu=0, sigma=1)
           self.play(Create(curve))

See :doc:`examples` for complete scenes.
