"""12.L02: Does practising with variation make the policy robust?

Two copies of the same trained policy keep training for a few minutes each:
  "one robot"  practises on the nominal robot only;
  "your range" practises on the conditions you choose in your_turn.py.
Both are then tested across one physical knob, as in L01.

Run: lab example 12/L02 (about 15 min)    Try: lab example 12/L02 test=friction    Design: edit your_turn.py
Outputs: compare.gif (both policies on the hardest test robot), robustness.png, table.
"""
import duckkit as dk

TESTS = {  # same grids as L01
    "delay":    ([0, 4, 8, 12, 16], "command delay, 5 ms steps"),
    "friction": ([0.05, 0.1, 0.2, 0.4, 1.0], "foot friction coefficient"),
    "voltage":  ([3.0, 3.5, 4.0, 5.0, 7.4], "V motor supply"),
}
run = dk.lab_config({"test": "delay", "minutes": 4.0, "robots": 16},
                    help={"test": "knob to test across: delay | friction | voltage",
                          "minutes": "extra training per copy (<= 10)", "robots": "robots per test"})

from your_turn import practice_conditions  # noqa: E402

NOMINAL = {"voltage": 7.4, "friction": 1.0, "delay_steps": 4}
mine = practice_conditions()
base = dk.shared_policy()

policies = {
    "one robot": dk.train(run.out / "one_robot", minutes=run.cfg.minutes, start_from=base,
                          configure=lambda cfg: dk.set_physics(cfg, **NOMINAL)),
    "your range": dk.train(run.out / "your_range", minutes=run.cfg.minutes, start_from=base,
                           configure=lambda cfg: dk.set_physics(cfg, **mine)),
}

values, unit = TESTS[run.cfg.test]
arg = {"voltage": "voltage", "friction": "friction", "delay": "delay_steps"}[run.cfg.test]
hardest = {"delay": values[-1], "friction": values[0], "voltage": values[0]}[run.cfg.test]
results = {name: {v: dk.evaluate(w.checkpoint, num_envs=run.cfg.robots, render=(v == hardest),
                                 test_configure=lambda cfg, v=v: dk.set_physics(cfg, **{arg: v}))
                  for v in values}
           for name, w in policies.items()}

# ---- show it -----------------------------------------------------------------------------
import matplotlib.pyplot as plt  # noqa: E402

dk.save_gif(dk.side_by_side([results[n][hardest].traj.frames for n in policies],
                            [f"{n} | {run.cfg.test} = {hardest}" for n in policies]), run.out / "compare.gif", fps=20)
dk.use_style()
fig, ax = plt.subplots(figsize=(8, 4))
for name in policies:
    ax.plot(values, [results[name][v].metrics["falls_per_robot_min"] for v in values], "o-", lw=2.2, label=name)
ax.set(xlabel=f"test {run.cfg.test} ({unit})", ylabel="falls per robot-minute",
       title="Practising with variation: robust where, and at what cost?")
ax.legend()
dk.save_fig(fig, run.out / "robustness.png")

print(f"\nyour practice conditions: {mine}")
print(f"{'test ' + run.cfg.test:>14} | " + " | ".join(f"{n:>17}" for n in policies) + "   (falls per robot-minute)")
for v in values:
    print(f"{v:>14} | " + " | ".join(f"{results[n][v].metrics['falls_per_robot_min']:17.1f}" for n in policies))
run.save_json("metrics.json", {"practice_conditions": mine,
                               **{n: {str(v): r.metrics for v, r in res.items()} for n, res in results.items()}})
