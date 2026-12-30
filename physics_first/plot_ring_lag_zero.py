"""R434. Two consequences of keeping one zero. Check the plotted evidence first."""
import argparse
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon, Rectangle

from .plot_ring_lag_report import BLUE, LINE
from .plot_ring_map import INK, MUTED, RED, TEAL
from .plot_ring_remainder import read
from .ring_lag_zero_audit import compare
from .ring_lag_zero_cases import scenarios


def evidence(folder):
    cases = {n: (h, k, t) for n, h, k, t in scenarios()}
    checks = compare(*cases['B-shared'])
    summaries = read(folder, 'summary')
    scopes = read(folder, 'scopes')
    by_map = read(folder, 'by_map')
    count = read(folder, 'orders')
    rho = F('.02')

    def row(name, mode, field):
        site, = (r for r in scopes if r['problem'] == 'pairs' and r['case'] == 'all'
                 and r['measurement'] == field and r['horizontal'] == 'hidden')
        sample, = (r for r in summaries if r['scenario'] == name and r['mode'] == mode and F(r['rho']) == rho)
        data, = (r for r in by_map if r['scenario'] == name and r['mode'] == mode
                 and r['scope'] == site['scope'] and r['interval'] == sample['interval'])
        return sample, data

    sample, narrow = row('B-shared', 'shared', 'combined')
    band, = (r for r in read(folder, 'bands') if r['scenario'] == 'B-shared'
             and r['sample'] == sample['sample'] and r['mode'] == 'shared')
    if ([band[k] for k in ('neg_m', 'm', 'neg_p', 'p', 'p_minus_m', 'm_plus_p',
                            'm_minus_p', 'neg_m_minus_p')]
            != ['<=-9/100', '<21/100', '<=0', '<13/100', '<0', '<3/10', '', '']
            or narrow['least'] != '1' or row('B-shared', 'separate', 'combined')[1]['least'] != '4'
            or row('B-shared', 'tight', 'combined')[1]['least'] != '4'):
        raise ValueError('Narrow record changed')
    for mode, a in checks.items():
        if bool(a.thresholds((1425,))['lower']) != (mode != 'shared'):
            raise ValueError('one-count match changed')
    model = checks['shared'].model
    model.realize(F('.11'), F('.10'), rho, zero=0)
    model.realize(F('.20'), F('.08'), rho, zero=rho)
    if model.zeros(F('.20'), F('.10'), rho):
        raise ValueError('false corner now fits')

    name = 'four-counts'
    rows = [r for r in read(folder, 'zeros') if r['scenario'] == name and r['choice'] == 'all']
    segments = []
    for r in rows:
        group, = (q for q in count if q['scenario'] == name and q['mode'] == 'shared'
                  and q['geometry'] == r['geometry'])
        segments.append((int(r['geometry']), len(group['order_ids'].split()),
                         F(r['lo']), F(r['hi']), bool(int(r['left'])), bool(int(r['right']))))
    _, actual = row(name, 'shared', 'position')
    _, other = row(name, 'separate', 'position')
    if (segments != [(177, 6, F('-.015'), F('.01'), False, False),
                     (481, 10, F('-.015'), rho, False, True),
                     (1577, 10, F('.01'), rho, False, True)]
            or [actual[k].split()[-1] for k in ('orders', 'disjoint', 'attainable')] != ['26', '26', '20']
            or other['attainable'].split()[-1] != '26' or actual['joint_lists']):
        raise ValueError('four-count record changed')
    return segments


def plot(folder, destination):
    segments = evidence(folder)
    fig = plt.figure(figsize=(13.5, 10.6))

    def text(x, y, words, size=12, color=INK, bold=False, ha='left'):
        fig.text(x, y, words, fontsize=size, color=color, weight='bold' if bold else 'normal',
                 va='center', ha=ha)

    def line(x, y, u, v, color=LINE, width=1, **kw):
        fig.add_artist(Line2D([x, u], [y, v], transform=fig.transFigure, color=color,
                              lw=width, solid_capstyle='butt', **kw))

    def dot(x, y, color, filled):
        line(x, y, x, y, color, 0, marker='o', markeredgewidth=1.7, markersize=8.2,
             markerfacecolor=color if filled else 'white', markeredgecolor=color)

    text(.046, .949, 'What one shared zero rules out', 24, INK, True)
    text(.046, .904, 'Two modeled records with equal opposite steps and a zero between −0.02 and 0.02 µm.',
         13.4, MUTED)
    line(.046, .868, .954, .868)
    text(.046, .829, '1    Narrow B with both signed changes', 16, INK, True)
    text(.046, .793, 'Green dots mark possible bands. Green dashes exclude equality.', 11.8, MUTED)

    ax = fig.add_axes([.103, .508, .374, .247])
    ax.set_xlim(.077, .218)
    ax.set_ylim(-.006, .145)
    ax.set_xticks([.09, .11, .13, .15, .17, .20], ['0.09', '0.11', '0.13', '0.15', '0.17', '0.20'])
    ax.set_yticks([0, .04, .08, .10, .13], ['0', '0.04', '0.08', '0.10', '0.13'])
    ax.tick_params(length=0, pad=5, labelsize=10.5, labelcolor=MUTED)
    ax.set_xlabel('Negative edge distance m (µm)', fontsize=11.3, color=MUTED, labelpad=7)
    ax.set_ylabel('Positive edge distance p (µm)', fontsize=11.3, color=MUTED, labelpad=7)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.add_patch(Rectangle((.09, 0), .12, .13, color='#ebeff3', lw=0))
    ax.add_patch(Polygon([(.09, 0), (.09, .09), (.13, .13), (.17, .13), (.21, .09), (.21, 0)],
                         closed=True, facecolor='#c9ede4', edgecolor='none'))
    ax.add_patch(Rectangle((.20, .10), .01, .03, color='#ffb8a6', lw=0))
    ax.plot([.09, .09, .21], [.09, 0, 0], color=TEAL, lw=1.7)
    ax.plot([.09, .13, .17, .21, .21], [.09, .13, .13, .09, 0], color=TEAL, ls='--', lw=1.7)
    ax.plot([.09, .09, .13], [.09, .13, .13], color=MUTED, ls=':', lw=1.6)
    ax.plot([.17, .21, .21], [.13, .13, .09], color=MUTED, ls=':', lw=1.6)
    ax.plot([.20, .20, .21], [.13, .10, .10], color=RED, lw=1.5)
    ax.plot([.077, .20, .20], [.10, .10, 0], color='#849aa7', lw=1, ls=':')
    ax.plot(.20, .10, marker='o', ms=8.5, mec=RED, mfc='white', mew=1.9)
    ax.plot([.11, .20], [.10, .08], ls='none', marker='o', ms=6.8, mec='white', mfc=TEAL)
    ax.text(.143, .060, 'Fits one zero', ha='center', va='center', fontsize=12.3, color=TEAL, weight='bold')
    ax.text(.143, .040, 'm + p < 0.30', ha='center', va='center', fontsize=12.2, color=TEAL)

    text(.522, .741, '1 count with a shared zero', 15, TEAL, True)
    text(.522, .698, 'Saving the lower facing count rules out a match.', 12.1)
    text(.522, .666, 'Matching needs m ≥ 0.20 and p ≥ 0.10 together.', 12.1)
    text(.522, .634, 'Even their common corner lies outside the fit.', 12.1)
    text(.522, .569, '4 counts with separate zeros', 15, RED, True)
    text(.522, .526, 'The red corner becomes possible. Using just the', 12.1)
    text(.522, .494, 'two edge ranges also admits this corner.', 12.1)
    text(.522, .462, 'The full rectangle spans the two edge ranges.', 11, MUTED)

    line(.046, .421, .954, .421)
    text(.046, .381, '2    Positions alone with all four counts', 16, INK, True)
    text(.046, .343, 'The bars show which zeros allow each group of matching orders when horizontal alignment is hidden.',
         11.8, MUTED)
    text(.046, .294, 'Geometry', 10.8, MUTED, True)
    text(.177, .294, 'Orders', 10.8, MUTED, True, 'right')
    text(.236, .294, 'Shared zero z (µm)', 10.8, MUTED, True)

    def x(z):
        return .236+(.687-.236)*(float(z)+.02)/.04

    for z in (-.02, -.015, 0, .01, .02):
        line(x(z), .265, x(z), .118, LINE if z != .01 else MUTED, 1, ls='--' if z == .01 else '-')
        text(x(z), .095, str(z).replace('-', '−'), 10.5, INK if z == .01 else MUTED, z == .01, 'center')
    for i, (n, size, lo, hi, left, right) in enumerate(segments):
        y = .245-.053*i
        color = (BLUE, TEAL, RED)[i]
        text(.046, y, str(n), 12, color, True)
        text(.177, y, str(size), 12.4, INK, True, 'right')
        line(x(lo), y, x(hi), y, color, 5)
        dot(x(lo), y, color, left)
        dot(x(hi), y, color, right)

    text(.738, .251, '26 across settings', 14, INK, True)
    text(.738, .208, '20 at one setting', 14, TEAL, True)
    text(.738, .157, 'The first and last groups', 11.4)
    text(.738, .126, 'need zeros on opposite', 11.4)
    text(.738, .095, 'sides of 0.01 µm.', 11.4)
    line(.046, .061, .954, .061)
    dot(.052, .031, INK, True)
    text(.066, .031, 'Included', 11.1, INK, True)
    dot(.165, .031, INK, False)
    text(.179, .031, 'Excluded', 11.1, INK, True)
    text(.954, .031, 'The two examples use different histories. No tank accuracy is inferred.', 10.9, MUTED,
         ha='right')
    fig.savefig(destination, dpi=128, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
