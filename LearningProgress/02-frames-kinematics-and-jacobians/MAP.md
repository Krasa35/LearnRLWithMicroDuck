# Module 02 — Frames, kinematics, and motion sensitivity

![Module map](figures/map_L01.png)

**Big question:** How do joint angles become world-space positions and velocities?

Trace each point through body frames, compose rotations and translations, then measure the motion that a joint change creates. Kinematics connects joint commands to sensor and end-effector positions before learning or control policies use them.

## Lessons

| Lesson | Question you answer | What you change | What you see | Time | Status |
|---|---|---|---|---|---|
| L01 | How do joint angles place a foot or head in the world? | joint angles and reference frame | world positions, frame arrows, and MuJoCo FK error | ~20 min | finished 2026-12-08 |
| L02 | Which joints move a site toward a target, and which targets cannot be reached? | target position and site/joint selection | site path, final error, and sensitivity table | ~20 min | delivered 2026-12-08 |

**You can do afterwards:** trace a target from one robot frame to joint motion on any mechanism with named joints and sites.

<sub>Planning notes, deferred topics and feasibility checks are in NOTES.md and TODO.md.</sub>
