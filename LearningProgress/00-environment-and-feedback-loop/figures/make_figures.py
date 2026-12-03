from pathlib import Path

import duckkit as dk

HERE = Path(__file__).resolve().parent
STEPS = [
    ("Set a goal", "target position or task"),
    ("Measure state", "position and robot signals"),
    ("Choose action", "fixed rule or learned policy"),
    ("Dynamics move the robot", "step the simulator"),
    ("Learn or repeat", "update weights or feedback again"),
]

for lesson, hl, tag in [
    ("L01", [0, 1, 2, 3], "TODAY: L01"),
    ("L02", [2, 4], "TODAY: L02"),
]:
    dk.flow_diagram(
        STEPS,
        highlight=hl,
        highlight_tag=tag,
        title="Module 00: make the feedback loop real",
        path=HERE / f"map_{lesson}.png",
    )
