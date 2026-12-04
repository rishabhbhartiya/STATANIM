"""Series, ACF, PACF and an AR forecast. series=None simulates AR(1) with phi=0.7."""
from statanim import quick

video = quick.time_series(series=None, phi=(0.7,), n=200, d=0, forecast_steps=30, title="Autocorrelation and forecast")
# own data:  quick.time_series(series=my_list_of_numbers, d=1)     # d=1 differences a trending series first
