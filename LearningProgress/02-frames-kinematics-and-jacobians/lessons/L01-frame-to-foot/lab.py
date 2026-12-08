"""02.L01: How do leg joint angles place a foot in the world?

Run: lab 02/L01
Tweak: lab 02/L01 bend=30
"""
import duckkit as dk

run = dk.lab_config(
    {"bend": 20.0,
    "joint_nr": None},
    help={"bend": "left-leg bend amplitude in degrees",
    "joint_nr": "joint index from the list below (0-13); omit for the three-joint bend"
    },
)

import matplotlib.pyplot as plt
import mujoco
import numpy as np

XML = dk.RL_REPO / "src/mjlab_microduck/robot/microduck/scene_walk.xml"
model = mujoco.MjModel.from_xml_path(str(XML))
key = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, "STAND")
site = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SITE, "left_foot")

bend = float(run.cfg.bend)
poses = {"STAND": 0.0, "bend": bend, "bend 30": 30.0}
positions = {}
errors = {}
frames_by_pose = {}

joint_names = [
    "left_hip_yaw",
    "left_hip_roll",
    "left_hip_pitch",
    "left_knee",
    "left_ankle",
    "neck_pitch",
    "head_pitch",
    "head_yaw",
    "head_roll",
    "right_hip_yaw",
    "right_hip_roll",
    "right_hip_pitch",
    "right_knee",
    "right_ankle"
]

if run.cfg.joint_nr is not None:
    joint_nr = int(run.cfg.joint_nr)
    if not (0 <= joint_nr < len(joint_names)):
        raise ValueError(f"joint_nr must be in [0, {len(joint_names)}), got {joint_nr}")
    joint_names = [joint_names[joint_nr]]
else:
    joint_names = ["left_hip_pitch", "left_knee", "left_ankle"]

joint_scales = {
    "left_hip_pitch": 0.5,
    "left_knee": -1.0,
    "left_ankle": 0.5,
}

for label, degrees in poses.items():
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, key)
    angle = np.deg2rad(degrees)
    for name in joint_names:
        joint = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)
        scale = joint_scales.get(name, 1.0)
        data.qpos[model.jnt_qposadr[joint]] = scale * angle
    mujoco.mj_forward(model, data)

    mu_pos = data.site_xpos[site].copy()
    body = model.site_bodyid[site]
    body_rotation = data.xmat[body].reshape(3, 3)
    frame_pos = data.xpos[body] + body_rotation @ model.site_pos[site]
    positions[label] = mu_pos
    errors[label] = float(np.linalg.norm(frame_pos - mu_pos) * 1000)

    frames = []
    if dk.can_render():
        renderer = mujoco.Renderer(model, 360, 480)
        camera = mujoco.MjvCamera()
        mujoco.mjv_defaultFreeCamera(model, camera)
        camera.lookat[:] = mu_pos
        camera.distance = 0.65
        camera.azimuth = 45
        camera.elevation = -20
        renderer.update_scene(data, camera=camera)
        frames.append(renderer.render().copy())
        renderer.close()
    frames_by_pose[label] = frames

print(f"{'pose':>10}{'x m':>10}{'y m':>10}{'z m':>10}{'frame error mm':>16}")
for label, p in positions.items():
    print(f"{label:>10}{p[0]:10.3f}{p[1]:10.3f}{p[2]:10.3f}{errors[label]:16.3f}")

run.save_json("metrics.json", {
    "runs": {
        label: {
            "left_foot_x_m": float(p[0]),
            "left_foot_y_m": float(p[1]),
            "left_foot_z_m": float(p[2]),
            "frame_error_mm": errors[label],
        }
        for label, p in positions.items()
    }
})

fig, ax = plt.subplots(figsize=(7, 5))
xs = [p[0] for p in positions.values()]
zs = [p[2] for p in positions.values()]
ax.plot(xs, zs, "o-", linewidth=2)
for label, p in positions.items():
    ax.annotate(label, (p[0], p[2]), xytext=(5, 5), textcoords="offset points")
ax.set(xlabel="left-foot x (m)", ylabel="left-foot z (m)", title="Leg bend moves the foot in world coordinates")
ax.grid(alpha=0.25)
dk.save_fig(fig, run.out / "foot_positions.png")

if dk.can_render():
    dk.save_gif(
        dk.side_by_side(
            [frames_by_pose[label] for label in poses],
            list(poses),
        ),
        run.out / "compare.gif",
    )
