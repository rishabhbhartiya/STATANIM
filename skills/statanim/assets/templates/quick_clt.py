"""Central Limit Theorem. population: exponential | uniform | skewed | bimodal. n may be a list."""
from statanim import quick

video = quick.clt("skewed", n=[2, 10, 50], trials=600, title="Averages become normal")
