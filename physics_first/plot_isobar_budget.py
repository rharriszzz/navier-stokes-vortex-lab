"""R321. Column energy demands and the shortfall in a closed periodic square."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

INK = '#132f46'
GRAY = '#415e70'
LINE = '#cedce3'
COLD, MID, WARM = '#146899', '#16776e', '#bc4b26'


def plot(source: Path, output: Path):
    water = json.loads(source.read_text())['water']
    case = water['cases']['ABC']
    h = case['h']
    power = [3*h*h*d/1000 for d in case['demand']]  # kW per m of depth
    need, available = power[0]+power[2], -power[1]
    gap = case['power_per_depth']/1000
    if not 0 < available < need or abs(gap-(need-available)) > 1.e-10:
        raise ValueError('expected a positive shortfall')
    temps = [round(s['T']-273.15) for s in reversed(water['checks']['samples'])]
    fig = plt.figure(figsize=(12.8, 5.8), facecolor='white')

    def label(x, y, text, size=11, color=GRAY, weight='normal', align='left'):
        fig.text(x, y, text, fontsize=size, color=color, weight=weight, ha=align)

    label(.035, .902, 'Holding pressure fixed would require extra energy', 21, INK, 'bold')
    label(.035, .833, 'A 10 cm periodic square of water moves at uniform velocity. '
          'Each column starts at 101,325 Pa. The grid uses centered mass flux.', 11.7)
    fig.add_artist(plt.Line2D([.492]*2, [.172, .764], transform=fig.transFigure, color=LINE))
    label(.035, .712, 'Three columns moving together', 14.5, INK, 'bold')
    label(.035, .645, 'Horizontal motion wraps from right to left.')
    ax = fig.add_axes([.035, .326, .42, .265])
    ax.set(xlim=(0, 3), ylim=(0, 1))
    ax.axis('off')
    for i, (t, tint, fill) in enumerate(zip(temps, (COLD, MID, WARM),
                                           ('#e1f0fa', '#def3ef', '#fbe7df'))):
        ax.add_patch(Rectangle((i, 0), 1, 1, fc=fill, ec='white', lw=2))
        ax.text(i+.5, .60, f'{t} °C', color=tint, fontsize=17, weight='bold', ha='center')
        ax.annotate('', xy=(i+.82, .36), xytext=(i+.18, .36),
                    arrowprops=dict(arrowstyle='->', lw=2, color=tint, mutation_scale=15))
        label(.035+(i+.5)*.14, .259, f'{power[i]:+.3f}'.replace('-', '−'), 14, tint,
              'bold', 'center')
    label(.245, .19, 'Required internal power  (kW per metre of depth)', 10.5,
          align='center')

    label(.527, .712, 'The energy budget falls short', 14.5, INK, 'bold')
    label(.527, .645, 'The two outer columns need more than the middle one loses.')
    graph = fig.add_axes([.527, .291, .427, .276])
    graph.set(xlim=(0, need), ylim=(0, 2))
    graph.axis('off')
    for x, width, y, color in ((0, power[0], 1.14, COLD), (power[0], power[2], 1.14, WARM),
                               (0, available, .05, MID)):
        graph.add_patch(Rectangle((x, y), width, .43, fc=color))
    graph.add_patch(Rectangle((available, .05), gap, .43, fc='white', ec=INK, hatch='////'))
    graph.plot([need, need], [.48, 1.14], ls='--', color=GRAY, clip_on=False)
    for y, text, size in ((1.72, 'Required gain', need), (.63, 'Available from middle', available)):
        graph.text(0, y, text, fontsize=11, color=INK)
        graph.text(need-1.3, y, f'{size:.3f} kW/m', fontsize=11, color=INK, weight='bold', ha='right')
    label(.527, .19, f'Shortfall    {gap*1000:,.2f} W per metre of depth', 13, INK, 'bold')
    fig.add_artist(plt.Line2D([.035, .96], [.128]*2, transform=fig.transFigure, color=LINE))
    label(.035, .047, 'If energy is conserved, at least one cell must initially lose pressure '
          f'at {abs(case["signed_peak"])/1000:.3f} kPa/s or faster.', 13, INK, 'bold')
    with output.open('xb') as f:
        fig.savefig(f, format='png', dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.source, args.output)
