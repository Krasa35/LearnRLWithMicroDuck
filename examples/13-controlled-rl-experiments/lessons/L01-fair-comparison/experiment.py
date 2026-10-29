"""Provenance, cached training and result presentation for the experiment."""
import duckkit as dk
import hashlib
import json
import math
from pathlib import Path
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def prepare(run, plan):
    if not 2 <= run.cfg.updates <= 120 or not 0 <= run.cfg.test_delay <= 40:
        raise ValueError('Use updates=2..120 and test_delay=0..40')
    if plan['baseline'] not in {'short', 'matched'} or plan['variant'] != 'wider':
        raise ValueError('Compare baseline short or matched with variant wider')
    if plan['metric'] != 'falls_per_robot_min':
        raise ValueError('This lab declares falls_per_robot_min as the selection metric')
    base = dk.shared_policy()
    record = {**plan, 'settings': vars(run.cfg), 'base_sha256': digest(base),
              'evaluation_seed': 1000, 'evaluation_seconds': 6, 'evaluation_robots': 16,
              'selection': 'final checkpoint at declared update count; lower fall rate',
              'stop': '8 minute cap per run or non-finite actor; no incomplete matched comparisons',
              'scope': 'single training seed; exploratory continuation from one shared checkpoint'}
    run.save_json('plan.json', record)
    return record, base

def train_case(run, base, name, delay, count):
    spec = {'base': digest(base), 'base_config': digest(base.with_suffix('.json')),
            'delay': delay, 'updates': count, 'seed': run.cfg.seed, 'robots': dk.default_robots(),
            'trainer': digest(dk.LEARNING_ROOT / '_shared/duckkit/policy.py'),
            'experiment': digest(__file__), 'voltage': 7.4, 'friction': 1.0}
    key = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:16]
    folder = HERE / 'cache' / key
    checkpoint = folder / 'policy.pt'
    if not (folder / 'complete.json').exists():
        result = dk.train(folder, iterations=count, minutes=8, num_envs=spec['robots'],
                          seed=run.cfg.seed, start_from=base,
                          configure=lambda cfg: dk.set_physics(cfg, voltage=7.4,
                                                               friction=1.0, delay_steps=delay))
        assert result.iterations == count
        (folder / 'complete.json').write_text(json.dumps(spec, indent=2))
    budget = json.loads((folder / 'budget.json').read_text())
    assert budget['completed_iterations'] == count
    return checkpoint

def report(run, plan, policies, results):
    budgets = {name: json.loads((path.parent / 'budget.json').read_text()) for name, path in policies.items()}
    rows = {name: {**result.metrics, **budgets[name], 'checkpoint': str(policies[name])}
            for name, result in results.items()}
    assert rows['matched']['transitions'] == rows['wider']['transitions']
    assert all(math.isfinite(row['falls_per_robot_min']) for row in rows.values())
    run.save_json('metrics.json', rows)
    labels = [f"{name}: {rows[name]['completed_iterations']} updates" for name in results]
    # Evaluation frames are 4 control steps apart: 0.08 s, hence 12.5 fps.
    dk.save_gif(dk.side_by_side([r.traj.frames for r in results.values()], labels),
                run.out / 'compare.gif', fps=12.5)
    dk.use_style()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    axes[0].bar(labels, [r['transitions'] / 1e6 for r in rows.values()])
    axes[0].set(ylabel='training transitions (millions)', title='Who got more practice?')
    axes[1].bar(labels, [r['falls_per_robot_min'] for r in rows.values()])
    axes[1].set(ylabel='falls per robot-minute', title=f'Test delay: {run.cfg.test_delay * 5} ms')
    for ax in axes:
        ax.tick_params(axis='x', labelsize=9)
    fig.tight_layout()
    dk.save_fig(fig, run.out / 'comparison.png')
    table = ['| Policy | Updates | Robot steps | Falls/min | Mean speed (m/s) |',
             '|---|---:|---:|---:|---:|']
    for name, row in rows.items():
        table.append(f"| {name} | {row['completed_iterations']} | {row['transitions']} | "
                     f"{row['falls_per_robot_min']:.1f} | {row['forward_speed_m_s']:.3f} |")
    a, b = plan['baseline'], plan['variant']
    fair = rows[a]['transitions'] == rows[b]['transitions']
    text = '\n'.join(table) + f'\n\nYour comparison: {a} vs {b}. Equal practice: {fair}.\n'
    text += 'Reference comparison: matched vs wider; same steps, start, test and training seed.\n'
    text += 'One training seed: this result is exploratory. Commanded speed is 0.15 m/s.\n'
    (run.out / 'RESULTS.md').write_text(text)
    print(text)
