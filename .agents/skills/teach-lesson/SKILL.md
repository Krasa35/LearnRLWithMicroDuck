---
name: teach-lesson
description: Prepare and deliver one hands-on lesson of the MicroDuck robotics/RL course - a short lesson card, a tested lab the learner runs and tweaks (often with a few minutes of training), and three short chat turns. Use when the learner says "continue", "next lesson", or asks to learn a course topic.
---

# Teach one lesson

A lesson is **one experiment** (20–40 minutes of doing) that teaches 2–4 related ideas. The learner should spend most of the time running, tweaking and watching, and little time reading. Rules: `LearningPlan/TEACHING_RULES.md`. Style: `LearningPlan/WRITING_GUIDE.md`.

## 1. Prepare (before saying anything)

0. Read `LearningProgress/STATE.md`. If the course has not started, use `start-course` instead. Read `LEARNER.md` (level, language, any compute limits) and `.course/env.json` (`launcher`, `device`, `torch_device`, `mujoco_gl`).
1. Read the module's `MAP.md`. No `MAP.md` → use `plan-module` first. If `STATE.md` says a lesson is in progress and its `results/` folders are newer than the last `NOTES.md` entry, ask in one line whether it is finished. If it is, record it with `session-handoff`. If this lesson's `LESSON.md` and `lab.py` already exist (prepared in an earlier session but not delivered), re-run the lab, check the card against the output, and go to section 2.
2. Write in `NOTES.md` (not to the learner): the experiment's question, the 2–4 ideas it teaches, and what you leave out.
3. Design the experiment so a **change shows its consequence in behavior** (rule 4). If the topic is a design choice, include `your_turn.py` (rule 5). Build it with `build-lab`. Check facts against the MicroDuck checkouts and installed libraries (`lab py tools/where.py mjlab`), read-only.
4. **Run it** and look at every output. Size it for this machine: small and evaluation-focused on `cpu`; a result that still makes sense without GIFs when `mujoco_gl` is `null`.
5. Write `lessons/Lnn-name/LESSON.md` from [assets/LESSON_TEMPLATE.md](assets/LESSON_TEMPLATE.md). Prose ≤ 200 words; derivations and source details go in the folded block.
6. Run `lab py LearningProgress/_shared/lesson_stats.py <module>/lessons/<lesson>/LESSON.md`, then the `review-lesson` checklist. Fix until both pass.

## 2. Deliver: three short turns (≤ 120 words each, one picture or code block)

Write in the learner's language. `<launcher>` is `launcher` from `.course/env.json` (`./lab.sh` or `.\lab`). Write skill names the way the learner's agent expects (`$name` in Codex, `/name` in Claude Code, plain elsewhere).

**Turn 1. Start doing.** Module map image + one sentence of context + the experiment in one or two lines of code + the command and how long it takes + what to watch.
`▶ Next: run <launcher> <MM>/L<nn> (about N min), then reply "I ran it" (or "run it for me").`

**Turn 2. Read the result together.** Show their result (side-by-side GIF or comparison table). Two or three sentences: what it shows and why. Offer 1–2 tweaks, each with what to watch, including an edit to `your_turn.py` when the lab has one.
`▶ Next: try <tweak> and reply "I ran <tweak>", or reply "wrap up".`

**Turn 3. Wrap up.** Two-bullet takeaway, one line on what transfers to other robots, then record progress (section 3).
`✅ Progress saved. ▶ Next: close this session, start a new one in this folder, and type teach-lesson continue.`

Between turns:
- **Questions:** answer only the question, at the same brevity. Then `▶ Next:` restating where the lesson stands.
- **`math` / `deeper` / `why` / `source`:** expand fully on that point (use `explain-math`), then return.
- **`faster`:** shorter turns from now on; merge turns 2 and 3.
- **`run it for me`**, or "continue" without having run it: run the lab and show the result.

Do not repeat the card in chat, recap earlier turns, or report verification or status. That goes in `NOTES.md`.

## 3. Finish (in the same turn as turn 3)

Use `session-handoff`: mark the lesson done in `MAP.md`, and set `STATE.md`'s next action to the next lesson. A lesson that is not recorded gets repeated.

## References

- `LearningPlan/WRITING_GUIDE.md`: before → after rewrites; card and turn shapes.
- `examples/`: four finished lessons (Modules 12 and 13) in this format, with measured timings. Use them as format references; never copy them in as the learner's lessons or count them as progress.
- `LearningPlan/examples/`: past failures (scattered lessons, unintroduced methods, results as text).
