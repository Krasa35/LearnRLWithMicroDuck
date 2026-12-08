"""02.L02: Which joints move a site toward a target, and which targets cannot be reached?

Run: lab 02/L02
Tweak: lab 02/L02 damping=0.5
Design: edit your_turn.py
"""
import duckkit as dk

run = dk.lab_config(
    {"damping": 0.2},
    help={"damping": "damped least-squares scale; unitless"},
)

import matplotlib.pyplot as plt
import mujoco
import numpy as np

from your_turn import reach_step

XML = dk.RL_REPO / "src/mjlab_microduck/robot/microduck/scene_walk.xml"
model = mujoco.MjModel.from_xml_path(str(XML))
key = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, "STAND")
site = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SITE, "left_foot")
joint_names = ["left_hip_pitch", "left_knee", "left_ankle"]
joint_ids = [
    mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)
    for name in joint_names
]
qadr = [model.jnt_qposadr[joint] for joint in joint_ids]

data = mujoco.MjData(model)
mujoco.mj_resetDataKeyframe(model, data, key)
mujoco.mj_forward(model, data)
start = data.site_xpos[site].copy()

def jacobian():
    result = np.empty((3, len(qadr)))
    epsilon = 1e-6
    for column, address in enumerate(qadr):
        original = data.qpos[address]
        data.qpos[address] = original + epsilon
        mujoco.mj_forward(model, data)
        plus = data.site_xpos[site].copy()
        data.qpos[address] = original - epsilon
        mujoco.mj_forward(model, data)
        minus = data.site_xpos[site].copy()
        data.qpos[address] = original
        result[:, column] = (plus - minus) / (2 * epsilon)
    mujoco.mj_forward(model, data)
    return result

def solve(target):
    mujoco.mj_resetDataKeyframe(model, data, key)
    path = [data.site_xpos[site].copy()]
    damping = float(run.cfg.damping)
    for _ in range(100):
        mujoco.mj_forward(model, data)
        position_error = target - data.site_xpos[site]
        if np.linalg.norm(position_error) < 1e-4:
            break
        delta = reach_step(jacobian(), position_error, damping)
        for address, change in zip(qadr, delta):
            data.qpos[address] += float(change)
        mujoco.mj_forward(model, data)
        path.append(data.site_xpos[site].copy())
    return np.asarray(path), float(np.linalg.norm(target - data.site_xpos[site]))

targets = {
    "reachable": start + np.array([0.08, 0.0, 0.05]),
    "sideways": start + np.array([0.0, 0.10, 0.02]),
    "far": start + np.array([0.30, 0.0, 0.15]),
}
paths = {}
final_errors = {}
final_qpos = {}
for name, target in targets.items():
    paths[name], final_errors[name] = solve(target)
    final_qpos[name] = data.qpos.copy()

J = jacobian()
singular_values = np.linalg.svd(J, compute_uv=False)

print(f"{'target':<12}{'start m':>10}{'final m':>10}{'final error mm':>16}")
for name, target in targets.items():
    print(f"{name:<12}{np.linalg.norm(paths[name][0]-start):10.3f}"
          f"{np.linalg.norm(paths[name][-1]-start):10.3f}"
          f"{final_errors[name]*1000:16.1f}")
print("sensitivity m/rad:", "  ".join(f"{value:.3f}" for value in singular_values))

fig, ax = plt.subplots(figsize=(7, 5))
for name, path in paths.items():
    ax.plot(path[:, 0], path[:, 2], "o-", linewidth=2, label=name)
    ax.scatter([targets[name][0]], [targets[name][2]], marker="x", s=100)
for name in targets:
    ax.annotate(name, (targets[name][0], targets[name][2]),
                xytext=(5, 5), textcoords="offset points")
ax.set(xlabel="left-foot x (m)", ylabel="left-foot z (m)",
       title="Jacobian steps move the site toward target positions")
ax.grid(alpha=0.25)
dk.save_fig(fig, run.out / "reaching_paths.png")

run.save_json("metrics.json", {
    "start_m": start.tolist(),
    "damping": float(run.cfg.damping),
    "targets_m": {name: target.tolist() for name, target in targets.items()},
    "final_error_mm": {name: error * 1000 for name, error in final_errors.items()},
    "singular_values_m_per_rad": singular_values.tolist(),
})

if dk.can_render():
    frames = []
    labels = []
    for name in targets:
        mujoco.mj_resetDataKeyframe(model, data, key)
        data.qpos[:] = final_qpos[name]
        mujoco.mj_forward(model, data)
        renderer = mujoco.Renderer(model, 360, 480)
        camera = mujoco.MjvCamera()
        mujoco.mjv_defaultFreeCamera(model, camera)
        camera.lookat[:] = targets[name]
        camera.distance = 0.65
        camera.azimuth = 45
        camera.elevation = -20
        renderer.update_scene(data, camera=camera)
        frames.append(renderer.render().copy())
        labels.append(name)
        renderer.close()
    dk.save_gif(dk.side_by_side([[frame] for frame in frames], labels), run.out / "compare.gif")
