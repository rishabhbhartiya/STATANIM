"""Monty Hall simulation: stay wins ~1/3, switch wins ~2/3."""
from statanim import quick

video = quick.monty_hall(trials=1000, title="The Monty Hall problem")
