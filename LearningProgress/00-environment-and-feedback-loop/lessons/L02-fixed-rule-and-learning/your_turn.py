"""Fixed action baseline; edit this first, then compare it with the trained checkpoint."""
import torch


def fixed_policy(env):
    shape = env.action_space.shape

    def policy(obs: dict, t: int) -> torch.Tensor:
        # Try changing 0.0 to a small positive or negative constant.
        return torch.full(shape, 0.3, device=env.device)

    return policy
