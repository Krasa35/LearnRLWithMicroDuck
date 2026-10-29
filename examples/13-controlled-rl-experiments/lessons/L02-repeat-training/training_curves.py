"""Plot the six saved training histories without running another simulation."""
import duckkit as dk
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

here = Path(__file__).resolve().parent
for folder in (here / 'results').iterdir():
    rows = json.loads((folder / 'metrics.json').read_text())['runs']
    dk.use_style()
    fig, ax = plt.subplots(figsize=(9, 4))
    for row in rows:
        history = json.loads((Path(row['checkpoint']).parent / 'history.json').read_text())
        values = [r['mean_episode_s'] for r in history]
        ax.plot([r['minutes'] for r in history],
                [np.nan if value is None else value for value in values],
                color='#2f6fde' if row['setting'] == 'matched' else '#e8833a',
                linestyle=['-', '--', ':'][row['seed']],
                label=f"{row['setting']}, seed {row['seed']}")
    ax.set(xlabel='training time (minutes)', ylabel='mean ended episode length (seconds)',
           title='Six continuations from the same starting checkpoint')
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    dk.save_fig(fig, folder / 'training.png')
