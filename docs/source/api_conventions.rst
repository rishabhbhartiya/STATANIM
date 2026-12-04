API conventions
===============

These naming rules apply to the whole public API. Older names keep working for now and emit a
``DeprecationWarning`` that names the replacement.

Bounds and ranges
-----------------

=========================================  =====================================  =====================================================
Meaning                                    Parameter names                        Example
=========================================  =====================================  =====================================================
Region / interval along x                  ``x_min``, ``x_max``                   ``shade_region(x_min=-1, x_max=1)``
Span or bracket along a chosen axis        ``start``, ``end`` (+ ``axis``)        ``add_span("ci", start=-1.96, end=1.96)``
Confidence-interval bounds                 ``ci_lower``, ``ci_upper``             ``show_ci_annotation(ci_lower=-0.2, ci_upper=0.6)``
Axis range as a tuple                      ``x_range=(min, max[, step])``         ``FlatAxes(x_range=(0, 10, 2))``
Parametric surfaces                        ``u_range``, ``v_range``               ``Surface(u_range=(0, 1))``
Distribution parameters (maths symbols)    ``a``, ``b``, ``mu``, ``sigma`` ...    ``DiscreteUniformDist(a=1, b=6)``
=========================================  =====================================  =====================================================

Renamed keywords (old names still accepted)
-------------------------------------------

* ``lo`` / ``hi`` and ``x_lo`` / ``x_hi`` are now ``x_min`` / ``x_max`` (``shade_region``, ``shade_between``,
  ``highlight_range``, ``add_rolling_window``, ``StepFunction3D``, ``ShadeRegionConfig``)
* ``lo`` / ``hi`` are now ``start`` / ``end`` (``add_span``, ``add_bracket``)
* ``lo`` / ``hi`` are now ``ci_lower`` / ``ci_upper`` (``show_ci_annotation``)

Class names
-----------

Every public class name has exactly one owner (a test enforces it). Classes that used to share a name were
given distinct names; the old names still import, with a ``DeprecationWarning``.

===============================================  ==================================================================
Old (module)                                     New
===============================================  ==================================================================
``core.colors.StatsTheme``                       ``ColorTheme`` (``core.base.StatsTheme`` is the global registry)
``core.colors.ThemeMode``                        ``ColorThemeMode``
``animations.flip_roll.Coin3D``                  ``SimpleCoin3D``
``animations.flip_roll.Die3D``                   ``SimpleDie3D``
``ui.labels.Ticker3D``                           ``CountingLabel3D``
``ui.labels.LabelConfig``                        ``LabelCardConfig``
``regression.residuals.QQPlot3D``                ``ResidualQQPlot3D``
``regression.regression_plane.PlaneGeometry``    ``RegressionPlaneGeometry``
``axes.grid3d.GridConfig``                       ``FullGridConfig``
``axes.axes3d.GridPlane3D``                      ``AxesGridPlane3D``
``axes.axes3d.AxisLabel3D``                      ``AxisTitle3D``
``scenes.demo_clt.CLTDemo``                      ``CLTDemoScene``
``scenes.demo_hypothesis.HypothesisDemo``        ``HypothesisDemoScene``
``distributions.base_dist.BarConfig``            ``DistBarConfig``
``distributions.cdf_viz.ComparisonConfig``       ``CDFComparisonConfig``
``core.math_utils.CorrelationResult``            ``CorrelationStats``
``core.math_utils.ProbTreeNode``                 ``TreeNodeLayout``
===============================================  ==================================================================

Staged objects
--------------

The newer topic classes (``ANOVA3D``, ``ChiSquareTest3D``, ``HypothesisTestPlot`` ...) put every layer in the group
from the start and hide it with opacity; ``show_*`` methods return the animation that reveals a layer. Because the
layers always belong to the group, ``shift`` / ``scale`` / ``move_to`` keep them aligned. Build anything that uses
``axes.c2p(...)`` *after* the axes have been positioned.
