"""Static R299 checks of the order-h² tilted shear compatibility argument.

The potentials below use the known analytic profile as a diagnostic only.
All loads, derivatives and mass solves use the unchanged R298 implementation.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from . import disk_kinetic as pair
from .disk_circulation import Edges


def profile(x, amplitude):
    """Speed and first two phase derivatives for sin(x) + amplitude sin(2x)."""
    return (np.sin(x) + amplitude*np.sin(2*x),
            np.cos(x) + 2*amplitude*np.cos(2*x),
            -np.sin(x) - 4*amplitude*np.sin(2*x))


def samples(n, mode, amplitude):
    """Return vertex and edge phases and exact normal face means."""
    mx, my = mode
    j, i = np.indices((n, n))
    phase = (2*np.pi/n)*((mx*i + my*j) % n)
    edge = Edges(phase + np.pi*mx/n, phase + np.pi*my/n)

    def mean(t, transverse):
        return (np.sinc(transverse/n)*np.sin(t)
                + amplitude*np.sinc(2*transverse/n)*np.sin(2*t))

    a, b = np.array(mode)/np.hypot(mx, my)
    velocity = Edges(-b*mean(edge.x, my), a*mean(edge.y, mx))
    return phase, edge, velocity


def compare(n, mode, amplitude):
    """Check the forced mean and resolve the signed residual on both edge sets."""
    k = 2*np.pi*np.hypot(*mode)
    h = 1/n
    z = k*h
    direction = np.array(mode)*(2*np.pi/k)
    s = np.prod(direction)**2
    phase, edge, e = samples(n, mode, amplitude)
    f, df, ddf = profile(phase, amplitude)
    primitive = .5*f**2 - z**2*(df**2 + f*ddf)/24
    energy = .5*h**2*e.dot(pair.mass(e))
    shift = energy - primitive.mean()
    # The first potential uses a single domain-wide value. The second
    # substitutes the unique regular quadratic coefficient for one sine.
    global_k = primitive + shift
    local_k = primitive + z**2*s*(df**2 - f*ddf)/24
    rotation = pair.rotational(e, h)

    def acceleration(potential):
        return pair.inverse_mass(rotation + pair.gradient(-potential, h))

    def rms(field):
        return h*np.sqrt(field.dot(field))

    global_acc = acceleration(global_k)
    local_acc = acceleration(local_k)

    def harmonic(index):
        # Unit-amplitude longitudinal sine at the two native edge locations.
        return Edges(*(c*np.sin(index*t) for c, t in zip(direction, edge)))

    scale = k*z**2
    first, third = harmonic(1), harmonic(3)
    predicted = Edges(*(scale*s*amplitude*(9*x-3*y)/48 for x, y in zip(first, third)))
    residual = Edges(*(x-y for x, y in zip(local_acc, predicted)))
    return dict(n=n, energy=energy, required_shift_over_z2=shift/z**2,
                global_sum_error=global_k.mean()-energy, local_sum_error=local_k.mean()-energy,
                divergence_max=abs(pair.divergence(e, h)).max(),
                global_rms=rms(global_acc), local_rms=rms(local_acc),
                first=2*h**2*local_acc.dot(first)/scale,
                third=2*h**2*local_acc.dot(third)/scale,
                predicted_rms=rms(predicted), vector_residual_rms=rms(residual),
                original_rms=rms(acceleration(pair.kinetic(e))))


def study(mode=(3, 4)):
    results = {}
    for name, amplitude in [('sine', 0.), ('mixture', 1/3)]:
        levels = [compare(n, mode, amplitude) for n in (64, 128, 256, 512)]
        coarse, fine = levels[-2:]
        estimates = {key: (4*fine[key]-coarse[key])/3
                     for key in ('required_shift_over_z2', 'first', 'third')}
        results[name] = dict(mode=mode, amplitude=amplitude, levels=levels,
                             extrapolated=estimates)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(study(), indent=2, allow_nan=False)+'\n')
