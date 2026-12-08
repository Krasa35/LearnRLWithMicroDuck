from pathlib import Path

import duckkit as dk

HERE = Path(__file__).resolve().parent
STEPS = [
    ("Name frame", "joint, site, body, world"),
    ("Read pose", "angles and body transforms"),
    ("Compose transform", "translation and rotation"),
    ("Predict position", "world-space foot or head"),
    ("Measure motion", "Jacobian and target error"),
]

for lesson, highlights, tag in [
    ("L01", [0, 1, 2, 3], "TODAY: L01"),
    ("L02", [4], "TODAY: L02"),
]:
    dk.flow_diagram(
        STEPS,
        highlight=highlights,
        highlight_tag=tag,
        title="Module 02: frames to motion",
        path=HERE / f"map_{lesson}.png",
    )
