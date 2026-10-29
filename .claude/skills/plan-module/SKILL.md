---
name: plan-module
description: Start a new module of the MicroDuck robotics/RL course - a big-picture map and 2-3 experiment-sized lessons, each one a hands-on lab where a change shows its effect on robot behavior. Use before the first lesson of any module or when a module's scope changes.
---

# Plan a module

Output: `LearningProgress/<module>/MAP.md` (from [assets/MAP_TEMPLATE.md](assets/MAP_TEMPLATE.md)), map figures, and a short overview message.

## Steps

0. From the repository root, run `lab py .agents/skills/plan-module/scripts/scaffold_module.py <NN>`. It creates `MAP.md`, `NOTES.md`, `TODO.md`, `figures/` and `lessons/`, and never overwrites existing files.
1. Read the module's entry in `LearningPlan/LEARNING_PLAN.md`, the open items in `STATE.md`, and the previous module's `TODO.md`. Every module, including 12 and 13, is planned fresh for this learner; `examples/` shows finished lessons in the target format, as references only.
2. **Big question** in plain words, and the **process** as 4–6 boxes for a map figure (`dk.flow_diagram`; keep the script in `figures/`).
3. **Pick the 2–3 experiments** that teach the module. For each one:
   - one question the learner answers by running it;
   - the 2–4 ideas it teaches (small ideas become bullets inside a lesson, never lessons of their own);
   - **what the learner changes and what behavior changes as a result** (robot GIFs side by side and a metric table, not just a printed value);
   - whether it trains (≤ 10 min per run is pre-approved) and whether it has a `your_turn.py` design task;
   - its rough runtime **on this machine** (`.course/env.json`: on `cpu`, prefer evaluation over training).
   If you cannot name a visible behavior change, the experiment is not ready.
4. **Build track** (Modules 10 on): where the module is about designing a component, one lesson has the learner build their own version first and then compare it with MicroDuck's design and the reasons behind it.
5. Check feasibility: APIs exist, the run fits the budget, and the effect is large enough to see. If unsure, run a quick pilot.
6. If the course stage changed: `lab py LearningPlan/figures/make_course_map.py <stage 0-5>`.
7. Send the overview (≤ 120 words): the module map image, the big question in one line, and a table with one row per lesson (question · what you'll change · what you'll see). End with `▶ Next: reply "start" to begin L01.`

Put the planning detail (ranking, deferred topics, feasibility notes) in `NOTES.md`, not in the overview.
