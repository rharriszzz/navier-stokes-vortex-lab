# Translation of a circular cross section in the ring's meridional plane

[Report](../RING_FLIGHT.md) · [Plan](PLAN.md) · [Frozen inputs](inputs.sha256) · [Resources](resources.txt) · [Driver](../../../physics_first/ring_flight_check.py)

## Where the factor of two comes from

Start with the [left ring](../../../physics_first/ring_strain.py)
alone, axisymmetric about its nominal direction of flight a. Let r
be distance from this axis, s distance along it, u_r the velocity
away from it and u_s the axial velocity. The symmetry plane of the
two rings contains both axes at release. In a meridional section of
one ring, incompressibility for its own axisymmetric velocity gives

    0 = (1/r) ∂(r u_r)/∂r + ∂u_s/∂s
    D = ∂u_r/∂r + ∂u_s/∂s = −u_r/r.

The image-plane divergence D can be nonzero. The two-dimensional
divergence theorem gives the net outward flow N(d) through a copy
of a curve translated by d, holding the velocity field fixed.

    N(d) = ∫_Ω D(p+d) dA
    derivative at zero in direction d = ∮ D (d · n) dl

Here n is the outward unit normal and dl is positive arclength. This
is the translation derivative of a measured flow, distinct from any
time derivative of the moving core. For a smooth field the omitted
terms are second order and higher in d. We do not bound them here.

Take a circular rim of radius b centered at r = R. In the local
radial and axial basis, n = (cos θ, sin θ) and dl = b dθ. Positive
local circulation C means clockwise swirl in this basis, so constant
tangential speed gives u_r = C sin θ/(2πb). A uniform axial drift has
no radial component. The leading approximation replaces 1/r by 1/R
on the rim. The derivative becomes

    −C/(2πR) ∫₀²π sin θ (d_r cos θ + d_s sin θ) dθ = −C d_s/(2R).

The mixed term integrates to zero and the mean of sin²θ is 1/2.
The rim radius b cancels. Using the ideal C = 1,800 mm²/s and ring
radius R = 15 mm gives 60 mm/s. These parameters are prescribed.
The [R386 reference](../r386/reference.csv) checks C against both the
enclosed flux and the velocity loop. The true boundary need not be
circular or have uniform swirl speed. The full two-ring field need
not be axisymmetric about the left ring. The entire calculation above
predicts a leading contribution, without assigning the residual to
one cause or claiming a physical error bound.

## Projection and sign

Use the [section frames](../../../physics_first/ring_sections.py) at
0° and 180°. The local radial vectors point in opposite directions.
At the facing side the radial vector in laboratory x,y,z is
(cos 30°, 0, −sin 30°), and the tangent is +ŷ. At the far side both
reverse. Their cross product in radial-then-tangent order gives the
same flight axis (sin 30°, 0, cos 30°). The second vector returned
by frame uses the reverse cross product. The normal in [the signed
loop check](../r386/REPLAY.md) follows the tangent. Thus the two lab
swirls have opposite senses and both local sections have the same
sign of circulation in the derivation.

[Geometry](geometry.csv) · [Manufactured circles](circles.csv)
The separate angular calculation uses laboratory normals and the
full swirl plus translation. Integrate at 16 and 64 equally spaced
angles, with a nonzero phase, for both orientations, four inclinations,
three signed circulations, two radii and two constant axial translations.
All 192 cases agree with the analytic vector within 3 × 10⁻¹⁴ mm/s.
No new physical velocity samples enter the controls.

For d = (x,z) in µm the predicted change in outward flow is
−0.030 (x + √3 z) mm²/s. For X = far minus facing the predicted
change is +0.030 (x + √3 z) where x,z are now the **change** in
facing-minus-far position. The comparison uses X before calibration.
For the percentage-point columns use the same central factor and
reference effect as [R387](../r387/scales.csv). Check the signs and
reproduce the central scaled changes exactly. Classification against
the effect or a common 1% band stays with [R389](../r389/comparisons.csv)
and its original uncertainty calculations. No such verdict comes
from applying calibration to this approximation.

## Numerical comparisons

Use [R389 positions and costs](../r389/REPLAY.md), including the exact
identity if a position is held fixed. Retain [R387](../r387/sections.csv)
through-original paired charges and separate endpoint charges. Add
the absolute costs on both sides. The three calculations are named
direct, paired and separate. The exact central changes come from the
signed weights on the ten original velocity maps. Verify both position
indices, section closure, reversal of each pair, opposite loop signs,
the difference of the two readings, all calibration signs and prior
labels. All single moves keep the original paired cost in the direct
comparison.

Write the prediction as a + b√3 with rational coefficients recorded
in each table. Bracket √3 between adjacent multiples of 10⁻²⁴ using
integer squares. Keep the midpoint for central values and add the
half-width to each numerical cost for the residual. Prove its sign
only when both strict tests pass. For center m and limits l,u these
are 4l−3m > 0 and 5m−4u > 0. Apply both to (−m,−u,−l) for a negative
result. A zero prediction with equal position changes need not be a
zero measurement. Only the unchanged assignment compared with itself
is a fixed identity.

The residual is observed minus predicted. Bounds low_abs and high_abs
include four times the direct cost and radical allowance. The ratio
is observed divided by predicted. Test all four corners of the
fourfold measured range and the radical bracket for each nonzero
prediction. Leave the ratio blank for a zero prediction. No numerical
uncertainty interval for an approximation covers all model errors.

[200 section changes](sections.csv) · [250 readings versus original](assignments.csv) · [3,000 comparisons](comparisons.csv) · [Summary](summary.csv)
The independent audit reads the original nodal weights and velocities,
uses squared integers for direction, an 80-digit decimal root for
the magnitudes, and recovers all signed costs and verdicts.

## Clean replay

From a clean export run separately and in order.

    bash docs/physics-first/r390/replay.sh maps
    bash docs/physics-first/r390/replay.sh traces
    bash docs/physics-first/r390/replay.sh comparisons

[Driver](replay.sh) · [Definitions](../r387/phases.sh). Path overrides
are WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON. One numerical
thread, disk scratch, 1,536 MiB address space, 420 s per command.
Each phase verifies 5,887 prior entries, 29 interruption hashes,
393 inputs and 18 result hashes before and after. Recover 13 direct
tables and all 130 R379–R389 outputs. Rebuild the six new tables and
figure byte for byte on the recorded stack. Run 972 prerequisites
and 1,000 targeted tests including [method checks](../../../tests/test_ring_flight.py)
and [independent recovery](../../../tests/test_ring_flight_archive.py).
Keep the [stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
