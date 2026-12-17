"""Plot the measured R306 error budget at the original R305 spacing."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt

INK, MUTED, GRID = '#132F42', '#486173', '#DCE6EC'
FASTER, SLOWER = '#B44218', '#006C84'


def percent(number: float) -> str:
    return f'{number:+.3f}%'.replace('-', '−')


def plot(source: Path, output: Path):
    report = json.loads(source.read_text())
    if report['stop'] != 'static comparison complete':
        raise ValueError('incomplete comparison')
    rows = {(r['method'], r['angle_deg']): r['relative_errors'] for r in report['cases']
            if r['h_m'] == .0003125 and abs(r['angle_deg']) == 22.5}
    order = [('R301', 22.5), ('R301', -22.5), ('R302', 22.5), ('R302', -22.5)]
    bias = 100*rows[order[0]]['viscous']
    fig = plt.figure(figsize=(12, 6.25), facecolor='white')
    fig.text(.045, .897, 'The tilt reverses the transport error', color=INK,
             size=22, weight='bold')
    fig.text(.045, .827, 'At 0.3125 mm, the grid also underestimates viscous loss by '
             f'{bias:.3f}% at both tilts.', color=MUTED, size=13)
    for left, key, title in [(.205, 'advection', 'Transport error alone'),
                             (.605, 'total', 'Combined error')]:
        ax = fig.add_axes([left, .22, .36, .47])
        ax.set(xlim=(-1.3, 1.69), ylim=(-.46, 3.46))
        ax.set_axis_off()
        ax.set_title(title, color=INK, fontsize=14, weight='bold', pad=15)
        ax.axvline(0, color=MUTED, lw=1.15, zorder=0)
        ax.axhline(1.5, color=GRID, lw=1.1, zorder=0)
        for i, case in enumerate(order):
            y = 3-i
            value = 100*rows[case][key]
            color = FASTER if value < 0 else SLOWER
            ax.barh(y, value, height=.34, color=color)
            ax.text(value+(.065 if value > 0 else -.065), y, percent(value),
                    color=color, weight='bold', size=11, va='center',
                    ha='left' if value > 0 else 'right')
            if key == 'advection':
                ax.text(-1.49, y, '+22.5°' if case[1] > 0 else '−22.5°',
                        va='center', ha='right', size=12, color=INK)
                if i in (0, 2):
                    ax.text(-2.63, y-.5, 'One\ninterval' if i == 0 else 'Two\nintervals',
                            va='center', size=12, weight='bold', color=INK)
        for x, color, label in [(-.675, FASTER, 'Faster loss'), (.77, SLOWER, 'Slower loss')]:
            ax.text(x, -.78, label, ha='center', va='center', color=color, size=11)
    fig.add_artist(plt.Line2D([.045, .955], [.123, .123], color=GRID))
    fig.text(.045, .052, 'Errors are percentages of the exact instantaneous viscous loss. '
             'Enstrophy decreases in all four cases.', color=MUTED, size=11.5)
    fig.savefig(output, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
