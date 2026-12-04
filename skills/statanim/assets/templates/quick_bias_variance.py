"""Bias-variance trade-off with polynomial fits of sin(2*pi*x) (a synthetic demonstration)."""
from statanim import quick

video = quick.bias_variance(max_degree=11, n_train=14, noise=0.3, title="Bias-variance trade-off")
