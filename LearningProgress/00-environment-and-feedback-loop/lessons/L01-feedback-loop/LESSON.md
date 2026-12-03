# 00.L01 Where does feedback act?

![Module map](../../figures/map_L01.png)

Set a goal, compare your measured position with it, and send an action back to the joint.

```python
error = target - position
action = joint_action(error, gain)
velocity += (action - damping * velocity) * dt
position += velocity * dt
```

🔧 **Run:** `lab 00/L01` (about 1 min). **Watch:** whether the response stays near the target, and how far it overshoots.

**Try:**
- `lab 00/L01 target=40 gain=8` → watch whether the new target settles and whether gain increases oscillation.
- `lab 00/L01 robot=true` → compare commanded and measured `neck_pitch` in `robot_response.png`; watch the same run in `robot.gif`.
- Edit `your_turn.py`: add deadband or scale the gain → watch how error correction changes.

**Takeaway:** A feedback controller compares goal and measurement to choose an action. Gain changes the response; dynamics and damping determine whether the result is smooth or oscillatory.

<details><summary>math · source</summary>

For `e = target - position`, the toy model uses `u = gain * e`. The MicroDuck preview plots its commanded joint target and physical `neck_pitch` angle from MuJoCo; the target is a relative offset from the default pose. Only `neck_pitch` receives a nonzero action. Here the policy output is a joint-position offset, not torque, so `gain * error` can retreat as the error shrinks and settle short of the requested target.

</details>

<sub>Sources: the method is standard feedback control; MicroDuck maps observations and actions through its configured environment in Module 08. New term: feedback controller — a rule that chooses actions from measured error. `lab` = `./lab.sh`, or `.\lab` on Windows.</sub>
