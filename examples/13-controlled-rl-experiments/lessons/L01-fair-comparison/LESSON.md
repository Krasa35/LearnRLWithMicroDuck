# 13.L01 Is the comparison fair?

![Module map](../../figures/map_L01.png)

Give both policies equal practice before judging whether wider delay training helps.

Edit `your_turn.py`: choose your baseline and write your prediction before running.

```python
# All three start from the same checkpoint.
short   = train(delay=4,       updates=20)
matched = train(delay=4,       updates=60)
wider   = train(delay=(2, 20), updates=60)
# Test every policy at the same delay and random seed.
```

🔧 **Run:** `lab example 13/L01` (about 4 minutes with cached training; about 11 minutes without).
**Watch:** which duck stays upright in `results/default/compare.gif`? Compare its practice budget in `RESULTS.md`.

**Try:**
- Change `baseline` from `short` to `matched` in `your_turn.py`. Does your explanation still hold?
- Run `lab example 13/L01 test_delay=24` to test a delay beyond both practice settings.

**Takeaway:** changing both practice time and practice conditions hides which caused the difference. Match training steps and test conditions.

One training seed gives an exploratory result; repeated training comes next.

<details><summary>math · why · source</summary>

The code above summarizes the experiment; `lab.py` calls `dk.train` and `dk.evaluate`.
Each update uses 2,048 environments × the saved runner's 24 rollout steps. The short run uses 983,040 transitions; each full run uses 2,949,120. Every run starts from the shared balancing checkpoint, including its optimizer state. Curriculum counters restart identically; the matched pair reaches the same curriculum step. Eight minutes is a per-run training cap; incomplete runs raise and cannot be labelled matched.

Only delay practice changes between matched and wider: 4 physics steps versus a sampled 2–20 steps. One physics step lasts 5 ms. Both use fixed voltage 7.4 V and friction 1.0, with other task settings shared. Test delay 16 is inside the wide practice range; 24 is outside it. Evaluation uses seed 1000 and 16 robots for six seconds. Falls are counted across resets per robot-minute; mean speed ends at each robot's first termination. The GIF displays one robot per policy; the table covers all 16.

`plan.json` records your prediction and comparison before evaluation. Final checkpoints are selected by the declared update count. Cache keys include training configuration, seed, base checkpoint and helper code; changing the comparison alone reuses training. Changing the seed trains fresh copies.

Sources: `_shared/duckkit/policy.py`, the saved runner `policy.json`, and `LearningPlan/LEARNING_PLAN.md` Module 13. The protocol follows the course experiment requirements; MicroDuck supplies the actual runner and physics configuration.

</details>

<sub>`lab` = `./lab.sh`, or `.\lab` on Windows. Timings are for an NVIDIA GPU; on a CPU these labs train far fewer robots and may stop at the 8-minute cap.</sub>
