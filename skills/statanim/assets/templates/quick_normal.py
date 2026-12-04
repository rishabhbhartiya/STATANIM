"""Normal curve with a shaded probability. This class is 3-D, so it renders as a ThreeDScene."""
from statanim import quick

video = quick.normal(mu=0, sigma=1, shade=(-1, 1), title="68% of values lie within one sd")
