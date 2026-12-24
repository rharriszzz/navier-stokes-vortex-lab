"""Evaluate the frozen nominal factor on R352 far rates and R349 facing rates."""
import argparse
import csv
from dataclasses import dataclass
from itertools import product
from math import inf, isfinite, nextafter
from operator import mul, truediv
from pathlib import Path

from .ring_contour_check import resolved
from .ring_far import MODES, ORIGINS, inputs
from .ring_radius import FRACTIONS, require, within
from .ring_radius_check import EVIDENCE
from .ring_sensitivity_check import LIMITS
from .ring_sides import COMPONENTS, TOTAL, Rate, comparison
from .ring_thresholds import write_csv


@dataclass(frozen=True)
class Interval:
    """Central estimate and a possibly asymmetric numerical sensitivity interval."""
    value: float
    low: float
    high: float

    def __post_init__(self):
        require(isfinite(self.low) and isfinite(self.high) and self.low <= self.value <= self.high,
                'invalid interval')

    @classmethod
    def around(cls, value, error):
        require(error >= 0, 'negative error')
        return cls.enclose(value, value-error, value+error)

    @classmethod
    def enclose(cls, value, low, high):
        return cls(value, nextafter(low, -inf), nextafter(high, inf))

    @property
    def error(self):
        return max(self.value-self.low, self.high-self.value)

    @property
    def sign(self):
        return resolved(self.value, self.error)

    def __sub__(self, other):
        return self.enclose(self.value-other.value, self.low-other.high, self.high-other.low)

    def __abs__(self):
        low = 0. if self.low <= 0 <= self.high else min(abs(self.low), abs(self.high))
        return Interval(abs(self.value), low, max(abs(self.low), abs(self.high)))

    def corners(self, other, op):
        values = [op(x, y) for x, y in product((self.low, self.high), (other.low, other.high))]
        return self.enclose(op(self.value, other.value), min(values), max(values))

    def __mul__(self, other):
        return self.corners(other, mul)

    def __truediv__(self, other):
        require(other.sign != 'unresolved', 'unresolved divisor')
        return self.corners(other, truediv)

    def columns(self, key):
        return {key: self.value, 'low_'+key: self.low, 'high_'+key: self.high,
                'error_'+key: self.error, 'sign_'+key: self.sign}


def interval(row, key):
    return Interval.around(float(row[key]), float(row['error_'+key]))


def calibration(row):
    require(float(row['gap_mm']) == 8. and float(row['fraction']) == .5 and
            row['quantity'] == TOTAL, 'wrong calibration row')
    effect, contrast = interval(row, 'effect'), interval(row, 'contrast')
    factor = effect/contrast
    require(effect.sign != 'unresolved' and factor.sign == 'positive', 'unresolved calibration')
    return factor


def evaluate(effect: Interval, contrast: Interval, factor: Interval):
    """Apply K once to the total contrast. Repeated uncertainties do not cancel."""
    corrected = factor*contrast
    raw = contrast-effect
    residual = corrected-effect
    gain = abs(raw)-abs(residual)
    decision = {'positive': 'improved', 'negative': 'degraded', 'unresolved': 'unresolved'}
    one = Interval(1., 1., 1.)
    two = Interval(2., 2., 2.)
    percent = Interval(100., 100., 100.)
    # |K C - E| = |C - E| at K = 1 and K = 2 E/C - 1.
    other = two*(effect/contrast)-one if contrast.sign != 'unresolved' else None
    raw_pct = percent*raw/effect if effect.sign != 'unresolved' else None
    corrected_pct = percent*residual/effect if effect.sign != 'unresolved' else None
    values = dict(factor=factor, effect=effect, contrast=contrast, corrected=corrected,
                  raw_error=raw, corrected_error=residual, raw_abs=abs(raw),
                  corrected_abs=abs(residual), gain=gain, raw_pct=raw_pct,
                  corrected_pct=corrected_pct, other_boundary=other)
    out = dict(decision=decision[gain.sign], unit_boundary=1.)
    for name, number in values.items():
        if number is None:
            out.update(dict.fromkeys(one.columns(name)))
        else:
            out.update(number.columns(name))
    return out


def table(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def rates(folder, name):
    rows = table(folder/name)
    return {(r['release'], float(r['fraction']), r['case']): r for r in rows}


def loops(folder):
    return {(r['release'], float(r['fraction']), r['case'], r['origin']): r
            for r in table(folder/'budgets.csv') if r['resolution'] == 'fine'}


def run(folder: Path):
    cases = inputs()
    previous = {(float(r['gap_mm']), float(r['fraction']), r['quantity']): r
                for r in table(EVIDENCE/'r351/comparison.csv')}
    factor = calibration(previous[8., .5, TOTAL])
    facing = rates(EVIDENCE/'r349', 'rates.csv')
    far = rates(folder, 'far.csv')
    front_loops, back_loops = loops(EVIDENCE/'r349'), loops(folder)
    require(set(far) == set(product(cases, FRACTIONS, MODES)), 'release inventory')
    sides, results = [], []
    for label, f, term in product(cases, FRACTIONS, COMPONENTS):
        def rate(data, mode):
            row = data[label, f, mode]
            return Rate(float(row[term]), float(row['error_'+term]))

        r = comparison(rate(facing, 'pair'), rate(far, 'pair'),
                       rate(facing, 'isolated'), rate(far, 'isolated'))
        archived = rate(facing, 'difference')
        require((r['effect'], r['error_effect']) == (archived.value, archived.error),
                'R349 effect')
        for origin in ORIGINS:
            i = float(front_loops[label, f, 'isolated', origin]['loop_'+term])
            b = float(back_loops[label, f, 'pair', origin]['loop_'+term])
            within(i-b-r['bias'], 2*LIMITS[term], 'loop bias')
            r['loop_bias_'+origin] = i-b
        if label in ('nominal', 'gap_high'):
            ref = previous[1000*cases[label].gap, f, term]
            for key in ('effect', 'contrast', 'far_effect', 'bias'):
                within(r[key]-float(ref[key]), LIMITS[term], 'R351 '+key)
        sides.append(dict(release=label, fraction=f, quantity=term, **r))
        if term != TOTAL:
            continue
        role = 'transfer'
        if label == 'nominal':
            role = 'calibration' if f == .5 else 'nominal_control'
        result = evaluate(interval(r, 'effect'), interval(r, 'contrast'), factor)
        if role == 'calibration':
            require(result['low_corrected_error'] <= 0 <= result['high_corrected_error'],
                    'calibration failed to recover the nominal effect')
        results.append(dict(release=label, fraction=f, role=role, **result))
        print(label, f, role, result['decision'], result['raw_error'], result['corrected_error'])
    write_csv(folder/'sides.csv', sides)
    write_csv(folder/'comparison.csv', results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    run(parser.parse_args().directory)
