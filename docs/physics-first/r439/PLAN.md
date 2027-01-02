# What can identical 0.500 mm square readings hide?

Scientific R439 · Request R461 · 2 January 2027 UTC
[Original question](../../../SESSION_HANDOFF.md#historical-scientific-r439-task) · [Inputs](inputs.sha256)

## Freeze the comparison

Use the publication at `6b9280338b45d16c1826c5c13ed86bd90779628a`.
Before new science, verified 52,990 entries plus the 29 R374
interruption hashes and [reproduced R438](../r438/REPLAY.md#clean-replay)
from a fresh disk export. Keep the 28 phases, 146 extended parts,
175 reader commands, 27 reconstructed tables and 262,226 rows,
31,230 order identities, signed links, products, common assignments,
residuals, exclusions and certificates. The ten R379 maps and later
choices of five positions per side belong to that recovery. Keep
the independent-zero comparison deferred.

Analyze only [gap_high, lower, 0.5](../r375/direct_observations.csv).
Keep the 9 mm gap, 2 mm core, 3,600 mm²/s per ring, 30° tilt,
half the original circulation, both signed lab traversals and both
origins. Use x and z in mm, y = 0. Verify the original support and
both components of [all the square means](../r379/velocities.csv).
Pitch, true width and assumed width all equal 0.500 mm. Keep
(p,q) = (17082,32254)/32768. Recover F, B and the fixed full-square
reconstruction, the original K, paired minus isolated E and
S = 100 K/E < 0 with numerical sensitivities. Check the signed
interval P = 100[K(F−B)−E]/E and both [strict margins](../r379/REPLAY.md#why-the-cutoff-is-open).
Retain all four rational tests on the saved numbers. Expect P near
−0.934478% and smaller strict room near 0.05817 percentage points.
Do not use the smaller point-reading margin.

Keep every measured mean and the reconstructed estimate fixed.
Let e be the **difference** of two possible planar velocity fields,
with zero vector average over each measured square and independent
Euclidean Lipschitz bound L in s⁻¹. Let J be its true outward flow on
the fixed facing outline minus its true outward flow on the fixed far
outline. Compare S J with the archived room, using K and E only to set
a scale. Positive J spends lower-side room. Check both signs and zero.
The actual partner effect could change. Make no inference about the
error of the fixed estimate in another flow or the rate of a moving rim.

## Bound and challenge the missing flow

1. On each outline integrate the pointwise minimum of
   √(‖x−c‖²+w²/6) over measured centers c. Use the actual edges
   between nearest centers. Bound quadrature and crossing errors on
   the recovered trigonometric curves. Independently check the
   intersections and integrals using Cartesian splines and the
   measured centers. Require full coverage, correct orientation,
   both origins, original resolution checks, mesh relabeling and
   agreement with controls. Add the nonnegative integrals across
   sides. As an additional bound check whether the variance of
   squared distance improves the root mean square by a uniform
   factor 44/45 on a covering square. This uses the same means.
2. Try a smooth localized change on the facing outline, centered
   at its existing negative-x ray from the peak (angle π). Use
   signed outward distance a and arclength s. Check uniqueness,
   curvature, slope, clearance to **every** square edge and separation
   from the far outline. Take a potential proportional to f(a)q(s),
   with f(0) = 0, f′(0) = 1. Use 0.190 and 0.160 mm as normal
   and tangential scales. Smooth each profile by convolution with
   an even unit-mass bump of dimensionless radius 1/32. Before
   smoothing let f′ be even and piecewise linear through
   (0,1), (1/16,1), (11/16,−4/5) and (1,0), zero beyond.
   Let q be even, 1−2t² to 1/2, then 2(1−t)² to 1 and zero beyond.
   Check the exact integral by another calculation.
3. A single short arc could greatly understate the ambiguity.
   On the **same** squares also test a fixed smooth potential
   −[cos(k X)+cos(k Z)]/k² with k = 2π/w and coordinates relative
   to each peak. Use opposite signs on the two patches. Multiply
   each potential by a smooth radial cutoff, one through 5 mm
   and zero from 12 mm, and include all transition derivatives
   in the slope bound. Use no fitted phase or wavelength. Compare
   the line integrals independently against area integrals of the
   divergence. Report the result even if the contributions cancel.
4. For both examples give a smooth incompressible extension, prove
   exact cancellation of all means and zero change to signed normal
   vorticity and circulation. Test positive, negative and zero amplitude.
   No failed sufficient test counts as an example. State the gap
   between the sufficient bound and demonstrated ambiguity. Avoid
   claiming a sharp limit or a physical instance.

Check arc integrals independently to within 0.00002 mm² per side
for a unit slope. Require a quadrature enclosure with radius below
0.000001 mm² for the trigonometric integrals. Distinguish those
bounds on the represented curves from prior empirical numerical
sensitivities. Preserve the original costs. In a separate conservative
comparison of responses include a 0.00002 mm² floor per side for the
integrated coefficients, last resolution changes, independent check,
origin shift and the scale uncertainty including products. Use four
times the added sensitivity and check strict equality separately.
For an exact arclength integral prove the coefficient directly.
Archive enough information to reproduce signs, units, support, splits,
slope bounds and strict decisions. Bind the code before running it.
Check a fresh export, fixtures, changed inputs, outputs and illustration.

## What is hardest to do in water?

For production, can the gap, tilt, circulation, core profiles and wake
repeat together at the same age after detachment? For measurement,
what finer calibrated observation or justified smoothing estimate could
bound differences inside the squares through the filled tank? Preserve
time, orientation, reference, uncertainty, the two original outlines
and whether they still close. No real resolution, pump requirement,
launch repeatability or sustained contraction follows.

Use local disk scratch, one numerical thread, 1,536 MiB and 420 s
per command and phase, separate sequential callers, UTC and elapsed
logs and preservation of interruptions. Stop after this comparison,
including a verified inconclusive interval, or earlier on unresolved
prerequisites, independent controls, support, identity, scientific
contradiction, resource, ownership or decision issues. Keep the
[R291 limits](../r291/PROTOCOL.md) and existing stops. No new launch,
calibration study, tuning, placement search, noise, fit, evolution,
solver change, pressure replay, hardware design, FEM or historical
allocation.
