"""13.L02: repeat equal-budget training, then change which runs you show."""
import duckkit as dk
from experiment import prepare, collect, report

run = dk.lab_config({'view': 'median', 'keep': 3}, help={
    'view': 'motion clips: median or best training run, ranked by measured falls',
    'keep': 'show the best 1, 2 or all 3 runs per setting in the selected summary',
})
plan = prepare(run)
rows = collect(run, plan)
report(run, plan, rows)
import training_curves  # Draw saved histories; no extra simulation.
