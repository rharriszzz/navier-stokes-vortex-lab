"""Compare an independent in-plane slope bound with the two signed R439 margins."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
from math import ceil, floor
from pathlib import Path

TABLE = Path(__file__).resolve().parents[1]/'docs/physics-first/r439/decisions.csv'
DIGEST = '3490987b2b9423183702d5c339b2858f9912742890c7b90c9b8f496da1452e69'


def read(path=TABLE):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('R439 decision table changed')
    rows = csv.DictReader(raw.decode('ascii').splitlines())
    return {(r['kind'], r['side']): r for r in rows}


def compare(slope, table):
    """Exact comparisons. Reaching an open limit uses up the room."""
    slope = F(slope)
    if slope < 0:
        raise ValueError('L must be nonnegative')
    for side in ('lower', 'upper'):
        amount = {k: slope*F(table[k, side]['strict_rate']) for k in ('rms', 'mean', 'arc', 'wave')}
        room = F(table['mean', side]['room'])
        if amount['mean'] < room:
            status = 'protected'
        elif amount['wave'] >= room:
            status = 'wave reaches the limit'
        else:
            status = 'unresolved'
        yield side, status, room, amount


def number(value, upward):
    ticks = (ceil if upward else floor)(value*10**9)
    return f'{ticks//10**9}.{ticks%10**9:09d}'


def report(slope, table):
    first, second = compare(slope, table)
    a = first[3]
    lines = [
        f'9 mm gap, Lower, 0.500 mm square means. Assumed difference bound L = {slope} /s.',
        'Guarded magnitudes of S J in percentage points, rounded outwards',
        f'Every field pair <= {number(a["mean"], True)}  (RMS alone <= {number(a["rms"], True)})',
        f'Examples of either sign  wave >= {number(a["wave"], False)}, '
        f'single arc >= {number(a["arc"], False)}',
    ]
    for (side, status, room, _), sign in zip((first, second), ('+', '-')):
        lines.append(f'J {sign}  {side} margin  room in [{number(room, False)}, '
                     f'{number(room, True)}]  {status}')
    lines.append('Exact decisions with fixed outlines and reference scale. No tank accuracy inferred.')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('slope', help='L in inverse seconds, decimal or fraction')
    args = parser.parse_args()
    try:
        print(report(F(args.slope), read()))
    except (ValueError, ZeroDivisionError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
