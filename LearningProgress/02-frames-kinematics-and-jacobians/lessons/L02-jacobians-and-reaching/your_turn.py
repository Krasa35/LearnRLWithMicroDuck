"""Learner-editable inverse-kinematics step."""

import numpy as np


def reach_step(jacobian, position_error, damping):
    """Return joint-angle change that moves the site toward the target."""
    identity = np.eye(jacobian.shape[0])
    return jacobian.T @ np.linalg.solve(
        jacobian @ jacobian.T + damping * damping * identity,
        position_error,
    )
