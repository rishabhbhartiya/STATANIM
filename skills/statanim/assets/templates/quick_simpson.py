"""Simpson's paradox. groups = list of (x_values, y_values). Omit `groups` for the textbook example."""
from statanim import quick

video = quick.simpson(x_label="hours of exercise", y_label="health score", title="Simpson's paradox")
# own data: quick.simpson([(x_a, y_a), (x_b, y_b), (x_c, y_c)], labels=["A", "B", "C"])
