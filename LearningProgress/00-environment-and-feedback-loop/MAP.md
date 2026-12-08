# Module 00 — Environment and feedback loop

![Module map](figures/map_L01.png)

**Big question:** How does feedback produce goal-directed behavior, and what changes when a controller is learned?

Set a goal, measure the robot, choose an action, apply dynamics, then repeat. A fixed feedback rule does that every control step; a learned policy also chooses actions but is first shaped by training.

## Lessons

| Lesson | Question you answer | What you change | What you see | Time | Status |
|---|---|---|---|---|---|
| L01 | Where does feedback act? | target and gain in a toy joint response; optionally run MicroDuck `neck_pitch` | overshoot, whether the toy settles, and commanded versus measured robot angle | ~5 min | finished |
| L02 | What separates a controller from a learner? | fixed rule versus one short training smoke run | fixed behavior and a learned-policy checkpoint, plus training versus inference | ~10 min | finished 2026-12-08 |

**You can do afterwards:** identify goal, observation, action, reward and update roles in any robot control loop.

<sub>Planning notes, deferred topics and feasibility checks are in NOTES.md and TODO.md.</sub>
