"""Fixed protocol, cached evaluation, and transparent selection of measured runs."""
import duckkit as dk
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

HERE = Path(__file__).resolve().parent
# Reuse L01's exact training implementation and provenance-keyed checkpoint cache.
spec = importlib.util.spec_from_file_location('fair_training', HERE.parent / 'L01-fair-comparison/experiment.py')
training = importlib.util.module_from_spec(spec)
spec.loader.exec_module(training)

def prepare(run):
    if run.cfg.view not in ('median', 'best') or run.cfg.keep not in (1, 2, 3):
        raise ValueError('Use view=median|best and keep=1|2|3')
    plan = dict(training_seeds=[0, 1, 2], evaluation_seeds=[2000, 2001],
                delay_steps=28, physics_step_ms=5, updates=60, training_robots=dk.default_robots(),
                evaluation_robots=16, seconds=6, forward_m_s=0.15,
                practice={'matched': 4, 'wider': [2, 20]},
                primary_metric='falls_per_robot_min',
                selection='final checkpoint; rank by mean falls across both evaluation seeds, ties by training seed',
                clips='robot 0, evaluation seed 2000; illustrative replay, not aggregate evidence',
                scope='three continuations of one shared checkpoint, not training from scratch',
                base_sha256=training.digest(dk.shared_policy()))
    run.save_json('plan.json', plan)
    return plan

def collect(run, plan):
    rows = []
    for seed in plan['training_seeds']:
        for name, delay in [('matched', 4), ('wider', (2, 20))]:
            path = training.train_case(SimpleNamespace(cfg=SimpleNamespace(seed=seed)),
                                       dk.shared_policy(), name, delay, plan['updates'])
            provenance = dict(plan=plan, checkpoint=training.digest(path),
                              evaluator=training.digest(dk.LEARNING_ROOT / '_shared/duckkit/policy.py'),
                              helper=training.digest(__file__))
            key = hashlib.sha256(json.dumps(provenance, sort_keys=True).encode()).hexdigest()[:16]
            cache = HERE / 'cache' / key
            cache.mkdir(parents=True, exist_ok=True)
            if not (cache / 'row.json').exists():
                measures = []
                for eval_seed in plan['evaluation_seeds']:
                    result = dk.evaluate(path, seconds=6, num_envs=16, seed=eval_seed,
                        test_configure=lambda cfg: dk.set_physics(cfg, voltage=7.4,
                            friction=1.0, delay_steps=28))
                    measures.append(result.metrics)
                row = dict(setting=name, seed=seed, checkpoint=str(path), evaluations=measures,
                           budget=json.loads((path.parent / 'budget.json').read_text()),
                           falls=float(np.mean([r['falls_per_robot_min'] for r in measures])),
                           speed=float(np.mean([r['forward_speed_m_s'] for r in measures])))
                (cache / 'provenance.json').write_text(json.dumps(provenance, indent=2))
                (cache / 'row.json').write_text(json.dumps(row, indent=2))
            row = json.loads((cache / 'row.json').read_text())
            assert row['budget']['completed_iterations'] == 60
            assert np.isfinite([row['falls'], row['speed']]).all()
            row['cache'] = str(cache)
            row['checkpoint'] = str(path)  # cached rows may come from another folder location
            rows.append(row)
    assert len({r['budget']['transitions'] for r in rows}) == 1
    return rows

def ranked(rows, name):
    return sorted((r for r in rows if r['setting'] == name), key=lambda r: (r['falls'], r['seed']))

def clip(row):
    path = Path(row['cache']) / 'clip.gif'
    if not path.exists():
        result = dk.evaluate(row['checkpoint'], seconds=6, num_envs=16, seed=2000,
            render=True, test_configure=lambda cfg: dk.set_physics(cfg, voltage=7.4,
                                                                  friction=1.0, delay_steps=28))
        # Replays may differ slightly on GPU; keep replay metrics separate from ranking.
        (path.parent / 'replay_metrics.json').write_text(json.dumps(result.metrics, indent=2))
        dk.save_gif(result.traj.frames, path, fps=12.5)
    with Image.open(path) as gif:
        frames = []
        for i in range(gif.n_frames):
            gif.seek(i)
            frames.append(np.array(gif.convert('RGB')))
    return frames

def report(run, plan, rows):
    groups = {name: ranked(rows, name) for name in ['matched', 'wider']}
    run.save_json('metrics.json', {'runs': rows})
    selection = [group[0 if run.cfg.view == 'best' else 1] for group in groups.values()]
    run.save_json('selection.json', {'view': run.cfg.view, 'keep': run.cfg.keep,
                                    'clip_seeds': {r['setting']: r['seed'] for r in selection}})
    dk.save_gif(dk.side_by_side([clip(r) for r in selection],
        [f"{r['setting']}, seed {r['seed']} ({run.cfg.view})" for r in selection]),
        run.out / 'compare.gif', fps=12.5)
    dk.use_style()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for x, (name, group) in enumerate(groups.items()):
        for r in group:
            axes[0].scatter(x + .16 * (r['seed'] - 1), r['falls'], s=65,
                            color=['#2f6fde', '#e8833a'][x], marker=['o', 's', '^'][r['seed']],
                            label=f"seed {r['seed']}" if x == 0 else None)
        axes[1].bar(x, np.mean([r['falls'] for r in group[:run.cfg.keep]]))
    for ax in axes:
        ax.set(xticks=[0, 1], xticklabels=list(groups), ylabel='falls per robot-minute', xlim=(-.5, 1.65))
    axes[0].set_title('Every training run (lower is better)')
    axes[1].set_title(f'Mean of best {run.cfg.keep} of 3 runs')
    axes[0].set_ylim(0, 110)
    axes[0].legend(loc='lower right', fontsize=9)
    fig.tight_layout()
    dk.save_fig(fig, run.out / 'comparison.png')
    dk.slider_page(run.out / 'explore.html', 'How many training runs do you show?',
        'Best runs retained per setting', [1, 2, 3], [0, 1],
        {'mean falls': [[float(np.mean([r['falls'] for r in g[:k]])) for g in groups.values()] for k in [1, 2, 3]]},
        xlabel='0 = matched; 1 = wider', ylabel='falls per robot-minute', start=2,
        note='Same six trained policies. Selecting fewer runs hides failures; it does not improve a policy.')
    table = ['| Practice | Training seed | Falls/min | Mean speed (m/s) |', '|---|---:|---:|---:|']
    for row in rows:
        table.append(f"| {row['setting']} | {row['seed']} | {row['falls']:.1f} | {row['speed']:.3f} |")
    for name, group in groups.items():
        table.append(f"\n{name}: all-run mean {np.mean([r['falls'] for r in group]):.1f}; best-only {group[0]['falls']:.1f} falls/min.")
    table += ['\nEach row averages evaluation seeds 2000 and 2001; each test uses 16 robots for 6 seconds.',
              f"All runs: 60 updates, {rows[0]['budget']['transitions']:,} training transitions. Test delay: 28 steps (140 ms).",
              'Commanded speed: 0.15 m/s. Three training repeats, not 96 independent training runs.',
              'Motion: one robot per selected policy, replay seed 2000. Ranking uses the original pooled evaluations.']
    text = '\n'.join(table)
    (run.out / 'RESULTS.md').write_text(text)
    print(text)
