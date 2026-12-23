"""Draw the two principal rates and the independent area rate at release."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
import numpy as np


INK = '#132f46'
TEXT = '#445e70'
TEAL = '#04766b'
RUST = '#af4622'
LINE = '#cfdee4'


def signed(value, digits=2):
    return f'{value:+.{digits}f}'.replace('-', '−')


def plot(folder, destination):
    with (folder/'rates.csv').open() as stream:
        data = {(int(float(r['gap_mm'])), r['case'], r['region']): r
                for r in csv.DictReader(stream) if float(r['fraction']) == .5}
    fig = plt.figure(figsize=(12, 7.65))

    def label(x, y, text, color=INK, size=11, weight='normal', align='center'):
        fig.text(x, y, text, ha=align, va='center', color=color, fontsize=size, weight=weight)

    label(.048, .932, 'One width shrinks and the other grows at both gaps',
          size=21, weight='bold', align='left')
    label(.048, .878, 'Equivalent ellipses for the facing sections that hold half the original circulation at release.',
          TEXT, 12, align='left')
    for cx, gap, case, title in ((.19, 8, 'isolated', 'Alone'), (.5, 8, 'pair', '8 mm gap'),
                                (.81, 9, 'pair', '9 mm gap')):
        r = data[gap, case, 'fixed']
        label(cx, .791, title, size=15, weight='bold')
        ax = fig.add_axes([cx-.143, .369, .286, .385])
        ax.set(aspect='equal', xlim=(-3.25, 3.25), ylim=(-2.82, 2.82))
        ax.axis('off')
        major, minor = float(r['major']), float(r['minor'])
        angle = float(r['angle'])
        ax.add_patch(Ellipse((0., 0.), 2*major, 2*minor, angle=np.degrees(angle),
                             facecolor='#edf5f7', edgecolor='#58788b', lw=1.7))
        for i, (axis, length) in enumerate((('major', major), ('minor', minor))):
            phi = angle + i*np.pi/2
            unit = np.array([np.cos(phi), np.sin(phi)])
            speed = float(r[axis+'_speed'])
            color = RUST if speed > 0 else TEAL
            for side in (1, -1):
                d = unit*side
                ax.plot([0, d[0]*length], [0, d[1]*length], color='#8aa8b6',
                        ls=(0, (3, 3)), lw=1.)
                start, end = (length-.38)*d, (length+.38)*d
                if speed < 0:
                    start, end = end, start
                ax.annotate('', end, start, arrowprops=dict(arrowstyle='-|>', color=color,
                                                           lw=2.7, mutation_scale=16))
            loc = (0., 2.43) if i else (0., -.02)
            ax.text(*loc, signed(speed), weight='bold', size=15, va='center', ha='center',
                    color=color, bbox=dict(fc='white' if i else '#edf5f7', ec='none', pad=2))
        area = float(r['area_rate'])
        color = RUST if area > 0 else TEAL
        label(cx, .38, 'Area grows' if area > 0 else 'Area shrinks', color, 12, 'bold')
        label(cx, .329, signed(area, 3)+' mm²/s', color, 16, 'bold')
    fig.add_artist(plt.Line2D([.05, .95], [.27, .27], transform=fig.transFigure, color=LINE))
    label(.05, .217, 'How to read the arrows', size=12, weight='bold', align='left')
    label(.05, .166, 'The top number gives the shorter semiaxis rate and the center number gives the longer one, in mm/s.',
          TEXT, align='left')
    label(.05, .122, 'Arrows show direction only. These rates describe the shape of the section. Water can cross the outline.',
          TEXT, align='left')
    label(.05, .056, 'At release the semiaxes are about 1.665 and 1.669 mm. The longer one lies almost along the radial direction.',
          TEXT, 10.5, align='left')
    fig.savefig(destination, dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    plot(args.folder, args.destination)
