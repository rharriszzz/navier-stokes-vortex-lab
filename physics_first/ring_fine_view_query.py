"""Compare hypothetical bounds on field differences. No measured accuracy is implied."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path

from .ring_fine_rules import A, SLOPES, Sample, Scale, decision, envelope
from .ring_square_flux_query import number, read as original

DOCS = Path(__file__).resolve().parents[1]/'docs/physics-first'
DIGESTS = {
    'r439/reference': '4838bc9eda9fa89228440bada76497c33f01c89ad1e8c6d2bfcac85bd0c4b7ea',
    'r440/nodes': 'f84afee0a054411419af18682e24074427c0b62e802a13c30aff5dcd3462c127',
    'r440/waves': '1c36987830d7f7059079c186a139f53ebf3ea86c1545b7623f34a3a3299b7290',
    'r440/contacts': 'a18060030ef08324ad2b0a6cd502a0423480cac4905980ed1115903663c65755',
}


def read(docs=DOCS):
    def rows(name):
        raw = (docs/(name+'.csv')).read_bytes()
        if sha256(raw).hexdigest() != DIGESTS[name]:
            raise ValueError(name+' changed')
        return list(csv.DictReader(raw.decode('ascii').splitlines()))

    r, = (r for r in rows('r439/reference') if r['quantity'] == 'scale')
    scale = Scale(*(-F(float(r[k])) for k in ('center', 'high', 'low')))
    samples = [Sample(*(F(r[k]) for k in ('t', 'low', 'high', 'active_low', 'active_high')))
               for r in rows('r440/nodes')]
    waves = {r['wave']: r for r in rows('r440/waves')}
    contacts = {(r['kind'], r['side']): r for r in rows('r440/contacts')}
    return scale, samples, waves, contacts, original(docs/'r439/decisions.csv')


def admission(eta, low, high):
    if eta is None or eta >= high:
        return 'admitted'
    return 'excluded' if eta < low else 'at numerical boundary'


def compare(slope, eta, table):
    """Use the largest certainly allowed amplitude, including reduced versions."""
    slope = F(slope)
    eta = None if eta is None else F(eta)
    if slope not in SLOPES or (eta is not None and eta < 0):
        raise ValueError('Use L = 0.001 or 0.009 and a nonnegative eta or none.')
    scale, nodes, waves, contacts, old = table
    prior = old['mean', 'lower']
    flow = slope*F(prior['coeff_high'])
    low = high = slope*F(prior['strict_rate'])
    if eta is not None:
        l, u = envelope(nodes, eta/(slope*A))
        flow = min(flow, slope*A*u)
        low, high = (min(high, scale.charge(h, slope)) for h in (l, u))
    full, attained = {}, {}
    for kind, w in waves.items():
        a, b = (F(w['max_'+k])/F(w['slope']) for k in ('low', 'high'))
        full[kind] = admission(eta, a*slope, b*slope)
        allowed = slope if not b or eta is None else min(slope, eta/b)
        attained[kind] = allowed*F(contacts[kind, 'lower']['strict_rate'])
        if not 0 <= attained[kind] <= high:
            raise ValueError('example contradicts bound')
    margins = {}
    for side in ('lower', 'upper'):
        room = min(F(old['mean', side][key]) for key in ('minus', 'plus'))
        test = decision(low, high, room)
        if test == 'protected':
            label = 'protected'
        elif max(attained.values()) >= room:
            label = max(attained, key=attained.get)+' wave reaches the limit'
        else:
            label = 'unresolved' if test != 'bracket' else 'unresolved within cutoff bracket'
        margins[side] = room, label
    return flow, high, full, attained, margins


def report(slope, eta, table):
    flow, high, full, attained, margins = compare(slope, eta, table)
    view = 'no second view' if eta is None else f'eta = {eta} mm/s'
    lines = [
        f'9 mm gap, Lower, L = {slope} s^-1, {view}.',
        f'|J| <= {number(flow, True)} mm^2/s on the fixed outlines.',
        f'Guarded upper bound in percentage points <= {number(high, True)}.',
    ]
    for kind, period in (('wide', '0.500'), ('narrow', '0.250')):
        lines.append(f'{period} mm wave at full amplitude {full[kind]}. '
                     f'Allowed example >= {number(attained[kind], False)} points, either sign.')
    for key, sign in [('lower', '+'), ('upper', '-')]:
        room, label = margins[key]
        lines.append(f'J {sign}  {key} room in [{number(room, False)}, {number(room, True)}]  {label}')
    lines.append('J = 0 preserves both margins. Fixed reference scale. No tank accuracy inferred.')
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('slope', help='L in inverse seconds, 0.001 or 0.009')
    parser.add_argument('eta', help='mm/s for each quarter-square vector difference, or none')
    args = parser.parse_args()
    try:
        print(report(args.slope, None if args.eta == 'none' else args.eta, read()))
    except (ValueError, ZeroDivisionError, OSError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
