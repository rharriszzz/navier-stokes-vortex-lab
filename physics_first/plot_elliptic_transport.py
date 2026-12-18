"""R312. Locate actual and predicted sign reversals and show two weak rates."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np

ROOT = Path(__file__).resolve().parents[1]/'docs/physics-first'
INK, GRAY, GRID = '#162f45', '#496278', '#dce5eb'
HIT, EXTRA, TRUE = '#aa3f1b', '#7044a3', '#00725c'
GROW, DECAY = '#8cd9bd', '#dae4f2'


def patches(directory):
    report = json.loads((directory/'controls.json').read_text())
    if report['stop'] != 'static comparison complete':
        raise ValueError('incomplete comparison')
    row = next(r for r in report['pooled'] if r['method'] == 'R302' and r['h_m'] == .0003125)
    case = next(c for c in report['cases'] if c['angle_deg'] == 45 and c['h_m'] == row['h_m'])
    p = case['prefix']
    h = 1000*case['h_m']
    with np.load(ROOT/'r307/core.npz') as core, np.load(ROOT/'r311/loops.npz') as loops, \
            np.load(directory/'terms.npz') as terms:
        gamma = core[p+'gamma']
        truth = core[p+'diffusion']/gamma
        x, y = [(core[p+k]-round(35/h)+.5)*h for k in ('i', 'j')]
        base = (core[p+'outward']+loops[p+'stress'])/gamma
        grid = base+loops[p+'R302']/gamma
        forecast = base+loops[p+'sampled_advection']/gamma+terms[p+'R302']
    counts = case['R302']['signs']['forecast']
    hit = truth*grid < 0
    extra = (truth*forecast < 0) & ~hit
    if (np.min(np.abs([truth, grid, forecast])) <= report['sign_limit_per_s']
            or (grid[hit]*forecast[hit] <= 0).any() or hit.sum() != counts['retained']
            or extra.sum() != counts['introduced']):
        raise ValueError('unexpected patch classifications')
    examples = []
    for key, mask in (('strongest', hit), ('extra', extra)):
        example = row['examples'][key]
        distance = np.hypot(x-example['x_mm'], y-example['y_mm'])
        k = np.flatnonzero(mask & (distance < 1.e-10)).item()
        values = np.array([truth[k], forecast[k], grid[k]])
        if np.max(abs(values-[example[k] for k in ('truth', 'forecast', 'grid')])) >= 1.e-7:
            raise ValueError('inconsistent marker')
        examples.append((x[k], y[k], 1000*values))
    return row, h, x, y, truth, hit, extra, examples


def draw(directory, output):
    row, h, x, y, truth, hit, extra, examples = patches(directory)
    counts = row['signs']['forecast']
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': INK,
                         'axes.labelcolor': INK, 'xtick.color': GRAY, 'ytick.color': GRAY})
    fig = plt.figure(figsize=(12, 6.6), facecolor='white')
    fig.text(.045, .924, 'Where the grid gets growth and decay wrong', size=22, weight='bold')
    fig.text(.046, .858, f"Across four tilts, the leading error located all {counts['retained']} "
             f"reversals in {row['squares']:,} patches and flagged {counts['introduced']} more.",
             size=13)
    ax = fig.add_axes([.07, .17, .37, .595])
    fig.text(.047, .776, '45° tilt   /   Physical circulation change', size=13, weight='bold')
    axis = np.arange(-26, 26)*h+h/2
    z = np.full((len(axis), len(axis)), np.nan)
    z[np.searchsorted(axis, y), np.searchsorted(axis, x)] = (truth > 0)
    ax.pcolormesh(axis, axis, z, cmap=ListedColormap([DECAY, GROW]), shading='nearest')
    ax.set(aspect='equal', xlim=(-8.2, 8.2), ylim=(-8.2, 8.2), xlabel='x (mm)', ylabel='y (mm)')
    ax.set_xticks([-8, -4, 0, 4, 8])
    ax.set_yticks([-8, -4, 0, 4, 8])
    ax.text(.1, .35, 'Decay', ha='center', color=GRAY, weight='bold')
    ax.annotate('Growth', (5.46875, .15625), (5.7, -2.), ha='center', color=TRUE,
                weight='bold', arrowprops=dict(arrowstyle='->', color=TRUE, shrinkB=1))
    for mask, color, marker, label in ((hit, HIT, 'o', 'Grid reversal'),
                                       (extra, EXTRA, 'D', 'False alarm')):
        ax.scatter(x[mask], y[mask], marker=marker, s=68, color=color, edgecolor='white',
                   linewidth=1, label=f'{label} ({mask.sum()})', zorder=4)
    ax.legend(loc='upper left', fontsize=10, frameon=False, handletextpad=.4, borderaxespad=0)
    for name, color, offset, (px, py, _) in zip('CD', (HIT, EXTRA), [(-31, -12), (-5, -32)], examples):
        ax.annotate(name, (px, py), offset, textcoords='offset points', color=color, size=13,
                    weight='bold', arrowprops=dict(arrowstyle='-', color=color, shrinkB=6))
    for index, (_, _, values) in enumerate(examples):
        top = .776-index*.315
        title = ('C    Growth mistaken for decay', 'D    Decay despite a false alarm')[index]
        fig.text(.515, top, title, size=13, weight='bold')
        bars = fig.add_axes([.603, top-.203, .351, .17])
        bars.set(xlim=(-5.8, 5.8), ylim=(-.52, 2.52))
        bars.set_yticks([2, 1, 0], ['Physical', 'Predicted', 'Grid'])
        bars.set_xticks([-4, -2, 0, 2, 4])
        bars.grid(axis='x', color=GRID, linewidth=.8)
        bars.axvline(0, color=INK, linewidth=1.1)
        bars.set_axisbelow(True)
        for k, (value, color) in enumerate(zip(values, (TRUE, EXTRA, HIT))):
            bars.barh(2-k, value, color=color, height=.46)
            positive = value > 0
            bars.text(value+(.15 if positive else -.15), 2-k, f'{value:+.3f}', va='center',
                      ha='left' if positive else 'right', color=color, weight='bold', size=10.5)
        bars.tick_params(length=0, pad=6, labelbottom=index == 1)
        if index == 1:
            bars.set_xlabel('Fractional circulation change (10⁻³ s⁻¹)', labelpad=7)
    for a in fig.axes:
        a.spines[:].set_visible(False)
    fig.text(.045, .036, f'Water at 20 °C    •    No translation    •    {h:g} mm spacing    •    '
             'Two intervals    •    Prediction replaces only the transport error.', color=GRAY)
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    draw(args.directory, args.output)
