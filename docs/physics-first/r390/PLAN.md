# Does the ring's flight direction predict the tracing error?

Scientific R390 · Request R411, step 5 · 26 December 2026

## Freeze a physical prediction before calculating the comparison

Verify 5,887 earlier entries, 29 R374 interruption hashes and 972 tests.
Recover 130 R379–R389 products, the ten observations including all four
point repeats, geometry and orientation, 902 addresses, 2,266 velocity
pairs, all original controls and uncertainty calculations. Keep 9 mm
gap, 30° tilt, 15 mm ring radius, 2 mm core scale, 3,600 mm²/s
circulation, the original half-circulation contour and 0.500 mm pitch
and correction. Freeze a manifest including this plan. No new
sampling of the flow, axis fitting, calibration or tuning.

For the axisymmetric self field, derive the in-plane divergence
−u_r/r in each meridional section from incompressibility. Translate
the enclosed area. Approximate r in that divergence by the ring
radius R on the boundary. Use a circular boundary with purely tangential
swirl, constant speed and enclosed circulation C. A constant axial
translation can also be present. The [left ring](../../../physics_first/ring_strain.py)
flies along a = (sin 30°, cos 30°) in laboratory x,z coordinates.
Test the leading change in outward flow

    ΔN ≈ −C/(2R) a · d

for displacement d on either side in mm. For X = far minus facing
predict the opposite sign times the change of facing-minus-far position.
Use C = 1,800 mm²/s on each side. Derive the coefficient and sign
independently of the tabulated measurements. Check laboratory and local
basis orientation, SI conversion, circle integrals, reversal, rotation,
opposite sides, sign of circulation, radial cancellation, additive
closure and common translation. Bound the numerical representation of
√3 independently of the model approximation.

## Checks and deliverables

Recover signed products and section differences from the fixed
records. Use all 200 distinct single-section changes including 80
from the original, all 250 assignments relative to the original
and all 3,000 pairs of assignments within maps. Keep the [direct](../r389/REPLAY.md)
costs and both earlier budgets. Preserve the measured signs, exact
identities, strict two-direction tests and the archived verdicts.
Compare the signed leading predictions against the unscaled flows.
Report errors in physical units, including predictions of zero,
remaining discrepancies after the numerical allowance, and the
largest deviations. Check scaling and known-effect signs separately.
Revisit both signs of the 2 µm by 2 µm changes in relative position
and the opposite vertical offsets. Distinguish the predicted scale
from actual measured compatibility with a 1% band.

Give a worked physical explanation, a figure, tables, independent
nodal and algebraic checks, method tests and clean byte replay.
Distinguish prediction from a numerical guarantee. Preserve the
omitted partner, curvature variation, shape, finite displacement and
sampling as possible sources of disagreement. Separate making a
repeatable flow from locating the sections in the recorded velocities.

One numerical thread, disk scratch, 1,536 MiB address space, 420 s per
command. Stop at a failed prerequisite, identity, resolution, support,
independent control, contradictory numerical results, resource limit
or necessary owner decision. A poor physical prediction is a result
to report. Stop at this finite comparison. No new samples, release,
design, placement search, retuning, added velocity error, simulated
noise, outline fit, evolution, 3D, pressure replay, solver change or
qualification, hardware, FEM or historical allocation. Earlier stops stand.
