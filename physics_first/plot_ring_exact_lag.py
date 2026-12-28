"""R425. Where does a measured offset still leave three circulation matches?"""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from .plot_ring_flight import LINE
from .plot_ring_map import INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_exact_lag_regions import Band

D, E = F(4, 5), F(1, 1000)
H, W = D/2, 1-D
SAMPLES = ('half', 'minus-w', 'small-positive', 'plus-w', 'above-w',
           'lower-contact', 'hole', 'upper-contact', 'near-right')


def values(folder):
    """Draw the complete bands. Cross-check displayed minima using the counted orders."""
    center = [r for r in read(folder, 'ranges') if r['geometry'] == '1425'
              and tuple(F(r[k]) for k in ('delta', 'a', 'b')) == (D, -E, E)
              and r['choice'] in ('two', 'all')]
    spans = (Band(-H, -W, True), Band(W, W+E), Band(H-E, H))
    if len(center) != 2 or any(r['bands'] != ' '.join(map(str, spans)) for r in center):
        raise ValueError('Narrow bands')
    examples = {(r['report'], r['mode'], r['choice']): int(r['signed'])
                for r in read(folder, 'examples')}
    minima = {r['report']: r for r in read(folder, 'minimum') if r['comparison'] == 'combined'}
    result = []
    for name in SAMPLES:
        r = minima[name]
        lag = F(r['exact_lag'])
        if F(r['nu']) != abs(lag) or tuple(F(r[k]) for k in ('delta', 'a', 'b')) != (D, -E, E):
            raise ValueError('different calibration')
        for mode in ('exact', 'sign'):
            cost = next((n for n, key in (('0', 'none'), ('1', 'lower'), ('2', 'two'), ('4', 'all'))
                         if examples[name, mode, key] == 0), 'fail')
            if cost != r[mode]:
                raise ValueError('minimum disagrees with signed counts', name)
        count = 3 if any(t.contains(lag) for t in spans) else 0
        if any(examples[name, 'exact', key] != count for key in ('two', 'all')):
            raise ValueError('figure contact', name)
        result.append((lag, r['sign'], r['exact']))
    return spans, result


def number(n):
    text = f'{float(n):.4f}'
    if text.endswith('0'):
        text = text[:-1]
    return text.replace('-', '−') if n else '0'


def chart(ax, title, ticks, spans):
    """A filled dot includes an endpoint. +h is displayed only as a one-sided limit."""
    ax.set(xlim=(float(ticks[0]), float(ticks[-1])), ylim=(-.42, 1.45))
    ax.axis('off')
    ax.text(.5, 1.085, title, size=13, weight='bold', ha='center', va='center',
            color=INK, transform=ax.transAxes)
    for value in (0, 1):
        ax.axhline(value, color=LINE, lw=1.1, zorder=0)
    for t in ticks:
        ax.plot([t, t], [-.06, 1.06], color=LINE, lw=.95, ls=(0, (3, 3)), zorder=0)
        ax.text(t, -.28, number(t), ha='center', va='center', size=11.8, color=MUTED)
    for lo, hi in zip(ticks[:-1], ticks[1:], strict=True):
        y = int(any(s.contains((lo+hi)/2) for s in spans))
        color = RED if y else TEAL
        ax.plot([lo, hi], [y, y], lw=4, color=color, solid_capstyle='butt', zorder=1)
        for p in (lo, hi):
            if p in ticks[1:-1] and not any(p in (band.lo, band.hi) for band in spans):
                continue
            closed = p != H and any(s.contains(p) for s in spans) == bool(y)
            ax.plot(p, y, marker='o', ms=9, mfc=color if closed else 'white',
                    mec=color, mew=2, clip_on=False, zorder=3)


def plot(folder: Path, destination: Path):
    spans, result = values(folder)
    fig = plt.figure(figsize=(15, 8.6), facecolor='white')

    def label(x, y, name, size=12.2, color=MUTED, bold=False, align='left'):
        fig.text(x, y, name, size=size, color=color, weight='bold' if bold else 'regular',
                 ha=align, va='center')

    label(.048, .935, 'Why the exact offset matters, even with circulation', 24, INK, True)
    label(.048, .870, 'Ten modeled maps at a 9 mm ring gap    ·    Grid spacing 0.8 µm    ·    '
          'Center shift s from −0.001 to +0.001 µm', 13)
    for y in (.819, .406):
        fig.add_artist(Line2D([.048, .952], [y, y], transform=fig.transFigure, color=LINE, lw=1.1))

    label(.048, .771, 'Matches with two or four reference counts', 16, INK, True)
    label(.951, .771, 'Filled dots include the endpoint. Open dots exclude it.', 11.7, align='right')
    bottom, height = .482, .181
    for y, text, color in ((1, '3 matches', RED), (0, '0 matches', TEAL)):
        label(.048, bottom+height*(y+.42)/1.87, text, 12.4, color, True)
    chart(fig.add_axes([.159, bottom, .300, height]), 'Negative offsets to zero',
          (-H, -3*W/2, -W, -W/2, F(0)), spans)
    chart(fig.add_axes([.531, bottom, .208, height]), 'Near +0.200 µm',
          (W-E, W, W+E, W+2*E), spans)
    chart(fig.add_axes([.805, bottom, .136, height]), 'Near the wrap',
          (H-2*E, H-E, H), spans)
    label(.048, .450, 'Offset λ in µm, far minus facing', 12.2, INK, True)
    label(.952, .450, 'Other positive offsets give 0 matches. At +0.400 µm use −0.400 µm.',
          11.8, align='right')

    label(.048, .355, 'Fewest counts that separate every comparison', 16, INK, True)
    label(.952, .355, 'For the sign alone, allow magnitudes up to |λ|.', 11.8, align='right')
    for name, y in (('Offset λ (µm)', .292), ('Sign alone', .229), ('Exact value', .158)):
        label(.048, y, name, 12.5, INK, y != .292)
    width = .765/len(result)
    for j, (lag, prior, fixed) in enumerate(result):
        x = .187+width*(j+.5)
        label(x, .292, number(lag), 12.1, MUTED, align='center')
        for y, cost in ((.229, prior), (.158, fixed)):
            fill, ink = ('#fce6df', RED) if cost == 'fail' else ('#e3f4ef', TEAL)
            fig.add_artist(Rectangle((x-width*.47, y-.031), width*.94, .062, fc=fill, ec='none'))
            label(x, y, cost, 13.4, ink, True, 'center')
    label(.048, .084, 'Save the lower facing count first, then the upper far count. '
          'The table shows “fail” if even all four leave a match.', 11.7)
    label(.048, .039, 'Every record includes both starting heights, four signed movements '
          'and both signed circulation changes. Knowing the horizontal alignment gives the same result.', 11.5)
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
