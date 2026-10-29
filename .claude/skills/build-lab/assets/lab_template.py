"""<MM>.L<nn>: <question>. Compares <settings> side by side; trains about <N> min.

Run: lab <MM>/L<nn>      Tweak: lab <MM>/L<nn> <knob>=<value>      Design: edit your_turn.py
"""
import duckkit as dk

run = dk.lab_config({"<knob>": 1.0, "minutes": 4.0}, help={"<knob>": "<meaning, units>",
                                                           "minutes": "training time per variant (<= 10)"})

from your_turn import configure_variant   # the learner's design: edits the config copy

base = dk.train(run.out / "default", minutes=run.cfg.minutes)
mine = dk.train(run.out / "variant", minutes=run.cfg.minutes, configure=configure_variant)

a = dk.evaluate(base.checkpoint, render=True)
b = dk.evaluate(mine.checkpoint, render=True)
dk.save_gif(dk.side_by_side([a.traj.frames, b.traj.frames], ["default", "your design"]), run.out / "compare.gif")

print(f"{'':<14}{'falls/min':>10}{'speed m/s':>11}{'jitter':>8}")
for name, ev in [("default", a), ("your design", b)]:
    m = ev.metrics
    print(f"{name:<14}{m['falls_per_robot_min']:>10.1f}{m['forward_speed_m_s']:>11.2f}{m['jitter']:>8.2f}")
run.save_json("metrics.json", {"default": a.metrics, "your_design": b.metrics})
