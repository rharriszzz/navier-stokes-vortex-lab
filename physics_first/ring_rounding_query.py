"""Look for a first-match witness on the R406 ruler, in µm. Standard library only."""
import argparse
import csv
from fractions import Fraction
from pathlib import Path

from .ring_rounding import START, STOP, ZERO, Length, bands, movement, record, relative


def amount(parts: list[str]) -> Length:
    if len(parts) == 1:
        f = Fraction(parts[0])
        return Length(f.numerator, 0, f.denominator)
    if len(parts) == 3:
        return Length(*map(int, parts))
    raise ValueError('give one length or three integers x z d for (x + z√3)/d')


def show(v: Length) -> str:
    if not v.z:
        num = str(v.x)
    else:
        radical = (str(abs(v.z)) if abs(v.z) > 1 else '')+'√3'
        if v.x:
            num = f'({v.x}{"+" if v.z > 0 else "−"}{radical})'
        else:
            num = ('−' if v.z < 0 else '')+radical
    return num if v.den == 1 else f'{num}/{v.den}'


def arc(lo: Length, hi: Length, d: Length) -> str:
    """Express the half-open arc using 0 ≤ φ < δ, preserving a singleton at 0."""
    if hi < ZERO:
        return f'({show(lo+d)}, {show(hi+d)}]'
    if lo >= ZERO:
        return f'({show(lo)}, {show(hi)}]'
    head = '{0}' if hi == ZERO else f'[0, {show(hi)}]'
    return f'{head} ∪ ({show(lo+d)}, {show(d)})'


def select(folder, problem, measurement, site):
    """Read the earlier signed inventory and order the second pair for display."""
    if problem not in ('pairs', 'original') or measurement not in ('position', 'combined'):
        raise ValueError('unknown problem or measurement')
    selected = (site[0], Fraction(site[1])) if site else None
    with (folder/'bounds.csv').open(newline='') as stream:
        geometries = {r['geometry']: tuple(int(r[k]) for k in
                      ('first_a', 'second_a', 'first_b', 'second_b')) for r in csv.DictReader(stream)}
    result, found = [], False
    with (folder/'orders.csv').open(newline='') as stream:
        for r in csv.DictReader(stream):
            if r['problem'] != problem or (selected and
                    (r['case'], Fraction(r['width_mm'])) != selected):
                continue
            found = True
            if measurement == 'combined' and not r['circulation_link']:
                continue
            i, j, k, l = geometries[r['geometry']]
            if r['order'] == 'both':
                k, l = l, k
            result.append((r['case'], r['width_mm'], r['number'], i, j, k, l))
    if not found:
        raise ValueError('unknown map and averaging width')
    return result


def matches(orders, marks):
    for name, width, number, i, j, k, l in orders:
        a = movement(marks, i, j)
        if a == movement(marks, k, l):
            yield (f'{name.title()} {width} mm    {i} → {j} against {k} → {l}'
                   f'    {a} steps    order {number}')


def query(delta, phase=None, problem='pairs', measurement='combined', site=None, limit=6):
    if not ZERO < delta <= STOP or limit < 0:
        raise ValueError('expected 0 < increment ≤ 2 µm and a nonnegative output limit')
    if phase is not None and not ZERO <= phase < delta:
        raise ValueError('expected 0 ≤ phase < increment')
    orders = select(Path(__file__).resolve().parents[1]/'docs/physics-first/r405',
                    problem, measurement, site)
    lines = [f'{problem} · {measurement} · increment {show(delta)} µm']
    if not orders:
        return lines + ['No signed circulation link on this map.']
    if delta < START:
        return lines + ['Below every R405 zero-shift lower bound. No match.']
    if phase is None:
        choices = [(arc(*b.phase(delta), delta), b.marks) for b in bands() if b.contains(delta)]
    else:
        choices = [(show(phase), relative(record(delta, phase)))]
    for label, marks in choices:
        hits = list(matches(orders, marks))
        lines.append(f'Phase {label} µm    relative marks {marks}    matching orders {len(hits)}')
        lines.extend(hits[:limit])
        if len(hits) > limit:
            lines.append(f'  {len(hits)-limit} further orders omitted')
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('increment', 'phase'):
        parser.add_argument('--'+name, nargs='+', required=name == 'increment', metavar='LENGTH',
                            help='decimal, fraction or three integers x z d for (x + z√3)/d')
    parser.add_argument('--problem', choices=('pairs', 'original'), default='pairs')
    parser.add_argument('--measurement', choices=('position', 'combined'), default='combined')
    parser.add_argument('--map', nargs=2, metavar=('NAME', 'WIDTH_MM'))
    parser.add_argument('--limit', type=int, default=6, help='examples to print per phase interval')
    args = parser.parse_args()
    try:
        lines = query(amount(args.increment), amount(args.phase) if args.phase else None,
                      args.problem, args.measurement, args.map, args.limit)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines, sep='\n')


if __name__ == '__main__':
    main()
