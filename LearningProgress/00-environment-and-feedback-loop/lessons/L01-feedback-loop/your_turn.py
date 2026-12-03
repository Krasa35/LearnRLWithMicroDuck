"""Write the feedback rule used by the lab.

error is in degrees and gain is positive. Return the joint action.
"""


def joint_action(error: float, gain: float) -> float:
    return gain * error
