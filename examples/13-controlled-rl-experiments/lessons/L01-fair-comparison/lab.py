"""13.L01: compare a training change at unequal and equal practice budgets."""
import duckkit as dk
from your_turn import comparison
from experiment import prepare, train_case, report

run = dk.lab_config({"updates": 60, "test_delay": 16, "seed": 0}, help={
    "updates": "full training updates (2–120); short practice gets one third",
    "test_delay": "evaluation delay in 5 ms physics steps (0–40)",
    "seed": "training random seed; evaluation uses independent seed 1000",
})
plan, base = prepare(run, comparison())
cases = [("short", 4, max(1, run.cfg.updates // 3)),
         ("matched", 4, run.cfg.updates),
         ("wider", (2, 20), run.cfg.updates)]
policies = {name: train_case(run, base, name, delay, count)
            for name, delay, count in cases}
results = {name: dk.evaluate(path, seconds=6, num_envs=16, seed=1000, render=True,
                             test_configure=lambda cfg: dk.set_physics(
                                 cfg, voltage=7.4, friction=1.0, delay_steps=run.cfg.test_delay))
           for name, path in policies.items()}
report(run, plan, policies, results)
