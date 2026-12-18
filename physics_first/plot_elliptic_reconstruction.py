"""R311. Show how the loop and the face rates change three diagnoses."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

INK, LIGHT, OLD, NEW, TRUE = '#172d41', '#50687a', '#ae4e20', '#006f91', '#197551'


def patches(directory):
    report = json.loads((directory/'controls.json').read_text())
    if report['stop'] != 'static comparison complete':
        raise ValueError('incomplete comparison')
    row = next(r for r in report['pooled'] if r['method'] == 'R302' and r['h_m'] == .0003125)
    change = row['plus']['replacement']['grid']
    counts = change['counts']
    if (counts['unpaired'] or counts['retained']+counts['introduced'] != counts['wrong']
            or counts['wrong'] != row['plus']['counts']['grid']['wrong']):
        raise ValueError('inconsistent sign counts')
    examples = []
    for label in ('A', 'B'):
        patch = report['marked'][label]
        before, after = (patch[k]['plus'] for k in ('original', 'reconstructed'))
        examples.append(patch | after | dict(original_sampled=before['sampled'],
                                             original_grid=before['grid']))
    examples.append(change['strongest']['introduced'])
    for k, patch in enumerate(examples):
        if (patch['exact'] <= report['sign_limit_per_s']
                or (patch['original_grid'] > 0) != (k == 2)
                or (patch['grid'] < 0) != (k == 2)):
            raise ValueError('example has changed sign')
    return counts, examples


def draw(directory, output):
    counts, examples = patches(directory)
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'text.color': INK,
                         'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': LIGHT})
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 6.2))
    fig.subplots_adjust(left=.086, right=.975, bottom=.18, top=.66, wspace=.38)
    fig.text(.043, .92, 'When the grid mistakes circulation growth for decay',
             fontsize=21, weight='bold')
    fig.text(.044, .859, f"With two-interval rates, reconstruction corrected "
             f"{counts['corrected']} wrong signs and introduced {counts['introduced']}, "
             f"leaving {counts['wrong']} errors in {counts['total']:,} patches.", fontsize=12.5)
    lines = [Line2D([], [], color=color, marker=marker, lw=2, markersize=7, label=label)
             for color, marker, label in ((OLD, 'o', 'Original loop'), (NEW, 'D', 'Reconstructed loop'))]
    lines.append(Line2D([], [], color=TRUE, ls='--', lw=1.7, label='True rate on the patch'))
    fig.legend(handles=lines, loc='upper left', bbox_to_anchor=(.035, .833),
               ncol=3, frameon=False, handlelength=2.4)
    axes[0].set_ylabel('Fractional circulation change (s⁻¹)', labelpad=8)
    for ax, patch, title in zip(axes, examples, ('A    Growth recovered', 'B    Growth recovered',
                                                 'C    New false decay'), strict=True):
        small = ax is axes[2]
        ax.set_title(title, color=INK, loc='left', fontsize=13, fontweight='bold', pad=10)
        ax.set_xlim(-.52, 1.52)
        ax.set_ylim(*((-.003, .018) if small else (-.032, .08)))
        ax.set_yticks([0, .005, .01, .015] if small else np.arange(-.02, .08, .02))
        ax.set_xticks([0, 1], ['Exact face\nrates', 'Two-interval\nrates'])
        ax.tick_params(length=0, pad=6)
        ax.spines[:].set_visible(False)
        ax.axhspan(ax.get_ylim()[0], 0, color='#f9eee7')
        ax.grid(axis='y', color='#d9e3e9', lw=.8)
        ax.set_axisbelow(True)
        ax.axhline(0, lw=1.25, color=LIGHT)
        ax.axhline(patch['exact'], lw=1.7, color=TRUE, ls='--')
        for key, color, marker in (('original_', OLD, 'o'), ('', NEW, 'D')):
            values = [patch[key+'sampled'], patch[key+'grid']]
            ax.plot([0, 1], values, color=color, lw=2.5, marker=marker, markersize=8)
            for i, rate in enumerate(values):
                ax.annotate(f'{rate:+.5f}' if small else f'{rate:+.4f}', (i, rate),
                            xytext=(8 if i else 0, 12 if rate > 0 else -17), textcoords='offset points',
                            color=color, ha='center', fontsize=10.5, weight='bold')
    fig.text(.044, .04, 'Water at 20 °C   •   Travel +0.08 m/s   •   Grid spacing 0.3125 mm'
             '   •   Shading marks decay. Panel C uses a finer vertical scale.', color=LIGHT)
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    draw(args.directory, args.output)
