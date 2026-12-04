"""2-D PCA. data must be an (n, 2) array / list of [x, y] pairs."""
import numpy as np
from statanim import quick

rng = np.random.default_rng(0)
points = rng.multivariate_normal([2, 1], [[3, 2], [2, 2]], 120)     # replace with the user's (n, 2) data

video = quick.pca(points, title="Principal components")
