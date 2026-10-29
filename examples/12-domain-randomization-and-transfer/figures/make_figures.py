"""Module 12 map (redesigned 2026-10-25 as two experiment lessons).

Run: lab py 12-domain-randomization-and-transfer/figures/make_figures.py   (from LearningProgress)
"""
from pathlib import Path

import duckkit as dk

HERE = Path(__file__).resolve().parent
STEPS = [
    ("Sim ≠ real robot", "battery, floor, delays differ"),
    ("Find what hurts", "sweep one knob, policy fixed"),
    ("Practise on variation", "randomize while training"),
    ("Test unseen values", "values not trained on"),
    ("Measure the real robot", "narrow the ranges"),
]
for lesson, hl, tag in [("L01", [1], "TODAY: L01"), ("L02", [2, 3], "TODAY: L02")]:
    dk.flow_diagram(STEPS, highlight=hl, highlight_tag=tag,
                    title="Module 12: make a policy survive the robot it was not trained on",
                    path=HERE / f"map_{lesson}.png")
