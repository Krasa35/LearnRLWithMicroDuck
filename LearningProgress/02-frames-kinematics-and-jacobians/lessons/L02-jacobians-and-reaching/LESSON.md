# 02.L02: Which joints move a site toward a target?

![Module map](../../figures/map_L02.png)

This experiment turns a site position error into small joint-angle changes.

```python
J = finite_difference_jacobian(joint_names, site)
step = J.T @ np.linalg.solve(J @ J.T + damping**2 * I, target - site)
for address, change in zip(qadr, step):
    data.qpos[address] += change
```

**Run:** `lab 02/L02` (about 10 seconds). **Watch:** final target error and the path in `reaching_paths.png`.

**Try:**
- `lab 02/L02 damping=0.5` → compare stronger damping.
- Edit `your_turn.py` → change how the same Jacobian solves each step.

**Takeaway:** Finite differences measure joint sensitivity. Damped least squares uses that sensitivity to reduce a target error; geometry limits final error.

<details><summary>math · why · source</summary>

The Jacobian `J` is `d(site position)/d(joint angle)`. Damped least squares computes `J.T (J J.T + lambda² I)^-1 e`.

It favors small, bounded steps when joints overlap or become poorly conditioned. Three joints can reach many nearby 3D offsets, but not every target.

</details>

<sub>Sources: MuJoCo `MjData.site_xpos`, finite differences, and damped least squares. New terms: Jacobian — motion sensitivity; damping — a stabilizing penalty. `lab` = `./lab.sh`, or `.\lab` on Windows.</sub>
