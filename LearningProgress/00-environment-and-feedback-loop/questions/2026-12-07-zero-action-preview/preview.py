"""Render MicroDuck under a constant joint-target offset; no policy training.

Run from the course root:
    ./lab.sh py LearningProgress/00-environment-and-feedback-loop/questions/2026-12-07-zero-action-preview/preview.py
    ./lab.sh py LearningProgress/00-environment-and-feedback-loop/questions/2026-12-07-zero-action-preview/preview.py --offset 0.05
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import duckkit as dk
import torch
from PIL import Image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offset",
        type=float,
        default=0.0,
        help="constant joint-target offset applied to every action, in radians (default: 0)",
    )
    parser.add_argument(
        "--seconds",
        type=float,
        default=1.5,
        help="simulated preview duration (default: 1.5)",
    )
    args = parser.parse_args()
    if not math.isfinite(args.offset):
        parser.error("--offset must be finite")
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("--seconds must be finite and positive")

    output_dir = Path(__file__).resolve().parent / "results" / f"offset={args.offset:g}"

    def disable_pushes(cfg) -> None:
        cfg.events.pop("push_robot", None)

    env = dk.make_env(
        num_envs=1,
        seed=0,
        render=True,
        play=True,
        camera_distance=0.8,
        configure=disable_pushes,
    )
    action_dim = int(env.action_space.shape[-1])

    def constant_action(obs: dict, t: int) -> torch.Tensor:
        return torch.full(env.action_space.shape, args.offset, device=env.device)

    try:
        steps = max(1, round(args.seconds / env.step_dt))
        render_every = max(1, round(0.08 / env.step_dt))
        traj = dk.rollout(env, constant_action, steps=steps, render_every=render_every)
    finally:
        env.close()

    if traj.frames:
        output_dir.mkdir(parents=True, exist_ok=True)
        caption = f"All {action_dim} joint offsets: {args.offset:g} rad"
        captioned = dk.caption_frames(traj.frames, [caption] * len(traj.frames))
        Image.fromarray(captioned[len(captioned) // 2]).save(output_dir / "preview.png")
        dk.save_gif(captioned, output_dir / "preview.gif", fps=12.5)
    else:
        dk.save_gif([], output_dir / "preview.gif")
    print(f"Action: {args.offset:g} rad added to each of {action_dim} default joint targets.")
    if traj.frames:
        print(f"Preview: {output_dir / 'preview.png'} and {output_dir / 'preview.gif'}")


if __name__ == "__main__":
    main()
