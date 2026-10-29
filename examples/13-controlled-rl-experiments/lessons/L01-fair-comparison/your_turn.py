"""Choose your comparison before seeing its scores."""

def comparison():
    """Edit the baseline and prediction. Names: short, matched, wider."""
    return {
        "baseline": "short",    # Try "matched" to give both policies equal practice.
        "variant": "wider",
        "prediction": "Practising with wider delays reduces falls.",
        "metric": "falls_per_robot_min",  # Lower wins; keep this fixed before testing.
    }
