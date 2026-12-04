"""One-sample t (or z) test. Pass raw data, or statistic=... (and df=... for t)."""
from statanim import quick

sample = [104.2, 98.7, 110.5, 101.3, 95.9, 108.8, 103.1, 99.4, 106.7, 112.0, 97.5, 105.3, 102.8, 100.9, 107.4]

video = quick.hypothesis_test(sample, mu0=100, test="t", tail="two", alpha=0.05,
                              title="Is the true mean different from 100?")
# z test with known sigma:  quick.hypothesis_test(sample, mu0=100, test="z", sigma=8.0)
# from a statistic only:    quick.hypothesis_test(statistic=2.3, test="t", df=24, tail="right")
