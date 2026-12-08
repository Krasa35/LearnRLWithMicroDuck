# 01.L02 What happens when collision support disappears?

![Module map](../../figures/map_L02.png)

The model has already shown coordinates and poses. Now gravity, constraints, and collision geoms determine whether MicroDuck remains supported.

```python
model.geom_contype[foot_id] = 0
model.geom_conaffinity[foot_id] = 0
```

**Run:** `lab 01/L02` (about 1 min). **Watch:** the final height and tilt in `height_and_tilt.png`, and floor versus foot support in `compare.gif`.

**Try:**
- `lab 01/L02 duration=3.0` → give the fall more time.
- `lab 01/L02 tilt=30` → start with a larger pitch and compare the same support settings.

**Takeaway:** Gravity acts on every setting. Collision geoms convert surface overlap into constraints, while visual meshes do not create support.

<details><summary>source</summary>

The scene includes `robot_walk.xml` and a named `floor` plane. MuJoCo loads named foot collision geoms `left_foot_collision` and `right_foot_collision`. This lab masks their collision flags or the floor flag in memory; it does not edit upstream XML.

</details>

<sub>Sources: `robot/microduck/scene_walk.xml` and `robot/microduck/robot_walk.xml`; standard MuJoCo collision groups. `lab` = `./lab.sh`, or `.\lab` on Windows.</sub>
