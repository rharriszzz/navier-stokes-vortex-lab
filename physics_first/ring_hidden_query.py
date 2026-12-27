"""Check explanations for a single observation at a known image increment."""
import argparse
from fractions import Fraction as F

from .ring_anchors import PROBLEMS, REFERENCES, reference
from .ring_arrows import arrows
from .ring_arrows_query import DOCS
from .ring_clearance import Comparison
from .ring_components import projected
from .ring_components_query import arc
from .ring_hidden import READOUTS, agreements, grid_pairs
from .ring_rounding_query import select, show
from .ring_vertical_query import distinct


def possible(rows, pairs, d, problem, ref, readout):
    """All witnesses for each surviving order. No averaging over unknown offsets."""
    if ref not in REFERENCES or readout not in READOUTS or problem not in PROBLEMS:
        raise ValueError('unknown reference, readout or problem')
    for r in rows:
        p = Comparison(*r[-4:])
        if not arrows(p).agrees(15):
            continue
        witnesses = [(a, b) for a,b in pairs if readout in agreements(p,a,b,d,problem,ref)]
        if witnesses:
            yield r, witnesses


def describe(d, g, i, j, ref, x, z):
    steps = g.movement(i,j)
    f, b = projected(steps, d)
    value = reference(g.z, ref)
    info = '' if value is None else f'    {ref} {value}'
    xx = arc(g.x, d) if x is None else str(x)
    zz = arc(g.z, d) if z is None else str(z)
    return [f'  {i} → {j}    x {xx}    z {zz} µm'+info,
            f'    signed steps {steps}    projections ({show(f)}, {show(b)}) µm']


def query(d, problem='pairs', measurement='combined', site=None, ref='none', readout='full',
          shared=False, xa=None, za=None, xb=None, zb=None, order=None, limit=1, all_grids=False):
    if limit < 0:
        raise ValueError('expected a nonnegative example limit')
    pairs = grid_pairs(d, xa, za, xb, zb, shared)
    rows = select(DOCS/'r405', problem, measurement, site)
    if order is not None:
        rows = [r for r in rows if r[2] == str(order)]
        if not rows:
            raise ValueError('order outside selection')
    alignment = 'shared grid' if shared else 'unreported offsets'
    lines = [f'{problem} · {measurement} · {d} µm · {ref} · {readout} · {alignment}']
    hits = list(possible(rows, pairs, d, problem, ref, readout))
    if not rows:
        return lines+['No signed circulation link on this map.']
    lines.append(f'Conflicting orders {len(hits)} of {len(rows)}'
                 f'    distinct comparisons {distinct(r for r,w in hits)}')
    if shared:
        xa = xb = xa if xa is not None else xb
        za = zb = za if za is not None else zb
    for (case,w,n,i,j,k,l), witnesses in hits[:limit]:
        lines.append(f'{case.title()} {w} mm    order {n}    grid combinations {len(witnesses)}')
        for g, h in (witnesses if all_grids else witnesses[:1]):
            lines.extend(describe(d, g, i, j, ref, xa, za))
            lines.extend(describe(d, h, k, l, ref, xb, zb))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='µm, decimal or fraction')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--reference', choices=REFERENCES, default='none')
    parser.add_argument('--readout', choices=READOUTS, default='full')
    parser.add_argument('--shared', action='store_true', help='force both explanations onto the same grid')
    for name in ('xa','za','xb','zb'):
        parser.add_argument('--'+name, type=F, help='fix one offset for explanation a or b in µm')
    parser.add_argument('--order', type=int)
    parser.add_argument('--limit', type=int, default=1, help='maximum examples')
    parser.add_argument('--all-grids', action='store_true', help='list all offset products for each example')
    args = parser.parse_args()
    try:
        lines = query(args.increment, args.problem, args.measurement, args.map,
                      args.reference, args.readout, args.shared, args.xa, args.za,
                      args.xb, args.zb, args.order, args.limit, args.all_grids)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
