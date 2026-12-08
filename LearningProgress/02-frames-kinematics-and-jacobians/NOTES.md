# Module 02 notes — Frames kinematics and jacobians

Dated history: append entries, never rewrite. Format in the session-handoff skill.

## 2026-12-08 — module started

- Plan: `MAP.md` (written by plan-module).
- Learner did: nothing yet in this module.

## 2026-12-08 — planned experiments

- **Big question:** How do joint angles become world-space positions and velocities?
- **L01 question:** How do joint angles place a foot or head in the world?
- **L01 idea set:** local/body/world frames, radians, transform composition, forward kinematics, and quaternion boundary checks.
- **L01 visible change:** vary selected left-leg joint angles, compare the predicted `left_foot` position with MuJoCo, and show the position trace or body-frame arrows.
- **L02 question:** Which joints move a site toward a target, and which targets cannot be reached?
- **L02 idea set:** finite-difference Jacobian, damped least squares, redundancy, and singular/within-reach limits.
- **L02 visible change:** move `left_foot` toward an adjusted target, compare target reachable versus unreachable, and show site path plus final error.
- **Leave out:** exact inverse kinematics solvers, collision avoidance, dynamics, full 6D spatial velocity, and walking control. These require separate experiments.
- **Feasibility:** Direct MuJoCo site and joint queries support the run. `scene_walk.xml` exposes `left_foot`, `head_camera`, and named hinge joints. Finite-difference evaluation is small enough for a CPU or GPU setup.
- **Machine fit:** no neural training is needed. Use one MuJoCo model, one to four joint configurations, and short 2D plots or schematics. Rendering may be added only if stable.

## 2026-12-08 — L01 prepared and piloted

- **Question:** How do left-leg joint angles place `left_foot` in the world frame?
- **Idea set:** frame names, body-to-world composition, site offsets, and a numerical check against MuJoCo `site_xpos`.
- **Learner-visible change:** STAND, 20-degree bend, and 30-degree bend; side-by-side robot frames plus foot x/z plot.
- **Leave out:** full chain derivation, inverse kinematics, Jacobians, and target reaching. Those remain for L02.
- **Pilot:** default and `bend=30` both completed in under 10 seconds. STAND foot position was (-0.032, 0.043, 0.012) m; 20-degree and 30-degree bends moved it to (-0.071, 0.044, 0.030) m and (-0.087, 0.046, 0.046) m.
- **Check:** independent body-position plus body-rotation composition matched `site_xpos` with 0.000 mm numerical error in each pose.
- **Output:** `foot_positions.png` and `compare.gif` for the default and bend=30 runs.

## 2026-12-08 — L01 frame-to-foot delivered

- **Question / key idea:** Left-leg joint angles place `left_foot` in world coordinates.
- **Delivered:** `LESSON.md`, `lab.py`, the Module 02 map, `foot_positions.png`, and `compare.gif`.
- **Learner did:** ran `lab 02/L01` and confirmed the result. Did not report running the bend=30 tweak.
- **Results:** STAND foot position was (-0.032, 0.043, 0.012) m; 20-degree bend was (-0.071, 0.044, 0.030) m; 30-degree bend was (-0.087, 0.046, 0.046) m. The independent frame composition matched MuJoCo `site_xpos` with 0.000 mm error.
- **Source facts used:** `scene_walk.xml`, MuJoCo `MjData.site_xpos`, `xpos`, and `xmat`.
- **Problems / feedback:** no correction or confusion reported.

## 2026-12-08 — L01 joint selector added

- **Learner contribution:** extended `lab.py` with `joint_nr` so one of 14 named joints can be selected; changed the render camera angle.
- **Saved to lesson card:** added the joint-selection idea and `joint_nr=3` (left knee) as an experiment to try.
- **Integrated fix:** each named joint now uses its intended bend scale; other selected joints use a unit scale.
- **Verification:** default `02/L01` preserved its prior foot positions; `joint_nr=3` moved the foot from (0.000, 0.042, 0.003) m to (-0.022, 0.042, 0.000) m at 20 degrees. Both runs completed; frame-composition error remained 0.000 mm.
- **Learner did:** the learner's prior run of the default lesson is recorded above. The new selector run was teacher-verified; learner has not reported running it.

## 2026-12-08 — preparing L02

- **Question:** Which joints move `left_foot` toward a target, and which targets cannot be reached?
- **Idea set:** finite-difference Jacobian, damped least squares, reachable versus unreachable targets, and singular sensitivity.
- **Visible change:** reachable, sideways, and far targets; compare final errors and x/z paths.
- **Leave out:** collision avoidance, full 6D Jacobians, exact inverse-kinematics solvers, and dynamics.
- **Pilot:** default damping 0.2 reached the reachable target with 4.6 mm error. Sideways target ended 98.1 mm away; far target ended 193.2 mm away. Damping 0.5 reached the nearby target with 7.2 mm error and ended the sideways/far targets 100.9/196.9 mm away.

## 2026-12-08 — L02 delivered

- **Question / key idea:** Finite-difference Jacobians turn site position error into small joint-angle steps. Damped least squares trades accuracy for bounded, stable motion; geometry determines final reach.
- **Delivered:** `lessons/L02-jacobians-and-reaching/LESSON.md`, `lab.py`, `your_turn.py`, and Module 02 map L02. Verified default and `damping=0.5`.
- **Learner did:** ran `lab 02/L02 damping=0.5`; asked what "learned joint sensitivity map" meant; asked for a deeper explanation and why damping helps; asked how to edit `your_turn.py`; clarified reachable, far, and sideways targets.
- **Results:** damping 0.2 gave 4.6 mm reachable error, 98.1 mm sideways error, and 193.2 mm far error. Damping 0.5 gave 7.2 mm, 100.9 mm, and 196.9 mm.
- **Source facts used:** MuJoCo `site_xpos`, finite-difference Jacobian, damped least squares, and the selected leg joint positions.
- **Problems / feedback:** "learned sensitivity" was confusing; the card and follow-up clarified that the Jacobian is calculated numerically, not trained.
