"""Bayes' theorem with natural frequencies ("out of N people"). Leave `population` unset: it is chosen so that the
whole-number counts match Bayes' formula (rare conditions need more than 1000 people)."""
from statanim import quick

video = quick.bayes_theorem(prevalence=0.01, sensitivity=0.90, false_positive_rate=0.09,
                            condition="sick",
                            title="A positive test: how worried should you be?")
