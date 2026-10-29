from pathlib import Path
import duckkit as dk

HERE = Path(__file__).resolve().parent
STEPS = [
    ("Choose one change", "predict its effect"),
    ("Match practice", "same robot steps"),
    ("Repeat training", "different random starts"),
    ("Test fairly", "same unseen conditions"),
    ("Judge the evidence", "show motion and spread"),
]
for name, highlight in [("overview", None), ("L01", [0, 1]), ("L02", [2, 3, 4])]:
    dk.flow_diagram(STEPS, highlight=highlight, highlight_tag=f"TODAY: {name}",
                    title="Module 13: did the training change really help?",
                    path=HERE / f"map_{name}.png")
