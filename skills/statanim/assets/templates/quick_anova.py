"""One-way ANOVA video. Replace the numbers with the user's data (one list per group)."""
from statanim import quick

control = [5.1, 4.8, 5.6, 5.0, 4.4, 5.3, 4.9, 5.2]
drug_a = [6.0, 6.4, 5.8, 6.9, 6.1, 5.7, 6.5, 6.2]
drug_b = [7.9, 8.4, 7.5, 8.8, 8.1, 7.7, 8.3, 8.0]

video = quick.anova(control, drug_a, drug_b,
                    labels=["Control", "Drug A", "Drug B"],
                    y_label="response",
                    title="Do the three groups have the same mean?")   # post_hoc=True adds Tukey HSD for 3+ groups
