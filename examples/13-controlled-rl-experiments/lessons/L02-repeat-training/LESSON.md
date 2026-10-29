# 13.L02 Does the result survive different starts?

![Module map](../../figures/map_L02.png)

Repeat training, then see what disappears when you show only the best runs.

```python
training_seeds = [0, 1, 2]       # random choices during learning
evaluation_seeds = [2000, 2001] # separate random choices during testing
for seed in training_seeds:
    compare(matched=4, wider=(2, 20), updates=60, test_delay=28)
```

🔧 **Run:** `lab example 13/L02` (about 1 minute with prepared caches; about 20 minutes the first time).
Open `results/default/comparison.png`, `compare.gif`, and `RESULTS.md`.
Watch the spread between training runs and the robots' falls.

A **seed** fixes a sequence of random choices so you can repeat a run.

**Try:**
- Open `results/default/explore.html`; drag from three retained runs to one. Watch how the reported mean changes.
- Run `lab example 13/L02 view=best keep=1`; compare its motion with the default middle-ranked runs.

**Takeaway:** Repeat training to reveal variation. Showing only winners hides failed runs; shared test conditions make comparisons fair.

Three short continuations measure variation from one shared checkpoint.

<details><summary>why · source</summary>

Each setting gets 60 updates with 2,048 robots and 24 transitions per update per robot: 2,949,120 transitions.
Matched practice uses 4 physics steps of delay; wider practice samples 2–20. Test delay is 28 steps (140 ms), selected before evaluation; L01 used 16 and 24.
Each row averages two independent evaluation seeds, each with 16 robots for six seconds. These robots are not independent training repeats.
Rank by mean falls, breaking ties by training seed. Default motion shows the middle-ranked training run per setting; `view=best` shows the lowest fall rate. Clips replay robot 0 using evaluation seed 2000. GPU replay metrics can differ slightly; the original aggregate metrics determine ranking.
All six runs remain in the table. Commanded speed is 0.15 m/s; fewer falls alone does not demonstrate walking. Neither the shared checkpoint nor the training budget is tuned using this test. Further tuning would make this a development test.
Sources: `experiment.py`, L01 `experiment.py`, `_shared/duckkit/policy.py` (`train`, `evaluate`, `test_conditions`).

</details>

<sub>`lab` = `./lab.sh`, or `.\lab` on Windows. Timings are for an NVIDIA GPU; on a CPU these labs train far fewer robots and may stop at the 8-minute cap.</sub>
