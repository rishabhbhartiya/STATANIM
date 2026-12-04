Quick API
=========

One-liner videos: each function validates its input, builds a complete scene
and returns a :class:`~statanim.quick.QuickVideo`.

.. code-block:: python

   from statanim import quick

   quick.bayes_update(prior=(1, 1), observations=[(7, 3), (14, 6)]).render("high")
   quick.anova([5, 6, 4, 5], [7, 8, 6, 7], [9, 8, 10, 9], labels=["A", "B", "C"]).render()
   quick.chi_square([[30, 10], [20, 40]], labels=["Yes", "No"], row_labels=["M", "F"]).render()

.. automodule:: statanim.quick
   :members:
   :show-inheritance:
   :member-order: bysource
