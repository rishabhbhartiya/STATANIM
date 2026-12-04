"""Chi-square test. 1-D counts = goodness of fit; 2-D table = test of independence."""
from statanim import quick

# goodness of fit (equal expected counts unless `expected=` is given as counts or probabilities)
video = quick.chi_square([18, 22, 20, 25, 15, 40], labels=list("ABCDEF"), title="Is the die fair?")

# independence (uncomment):
# video = quick.chi_square([[30, 10, 12], [20, 40, 25]], labels=["Red", "Green", "Blue"],
#                          row_labels=["Men", "Women"], title="Is colour preference related to gender?")
