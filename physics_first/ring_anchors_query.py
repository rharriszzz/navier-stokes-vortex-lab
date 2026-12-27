"""Read possible lengths for a count, or compare marked movements from R405."""
import argparse
from fractions import Fraction as F
from functools import cache

from .ring_anchors import PROBLEMS, REFERENCES, REPORTS, interpret, reference
from .ring_arrows_query import DOCS
from .ring_components import Grid, choices
from .ring_components_query import arc
from .ring_rounding_query import select
from .ring_vertical import region_index
from .ring_vertical_query import distinct


def lookup(d, n, problem='pairs', ref='none', value=None):
    meaning = interpret(d, n, problem, ref, value)
    info = ref if value is None else f'{ref} {value}'
    lines = [f'{problem} · {d} µm · {n} steps · reference {info}',
             f'Full 2 µm move? {meaning.answer()}']
    for axis, length in meaning.options:
        lines.append(f'  z {arc(axis, d)} µm    gaps {axis.negative} {axis.positive}'
                     f'    true maximum {length} µm')
    return lines


def readings(rows, d, axis, problem, ref, report):
    """Independently obtain directions and step counts from the four marked components."""
    grid = Grid(choices(d, F(0))[0], axis)
    value = reference(axis, ref)

    @cache
    def reading(i, j):
        v = grid.movement(i, j)
        signs = tuple((x > 0)-(x < 0) for x in v)
        n = max(abs(v[1]), abs(v[3]))
        meaning = interpret(d, n, problem, ref, value)
        return signs, n, meaning.answer(), meaning.answer(report)

    for item in rows:
        i, j, k, l = item[-4:]
        a, b = reading(i, j), reading(k, l)
        yield item, a, b, a[0] == b[0] and a[-1] == b[-1]


def query(d, z=None, problem='pairs', ref='none', report='three',
          measurement='combined', site=None, order=None, limit=1):
    region_index(d)
    if ref not in REFERENCES or report not in REPORTS or limit < 0:
        raise ValueError('expected a reference, report and nonnegative example limit')
    variants = choices(d, z)
    rows = select(DOCS/'r405', problem, measurement, site)
    lines = [f'{problem} · {measurement} · {d} µm · reference {ref} · report {report}']
    if order is not None:
        rows = [r for r in rows if r[2] == str(order)]
        if not rows:
            raise ValueError('order outside selection')
    if not rows:
        return lines + ['No signed circulation link on this map.']
    combined = set()
    for axis in variants:
        hits, examples = [], []
        for item, a, b, matched in readings(rows, d, axis, problem, ref, report):
            if matched:
                hits.append(item)
            if order is not None or matched and len(examples) < limit:
                examples.append((item, a, b, matched))
        combined.update(hits)
        phase = arc(axis, d) if z is None else str(z)
        value = reference(axis, ref)
        shown = '' if value is None else f'    {ref} {value}'
        lines.append(f'z {phase} µm{shown}    matching orders {len(hits)} of {len(rows)}'
                     f'    distinct comparisons {distinct(hits)}')
        for (name, w, t, i, j, k, l), a, b, matched in examples:
            state = 'match' if matched else 'distinguished'
            lines.append(f'  {name.title()} {w} mm    order {t}    {state}')
            for start, end, (s, n, answer, kept) in ((i, j, a), (k, l, b)):
                lines.append(f'  {start} → {end}    signs {s}    max steps {n}    {answer}    kept {kept}')
    if len(variants) > 1:
        lines.append(f'Any phase    matching orders {len(combined)}    distinct comparisons {distinct(combined)}')
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--increment', type=F, required=True, help='µm, decimal or fraction')
    parser.add_argument('--problem', choices=PROBLEMS, default='pairs')
    parser.add_argument('--reference', choices=REFERENCES, default='none')
    parser.add_argument('--steps', type=int, help='interpret this maximum count instead of comparing pairs')
    parser.add_argument('--value', type=int, help='with --steps, supply the reference in steps or equality 0/1')
    parser.add_argument('--report', choices=REPORTS)
    parser.add_argument('--measurement', choices=('position', 'combined'))
    parser.add_argument('--order', type=int, help='inspect this order even when distinguished')
    parser.add_argument('--z', type=F, help='evaluate one actual offset in µm, hidden from the observer')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--limit', type=int, help='examples per phase interval')
    a = parser.parse_args()
    try:
        if a.steps is not None:
            if any(v is not None for v in (a.z, a.report, a.order, a.measurement, a.map, a.limit)):
                raise ValueError('a count lookup only takes increment, problem, reference and value')
            lines = lookup(a.increment, a.steps, a.problem, a.reference, a.value)
        else:
            if a.value is not None:
                raise ValueError('a fixed value requires --steps')
            lines = query(a.increment, a.z, a.problem, a.reference, a.report or 'three',
                          a.measurement or 'combined', a.map, a.order, 1 if a.limit is None else a.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
