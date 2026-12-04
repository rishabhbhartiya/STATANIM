Core
====

The ``statanim.core`` package contains the shared framework primitives used
throughout StatAnim: base visualization objects, themes and materials,
statistical computation helpers, and TeX/formula utilities.

Core Architecture
-----------------

The central visualization hierarchy is rooted in ``StatsObject3D``.

.. inheritance-diagram:: statanim.core.base.StatsObject3D
   :include-subclasses:
   :parts: 3
   :caption: StatsObject3D inheritance hierarchy

Base Framework
--------------

.. automodule:: statanim.core.base
   :members:
   :show-inheritance:
   :member-order: bysource

Colors and Themes
-----------------

.. automodule:: statanim.core.colors
   :members:
   :show-inheritance:
   :member-order: bysource

Statistical Mathematics
-----------------------

.. automodule:: statanim.core.math_utils
   :members:
   :show-inheritance:
   :member-order: bysource

TeX and Formula Utilities
-------------------------

.. automodule:: statanim.core.tex_utils
   :members:
   :show-inheritance:
   :member-order: bysource

Flat axes (LaTeX-free)
----------------------

.. automodule:: statanim.core.flat
   :members:
   :show-inheritance:
   :member-order: bysource

LaTeX-optional text
-------------------

.. automodule:: statanim.core.latex
   :members:
   :show-inheritance:
   :member-order: bysource
