"""01.L01: How do model numbers and an initial tilt determine the first motion?

Run: lab 01/L01
Tweak: lab 01/L01 tilt=30 duration=2.0
"""
import duckkit as dk

run = dk.lab_config(
    {"tilt": 15.0, "duration": 2.0, "pose": "INIT"},
    help={
        "tilt": "pitch of the trunk away from upright, in degrees",
        "duration": "simulation time in seconds",
        "pose": "starting keyframe: INIT, STAND, SIT, or FOLD",
    },
)

import matplotlib.pyplot as plt
import mujoco
import numpy as np

XML = dk.RL_REPO / "src/mjlab_microduck/robot/microduck/scene_walk.xml"
compare_tilts = sorted(set([0.0, float(run.cfg.tilt), 30.0]))[:3]
pose = str(run.cfg.pose).upper()
duration = float(run.cfg.duration)

model = mujoco.MjModel.from_xml_path(str(XML))
key_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_KEY, pose)
if key_id < 0:
    raise ValueError(f"Unknown keyframe {pose}; use INIT, STAND, SIT, or FOLD")

traces = {}
frames_by_tilt = {}
floor_geom = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "floor")
trunk_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "trunk_base")

for tilt_deg in compare_tilts:
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, key_id)
    angle = np.deg2rad(tilt_deg)
    data.qpos[3:7] = [np.cos(angle / 2), 0.0, np.sin(angle / 2), 0.0]
    mujoco.mj_forward(model, data)
    times, heights, tilts, contacts = [], [], [], []
    frames = []
    renderer = mujoco.Renderer(model, 360, 480) if dk.can_render() else None
    steps = int(round(duration / model.opt.timestep))
    for step in range(steps):
        mujoco.mj_step(model, data)
        if step % 8 == 0:
            times.append((step + 1) * model.opt.timestep)
            heights.append(float(data.qpos[2]))
            z_axis_world = data.xmat[trunk_id].reshape(3, 3)[:, 2]
            tilt = np.rad2deg(np.arccos(np.clip(z_axis_world[2], -1.0, 1.0)))
            tilts.append(float(tilt))
            contact_count = sum(
                data.contact[i].geom1 == floor_geom or data.contact[i].geom2 == floor_geom
                for i in range(data.ncon)
            )
            contacts.append(contact_count)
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
    traces[tilt_deg] = (np.asarray(times), np.asarray(heights), np.asarray(tilts), np.asarray(contacts))
    frames_by_tilt[tilt_deg] = frames

print(f"{'model':>18}{'nq':>5}{'nv':>5}{'nu':>5}{'joints':>8}")
print(f"{'MicroDuck':>18}{model.nq:5d}{model.nv:5d}{model.nu:5d}{model.njnt:8d}")
print(f"\n{'tilt deg':>10}{'height m':>12}{'tilt deg':>12}{'floor contacts':>16}")
for tilt_deg, (_, heights, tilts, contacts) in traces.items():
    print(f"{tilt_deg:10.0f}{heights[-1]:12.3f}{tilts[-1]:12.1f}{contacts[-1]:16d}")

run.save_json("metrics.json", {
    "model": {"nq": model.nq, "nv": model.nv, "nu": model.nu, "njnt": model.njnt},
    "runs": {
        str(tilt): {
            "final_height_m": float(heights[-1]),
            "final_tilt_deg": float(tilts[-1]),
            "floor_contacts": int(contacts[-1]),
        }
        for tilt, (_, heights, tilts, contacts) in traces.items()
    },
})

fig, axes = plt.subplots(2, 1, figsize=(7, 6), sharex=True)
for tilt_deg, (times, heights, tilts, _) in traces.items():
    axes[0].plot(times, heights, label=f"{tilt_deg:g} deg")
    axes[1].plot(times, tilts, label=f"{tilt_deg:g} deg")
axes[0].set(ylabel="trunk height (m)", title=f"{pose} pose: trunk motion")
axes[1].set(xlabel="time (s)", ylabel="tilt from upright (deg)")
axes[1].legend()
dk.save_fig(fig, run.out / "height_and_tilt.png")

dk.save_gif(
    dk.side_by_side(
        [frames_by_tilt[t] for t in compare_tilts],
            [f"{t:g} deg pitch" for t in compare_tilts],
    ),
    run.out / "compare.gif",
)
