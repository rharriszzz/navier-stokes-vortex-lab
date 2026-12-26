"""Plot one robust ordering conflict and distinct accurate cases it is impossible to spare."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from .plot_ring_flight import BLUE, LINE
from .plot_ring_map import INK, MUTED, TEAL
from .plot_ring_parity import interval
from .plot_ring_remainder import read

RUST = '#a34324'


def example(ax, folder):
    readings = {r['id']: r for r in read(folder, 'readings') if r['problem'] == 'pairs'}
    choice, = [r for r in read(folder, 'examples') if r['problem'] == 'pairs' and r['scheme'] == 'by_map']
    a, b = (readings[choice[c]] for c in ('alert', 'accurate'))
    if [(r['case'], r['width_mm'], r['first'], r['second']) for r in (a, b)] != [
            ('lower', '0.5', '19', '23'), ('lower', '0.5', '6', '12')]:
        raise ValueError('example changed')
    ax.set(xlim=(-60, 2040), ylim=(-.2, 3.95), yticks=[])
    ax.spines[:].set_visible(False)
    ax.set_xticks([0, 500, 1000, 1500, 2000], ['0','500','1,000','1,500','2,000'])
    ax.tick_params(axis='x', length=0, colors=MUTED, labelsize=10.5, pad=7)
    for t in ax.get_xticks():
        ax.axvline(t, color=LINE, lw=.9, zorder=0)
    white = dict(facecolor='white', edgecolor='none', pad=1.5)
    for y, row, c, shape, title in [(2.43, a, RUST, 's', 'Incompatible'),
                                    (.29, b, TEAL, 'o', 'Both accurate')]:
        x = abs(float(F(row['percent'])))
        title += f"   ·   {row['first']} and {row['second']}   ·   {x:.4f} points apart"
        ax.text(0, y+1.19, title, va='center', color=c, weight='bold', size=11.7, bbox=white)
        for field, offset in [('facing', .62), ('far', 0.)]:
            x, low, high = [float(F(row[field+'_'+k]))*1e6 for k in ('abs', 'low', 'high')]
            interval(ax, x, low, high, y+offset, c, shape)
            ax.text(300 if row is a else 1250, y+offset, f'{field.title()}   {x:,.1f}',
                    color=INK, ha='left' if row is a else 'right', va='center', size=11.5, bbox=white)
    ax.axhline(1.72, color=LINE, lw=1.)


def counts(ax, folder):
    data = {(r['scheme'], r['test']): r for r in read(folder, 'summary')
            if r['problem'] == 'pairs' and r['scheme'] != 'single'}
    ax.set(xlim=(0, 1), ylim=(-.16, 3.95))
    ax.set_axis_off()
    for y, scheme, name in [(2.44, 'by_map', 'A separate rule per map'), (.32, 'pooled', 'One common rule')]:
        ax.text(0., y+1.16, name, size=12, va='center', weight='bold', color=INK)
        for dy, test, c, legend in [(.57, 'central', BLUE, 'Central values'), (0, 'guaranteed', TEAL, 'Guaranteed')]:
            r = data[scheme, test]
            x, n = int(r['forced']), int(r['accurate'])
            ax.text(0., y+dy, legend, color=c, va='center', size=11.4)
            ax.plot([.294, .995], [y+dy]*2, solid_capstyle='butt', lw=12.8, color='#edf2f5')
            end = .294+.701*x/n
            ax.plot([.294, end], [y+dy]*2, solid_capstyle='butt', lw=12.8, color=c)
            ax.text(end+.021, y+dy, f'{x:,}', size=11.7, color=c, weight='bold', va='center')
    ax.axhline(1.73, color=LINE, lw=1.)


def plot(folder, destination):
    fig = plt.figure(figsize=(16., 8.64))
    def label(x, y, text, size=12., color=INK, bold=False):
        fig.text(x, y, text, size=size, va='center', color=color, weight='bold' if bold else 'normal')
    def line(x, y, u, v):
        fig.add_artist(Line2D([x, u], [y, v], lw=1., color=LINE, transform=fig.transFigure))
    label(.04, .938, 'A larger circulation change can come from two accurate tracings', 21., bold=True)
    label(.04, .875, 'If increasing either magnitude keeps a warning in force, catching every '
          'incompatible pair must also flag some accurate pairs.', 13., MUTED)
    line(.04, .818, .96, .818)
    line(.511, .15, .511, .78)
    label(.04, .756, 'Size of the circulation change  ·  µm²/s', 14.8, bold=True)
    label(.04, .694, 'Lower grid placement with 0.500 mm averaging', 11.8, MUTED)
    example(fig.add_axes([.04, .257, .446, .382]), folder)
    label(.04, .179, 'The accurate pair has larger changes on both sides.', 11.4, bold=True)
    label(.54, .756, 'Warnings among 1,023 accurate pairs', 14.8, bold=True)
    label(.54, .694, 'Minimum forced if all 146 incompatible pairs are flagged', 11.8, MUTED)
    counts(fig.add_axes([.54, .257, .414, .382]), folder)
    label(.54, .179, 'The guaranteed count allows for numerical uncertainty.', 11.35, bold=True)
    line(.04, .13, .96, .13)
    label(.04, .089, 'Whiskers include four times the numerical allowance. Points measure the '
          'gap between slowing estimates relative to the modeled effect.', 11.1, MUTED)
    label(.04, .047, 'Each bar spans a share of the same 1,023 pairs. Counts refer to the '
          'selected tracings on ten maps. A rule could also use signs or position.', 11.1, MUTED)
    fig.savefig(destination, dpi=132, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
