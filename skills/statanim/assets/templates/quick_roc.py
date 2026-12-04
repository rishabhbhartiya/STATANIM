"""ROC curve / AUC. y_true is 0/1 (1 = positive class); a higher score means more positive."""
import numpy as np
from statanim import quick

rng = np.random.default_rng(0)
y_true = np.r_[np.zeros(200), np.ones(150)].astype(int)
scores = np.r_[rng.normal(0, 1, 200), rng.normal(1.2, 1, 150)]       # replace with the model's scores

video = quick.roc(y_true, scores, title="How well does the score separate the classes?")
