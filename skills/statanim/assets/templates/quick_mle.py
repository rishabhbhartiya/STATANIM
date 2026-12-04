"""Maximum likelihood estimation. model: normal (estimates the mean) | exponential (estimates the rate)."""
from statanim import quick

data = [4.1, 5.3, 6.2, 4.8, 5.9, 5.1, 4.4, 6.0, 5.6, 4.9]

video = quick.mle(data, model="normal", title="Which mean makes the data most likely?")
