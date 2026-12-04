Examples
========

Every scene below ships in the repository's ``examples/`` folder. Render one with::

   manim -ql examples/card_probability.py SampleSpaceScene

(``-ql`` = quick, low quality; use ``-qh`` for the final video.) LaTeX is optional:
without it statanim falls back to plain Unicode text, see :doc:`getting_started`.

Minimal scenes
--------------

Normal distribution
~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   from manim import *
   from statanim import NormalCurve3D

   class NormalDemo(ThreeDScene):
       def construct(self):
           self.set_camera_orientation(phi=70 * DEGREES, theta=-45 * DEGREES)
           curve = NormalCurve3D(mu=0, sigma=1)
           self.play(Create(curve))
           self.play(FadeIn(curve.shade_region(x_min=-1, x_max=1, scene=self)))
           self.wait(2)

.. note::

   ``NormalCurve3D`` lives in 3D space, so use a ``ThreeDScene`` and set the
   camera orientation. In a plain ``Scene`` it collapses into a flat line.

Playing cards
~~~~~~~~~~~~~

.. code-block:: python

   from manim import *
   from statanim import Deck3D, CardFacing, standard_deck

   class CardDraw(Scene):
       def construct(self):
           deck = Deck3D(cards=standard_deck(shuffle=True, seed=0),
                         initial_facing=CardFacing.FACE_DOWN)
           deck.move_to(LEFT * 3)
           self.play(FadeIn(deck))
           self.play(deck.deal_one(target=RIGHT * 2, flip=True))
           self.wait(2)

Gallery
-------

Sample space and events with a card deck
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/SampleSpaceScene.gif
   :alt: SampleSpaceScene
   :width: 90%

.. literalinclude:: ../../examples/card_probability.py
   :language: python
   :pyobject: SampleSpaceScene
   :caption: examples/card_probability.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/card_probability.py>`_.

Classical probability: favourable over total outcomes
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/ClassicalProbabilityScene.gif
   :alt: ClassicalProbabilityScene
   :width: 90%

.. literalinclude:: ../../examples/classical_probability.py
   :language: python
   :pyobject: ClassicalProbabilityScene
   :caption: examples/classical_probability.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/classical_probability.py>`_.

Conditional probability, P(A | B)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/ConditionalProbabilityScene.gif
   :alt: ConditionalProbabilityScene
   :width: 90%

.. literalinclude:: ../../examples/conditional_probability.py
   :language: python
   :pyobject: ConditionalProbabilityScene
   :caption: examples/conditional_probability.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/conditional_probability.py>`_.

Hypergeometric distribution: sampling without replacement
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/HypergeometricScene.gif
   :alt: HypergeometricScene
   :width: 90%

.. literalinclude:: ../../examples/hypergeometricscene.py
   :language: python
   :pyobject: HypergeometricScene
   :caption: examples/hypergeometricscene.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/hypergeometricscene.py>`_.

The birthday paradox
~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/BirthdayParadoxScene.gif
   :alt: BirthdayParadoxScene
   :width: 90%

.. literalinclude:: ../../examples/birthdayparadox_scene.py
   :language: python
   :pyobject: BirthdayParadoxScene
   :caption: examples/birthdayparadox_scene.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/birthdayparadox_scene.py>`_.

Newer topics (flat classes, no LaTeX needed)
--------------------------------------------

The same scenes in one line: :doc:`api/quick`.

Bayesian updating: Beta prior to posterior
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/BayesScene.gif
   :alt: BayesScene
   :width: 90%

.. literalinclude:: ../../examples/topics_quickstart.py
   :language: python
   :pyobject: BayesScene
   :caption: examples/topics_quickstart.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_quickstart.py>`_.

One-way ANOVA with Tukey HSD
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/AnovaScene.gif
   :alt: AnovaScene
   :width: 90%

.. literalinclude:: ../../examples/topics_quickstart.py
   :language: python
   :pyobject: AnovaScene
   :caption: examples/topics_quickstart.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_quickstart.py>`_.

Chi-square goodness of fit
~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/ChiSquareScene.gif
   :alt: ChiSquareScene
   :width: 90%

.. literalinclude:: ../../examples/topics_quickstart.py
   :language: python
   :pyobject: ChiSquareScene
   :caption: examples/topics_quickstart.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_quickstart.py>`_.

Chi-square test of independence
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/ChiSquareTableScene.gif
   :alt: ChiSquareTableScene
   :width: 90%

.. literalinclude:: ../../examples/topics_quickstart.py
   :language: python
   :pyobject: ChiSquareTableScene
   :caption: examples/topics_quickstart.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_quickstart.py>`_.

Maximum likelihood estimation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/MLEScene.gif
   :alt: MLEScene
   :width: 90%

.. literalinclude:: ../../examples/topics_quickstart.py
   :language: python
   :pyobject: MLEScene
   :caption: examples/topics_quickstart.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_quickstart.py>`_.

Simpson's paradox
~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/SimpsonScene.gif
   :alt: SimpsonScene
   :width: 90%

.. literalinclude:: ../../examples/topics_quickstart.py
   :language: python
   :pyobject: SimpsonScene
   :caption: examples/topics_quickstart.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_quickstart.py>`_.

One-sample t test
~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/HypothesisScene.gif
   :alt: HypothesisScene
   :width: 90%

.. literalinclude:: ../../examples/topics_more.py
   :language: python
   :pyobject: HypothesisScene
   :caption: examples/topics_more.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_more.py>`_.

Central Limit Theorem
~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/CLTScene.gif
   :alt: CLTScene
   :width: 90%

.. literalinclude:: ../../examples/topics_more.py
   :language: python
   :pyobject: CLTScene
   :caption: examples/topics_more.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_more.py>`_.

Bayes' theorem with natural frequencies
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/NaturalFrequencyScene.gif
   :alt: NaturalFrequencyScene
   :width: 90%

.. literalinclude:: ../../examples/topics_more.py
   :language: python
   :pyobject: NaturalFrequencyScene
   :caption: examples/topics_more.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_more.py>`_.

Principal component analysis
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/PCAScene.gif
   :alt: PCAScene
   :width: 90%

.. literalinclude:: ../../examples/topics_more.py
   :language: python
   :pyobject: PCAScene
   :caption: examples/topics_more.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_more.py>`_.

Bias–variance trade-off
~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/BiasVarianceScene.gif
   :alt: BiasVarianceScene
   :width: 90%

.. literalinclude:: ../../examples/topics_more.py
   :language: python
   :pyobject: BiasVarianceScene
   :caption: examples/topics_more.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_more.py>`_.

ROC curve and AUC
~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/ROCScene.gif
   :alt: ROCScene
   :width: 90%

.. literalinclude:: ../../examples/topics_more.py
   :language: python
   :pyobject: ROCScene
   :caption: examples/topics_more.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_more.py>`_.

Monty Hall
~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/MontyHallScene.gif
   :alt: MontyHallScene
   :width: 90%

.. literalinclude:: ../../examples/topics_more.py
   :language: python
   :pyobject: MontyHallScene
   :caption: examples/topics_more.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_more.py>`_.

Time series: ACF, PACF and forecast
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: https://raw.githubusercontent.com/rishabhbhartiya/STATANIM/main/videos/TimeSeriesScene.gif
   :alt: TimeSeriesScene
   :width: 90%

.. literalinclude:: ../../examples/topics_more.py
   :language: python
   :pyobject: TimeSeriesScene
   :caption: examples/topics_more.py

`Full source on GitHub <https://github.com/rishabhbhartiya/STATANIM/blob/main/examples/topics_more.py>`_.

