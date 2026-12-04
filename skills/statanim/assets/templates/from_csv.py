"""Read the user's CSV (uploaded files are in /mnt/user-data/uploads) and animate it."""
import csv

from statanim import quick

path = "/mnt/user-data/uploads/data.csv"        # adjust; the CSV needs columns `group` and `value`
groups = {}
with open(path, newline="") as f:
    for row in csv.DictReader(f):
        groups.setdefault(row["group"], []).append(float(row["value"]))

video = quick.anova(*groups.values(), labels=list(groups), title="Group comparison")
