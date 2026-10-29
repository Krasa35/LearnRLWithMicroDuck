# Module 12 — Make a policy survive the robot it was not trained on

![Module map](figures/map_L01.png)

**Big question:** the real robot never matches the simulator. Which differences break a trained policy, and does practising on variation fix that?

Find what hurts by testing one fixed policy on changed robots; then train on a spread of robots and test on values it never saw.

## Lessons

| Lesson | Question you answer | What you change | What you see | Time | Status |
|---|---|---|---|---|---|
| L01 | Where does a trained duck break? | battery voltage, floor friction, command delay | the same balancing policy under changed conditions; a robustness curve; a slider page | ~4 min (+10 min once to train the shared policy) | example |
| L02 | Does practising with variation make it robust? | your practice ranges in `your_turn.py` | two policies side by side on the hardest robot; two robustness curves | ~15 min | example |

**You can do afterwards:** find the physical mismatches that matter for any learned controller, choose randomization ranges from measurements, and test robustness on held-out conditions.

<sub>An example module, not part of your course progress. Measured results and timings: `examples/README.md`.</sub>

