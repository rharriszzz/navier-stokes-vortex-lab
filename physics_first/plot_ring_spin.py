"""Plot the two contributions and three half-circulation readings from R345."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

INK = '#142f48'
SLATE = '#476077'
TEAL = '#00786c'
RUST = '#b6451b'
BLUE = '#3269a0'


def signed(x):
    return f'{x:+.3f}'.replace('-', '−')


def plot(folder, destination):
    with (folder/'rates.csv').open() as stream:
        rows = {(r['case'], float(r['gap_mm'])): r for r in csv.DictReader(stream)
                if float(r['fraction']) == .5}
    fig = plt.figure(figsize=(13.2, 6.75))
    fig.text(.042, .903, 'At 9 mm the marked water gains rotation as the peak weakens',
             color=INK, fontsize=21, weight='bold')
    fig.text(.043, .842, 'We mark the water enclosing half the original circulation. '
             'Every bar shows an initial fractional rate of change, in units of 1/s.',
             color=SLATE, fontsize=12)
    title = dict(color=INK, weight='bold', fontsize=14)
    fig.text(.043, .744, 'Three views of the facing section', **title)
    fig.text(.658, .744, 'Why the mean rises at 9 mm', **title)
    left = fig.add_axes([.043, .176, .569, .513])
    left.set(xlim=(-1.9, .88), ylim=(-.53, 2.53))
    left.axis('off')
    left.axhspan(-.49, .49, color='#eaf6f4', zorder=0)
    left.axvline(0, lw=1.15, color='#9ab1c0')
    for i, (case, gap, label) in enumerate([('isolated', 8, 'Alone'), ('pair', 8, '8 mm'),
                                            ('pair', 9, '9 mm')]):
        y = 2-i
        row = rows[case, gap]
        left.text(-1.86, y, label, fontsize=12, weight='bold', color=INK, va='center')
        for offset, key, color in [(.272, 'marked', TEAL), (0, 'local', INK),
                                   (-.272, 'fixed', BLUE)]:
            v = float(row[key])
            left.barh(y+offset, v, height=.18, color=color)
            left.text(v+(.042 if v > 0 else -.042), y+offset, signed(v), fontsize=11,
                      color=color, weight='bold' if key == 'marked' else 'normal',
                      ha='left' if v > 0 else 'right', va='center')
        if y == 2:
            left.axhline(y-.5, color='#d4e0e9', lw=.9)
    for x, label, color in [(.046, 'Marked mean', TEAL), (.218, 'Local peak', INK),
                            (.368, 'Fixed-circulation mean', BLUE)]:
        fig.text(x, .123, '■  '+label, weight='bold', color=color, fontsize=11)

    right = fig.add_axes([.658, .176, .307, .513])
    right.set(xlim=(-.1, 2.93), ylim=(-.105, 1.29))
    right.axis('off')
    right.axhline(0, color='#9ab1c0', lw=1)
    row = rows['pair', 9]
    gain, loss, net = (float(row[k]) for k in ('squeeze', 'circulation', 'marked'))
    for x, start, change, color in [(.4, 0, gain, BLUE), (1.4, gain, loss, RUST),
                                    (2.4, 0, net, TEAL)]:
        right.bar(x, change, width=.7, bottom=start, color=color)
        right.text(x, max(start, start+change)+.052, signed(change),
                   ha='center', color=color, weight='bold', fontsize=13)
    for x, value in [(.75, gain), (1.75, net)]:
        right.plot([x, x+.3], [value, value], lw=1.3, color=SLATE, ls='--')
    for x, label, color in [(.4, 'Smaller\narea', BLUE), (1.4, 'Less\ncirculation', RUST),
                            (2.4, 'Net change\nin mean', TEAL)]:
        right.text(x, -.045, label, va='top', ha='center', weight='bold', color=color, fontsize=11)
    fig.text(.043, .042, 'Positive rates mean stronger rotation. '
             'At both gaps the marked section shrinks faster than viscosity removes circulation.',
             fontsize=11.5, color=SLATE)
    fig.savefig(destination, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
