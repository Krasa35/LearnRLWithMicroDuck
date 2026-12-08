# 00.L02 Fixed rule or learned policy?

![Module map](../../figures/map_L02.png)

The learned policy is a neural network: training adjusts its parameters; inference uses them to choose actions from observations.

```python
fixed = fixed_policy(env)          # constant action; no neural network
checkpoint = dk.train(..., minutes=1)  # trains a separate neural policy
learned = dk.evaluate(checkpoint)  # uses observations; no updates
```

🔧 **Run:** `lab 00/L02` (about 4 min). **Watch:** `compare.gif`, then the falls and speed table.

**Try:**
- `lab 00/L02 minutes=2` → watch whether extra training changes the result.
- Edit `your_turn.py`: replace the constant with another fixed action → compare behavior, not just the number.

**Takeaway:** Changing the fixed action from `0.0` to `0.3` changes its joint targets, not neural-network parameters. The learned network separately maps observations to actions.

<details><summary>why the result differs · source</summary>

The fixed baseline does not update, observe training, or learn from reward. The learned checkpoint contains parameters found by PPO updates. Evaluation runs no updates: it only executes the policy. The total run includes first-use environment compilation and short GPU training.

</details>

<sub>Sources: MicroDuck `dk.train` and `dk.evaluate` in LearningProgress/_shared/duckkit/policy.py. New terms: **checkpoint** — saved policy parameters; **inference** — choosing actions with those saved parameters. `lab` = `./lab.sh`, or `.\lab` on Windows.</sub>
