# Module 13 — Conduct a fair RL experiment

![Module map](figures/map_overview.png)

**Big question:** did your training change help, or did it get more practice or a lucky start?

Choose one change, give both versions the same number of robot steps, repeat training, and test both on unseen conditions.

## Lessons

| Lesson | Question you answer | What you change | What you see | Time | Status |
|---|---|---|---|---|---|
| L01 | Is the comparison fair? | Write the comparison plan in `your_turn.py`; compare unequal and equal training budgets for two delay-practice ranges | Side-by-side balance and falls, with training steps beside each score | 20–30 min activity; ~4 min cached / ~11 min fresh compute | example |
| L02 | Does the result survive different starts? | Repeat the matched comparison with three training seeds per range; change which runs are displayed | All-run fall rates and representative motion beside the best-run-only view | 20–30 min activity; under 1 min with prepared caches, ~20 min fresh | example |

**You can do afterwards:** design a matched comparison and judge how much evidence supports a controller change on any robot.

<sub>An example module, not part of your course progress. Measured results and timings: `examples/README.md`.</sub>




