"""Compare R302 and R297 on the same static vortex. No evolution or wall."""
import argparse
import json
from pathlib import Path

import numpy as np

from . import circular_transfer as vortex
from . import flux_work_check
from .disk_circulation import Edges, gradient, stress
from .disk_circulation_check import H, Patch, radial, rate_summary
from .disk_spokes_check import cell_reference, pressure_potential
from .flux_work import TWO_INTERVAL
from .liquid_imex import Liquid
from .vortex_equilibrium import EVIDENCE


def rms(a):
    return np.sqrt(np.mean(a*a))


def matched(patch, factor):
    """Use the central square at h/factor. Preserve each strong cell's phase."""
    row, col = np.nonzero(patch.strong)
    if factor < 1 or factor % 2 != 1:
        raise ValueError('expected odd refinement')
    selection = tuple((k-n//2)*factor+n//2+factor//2
                      for k, n in zip((row, col), patch.strong.shape))
    for k, n in zip(selection, patch.strong.shape):
        if k.min() < 4 or k.max() >= n-4:
            raise ValueError('insufficient stencil margin')
    center = patch.center[selection]/factor
    np.testing.assert_allclose(center, patch.center[patch.strong], rtol=0., atol=1e-17)
    return selection


def inputs(patch, factor):
    h = H/factor
    select = matched(patch, factor)
    edges = Edges(*(p/factor for p in patch.edges))
    exact = vortex.area_circulation(patch.corners[select]/factor)
    line = vortex.circulation(vortex.samples(edges, h, average='line'), h, select)
    face = vortex.samples(edges, h, average='face')
    independent = vortex.stream_means(edges, h)
    error = max(abs(a-b).max() for a, b in zip(face, independent))
    line_error = abs(line/exact-1).max()
    if not (error < 1e-13 and line_error < 1e-12):
        raise ValueError('independent integration check failed')
    velocities = dict(midpoint=vortex.samples(edges, h), face=face)
    checks = dict(h_m=h, face_max_m_s=error, line_max_relative=line_error)
    return velocities, select, exact, checks


def check_baseline(fields, edges, old):
    """Reproduce R297 through conservative fluxes, allowing subtraction roundoff."""
    for key in ('circulation_m2_s', 'rate_pressure', 'rate_stress'):
        np.testing.assert_allclose(fields[key], old[key], atol=0., rtol=1e-12)
    for key in ('inviscid_radial_m_s2', 'total_radial_m_s2',
                'inviscid_native_m_s2', 'total_native_m_s2'):
        np.testing.assert_allclose(edges[key], old[key], atol=1e-12, rtol=0.)
    for key in ('rate_advection', 'rate_total'):
        np.testing.assert_allclose(fields[key], old[key], atol=1e-10, rtol=0.)
    np.testing.assert_array_equal(np.sign(fields['rate_total']), np.sign(old['rate_total']))
    if np.count_nonzero(fields['rate_total']*old['cell_reference_s'] < 0) != 476:
        raise ValueError('R297 sign count changed')


def investigate(patch, true, old, pressure, e, water, weight, mean):
    """Evaluate one coarse case on the original radial and strong masks."""
    h, mask = H, patch.strong
    gamma = vortex.circulation(e, h, mask)
    adv, face_dr = vortex.transport(e, water.rho, h, weight)
    visc = stress(e, h, water.mu/water.rho)
    total = pressure+adv+visc
    edges = {}
    balance = radial(patch, edges, pressure+adv, total)
    for key in ('xy_m', 'edge_axis'):
        np.testing.assert_array_equal(edges[key], old[key])
    for key in ('inviscid', 'total'):
        i = np.argmax(abs(edges[key+'_radial_m_s2']))
        balance[key].update(worst_edge=int(i), xy_mm=(1000*edges['xy_m'][i]).tolist(),
                            axis=int(edges['edge_axis'][i]),
                            signed_radial_m_s2=edges[key+'_radial_m_s2'][i])
    row = dict(radial=balance, radial_passed=bool(balance['total']['radial_rms_m_s2'] < .001))
    if not row['radial_passed']:
        return row, {}

    fields = dict(circulation_m2_s=gamma)
    for name, force in dict(pressure=pressure, advection=adv, stress=visc, total=total).items():
        fields['rate_'+name] = vortex.circulation(force, h, mask)/gamma
    if not mean and not weight:
        check_baseline(fields, edges, old)

    ref = old['cell_reference_s']
    previous = old['rate_total']
    now = fields['rate_total']
    center = old['center_m']
    leading, leading_bias = vortex.prediction(center, h, mean, weight)
    bias = gamma/true-1
    fields.update(leading_advection_s=leading, leading_bias=leading_bias)
    rate = fields['rate_advection']
    worst = np.argmax(abs(now-ref))

    def example(i):
        return dict(cell_id=int(old['cell_id'][i]), xy_mm=(center[i]*1000).tolist(),
                    reference_s=ref[i], **{k: fields['rate_'+k][i]
                                          for k in ('pressure', 'advection', 'stress', 'total')})

    wrong = now*ref < 0
    if wrong.any():
        radii = np.linalg.norm(center[wrong], axis=1)*1000
        row.update(wrong_radius_mm=[radii.min(), radii.max()],
                   worst_wrong=example(np.argmax(abs(now-ref)*wrong)))
    row.update(current=rate_summary(now, ref), worst=example(worst),
               old_worst=example(np.flatnonzero(old['cell_id'] == 27695).item()),
               corrected_signs=int(((previous*ref < 0) & (now*ref > 0)).sum()),
               new_sign_errors=int(((previous*ref > 0) & wrong).sum()),
               stress_wrong=int((fields['rate_stress']*ref < 0).sum()),
               max_stress_error_s=abs(fields['rate_stress']-ref).max(),
               max_pressure_s=abs(fields['rate_pressure']).max(),
               max_advection_s=abs(rate).max(), advection_rms_s=rms(rate),
               max_relative_density_rate_s=abs(patch.select(face_dr)).max()/water.rho,
               bias_min=bias.min(), bias_max=bias.max(), bias_rms=rms(bias),
               max_bias_prediction_error=abs(bias-leading_bias).max(),
               leading_max_error_s=abs(rate-leading).max(),
               leading_relative_l2=rms(rate-leading)/rms(rate),
               leading_sign_mismatches=int((np.sign(ref+leading) != np.sign(now)).sum()))
    return row, fields


def run(output):
    report = {}
    for name, weight in [('R301', 0), ('R302', TWO_INTERVAL)]:
        control = flux_work_check.run(weight)
        report[name] = dict(gates=control['gates'], stop=control['stop'])
        if control['stop'] != 'static comparison complete':
            report['stop'] = name+' failed'
            return report
    patch, water = Patch(), Liquid()
    with np.load(EVIDENCE/'r297/core.npz') as archive:
        old = dict(archive)
    common = dict(cell_id=np.flatnonzero(patch.strong), center_m=patch.center[patch.strong],
                  cell_reference_s=cell_reference(patch.corners[patch.strong], water.mu/water.rho))
    for key, value in common.items():
        np.testing.assert_array_equal(value, old[key])
    if len(common['cell_id']) != 3560 or len(old['edge_axis']) != 57896:
        raise ValueError('R297 masks changed')
    pressure = gradient(-pressure_potential(np.linalg.norm(patch.xy, axis=2)), H)
    data, _, true, coarse = inputs(patch, 1)
    report.update(strong_cells=len(true), density_kg_m3=water.rho, viscosity_Pa_s=water.mu,
                  coarse=coarse, cases={})
    common['true_circulation_m2_s'] = true
    cases = {}
    for source, e in data.items():
        for weight in (0, TWO_INTERVAL):
            name = source+('_two' if weight else '_one')
            row, fields = investigate(patch, true, old, pressure, e, water, weight, source == 'face')
            report['cases'][name] = row
            if not row['radial_passed']:
                report['stop'] = name+' failed radial gate'
                return report
            cases[name] = (source, weight, fields)

    fine, select, fine_true, report['fine'] = inputs(patch, 3)
    common['fine_true_circulation_m2_s'] = fine_true
    for name, (source, weight, fields) in cases.items():
        h = H/3
        e = fine[source]
        adv, _ = vortex.transport(e, water.rho, h, weight)
        gamma = vortex.circulation(e, h, select)
        curl = vortex.circulation(adv, h, select)/h**2
        coarse_curl = fields['rate_advection']*fields['circulation_m2_s']/H**2
        fields.update(fine_circulation_m2_s=gamma, fine_advective_curl_s2=curl)
        ratio = rms(coarse_curl)/rms(curl)
        fine_rate = curl*h**2/gamma
        report['cases'][name]['refinement'] = dict(
            curl_rms_s2=rms(coarse_curl), fine_curl_rms_s2=rms(curl), ratio=ratio,
            order=np.log(ratio)/np.log(3),
            fine_advection_rms_s=rms(fine_rate),
            fine_max_bias_prediction_error=abs(gamma/fine_true-1-fields['leading_bias']/9).max(),
            fine_leading_relative_l2=rms(fine_rate-fields['leading_advection_s']/9)/rms(fine_rate))
        common.update({name+'_'+k: value for k, value in fields.items()})
    np.savez_compressed(output/'core.npz', **common)
    report['stop'] = 'static comparison complete'
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    directory = parser.parse_args().output
    directory.mkdir(parents=True, exist_ok=True)
    report = run(directory)
    (directory/'controls.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print(report['stop'])
    if report['stop'] != 'static comparison complete':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
