"""Train a MicroDuck policy for a few minutes, load it back, and measure what it does.

    import duckkit as dk
    result = dk.train(run.out / "policy", minutes=5, configure=my_changes)   # <= 10 min pre-approved
    report = dk.evaluate(result.checkpoint, seconds=6, num_envs=16, render=True)
    report.metrics   # falls per robot-minute, survival, forward speed, jitter, reward per step

`configure(cfg)` edits the environment config copy before it is built: reward
weights (`cfg.rewards["name"].weight`), terminations, commands, randomization.
The same function can be given to `evaluate` through `test_configure`.

Compute budget (course rule): training up to 10 minutes per run is pre-approved.
Longer runs need the learner's explicit approval: pass allow_long=True only then.
"""

from __future__ import annotations

import contextlib
import copy
import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np
import torch
from tensordict import TensorDict

from duckkit.sim import DEFAULT_TASK, Rollout, make_env, rollout
from duckkit.setup import default_device
from mjlab.rl import RslRlVecEnvWrapper
from mjlab.tasks.registry import load_rl_cfg, load_runner_cls

PREAPPROVED_MINUTES = 10.0


def default_robots() -> int:
    """Parallel robots for training: plenty on an NVIDIA GPU, few on the CPU."""
    return 2048 if default_device().startswith("cuda") else 64


def _runner_class(task: str):
    cls = load_runner_cls(task)
    if cls is None:
        from mjlab.rl.runner import MjlabOnPolicyRunner as cls  # noqa: N813
    return cls


class _Tracked(RslRlVecEnvWrapper):
    """Counts finished episodes during training: how long they lasted and how they ended."""

    def __init__(self, env, clip_actions):
        super().__init__(env, clip_actions)
        self.ep_steps = torch.zeros(env.num_envs, device=env.device)
        self.lengths, self.falls, self.rewards = [], 0, []

    def step(self, actions):
        obs, rew, dones, extras = super().step(actions)
        self.ep_steps += 1
        self.rewards.append(float(rew.mean()))
        ended = dones.bool()
        if ended.any():
            timeouts = extras.get("time_outs")
            timeouts = timeouts.bool() if timeouts is not None else torch.zeros_like(ended)
            self.lengths += (self.ep_steps[ended] * self.unwrapped.step_dt).tolist()
            self.falls += int((ended & ~timeouts).sum())
            self.ep_steps[ended] = 0
        return obs, rew, dones, extras

    def pop(self) -> dict:
        n = len(self.lengths)
        out = {"episodes_ended": n,
               "mean_episode_s": float(np.mean(self.lengths)) if n else None,
               "fall_fraction": self.falls / n if n else None,
               "reward_per_step": float(np.mean(self.rewards)) if self.rewards else None}
        self.lengths, self.falls, self.rewards = [], 0, []
        return out


@dataclass
class TrainResult:
    checkpoint: Path
    iterations: int
    minutes: float
    num_envs: int
    history: list[dict] = field(default_factory=list)   # one row per training iteration


def train(out_dir: str | Path, minutes: float = 5.0, num_envs: int | None = None, seed: int = 0,
          task: str = DEFAULT_TASK, configure: Callable | None = None,
          configure_agent: Callable | None = None, start_from: str | Path | None = None,
          allow_long: bool = False, progress_every_s: float = 30.0,
          iterations: int | None = None) -> TrainResult:
    """Train with PPO for a wall-clock budget and save `policy.pt` (+ `policy.json`) in out_dir.

    start_from: an existing checkpoint to continue from (fine-tuning).
    num_envs: parallel robots; default 2048 on an NVIDIA GPU, 64 on the CPU (CPU training is slow:
              expect a much weaker policy in the same minutes).
    iterations: optional exact update target; minutes remains a wall-clock cap.
    A capped run saves its partial checkpoint, then raises instead of claiming completion.
    The trainer's own detailed log goes to out_dir/training.log; the console gets one line
    every `progress_every_s` seconds.
    """
    if not np.isfinite(minutes) or minutes <= 0:
        raise ValueError("minutes must be finite and positive")
    if iterations is not None and (isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1):
        raise ValueError("iterations must be a positive integer")
    if minutes > PREAPPROVED_MINUTES and not allow_long:
        raise SystemExit(f"Training for {minutes} min exceeds the pre-approved {PREAPPROVED_MINUTES:.0f} min. "
                         "Ask the learner first; then pass allow_long=True.")
    if num_envs is None:
        num_envs = default_robots()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    env = make_env(task=task, num_envs=num_envs, seed=seed, configure=configure)
    try:
        agent = load_rl_cfg(task)
        agent.seed, agent.logger, agent.upload_model = seed, "tensorboard", False
        if configure_agent is not None:
            configure_agent(agent)
        agent_dict = asdict(agent)
        # The runner pops keys (e.g. class_name) from the dict it receives: keep a pristine copy to save.
        saved_agent = copy.deepcopy(agent_dict)
        wrapped = _Tracked(env, agent.clip_actions)
        runner = _runner_class(task)(wrapped, agent_dict, log_dir=None, device=env.device)
        if start_from is not None:
            runner.load(str(start_from), map_location=env.device)
            runner.current_learning_iteration = 0
        history, started, last_print, first = [], time.perf_counter(), 0.0, True
        with (out / "training.log").open("w", encoding="utf-8") as log:
            while (elapsed := time.perf_counter() - started) < minutes * 60:
                if iterations is not None and len(history) >= iterations:
                    break
                with contextlib.redirect_stdout(log):
                    runner.learn(1, init_at_random_ep_len=first)
                first = False
                row = {"iteration": len(history) + 1, "minutes": (time.perf_counter() - started) / 60,
                       **wrapped.pop()}
                history.append(row)
                if any(not torch.isfinite(p).all() for p in runner.alg.actor.parameters()):
                    raise FloatingPointError("Non-finite actor parameters; stopped training")
                if row["minutes"] * 60 - last_print >= progress_every_s:
                    last_print = row["minutes"] * 60
                    ep = row["mean_episode_s"]
                    falls = row["fall_fraction"]
                    print(f"  training {row['minutes']:4.1f}/{minutes:.0f} min | iteration {row['iteration']:4d} | "
                          f"episodes last {'-' if ep is None else f'{ep:4.1f} s'} | "
                          f"ended by falling {'-' if falls is None else f'{falls:4.0%}'}", flush=True)
        checkpoint = out / "policy.pt"
        saved = runner.alg.save()
        saved["iter"] = len(history)
        saved["infos"] = None
        torch.save(saved, checkpoint)
        (out / "policy.json").write_text(json.dumps(saved_agent, indent=2, default=str), encoding="utf-8")
        (out / "history.json").write_text(json.dumps(history, indent=2), encoding="utf-8")
        (out / "budget.json").write_text(json.dumps({
            "requested_iterations": iterations, "completed_iterations": len(history),
            "num_envs": num_envs, "steps_per_env": saved_agent["num_steps_per_env"],
            "transitions": len(history) * num_envs * saved_agent["num_steps_per_env"],
            "minute_cap": minutes,
        }, indent=2), encoding="utf-8")
        if iterations is not None and len(history) != iterations:
            raise RuntimeError(f"Time cap reached: {len(history)}/{iterations} updates; partial checkpoint saved in {out}")
    finally:
        env.close()
    return TrainResult(checkpoint, len(history), (time.perf_counter() - started) / 60, num_envs, history)


def load_policy(env, checkpoint: str | Path) -> Callable:
    """A deterministic policy function for dk.rollout, from a checkpoint saved by train()."""
    checkpoint = Path(checkpoint)
    saved = json.loads(checkpoint.with_suffix(".json").read_text(encoding="utf-8"))
    agent_dict = _merge(asdict(load_rl_cfg(DEFAULT_TASK)), saved)   # defaults fill any missing keys
    agent_dict["upload_model"] = False
    wrapped = RslRlVecEnvWrapper(env, clip_actions=agent_dict.get("clip_actions"))
    runner = _runner_class(DEFAULT_TASK)(wrapped, agent_dict, log_dir=None, device=env.device)
    runner.load(str(checkpoint), map_location=env.device)
    actor = runner.get_inference_policy(device=env.device)

    def policy(obs: dict, t: int) -> torch.Tensor:
        with torch.inference_mode():
            return actor(TensorDict(obs, batch_size=[env.num_envs]))

    return policy


def test_conditions(forward: float = 0.15, pushes: bool = False, extra: Callable | None = None) -> Callable:
    """Config edits for a fair test: fixed forward command, no observation noise, optional pushes.

    Randomized physics (mass, friction, motor gains) stays as configured, because a test
    should sample the conditions the robot meets; pass `extra` to change them.
    """

    def configure(cfg):
        if not pushes:
            cfg.events.pop("push_robot", None)
        for group in cfg.observations.values():
            group.enable_corruption = False
        cfg.curriculum = {}
        twist = cfg.commands["twist"]
        twist.ranges.lin_vel_x = (forward, forward)
        twist.ranges.lin_vel_y = (0.0, 0.0)
        twist.ranges.ang_vel_z = (0.0, 0.0)
        twist.heading_command = False
        if hasattr(twist.ranges, "heading"):
            twist.ranges.heading = None
        for attr in ("rel_standing_envs", "rel_heading_envs", "rel_forward_envs", "rel_turn_in_place_envs"):
            if hasattr(twist, attr):
                setattr(twist, attr, 0.0)
        twist.resampling_time_range = (1e3, 1e3)
        for name in ("head_pose", "body_pose"):
            if name in cfg.commands:
                cmd = cfg.commands[name]
                cmd.ranges = tuple((0.0, 0.0) for _ in cmd.ranges)
                cmd.resampling_time_range = (1e3, 1e3)
        for cmd in cfg.commands.values():
            cmd.debug_vis = False
        if extra is not None:
            extra(cfg)

    return configure


@dataclass
class Evaluation:
    metrics: dict
    traj: Rollout


def evaluate(policy: str | Path | Callable, seconds: float = 6.0, num_envs: int = 16, seed: int = 0,
             forward: float = 0.15, render: bool = False, pushes: bool = False,
             test_configure: Callable | None = None, render_every: int = 4) -> Evaluation:
    """Run a policy (checkpoint path, or a function env -> policy) under fixed test conditions.

    Metrics (all robots pooled):
      falls_per_robot_min   how often robots fall
      survived_fraction     robots that never fell during the test
      first_fall_s          mean time to the first fall (robots that never fell count as `seconds`)
      forward_speed_m_s     mean forward speed until each robot's first fall or the end
      trunk_height_m        mean trunk height until the first fall (lower = sagging or crouching)
      jitter                mean squared change of the action between steps (lower = smoother)
      reward_per_step       mean training reward under the test conditions
    """
    configure = test_conditions(forward=forward, pushes=pushes, extra=test_configure)
    # Rendering dominates run time (about 0.5 s per frame here): render every 4th step by default.

    def full_configure(cfg):
        configure(cfg)
        cfg.episode_length_s = seconds + 1.0

    env = make_env(num_envs=num_envs, seed=seed, render=render, configure=full_configure,
                   width=480, height=360, camera_distance=0.8)
    try:
        pol = load_policy(env, policy) if isinstance(policy, (str, Path)) else policy(env)
        traj = rollout(env, pol, steps=int(round(seconds / env.step_dt)), render_every=render_every if render else 0)
    finally:
        env.close()
    fell = traj.termination_terms.get("fell_over", traj.terminated)
    t = traj.time
    first_fall, speeds, heights = [], [], []
    for e in range(num_envs):
        idx = np.flatnonzero(traj.done[:, e])
        end = int(idx[0]) if len(idx) else len(t)
        first_fall.append(float(t[idx[0]]) if len(idx) and fell[idx[0], e] else seconds)
        heights.append(float(np.mean(traj.base_height[:max(end, 1), e])))
        if end >= 2:
            speeds.append(float((traj.base_xy[end - 1, e, 0] - traj.base_xy[0, e, 0]) / t[end - 1]))
    action_change = np.diff(traj.action, axis=0)
    metrics = {
        "falls_per_robot_min": float(fell.sum() / (num_envs * seconds / 60)),
        "survived_fraction": float(np.mean(~fell.any(axis=0))),
        "first_fall_s": float(np.mean(first_fall)),
        "forward_speed_m_s": float(np.mean(speeds)) if speeds else float("nan"),
        "commanded_speed_m_s": forward,
        "trunk_height_m": float(np.mean(heights)),
        "jitter": float(np.mean(np.sum(action_change ** 2, axis=-1))),
        "reward_per_step": float(traj.reward.mean()),
    }
    return Evaluation(metrics, traj)


def shared_policy(name: str = "base10", minutes: float = 10.0, num_envs: int | None = None, seed: int = 0) -> Path:
    """A baseline policy that several labs reuse: trained once (pre-approved <= 10 min), then cached.

    Measured on a 16 GB NVIDIA GPU (2048 robots): after 10 minutes on the walking task it BALANCES
    reliably (no falls in 6 s tests) but barely walks (~0.01 m/s of the requested 0.15 m/s); real
    walking needs much longer training. On the CPU the same 10 minutes give a weaker policy.

    Stored in LearningProgress/_shared/policies/<name>/policy.pt on this machine (learner-local).
    The first lab that asks for it trains it and says so; later labs load it in seconds.
    """
    from duckkit.setup import LEARNING_ROOT

    folder = LEARNING_ROOT / "_shared" / "policies" / name
    checkpoint = folder / "policy.pt"
    if not checkpoint.exists():
        print(f"[duckkit] No cached '{name}' policy yet: training it once for {minutes:.0f} min "
              "(later labs reuse it).", flush=True)
        train(folder, minutes=minutes, num_envs=num_envs, seed=seed)
    return checkpoint


def set_physics(cfg, voltage=None, friction=None, delay_steps=None, pushes=None) -> None:
    """Fix or randomize the robot's physical conditions on a config copy (use inside configure).

    Each argument is either one number (fixed for every robot) or a (low, high) range
    (sampled per robot, as the training randomization does):
      voltage      motor supply voltage in volts (training default 6.5-8.2 V; sag disabled when fixed)
      friction     foot-ground friction coefficient (training default 0.7-1.3)
      delay_steps  command delay in 5 ms physics steps (training default 3-6, i.e. 15-30 ms)
      pushes       False to disable random pushes, True to keep them
    """
    def as_range(v):
        return (float(v[0]), float(v[1])) if isinstance(v, (tuple, list)) else (float(v), float(v))

    for act in cfg.scene.entities["robot"].articulation.actuators:
        if voltage is not None:
            lo, hi = as_range(voltage)
            act.vin_range = (lo, hi)
            act.vin_min = min(act.vin_min, lo)
            if lo == hi:
                act.vin_drop_gain_range = (0.0, 0.0)
        if delay_steps is not None:
            lo, hi = as_range(delay_steps)
            act.delay_min_lag, act.delay_max_lag = int(lo), int(hi)
    if friction is not None:
        cfg.events["foot_friction"].params["ranges"] = as_range(friction)
    if pushes is False:
        cfg.events.pop("push_robot", None)


def _merge(defaults: dict, saved: dict) -> dict:
    """Recursively overlay saved values on defaults (keeps keys the saved copy lacks)."""
    out = dict(defaults)
    for k, v in saved.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out
