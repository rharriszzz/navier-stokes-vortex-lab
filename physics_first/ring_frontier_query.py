"""Read the R405 tables at a specified shift g or spacing allowance h, in µm."""
import argparse
import csv
from fractions import Fraction
from math import gcd, isqrt
from pathlib import Path

from .ring_frontier import Bounds
from .ring_radius import require
from .ring_radius_check import EVIDENCE
from .ring_separation import Projection, ZERO


def amount(parts):
    """Accept a decimal, fraction or exact triple x z d meaning (x + z√3)/d."""
    if len(parts) == 1:
        f = Fraction(parts[0])
        x, z, d = f.numerator, 0, f.denominator
    elif len(parts) == 3:
        x, z, d = map(int, parts)
    else:
        raise ValueError('give one length or the three integers x z d')
    require(d > 0 and Projection(x,z) >= ZERO, 'expected a nonnegative length and positive denominator')
    # Extend the 1/192 grid by d, preserving exact division for either axis.
    return Projection(192*x,192*z), 192*d


def display(v, den):
    """Include the exact value. Round half up to nine places for the decimal."""
    k = gcd(v.x,v.z,den)
    x, z, d = v.x//k, v.z//k, den//k
    exact = str(x)
    if z:
        radical = (str(abs(z)) if abs(z) != 1 else '')+'√3'
        if x:
            exact = f'({x}{"+" if z>0 else "-"}{radical})'
        else:
            exact = ('-' if z<0 else '')+radical
    if d != 1:
        exact += f'/{d}'
    scale = 2*10**9
    root = isqrt(3*(z*scale)**2)
    floor = x*scale + (root if z >= 0 else -root-1)
    units, digits = divmod((floor+d)//(2*d), 10**9)
    return f'{exact} µm  ({units}.{digits:09d} µm)'


def query(folder: Path, given, parts, problem='pairs', measurement='combined', site=None):
    """Find every tie directly from the order bounds, including after the last h event."""
    require(given in ('h','g') and problem in ('pairs','original') and
            measurement in ('position','combined'), 'unknown axis, reference or measurement')
    value, den = amount(parts)
    selected = (site[0], Fraction(site[1])) if site else None
    with (folder/'bounds.csv').open(newline='') as stream:
        index = {r['geometry']:r for r in csv.DictReader(stream)}
    costs = {}
    found = eligible = False
    best, ties = None, []
    with (folder/'orders.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            if row['problem'] != problem or (selected and
                    (row['case'],Fraction(row['width_mm'])) != selected):
                continue
            found = True
            if measurement == 'combined' and not row['circulation_link']:
                continue
            eligible = True
            key = row['geometry']
            b = index[key]
            if key not in costs:
                def length(name):
                    k,rem = divmod(den,int(b[name+'_den']))
                    require(not rem, 'unexpected table denominator')
                    return Projection(k*int(b[name+'_x']),k*int(b[name+'_z']))

                q = Bounds(*(length(k) for k in ('spacing','two','four')))
                costs[key] = q.at_shift(value) if given == 'g' else q.at_spacing(value)
            y = costs[key]
            if y is None:
                continue
            if best is None or y < best:
                best, ties = y, []
            if y == best:
                i,j,k,l = (b[n] for n in ('first_a','second_a','first_b','second_b'))
                if row['order'] == 'both':
                    k,l = l,k
                ties.append((row['case'],row['width_mm'],i,j,k,l,row['number']))
    require(found, 'unknown map and averaging width')
    if not eligible:
        return ['No signed circulation link on this map.']
    if best is None:
        return ['The spacing differences exclude a match at every reference shift.']
    h,g = (best,value) if given == 'g' else (value,best)
    title = 'First h for this g' if given == 'g' else 'Least g for this h'
    lines = [f'{title} · {problem} · {measurement}', f'h = {display(h,den)}',
             f'Per saved coordinate  {display(h,2*den)}', f'g = {display(g,den)}',
             f'Attaining orders  {len(ties)}']
    return lines + [f'{name.title()} {width} mm    {i} → {j} against {k} → {l}    order {n}'
                    for name,width,i,j,k,l,n in ties]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    for name in ('h','g'):
        group.add_argument('--'+name,nargs='+',metavar='VALUE',
                           help='decimal, fraction or three integers x z d for (x + z√3)/d')
    parser.add_argument('--problem', choices=('pairs','original'), default='pairs')
    parser.add_argument('--measurement', choices=('position','combined'), default='combined')
    parser.add_argument('--map',nargs=2,metavar=('NAME','WIDTH_MM'))
    args = parser.parse_args()
    try:
        lines = query(EVIDENCE/'r405', 'h' if args.h else 'g', args.h or args.g,
                      args.problem,args.measurement,args.map)
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))
    print(*lines,sep='\n')


if __name__ == '__main__':
    main()
