from pathlib import Path

import duckkit as dk

HERE = Path(__file__).resolve().parent
STEPS = [
    ("Read model", "XML names and dimensions"),
    ("Set state", "keyframe and initial pose"),
    ("Apply forces", "gravity and actuators"),
    ("Solve contacts", "constraints and collisions"),
    ("Observe motion", "height, tilt, and support"),
]

for lesson, highlights, tag in [
    ("L01", [0, 1], "TODAY: L01"),
    ("L02", [3, 4], "TODAY: L02"),
]:
    dk.flow_diagram(
        STEPS,
        highlight=highlights,
        highlight_tag=tag,
        title="Module 01: from model to physics",
        path=HERE / f"map_{lesson}.png",
    )
