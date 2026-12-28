"""R424. The two recorded reference counts, the remaining conflicts and the sharp lag bound."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import GOLD, INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_lag_sign_regions import profile, selected, slice_at

D, E = F(4, 5), F(1, 1000)
W = 1-D
SIGNS = ('hidden', 'negative', 'zero', 'positive', 'reported')


def values(folder):
    """Read the Narrow example and independently tally the displayed geometry sets."""
    rows = {(r['choice'], r['lag_sign']): r for r in read(folder, 'examples')
            if r['report'] == 'cross-zero'}
    weights = {int(r['geometry']): (int(r['orders']), int(r['orders'])*int(r['known_x']),
                                    len(r['signed_orders'].split())) for r in read(folder, 'geometry')}
    counts = {}
    for sy in SIGNS:
        r = rows['two', sy]
        if tuple(F(r[k]) for k in ('delta', 'a', 'b', 'lag')) != (D, -E, E, E):
            raise ValueError('figure calibration')
        mask = selected(weights, profile(D, -E, E, E), 'two', sy)
        totals = tuple(sum(weights[n][i] for n in mask) for i in range(3))
        if totals != tuple(int(r[k]) for k in ('hidden', 'known', 'signed')):
            raise ValueError('incorrect totals', sy)
        counts[sy] = totals
    row = rows['lower', 'positive']
    ref = dict(zip(row['geometries'].split(), row['witnesses'].split(), strict=True))['1425']
    record, = [r for r in read(folder, 'witnesses') if r['id'] == ref]
    gaps = [tuple(map(int, record['gaps_'+side].split())) for side in 'ab']
    if (any(F(record['lag_'+s]) <= 0 for s in 'ab')
            or any(record[k+'_a'] != record[k+'_b'] for k in ('steps', 'start'))
            or [(g[0], g[3]) for g in gaps] != [(2, 1), (2, 2)]):
        raise ValueError('Narrow reading')
    for _, _, v in slice_at(D, -E, E, None):
        for key in ('two', 'all'):
            numbers = selected(weights, profile(D, -E, E, v), key, 'reported')
            if sum(weights[n][2] for n in numbers) != (3 if v > W else 0):
                raise ValueError('threshold')
    return gaps, counts


def label(ax, x, y, s, size=12, color=INK, bold=False, ha='left'):
    ax.text(x, y, s, ha=ha, va='center', fontsize=size, color=color,
            weight='bold' if bold else 'regular')


def marks(ax, gaps):
    label(ax, 0, .94, 'Why the second count matters', 16, bold=True)
    label(ax, 0, .825, 'Both explanations on Narrow give a positive sign.', 12.1, MUTED)
    for x, name in zip((.433, .804), ('Lower facing', 'Upper far'), strict=True):
        label(ax, x, .688, name, 12.4, INK, True, 'center')
    for y, tag, row in zip((.515, .283), ('Incompatible', 'Accurate'), gaps, strict=True):
        label(ax, 0, y, tag, 12.3, bold=True)
        for x, n, color in ((.433, row[0], MUTED), (.804, row[3], TEAL)):
            start = x-.098
            points = [start+.098*i for i in range(n+1)]
            ax.plot([start, start+.196], [y]*2, color=LINE, lw=2, zorder=0)
            ax.plot(start+.196, y, 'o', mfc='white', mec=LINE, ms=8, zorder=1)
            ax.plot(points, [y]*len(points), color=color, marker='o', ms=8, lw=3, zorder=2)
            label(ax, x, y-.086, '1 step' if n == 1 else '2 steps', 12, color, n == 1, 'center')
    label(ax, 0, .061, 'Dots show grid marks. Both physical gaps are 1 µm long.', 11.4, MUTED)


def table(ax, counts):
    label(ax, 0, .94, 'Conflicts with both counts saved', 16, bold=True)
    label(ax, 0, .825, 'The two vertical alignments differ by at most 0.001 µm.', 12.1, MUTED)
    columns = (.406, .623, .869)
    label(ax, 0, .69, 'Direction', 11.8, MUTED)
    for x, title in zip(columns, ('x hidden', 'x known', '+ circulation'), strict=True):
        label(ax, x, .69, title, 11.8, MUTED, ha='center')
    for sy, tag, y in zip(SIGNS, ('Hidden', 'Negative', 'Zero', 'Positive', 'Sign saved'),
                          (.566, .45, .334, .218, .065), strict=True):
        label(ax, 0, y, tag, 12, bold=sy in ('hidden', 'reported'))
        for x, n in zip(columns, counts[sy], strict=True):
            light, ink = ('#e3f4ef', TEAL) if not n else ('#fce6df', RED) if n == 3 else ('#fcf0dd', GOLD)
            ax.add_patch(Rectangle((x-.095, y-.05), .19, .1, fc=light, ec='none'))
            label(ax, x, y, str(n), 12.7, ink, True, 'center')
    ax.axhline(.143, color=LINE, lw=1)


def threshold(ax):
    label(ax, 0, .92, 'When the three circulation matches return', 16, bold=True)
    label(ax, 0, .744, 'Saving the sign and either two or four counts rules out all three matches '
          'through 0.200 µm.', 12.4, MUTED)
    left, mid, right = .045, .5, .955
    ax.plot([mid]*2, [.185, .62], color=MUTED, lw=1.25, ls=(0, (3, 3)))
    for a, b, y, color, name in ((left, mid, .286, TEAL, '0 matches, including 0.200 µm'), (mid, right, .55, RED, '3 matches above 0.200 µm')):
        ax.plot([a, b], [y, y], color=color, lw=4)
        ax.plot(a, y, 'o', mfc='white' if a == mid else color, mec=color, ms=10, mew=2.5)
        ax.plot(b, y, 'o', color=color, ms=11)
        label(ax, (a+b)/2, y+.105, name, 13, color, True, 'center')
    for j in range(5):
        x = left+(right-left)*j/4
        label(ax, x, .116, '0' if not j else f'{j/10:.3f}', 12, INK if j == 2 else MUTED,
              j == 2, 'center')
    label(ax, .5, -.047, 'Allowed difference in vertical alignment (µm)', 12.4, INK, True, 'center')


def plot(folder: Path, destination: Path):
    gaps, counts = values(folder)
    fig = plt.figure(figsize=(15, 9), facecolor='white')

    def panel(box):
        ax = fig.add_axes(box)
        ax.axis('off')
        ax.set(xlim=(0, 1), ylim=(0, 1))
        return ax

    def text(y, name, size=12.4, color=MUTED, bold=False):
        fig.text(.046, y, name, size=size, color=color, weight='bold' if bold else 'regular',
                 ha='left', va='center')

    text(.94, 'What the sign of the alignment difference tells us', 24, INK, True)
    text(.88, 'Ten modeled maps at a 9 mm ring gap   ·   Grid spacing 0.8 µm   ·   '
         'Center shift s from −0.001 to +0.001 µm')
    text(.837, 'Every record includes two starting heights and four signed movements. '
         'The direction is the sign of far minus facing alignment.')
    for y in (.794, .337):
        fig.add_artist(Line2D([.046, .954], [y, y], transform=fig.transFigure, color=LINE, lw=1))
    marks(panel([.046, .366, .421, .402]), gaps)
    table(panel([.52, .366, .434, .402]), counts)
    threshold(panel([.046, .094, .908, .218]))
    text(.032, 'The x columns use positions alone. The last column also requires both signed '
         'circulation changes and works for either horizontal alignment.', 11.4)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
