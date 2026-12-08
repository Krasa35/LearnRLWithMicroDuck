# 01.L01 What do the model numbers describe?

![Module map](../../figures/map_L01.png)

A robot model separates coordinates, joints, actuators, and bodies. This experiment compares three initial pitches and shows where the same model falls.

```python
model = mujoco.MjModel.from_xml_path(scene_xml)
print(model.nq, model.nv, model.nu, model.njnt)
```

**Run:** `lab 01/L01` (about 1 min). **Watch:** final height and tilt in `height_and_tilt.png`, and all three pitches in `compare.gif`.

**Try:**
- `lab 01/L01 pose=STAND tilt=30` → compare the STAND keyframe and a steeper pitch.
- Add a print loop for joint names and ranges; ask whether names, indices, and units are enough to drive a joint.

**Takeaway:** `nq` and `nv` can differ because one free joint has 7 position coordinates but 6 velocity coordinates. `nu` is actuator commands, not necessarily physical joint count.

<details><summary>source</summary>

MicroDuck reports `nq=21`, `nv=20`, `nu=14`, and `15` joints: one free joint plus 14 hinge joints. The XML reports 14 hinge joint names and 14 actuator controls. The first 7 `qpos` values belong to the free trunk pose: 3 position and 4 quaternion coordinates.

</details>

<sub>Sources: MuJoCo model loaded from `robot/microduck/scene_walk.xml`; standard MuJoCo generalized-coordinate conventions. `lab` = `./lab.sh`, or `.\lab` on Windows.</sub>
