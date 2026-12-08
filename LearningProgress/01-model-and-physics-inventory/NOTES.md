# Module 01 notes — Model and physics inventory

Dated history: append entries, never rewrite. Format in the session-handoff skill.

## 2026-12-08 — module started

- Plan: `MAP.md` (written by plan-module).
- Learner did: nothing yet in this module.

## 2026-12-08 — planned experiments

- **Big question:** How does a robot model turn coordinates and forces into motion?
- **L01 question:** What do the model numbers describe?
- **L01 idea set:** generalized position versus velocity coordinates, free joints and quaternion coordinates, joint versus actuator versus action dimensions, and units/ranges.
- **L01 visible change:** vary a documented keyframe or initial tilt and compare height/tilt plots and a rendered settle/fall frame.
- **L02 question:** What happens when contact support disappears?
- **L02 idea set:** gravity, constraints, collision geometry, contact support, and visual meshes versus collision geoms.
- **L02 visible change:** remove a foot collision geom or floor geom and compare height, tilt, and contact count; keep the XML read-only.
- **L01/L02 leave out:** full frame kinematics, Jacobians, actuator dynamics, and state estimation. These belong to Modules 02–04.
- **Feasibility:** local checkout has `robot_walk.xml`, `scene_walk.xml`, `robot_groundcontact_rollers.xml`, and `microduck_constants.py`; direct MuJoCo XML loading is sufficient and avoids a training run.
- **Machine fit:** NVIDIA GPU with EGL; both lessons use short headless simulations and small rendered frames. CPU behavior was not piloted.

## 2026-12-08 — L01 prepared and piloted

- Ran `lab 01/L01` in about 2 seconds of GPU setup plus the short simulation.
- Measured MicroDuck model: `nq=21`, `nv=20`, `nu=14`, `njnt=15`, with one free joint and 14 hinge joints.
- Default INIT run final states for 0/15/30 deg pitch: height -0.102/-0.100/-0.099 m, tilt 162.0/168.4/172.4 deg.
- STAND tweak run: 0/15/30 deg pitch ended at 168.1/167.7/176.9 deg tilt and -0.102/-0.105/-0.106 m height.
- Verified `height_and_tilt.png` and `compare.gif` were generated in the default and STAND result folders.

## 2026-12-08 — L01 delivered and learner ran it

- **Question / key idea:** Model dimensions and initial pose affect motion through free joints, hinge joints, actuators, gravity, and collision.
- **Delivered:** LESSON.md, lab.py, map_L01.png, height_and_tilt.png, and compare.gif.
- **Learner did:** ran `lab 01/L01`; ran `lab 01/L01 pose=STAND tilt=30`; asked for a deeper explanation.
- **Results:** measured `nq=21`, `nv=20`, `nu=14`, and `njnt=15`. INIT 0/15/30 deg runs ended at 162.0/168.4/172.4 deg tilt. STAND 0/15/30 deg runs ended at 168.1/167.7/176.9 deg tilt.
- **Source facts used:** `scene_walk.xml`, keyframes INIT/STAND, and MuJoCo model properties in the local selected checkout.
- **Problems / feedback:** no learner correction. The first run had a fixed-frame key mismatch, which was corrected before the successful default run.

## 2026-12-08 — preparing L02

- **Question:** What happens when floor or foot collision support disappears?
- **Idea set:** gravity continues to act; constraints and collision geoms turn surfaces into support; visual meshes do not create contacts; foot and floor contact geometries are separate assumptions.
- **Visible change:** compare normal support, feet without collision, and a floor without collision; show final height, tilt, floor-contact count, and side-by-side frames.
- **Leave out:** contact friction coefficients, contact force fields, and self-collision; those are follow-up settings, not needed for this experiment.

## 2026-12-08 — learner asked how to enable all collisions

- **Question:** What should I do to enable all collisions?
- **Answer:** Use the `scene_allcollisions.xml` wrapper or `MICRODUCK_ALLCOLLISIONS_ROBOT_CFG`; it loads `robot_allcollisions.xml` with every part carrying a collision geom. The direct MuJoCo equivalent is `mujoco.MjModel.from_xml_path(...)`.
- **Clarification:** `contype` and `conaffinity` control whether geoms can collide. For the lab, setting them back to `1` enables a selected pair. To enable all MicroDuck parts, switch to the full-collision exported model rather than naming and enabling geoms one by one.

## 2026-12-08 — L02 collision support delivered

- **Question / key idea:** What happens when floor or foot collision support disappears?
- **Delivered:** LESSON.md, lab.py, map L02, height-and-tilt plots, and side-by-side GIFs in the lesson results folders.
- **Learner did:** wrapped up the lesson. The agent ran the default, duration=3.0, and tilt=30.0 variants; no result setting was claimed as learner-run.
- **Results:** In the 3-second run, floor-and-feet support had 4 floor-foot contacts and settled at -0.105 m trunk height with 177.5 deg tilt. Foot-removed and floor-removed settings fell to -43.878 m and kept 0 contacts.
- **Source facts used:** `scene_walk.xml`, named foot collision geoms in `robot_walk.xml`, and MuJoCo `contype`/`conaffinity` runtime masking.
- **Problems / feedback:** no learner correction.
