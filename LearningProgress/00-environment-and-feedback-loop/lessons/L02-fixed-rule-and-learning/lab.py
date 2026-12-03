"""00.L02: Fixed action selection or learning? Compare a fixed baseline with one short training run.

Run: lab 00/L02
Tweak: lab 00/L02 minutes=2
Design: edit your_turn.py
"""
import matplotlib.pyplot as plt
import duckkit as dk

from your_turn import fixed_policy

run = dk.lab_config(
    {"minutes": 1.0, "seconds": 6.0, "robots": 16},
    help={
        "minutes": "from-scratch training time in minutes (<= 10)",
        "seconds": "evaluation time per robot in seconds",
        "robots": "parallel robots during evaluation",
    },
)

trained = dk.train(
    run.out / "trained",
    minutes=run.cfg.minutes,
    seed=0,
)

fixed = dk.evaluate(
    fixed_policy,
    seconds=run.cfg.seconds,
    num_envs=run.cfg.robots,
    render=True,
)
learned = dk.evaluate(
    trained.checkpoint,
    seconds=run.cfg.seconds,
    num_envs=run.cfg.robots,
    render=True,
)

dk.save_gif(
    dk.side_by_side(
        [fixed.traj.frames, learned.traj.frames],
        ["fixed: hold default pose", "learned: checkpoint"],
    ),
    run.out / "compare.gif",
)

print(f"{'policy':<12}{'falls/min':>12}{'survived':>12}{'speed m/s':>12}")
for name, ev in [("fixed", fixed), ("learned", learned)]:
    m = ev.metrics
    print(
        f"{name:<12}{m['falls_per_robot_min']:12.1f}"
        f"{m['survived_fraction']:12.2f}{m['forward_speed_m_s']:12.2f}"
    )

run.save_json(
    "metrics.json",
    {
        "training": trained.history,
        "fixed": fixed.metrics,
        "learned": learned.metrics,
    },
)

dk.use_style()
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
iterations = [row["iteration"] for row in trained.history]
rewards = [row["reward_per_step"] for row in trained.history]
ax1.plot(iterations, rewards, marker="o")
ax1.set(
    xlabel="PPO update",
    ylabel="reward per step",
    title="Training changes parameters",
)

names = ["fixed", "learned"]
values = [
    fixed.metrics["falls_per_robot_min"],
    learned.metrics["falls_per_robot_min"],
]
bars = ax2.bar(names, values, color=["#8ca0b3", "#f08c35"])
ax2.set(ylabel="falls per robot-minute", title="Inference result")
fig.tight_layout()
dk.save_fig(fig, run.out / "training_vs_inference.png")
