# 02.L01: How do leg angles place a foot in the world?

![Module map](../../figures/map_L01.png)

This module connects joint angles to positions. Change a single joint and see how the left foot moves in world coordinates.

```python
angle = np.deg2rad(degrees)
joint = joint_names[joint_nr]  # select one of 14 joints
joint_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, joint)
scale = joint_scales.get(joint, 1.0)
data.qpos[model.jnt_qposadr[joint_id]] = scale * angle
mujoco.mj_forward(model, data)
```

🔧 **Run:** `lab 02/L01` (about 10 seconds). **Watch:** whether the foot position changes and whether the frame check is near zero error.

**Try:**
- `lab 02/L01 bend=30` → compare a larger bend.
- `lab 02/L01 joint_nr=3` → bend only the left knee and watch the foot path.

**Takeaway:** A joint angle changes a body rotation, and composed body transforms place a site in the world frame.

<details><summary>frames · source</summary>

The foot site is expressed relative to its ankle body. World position is `body position + body rotation × site position`.

This lab checks that composition against MuJoCo's `site_xpos`. The result should be close to machine precision.

</details>

<sub>Sources: MuJoCo `MjModel`, `MjData.site_xpos`, and `scene_walk.xml`; no upstream files copied. New terms: frame — the coordinate system used to describe a position or rotation. `lab` = `./lab.sh`, or `.\lab` on Windows.</sub>
