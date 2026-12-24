"""Signed error before and after calibration for the eight transfer cases."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator

INK = '#122f46'
MUTED = '#425d71'
TEAL = '#006e68'
OCHRE = '#a45213'
NAMES = ['Circulation −10%', 'Circulation +10%', 'Core 1.8 mm', 'Core 2.2 mm',
         'Gap 7 mm', 'Gap 9 mm', 'Tilt 25°', 'Tilt 35°']


def signed(value):
    return f'{value:+.2f}%'.replace('-', '−')


def plot(folder: Path, destination: Path):
    with (folder/'comparison.csv').open() as stream:
        cases = {r['release']: r for r in csv.DictReader(stream)
                 if r['role'] == 'transfer' and float(r['fraction']) == .5}
    rows = [cases[name+'_'+suffix] for name in ('gamma', 'core', 'gap', 'tilt')
            for suffix in ('low', 'high')]
    if len(cases) != 8 or not all(r['sign_effect'] == 'negative' for r in rows):
        raise ValueError('expected eight resolved reductions in spreading')
    factor = float(rows[0]['factor'])
    fig = plt.figure(figsize=(11.8, 7.5))

    def label(x, y, text, size=11, color=INK, weight='normal', ha='left'):
        fig.text(x, y, text, color=color, fontsize=size, va='center', ha=ha, weight=weight)

    label(.043, .939, 'How much of the slowing does one ring reveal?', 22, weight='bold')
    label(.043, .882, 'Error relative to the isolated-ring comparison at release, using half the original circulation.',
          12, MUTED)
    label(.043, .799, 'Change from nominal', 11, weight='bold')
    label(.26, .799, 'Too little slowing', 11, MUTED)
    label(.746, .799, 'Too much', 11, MUTED, ha='right')
    label(.825, .799, 'Raw', 11, OCHRE, 'bold', 'right')
    label(.957, .799, 'Corrected', 11, TEAL, 'bold', 'right')

    ax = fig.add_axes([.236, .234, .505, .528])
    bound = max(abs(float(r[k])) for r in rows for k in ('raw_pct', 'corrected_pct'))
    ax.set(xlim=(-max(9, bound+.5), 2.4), ylim=(-.5, 7.5))
    ax.xaxis.set_major_locator(MultipleLocator(2))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x:g}%'.replace('-', '−')))
    ax.tick_params(axis='x', labelcolor=MUTED, length=0, pad=8, labelsize=10)
    ax.set_yticks([])
    ax.spines[:].set_visible(False)
    ax.grid(axis='x', color='#deeaee', lw=1)
    ax.axvline(0, color=INK, lw=1.6)
    for i, (name, row) in enumerate(zip(NAMES, rows, strict=True)):
        y = 7-i
        if i in (2, 4, 6):
            ax.axhline(y+.5, color='#deeaee', lw=1)
        raw = float(row['raw_pct'])
        corrected = float(row['corrected_pct'])
        unknown = row['sign_corrected_pct'] == 'unresolved'
        ay = .234+.528*(y+.5)/8
        label(.043, ay, name, 11, INK)
        label(.825, ay, signed(raw), 11, OCHRE, ha='right')
        label(.957, ay, '≈ 0%' if unknown else signed(corrected), 11, TEAL, 'bold', 'right')
        ax.plot([raw, corrected], [y, y], color='#90b4b9', lw=2.8, zorder=2)
        ax.scatter(raw, y, s=90, edgecolor=OCHRE, facecolor='white', lw=2.4, zorder=3)
        ax.scatter(corrected, y, s=100, edgecolor='white', facecolor=TEAL, lw=1.1, zorder=4)
    label(.043, .115, f'Open circles use facing minus far. Filled circles multiply that difference by {factor:.5f}.',
          11, INK, 'bold')
    label(.043, .061, 'The nominal release supplied the factor and is excluded here.  ≈ 0% means the remaining sign is unresolved.',
          10.5, MUTED)
    fig.savefig(destination, dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
