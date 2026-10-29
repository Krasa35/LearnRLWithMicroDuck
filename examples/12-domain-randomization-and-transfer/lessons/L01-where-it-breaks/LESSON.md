# 12.L01 Where does a trained duck break?

![Module map](../../figures/map_L01.png)

A real robot never matches the simulator exactly. First, find which mismatches hurt.

```python
policy = dk.shared_policy()            # one trained policy (it balances; walking needs longer training)
for mu in [0.05, 0.1, 0.2, 0.4, 1.0]:          # floor friction: ice ... rubber
    dk.evaluate(policy, test_configure=lambda cfg: dk.set_physics(cfg, friction=mu))
```

🔧 **Run:** `lab example 12/L01` (about 4 min; the first time it trains the shared policy, about 10 min).
**Watch:** `compare.gif`, the same policy on ice, a slippery floor and a normal floor. Then drag the slider in `explore.html`.

**Try:**
- `lab example 12/L01 knob=delay`: commands arrive later (training only saw 15–30 ms).
- `lab example 12/L01 knob=voltage`: weaker battery.

**Takeaway:** a *sensitivity sweep* holds the policy fixed and changes one physical quantity. Its curve shows which mismatch to measure on the real robot, or to train against, which is the next lesson.

<details><summary>why MicroDuck randomizes these · source</summary>

- **Voltage:** battery voltage drops as it discharges and sags under load. MicroDuck samples 6.5–8.2 V per robot, plus a load-dependent sag (`microduck_constants.py`, `_BAM_ACTUATOR_KWARGS`).
- **Delay:** USB and servo-bus latency; training uses 3–6 physics steps (15–30 ms).
- **Friction:** floors differ. Joint friction is randomized through the actuator model's friction scale, because MuJoCo's own joint friction is zeroed under that model (upstream `AGENTS.md`).
- Each test uses 16 robots for 6 s, with no pushes and no sensor noise.

</details>

<sub>Sources: `microduck_rl` constants and `AGENTS.md` (Pollen Robotics, Apache-2.0); Tobin et al., *Domain Randomization*, IROS 2017. New term: **sensitivity sweep**, see the takeaway. `lab` = `./lab.sh`, or `.\lab` on Windows.</sub>
