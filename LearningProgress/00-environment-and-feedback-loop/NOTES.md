# Module 00 notes — Environment and feedback loop

Dated history: append entries, never rewrite. Format in the session-handoff skill.

## 2026-12-01 — module started

- Plan: `MAP.md` (written by plan-module).
- Learner did: nothing yet in this module.
- Ranked experiments:
  1. Feedback trace: change target and gain, show a joint-position trace with overshoot and settling.
  2. Fixed controller versus learned policy: compare a fixed hand-written action or policy with a short `dk.train` smoke run and `dk.evaluate`.
- Why this order: L01 establishes the control loop without neural-network complexity; L02 separates action selection from parameter updates.
- Deferred: reward-shape details, observation construction, PPO mechanics, and MicroDuck walking are better taught in Modules 04–10.
- Feasibility: L01 uses short rollouts and no training. L02 uses `dk.train(..., minutes<=10)` on the detected NVIDIA GPU and `dk.evaluate`; first run is infrastructure practice, not a walking baseline.

## 2026-12-01 — L01 preparation

- Experiment: L01 uses a one-joint second-order model to show goal, measurement, action and repeated dynamics.
- Ideas: goal vs observation vs action; proportional feedback; gain versus overshoot and settling.
- Left out: rewards, neural policies, MicroDuck kinematics and the full robot environment; those belong to later modules.
- Question: “explain this lab, which joint it runs” — the initial robot preview mistakenly sent the same feedback target to all 14 joints. Updated it to control only `neck_pitch` (joint index 5 in the actor joint-position slice); other target offsets stay zero. In the preview, the target angle is relative to the default pose. Verified the joint order from the active environment and upstream observation layout.
- Follow-up: added `robot_response.png` when `robot=true`. It plots the commanded `neck_pitch` position target (default pose plus clipped action) and MuJoCo's measured joint position in degrees, sampled once per policy step; the dashed line is the requested target. Verified the default and `target=40 gain=8` runs.
- Bug fix: format an unsettled response as `-` instead of applying a float format to a string. Verified with `duration=0.1`; numeric settling times were already covered by the default run.
- Learner ran `robot=true gain=1`: the requested angle was about 50°, the plotted command settled near 30°, and the measured `neck_pitch` near 40°. Clarified in the lesson that the policy output is a joint-position offset, not torque, so this proportional map can settle short of the requested target.

## 2026-12-01 — L01 Where does feedback act?

- Question / key idea: how a target and measured state produce an action; compared fixed toy dynamics with MuJoCo joint feedback.
- Delivered: `lessons/L01-feedback-loop/LESSON.md`, `figures/map_L01.png`, `lessons/L01-feedback-loop/lab.py`. Verified with default and tweaked robot runs, plus `duration=0.1`; lesson card passes the 200-word budget.
- Learner did: reported running `./lab.sh 00/L01 robot=true gain=1`; asked which joint moves and requested a plot of input versus MuJoCo state.
- Results: the graph shows requested target about 50°, command about 30°, and measured `neck_pitch` about 40°; saved under `lessons/L01-feedback-loop/results/robot=True,gain=1.0/`.
- Source facts used: `microduck_rl/scripts/plot_observations_comparison_plotly.py:51-65` joint order; `microduck_rl/src/mjlab_microduck/tasks/microduck_velocity_env_cfg.py:271-273` action scale.
- Problems / feedback: initial robot preview commanded all joints; narrowed it to `neck_pitch`. The physical-state plot exposed that the output is a position offset, not torque; this behavior is explained in the card.

## 2026-12-01 — L02 preparation

- Experiment: compare a fixed zero-action policy with one short from-scratch training run, then evaluate both without further learning.
- Ideas: action selection versus parameter update; training versus inference; a checkpoint is the saved result of training.
- Left out: PPO math, advantage estimation, reward shaping and walking; those belong in Modules 06–10.
- Lab/test: `lab.py`, `your_turn.py`, and `LESSON.md` prepared for fixed zero-action versus a short from-scratch checkpoint.
- Default 1-minute smoke run measured fixed 42.5 falls per robot-minute and learned 5.0; learned survived 81% with 0.01 m/s forward speed.
- Two-minute tweak measured fixed 42.5 falls per robot-minute and learned 0.0; learned survived 100% with 0.00 m/s. This is balancing/survival, not walking.

## 2026-12-01 — learner question: run policy in duck-sim and inspect forces

- Asked whether the L02 policy can run in `scripts/duck-sim` and whether motor torques and forces can be viewed.
- Answer: not directly; L02 produced a `.pt` training checkpoint, while runtime inference expects a compatible exported ONNX policy and observation/action contract. `duck-sim` runs the real runtime daemons with installed policies; standalone `microduck_rl/scripts/infer_policy.py` accepts compatible ONNX files. Standard debug/CSV output shows observations/actions and control, not a force/torque time-series; instrument MuJoCo/BAM state to record actuator torques and contact forces. The L02 policy emitted joint-target offsets, not torques.
