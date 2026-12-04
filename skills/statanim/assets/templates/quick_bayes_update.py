"""Bayesian updating (Beta prior, binomial data). observations = (successes, failures) batches."""
from statanim import quick

video = quick.bayes_update(prior=(1, 1),                     # (1, 1) = uniform: no initial opinion
                           observations=[(7, 3), (14, 6)],   # each batch updates the previous posterior
                           title="Updating our belief about a coin")   # y_max is chosen automatically
