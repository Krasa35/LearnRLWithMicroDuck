---
name: review-lesson
description: Check a drafted MicroDuck lesson card or teaching message against the course's reading budget and teaching rules, and cut or rewrite what fails, before the learner sees it. Use before delivering every lesson, module overview, or long explanation.
---

# Review before delivery

Do not show this checklist to the learner. Fix every "no" by cutting or rewriting; never by adding text.

## Budget (check first)

1. `lab py LearningProgress/_shared/lesson_stats.py <module>/lessons/<lesson>/LESSON.md` passes (≤ 200 words of prose).
2. Each chat turn is ≤ 120 words, plus one picture or code block.
3. Did you cut about 40% after drafting? No restated question, no recap, no status or verification report, no hedges (see `LearningPlan/WRITING_GUIDE.md`).

## Substance

4. **Experiment-sized?** One experiment that teaches 2–4 ideas. Nothing that is "just one sentence" stretched into a section.
5. **Doing first?** The learner runs, edits or drags something before reading much. Is the result shown before the explanation?
6. **Consequence visible?** Does the lab show what the change does to robot behavior (side-by-side GIF and metrics), not only a changed number?
7. **Build-first where it fits?** For a design topic: is there a `your_turn.py` and a comparison with MicroDuck's design and the reasons for it?
8. **Map in one glance?** Map image plus one placing sentence. No long process recap.
9. **Plain?** New terms defined in one sentence where they appear; no invented labels; code instead of prose for computations.
10. **Depth folded?** Derivations, symbol tables, arithmetic and source details are inside `<details>` or held for `math` / `deeper`.
11. **Honest and credited?** Claims match the real output on this machine; toys are labelled; no learner mastery claimed; sources named in one line; no upstream files copied; no robot renders outside `results/`.
12. **Fits the learner?** Written in the language in `LEARNER.md`, at their level; runtime and commands fit `.course/env.json` (launcher form, CPU or GPU, renderer).
13. **Next step?** One `▶ Next:` line with the exact command or reply, matching `START_HERE.md`.
