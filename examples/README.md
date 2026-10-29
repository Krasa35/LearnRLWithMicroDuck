# Example lessons

Four finished lessons from two later modules, to show what the course feels like before you start. They are **a preview, not part of your course**: your own lessons are planned and built for you by the agent when you reach each module, in `LearningProgress/`, starting from Module 00.

| Lesson | Question | What you do | Time on an NVIDIA GPU |
|---|---|---|---|
| [12.L01](12-domain-randomization-and-transfer/lessons/L01-where-it-breaks/LESSON.md) | Where does a trained duck break? | test one policy on icy floors, late commands, weak batteries; drag a slider | ~4 min (+10 min once to train the shared policy) |
| [12.L02](12-domain-randomization-and-transfer/lessons/L02-practice-with-variation/LESSON.md) | Does practising with variation make it robust? | choose the practice conditions in `your_turn.py`; compare two policies | ~15 min |
| [13.L01](13-controlled-rl-experiments/lessons/L01-fair-comparison/LESSON.md) | Is the comparison fair? | declare your comparison and prediction; equal vs unequal training budgets | ~11 min fresh, ~4 min cached |
| [13.L02](13-controlled-rl-experiments/lessons/L02-repeat-training/LESSON.md) | Does the result survive different starts? | repeat training with three seeds; see what showing only the best run hides | ~20 min fresh, ~1 min cached |

Module overviews: [12 MAP](12-domain-randomization-and-transfer/MAP.md) · [13 MAP](13-controlled-rl-experiments/MAP.md).

## Try one

After setup, from the course folder (`lab` is `./lab.sh`, or `.\lab` on Windows):

```
lab example 12/L01
lab example 12/L01 knob=delay
```

Results land in the lesson's `results/` folder. The first run trains a shared 10-minute policy, cached in `LearningProgress/_shared/policies/` and reused later. These labs are sized for an NVIDIA GPU; on a CPU they run, but training-based comparisons (12.L02, Module 13) may show no clear difference. The robot only balances in these lessons; walking needs a longer training run.

## For teaching agents

- Use these as references for the lesson format: card length and shape, one experiment per lesson, side-by-side comparison, `your_turn.py`, `<details>` for depth, a Sources line. `LearningPlan/WRITING_GUIDE.md` explains the rules behind them.
- Do not copy them into `LearningProgress/` as the learner's lessons, and do not count them as progress. When the learner reaches Modules 12 or 13, plan the module with `plan-module` for this learner and machine. Reusing their code patterns and `duckkit` calls is fine.
- In the learner's own lessons, the command is `lab <MM>/L<nn>`, not `lab example`.

<details><summary>Measured results (Windows 11 + WSL 2, 16 GB NVIDIA GPU, pinned MicroDuck commits)</summary>

- Shared policy: 10 minutes, 2048 robots, about 210–230 PPO iterations. It balances but does not walk (about 0.01 of the commanded 0.15 m/s).
- 12.L01, falls per robot-minute, 16 robots for 6 s. Friction 0.05/0.1/0.2/0.4/1.0: 15–18 / 6–11 / 1–2 / 0 / 0 across two independently trained policies. Delay 0/12/24/36 steps: 0/25/82.5/100. Voltage 7.4/5/4/3 V: 0/0/5.6/51.9.
- 12.L02, 4 minutes of fine-tuning per variant: one robot vs the default ranges at delay 12 steps: 16.9 vs 7.5 and 28.1 vs 8.8 (two runs); at 16 steps: 62.5 vs 44.4 and 63.1 vs 46.9.
- 13.L01 at test delay 16: short/matched/wider 73.8/70.0/21.2 falls per robot-minute (one training seed).
- 13.L02 at test delay 28, mean of three training seeds: matched 91.2, wider 77.3.
- GPU training is not bit-reproducible, so the cards make no exact numeric claims. Expect other values on other machines.

</details>
