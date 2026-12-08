"""01.L02: What happens when collision support disappears?

Run: lab 01/L02
Tweak: lab 01/L02 duration=3.0 tilt=15
"""
import duckkit as dk

run = dk.lab_config(
    {"duration": 2.0, "tilt": 15.0, "pose": "STAND"},
    help={
        "duration": "simulation time in seconds",
        "tilt": "extra pitch of the trunk, in degrees",
        "pose": "starting keyframe: INIT or STAND",
    },
)

import matplotlib.pyplot as plt
import mujoco
import numpy as np

# print(dk.RL_REPO)
XML = dk.RL_REPO / "src/mjlab_microduck/robot/microduck/scene_rollers.xml"
model = mujoco.MjModel.from_xml_path(str(XML))
key_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, str(run.cfg.pose).upper())
if key_id < 0:
    raise ValueError(f"Unknown keyframe {run.cfg.pose}; use INIT or STAND")

floor_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "floor")
left_foot_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "left_foot_collision")
right_foot_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "right_foot_collision")
trunk_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "trunk_base")
foot_ids = {left_foot_id, right_foot_id}

settings = {
    "floor_and_feet": "floor + feet",
    "feet_removed": "feet collision off",
    "floor_removed": "floor collision off",
}
traces = {}
frames_by_setting = {}

for setting, label in settings.items():
    model.geom_contype[:] = np.maximum(model.geom_contype[:], 0)
    model.geom_conaffinity[:] = np.maximum(model.geom_conaffinity[:], 0)
    model.geom_contype[floor_id] = 1
    model.geom_conaffinity[floor_id] = 1
    model.geom_contype[left_foot_id] = 1
    model.geom_conaffinity[left_foot_id] = 1
    model.geom_contype[right_foot_id] = 1
    model.geom_conaffinity[right_foot_id] = 1
    if setting == "feet_removed":
        model.geom_contype[left_foot_id] = 0
        model.geom_conaffinity[left_foot_id] = 0
        model.geom_contype[right_foot_id] = 0
        model.geom_conaffinity[right_foot_id] = 0
    elif setting == "floor_removed":
        model.geom_contype[floor_id] = 0
        model.geom_conaffinity[floor_id] = 0

    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, key_id)
    angle = np.deg2rad(float(run.cfg.tilt))
    data.qpos[3:7] = [np.cos(angle / 2), 0.0, np.sin(angle / 2), 0.0]
    mujoco.mj_forward(model, data)

    times, heights, tilts, contacts = [], [], [], []
    frames = []
    renderer = mujoco.Renderer(model, 360, 480) if dk.can_render() else None
    steps = int(round(float(run.cfg.duration) / model.opt.timestep))
    for step in range(steps):
        mujoco.mj_step(model, data)
        if step % 8 == 0:
            times.append((step + 1) * model.opt.timestep)
            heights.append(float(data.qpos[2]))
            z_world = data.xmat[trunk_id].reshape(3, 3)[:, 2]
            tilts.append(float(np.rad2deg(np.arccos(np.clip(z_world[2], -1.0, 1.0)))))
            floor_contacts = sum(
                (data.contact[i].geom1 == floor_id or data.contact[i].geom2 == floor_id)
                and (data.contact[i].geom1 in foot_ids or data.contact[i].geom2 in foot_ids)
                for i in range(data.ncon)
            )
            contacts.append(floor_contacts)
            if renderer is not None:
                camera = mujoco.MjvCamera()
                mujoco.mjv_defaultFreeCamera(model, camera)
                camera.lookat[:] = data.qpos[:3]
                camera.distance = 0.65
                camera.azimuth = 135
                camera.elevation = -20
                renderer.update_scene(data, camera=camera)
                frames.append(renderer.render().copy())
    if renderer is not None:
        renderer.close()
    traces[setting] = (np.asarray(times), np.asarray(heights), np.asarray(tilts), np.asarray(contacts))
    frames_by_setting[setting] = frames

print(f"{'support':>16}{'height m':>12}{'tilt deg':>12}{'floor+foot contacts':>22}")
for setting, (_, heights, tilts, contacts) in traces.items():
    print(f"{settings[setting]:>16}{heights[-1]:12.3f}{tilts[-1]:12.1f}{contacts[-1]:22d}")

run.save_json("metrics.json", {
    "runs": {
        setting: {
            "final_height_m": float(heights[-1]),
            "final_tilt_deg": float(tilts[-1]),
            "floor_foot_contacts": int(contacts[-1]),
        }
        for setting, (_, heights, tilts, contacts) in traces.items()
    }
})

fig, axes = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
for setting, (times, heights, tilts, _) in traces.items():
    axes[0].plot(times, heights, label=settings[setting])
    axes[1].plot(times, tilts, label=settings[setting])
axes[0].set(ylabel="trunk height (m)", title=f"{str(run.cfg.pose).upper()} pose: collision support")
axes[1].set(xlabel="time (s)", ylabel="tilt from upright (deg)")
axes[1].legend()
dk.save_fig(fig, run.out / "height_and_tilt.png")

dk.save_gif(
    dk.side_by_side(
        [frames_by_setting[s] for s in settings],
        list(settings.values()),
    ),
    run.out / "compare.gif",
)
