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

## 2026-12-07 — learner question: preview a fixed action

- Asked for a MuJoCo visualization of the `torch.full(..., 0.0)` fixed-action policy without training.
- Added `questions/2026-12-07-zero-action-preview/preview.py`: a short MuJoCo rollout with a configurable constant joint-target offset and PNG/GIF output; default is zero offset. It disables scheduled external pushes.
- Verified zero offset, `+0.05` rad, and `-0.05` rad runs without training; generated the default render under the question's `results/offset=0/`.

## 2026-12-07 — learner question: interpret environment log

- Asked what the MuJoCo environment and manager tables mean.
- Answer focus: one GPU environment, 200 Hz physics and 50 Hz actions; reset/startup randomization config; action vs observations and actor vs critic; stop conditions and weighted rewards; curriculum/metric managers are configuration, not evidence that policy training occurred in the preview.

## 2026-12-07 — learner question: distinguish course helpers and upstream repos

- Asked whether `dk.make_env` is from duckkit and how duckkit, microduck, and microduck_rl differ.
- Answer: duckkit is a helper library inside LearnRLWithMicroDuck, not a separate vendor repo. It wraps environment creation and lab tasks; microduck_rl (Pollen Robotics) contains RL tasks/training/simulation/export; microduck (Pollen Robotics) contains the robot runtime and `duck-sim`, which connects those runtime daemons to a MuJoCo body.

## 2026-12-08 — L02 delivered, results pending learner wrap-up

- On learner request `teach-lesson continue`, ran `./lab.sh 00/L02` again.
- Measured this run: fixed baseline 41.2 falls per robot-minute, 0% survived, 0.02 m/s; learned checkpoint 6.2 falls per robot-minute, 81% survived, 0.00 m/s.
- Inspected training/inference plot and extracted `results/default/compare-frame.png` from the generated comparison GIF for display. Interpretation: brief training improved survival in this evaluation, but neither speed nor duration establishes walking quality.
- Offered longer training (`minutes=2`) or a changed constant action via `your_turn.py` as the learner's next experiment. Do not mark L02 complete until learner wraps up.

## 2026-12-08 — learner ran L02 with minutes=2

- Learner reported running `lab 00/L02 minutes=2`.
- Inspected saved metrics: fixed baseline 42.5 falls/min, 0% survived, 0.021 m/s; learned policy 0 falls/min, 100% survived, 0.0001 m/s over the 6-second evaluation.
- Compared with the one-minute result, extra training improved survival in this evaluation, not walking speed. Extracted `results/minutes=2.0/compare-frame.png` from the GIF to show the run. L02 remains pending learner wrap-up.

## 2026-12-08 — L02 Fixed rule or learned policy?

- Question / key idea: distinguish action selection from training updates; identify how a learned policy differs from a constant action.
- Delivered: `lessons/L02-fixed-rule-and-learning/LESSON.md`, `lab.py`, `your_turn.py`; ran the lab with 1-minute and 2-minute training settings and inspected training/inference plots and MuJoCo comparisons.
- Learner did: reported running `minutes=2`; changed the fixed action constant to `0.3` and reported seeing slight robot movement. Asked what `torch.full` does and how to interpret the fixed-versus-learned image.
- Results: 2-minute evaluation: fixed 42.5 falls/robot-minute, 0% survived, 0.021 m/s; learned 0 falls/robot-minute, 100% survived, 0.0001 m/s. Survival improved; walking was not demonstrated. Learner observed slight movement at the nonzero constant; no metric reported.
- Result image: `lessons/L02-fixed-rule-and-learning/results/minutes=2.0/compare-frame.png`.
- Problems / feedback: learner asked several clarifying questions about environment creation, repository roles, action constants, and the GIF comparison; answered with the relevant component distinctions. No correction to teaching recorded.

## 2026-12-08 — learner question: does the fixed 0.3 affect the network?

- Asked: “so what my neural network maintain with this 0.3 that is different from 0.0”
- Answer: the edited `your_turn.py` fixed baseline is not a neural network. Its constant changes joint-target offsets only; the separately trained checkpoint and its parameters are unchanged.
- Page fix: clarified this distinction in `lessons/L02-fixed-rule-and-learning/LESSON.md`.
