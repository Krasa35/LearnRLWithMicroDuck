# Learner feedback log

When the learner corrects the teaching, the agent adds one dated line here: what went wrong and what the learner wants instead. The `consolidate-rules` skill later folds entries into `TEACHING_RULES.md` and marks them `[merged]`. New rule sections are never pasted into the rules file directly; that is how rule files become long and get ignored.

## Entries

<!-- YYYY-MM-DD  what went wrong  ->  what the learner wants instead -->
2026-12-08  L02 did not make clear that the edited fixed-action baseline is separate from the learned neural network  ->  label the fixed action and checkpoint as separate policies and state that changing one does not change the other's parameters
