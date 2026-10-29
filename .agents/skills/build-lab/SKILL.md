---
name: build-lab
description: Write and test a hands-on lab for the MicroDuck course with the duckkit library - a short script that compares several settings in one run, can train a policy for a few minutes, offers an editable your_turn.py design task, and shows the effect on robot behavior. Use when preparing a lesson's lab or any learner-run experiment.
---

# Build a lab

A lab lives at `LearningProgress/<module>/lessons/<Lnn-name>/lab.py` and runs with `lab <MM>/L<nn> [key=value ...]` from the repository root. `lab` means the launcher recorded in `.course/env.json` (`./lab.sh`, or `.\lab` on Windows).

## What a good lab does

1. **Compares, in one run.** 2–5 settings side by side: a `dk.side_by_side(...)` GIF, a small metric table, and one plot. The learner should not need to re-run just to compare.
2. **Shows consequences in behavior.** Falls, speed, smoothness and survival from `dk.evaluate`, not just an intermediate number. If a setting acts through learning (reward, observation, termination, randomization, PPO), train with `dk.train` and evaluate the result.
3. **Lets the learner design.** When the lesson is about a design choice, put the part they design in `your_turn.py`: one short function with a clear docstring and a working default. The lab imports it.
4. **Lets them explore instantly** when something computes in seconds: `dk.slider_page(...)` writes `explore.html`.
5. **Is short and readable.** `lab.py` is about 20–60 lines: the experiment, not plumbing. Repeated plumbing belongs in `duckkit`; add a helper there instead of copying code between labs.

## Fit the learner's machine

Read `.course/env.json` first.

- `device: cpu` (no NVIDIA GPU, including Apple Silicon): `dk.train` uses 64 robots by default and learns far less per minute. Prefer labs that **evaluate** a policy under different conditions; keep any training a short demonstration and say so in the card.
- `mujoco_gl: null` (no renderer): GIFs are skipped. Every lab must also produce a table and a plot that answer its question on their own.
- Never hard-code `cuda`. The first simulation run compiles code and takes 1–3 minutes; later runs are faster.

## Compute

- Training up to **10 minutes per run** is pre-approved (`dk.train(minutes<=10)`), unless `LEARNER.md` sets a lower limit. A lab may train 2–3 short runs, for example a baseline and a variant. Say the total time in the card.
- For training-based comparisons, start from the shared checkpoint (`start_from=dk.shared_policy()`; the first call trains it once, about 10 minutes, and caches it). In the example lesson 12.L02 (`examples/`), 4 minutes of fine-tuning per variant was enough to show a clear robustness difference. Before relying on a new kind of change (for example a reward weight), pilot it once and confirm the effect is visible within the budget.
- Longer runs need the learner's approval first (`allow_long=True` only after a yes).
- Measured on a 16 GB NVIDIA desktop GPU (2048 robots): about 2.6 s per PPO iteration, about 230 iterations in 10 minutes. From scratch, that policy **balances but does not walk** (0.007 of 0.15 m/s). Walking needs much longer training, so ask before a 1–2 hour run. One evaluation (16 robots, 6 s) takes about 15 s, plus about 0.5 s per rendered frame.

## Rules

- `import duckkit as dk` first. Settings through `dk.lab_config({...}, help={...})` with units in the help text.
- Never write to the MicroDuck checkouts. Change behavior with `configure(cfg)` functions on the config copy.
- Outputs go in `run.out`. Cross-setting comparisons go in `run.lab_dir / "results"`. Robot GIFs and renders stay in `results/` (ignored by Git): the robot model has a non-commercial license, so renders are never committed.
- Printed output: one small table, with words for column names. No tensor dumps or verification essays.
- The docstring names the question, the run command, one tweak, and the design file if there is one. If an idea comes from a paper or upstream file, name it in the card's Sources line.

## Test before the lesson

Run the default and one tweak. Open every output. Check the claims the card will make. Record timing and checks in `NOTES.md`. Delete test `results/` folders unless they hold cached checkpoints the lab reuses (say so in `NOTES.md`).

API: [references/duckkit.md](references/duckkit.md). Template: [assets/lab_template.py](assets/lab_template.py).
