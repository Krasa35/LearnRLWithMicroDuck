"""L01: where does feedback act? Compare joint-target and gain settings.

Run: lab 00/L01
Tweak: lab 00/L01 target=40 gain=8
Design: edit your_turn.py
"""
import duckkit as dk

run = dk.lab_config(
    {"target": 30.0, "gain": 6.0, "duration": 2.0, "robot": False},
    help={
        "target": "goal joint position in degrees",
        "gain": "proportional feedback gain",
        "duration": "simulation time in seconds",
        "robot": "also run rendered feedback on MicroDuck's neck_pitch joint",
    },
)

import matplotlib.pyplot as plt
import numpy as np
import torch
from your_turn import joint_action

gain_values = [4.0, run.cfg.gain, 12.0]
gain_values = sorted(set(gain_values))
gain_values = gain_values[:3]
dt = 0.02
steps = int(run.cfg.duration / dt)
curves = {}

for gain in gain_values:
    position = 0.0
    velocity = 0.0
    times = []
    positions = []
    for step in range(steps):
        error = run.cfg.target - position
        torque = joint_action(error, gain)
        velocity += (torque - 0.8 * velocity) * dt
        position += velocity * dt
        times.append((step + 1) * dt)
        positions.append(position)

    trace = np.asarray(positions)
    within = np.abs(trace - run.cfg.target) <= 0.02 * abs(run.cfg.target)
    hold_steps = max(2, round(0.1 / dt))
    settle = next(
        (times[i] for i in range(len(within) - hold_steps + 1)
         if len(within) - i >= hold_steps and within[i:].all()),
        None,
    )
    overshoot = max(0.0, 100.0 * (trace.max() - run.cfg.target) / abs(run.cfg.target))
    curves[gain] = (np.asarray(times), trace, settle, overshoot)

fig, ax = plt.subplots(figsize=(7, 4))
for gain, (times, trace, _, _) in curves.items():
    label = f"gain {gain:g}"
    ax.plot(times, trace, label=label)
ax.axhline(run.cfg.target, color="gray", linestyle="--", label="target")
ax.set(xlabel="time (s)", ylabel="joint position (deg)", title="Feedback response")
ax.legend()
dk.save_fig(fig, run.out / "response.png")

print(f"{'gain':>8}{'settle s':>10}{'overshoot':>12}")
for gain, (_, _, settle, overshoot) in curves.items():
    settle_text = "-" if settle is None else f"{settle:.2f}"
    print(f"{gain:8.1f}{settle_text:>10}{overshoot:11.1f}%")
run.save_json("metrics.json", {
    str(gain): {"settle_s": settle, "overshoot_percent": overshoot}
    for gain, (_, _, settle, overshoot) in curves.items()
})

if run.cfg.robot:
    env = dk.make_env(num_envs=1, render=True)
    target_rad = float(np.deg2rad(run.cfg.target))
    joint_index = 5
    robot = env.scene["robot"]
    default_position = robot.data.default_joint_pos[0, joint_index]
    command_positions = []
    measured_positions = []

    def robot_policy(obs: dict, t: int) -> torch.Tensor:
        joint_pos = obs["actor"][:, 6:20]
        error = target_rad - joint_pos[:, joint_index]
        action = torch.zeros_like(joint_pos)
        action[:, joint_index] = run.cfg.gain * error
        action = action.clamp(-1.0, 1.0)
        command_positions.append(float((default_position + action[0, joint_index]).item()))
        measured_positions.append(float(robot.data.joint_pos[0, joint_index].item()))
        return action

    steps = int(run.cfg.duration / env.step_dt)
    traj = dk.rollout(env, robot_policy, steps=steps, render_every=4)
    env.close()
    dk.save_gif(traj.frames, run.out / "robot.gif", fps=12.5)

    robot_times = np.arange(steps) * traj.step_dt
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(robot_times, np.rad2deg(command_positions), label="commanded joint target")
    ax.plot(robot_times, np.rad2deg(measured_positions), label="measured joint position")
    target_position = float(default_position.item()) + target_rad
    ax.axhline(np.rad2deg(target_position), color="gray", linestyle="--", label="requested target")
    ax.set(
        xlabel="time (s)",
        ylabel="neck_pitch angle (deg)",
        title="MicroDuck neck_pitch: command and physical state",
    )
    ax.legend()
    dk.save_fig(fig, run.out / "robot_response.png")
