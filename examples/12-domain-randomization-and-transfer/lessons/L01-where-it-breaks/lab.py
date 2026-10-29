"""12.L01: Where does a trained duck break? One trained policy; one physical knob swept.

Run: lab example 12/L01        Try: lab example 12/L01 knob=friction    lab example 12/L01 knob=delay
Outputs: compare.gif (weakest / nominal / strongest), robustness.png, explore.html, table.
"""
import duckkit as dk

SWEEPS = {  # knob: (values to test, nominal value, training range, unit)
    "friction": ([0.05, 0.1, 0.2, 0.4, 1.0], 1.0, (0.7, 1.3), "foot friction coefficient"),
    "delay":    ([0, 4, 8, 12, 16], 4, (3, 6), "command delay, 5 ms steps"),
    "voltage":  ([3.0, 3.5, 4.0, 5.0, 7.4], 7.4, (6.5, 8.2), "V motor supply"),
}
run = dk.lab_config({"knob": "friction", "robots": 16},
                    help={"knob": "what to vary: friction | delay | voltage", "robots": "robots per test"})
values, nominal, train_range, unit = SWEEPS[run.cfg.knob]
arg = {"voltage": "voltage", "friction": "friction", "delay": "delay_steps"}[run.cfg.knob]

policy = dk.shared_policy()   # one trained policy for every test (10 min of training: balances well, barely walks)

tests = {}
for v in values:
    tests[v] = dk.evaluate(policy, num_envs=run.cfg.robots, render=v in (values[0], nominal, values[-1]),
                           test_configure=lambda cfg, v=v: dk.set_physics(cfg, **{arg: v}))

# ---- show it -----------------------------------------------------------------------------
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

shown = [values[0], nominal, values[-1]]
dk.save_gif(dk.side_by_side([tests[v].traj.frames for v in shown], [f"{run.cfg.knob} = {v}" for v in shown]),
            run.out / "compare.gif", fps=20)

dk.use_style()
fig, ax = plt.subplots(figsize=(8, 4))
ax.axvspan(*train_range, color=dk.COLORS["green"], alpha=0.12, label="range seen in training")
ax.plot(values, [tests[v].metrics["falls_per_robot_min"] for v in values], "o-", lw=2.2, label="falls per robot-minute")
ax.axvline(nominal, color=dk.COLORS["muted"], ls=":", label="nominal robot")
ax.set(xlabel=f"{run.cfg.knob} ({unit})", ylabel="falls per robot-minute", title="Same policy, different robot: where does it break?")
ax.legend(fontsize=9)
dk.save_fig(fig, run.out / "robustness.png")

seconds = tests[nominal].traj.time
dk.slider_page(run.out / "explore.html", f"Trunk tilt of 4 robots as {run.cfg.knob} changes",
               slider_label=f"{run.cfg.knob} ({unit})", slider_values=values, start=values.index(nominal),
               x=seconds, series={f"robot {i}": [tests[v].traj.tilt_deg[:, i] for v in values] for i in range(4)},
               xlabel="time (s)", ylabel="trunk tilt (deg)", ylim=(0, 80),
               note="Drag the slider. Same trained policy every time; only the robot's physics changes. "
                    "A spike to 70° then a drop to 0 means the robot fell and was reset.")

print(f"\n{run.cfg.knob:>9} | falls/robot-min | survived | forward m/s (asked 0.15)")
for v in values:
    m = tests[v].metrics
    tag = "  <- nominal" if v == nominal else ("  (outside training range)" if not train_range[0] <= v <= train_range[1] else "")
    print(f"{v:>9} | {m['falls_per_robot_min']:15.1f} | {m['survived_fraction']:8.0%} | {m['forward_speed_m_s']:8.2f}{tag}")
run.save_json("metrics.json", {str(v): t.metrics for v, t in tests.items()})
