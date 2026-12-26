# Translation derivative of net outward flow

[Report](../RING_TANGENT.md) · [Frozen plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_tangent_check.py) · [Resources](resources.txt)

## Two formulas at zero shift

Hold the reconstructed velocity u fixed. For a closed trace Γ with
outward element dn = σ(−dz,dx), σ = +1 facing and −1 far, define
N(d) = ∮ u(p+d) · dn. Translation preserves the normal element. In
the laboratory x,z plane write D = ∂ₓuₓ + ∂_z u_z. The two components
of its derivative with respect to displacement are

    ∂ₐ N(0) = ∮ ∑ᵢ (∂ₐ uᵢ) dnᵢ = ∮ D dnₐ .

For a = x the first integral minus the second is σ∮ du_z, and for
a = z it is −σ∮ duₓ. Both vanish on a closed curve. The same
identity holds for the contribution of a single velocity component
at a single node. Thus the integrated scalar basis gradients times
the normal form a symmetric two by two matrix at each grid address.
We test that symmetry before forming a single weighted velocity sum.

The [full-square corrected cardinal basis](../../../physics_first/ring_reconstruct.py)
in one cell uses C = L − L″/24. On adjacent stencils its left and
right limits at a common edge both give (0,−1,26,−1,0)/24 in shared
coordinates. The transverse basis is unchanged. Therefore the
tensor field is continuous, including at corners. Its normal slope
can jump across an edge. A trace crossing changes cells, but moving
a split point contributes equal and opposite terms from the two
sides. Equivalently, on the finite supported neighborhood the
continuous piecewise polynomial is Lipschitz. Its difference quotients
are uniformly bounded and converge along the trace except at the
finite set of cell contacts. Dominated convergence gives the first
formula. Summing the exact differentials arc by arc gives the second,
even with isolated tangencies. A trace containing a segment on a
cell edge would require a separate analysis.

## Independent integrations

Use the [same 0.500 mm grid](../r383/REPLAY.md), sources, digests,
signed products, velocity nodes, point repeats and both origins.
Recheck the five sets of native cuts. Use the original trace for
all derivatives. All original arc checks have positive clearance,
at least 0.0136 mm, and no tangencies. The [64 disk controls](circles.csv)
include four tangencies each, both directions of traversal, both
field signs, four averaging widths, and angular and spline paths.
The polynomial used in [R383](../../../physics_first/ring_outline_forward.py)
has a plane divergence with gradient (2,−4) at the unit disk center.
The change in the constant part of that divergence due to averaging
has zero derivative. Integrating its affine gradient over the disk
gives (2π,−4π) times the field sign, for either orientation. The
largest disk error is below 5.4 × 10⁻¹¹ mm/s.

The [basis calculation](../../../physics_first/ring_tangent.py)
uses the derivative in unit **cell coordinates**. Keep the line
element in mm and let H = 0.500 mm. For node basis φⱼ store

    Qₐⱼᵢ = ∮ (∂φⱼ/∂tₐ) dnᵢ
    Sₐ = −∂ₐ N(0) = −∑ⱼᵢ Qₐⱼᵢ uⱼᵢ / H.

The oriented normal is computed at the quadrature nodes. Use analytic
cubic slopes for the trigonometric path on split arcs. Bisect every
arc independently. On the Cartesian spline use the divergence formula
and project monomials first. Invert the unit-square means from exact
antiderivatives in each coordinate. The tensor derivative has degrees
at most 2 and 3. A cubic spline on one arc gives degree at most 15
before the quadratic normal factor and 17 after. The 12-point rule
integrates through degree 23 in exact arithmetic.

For [forward integration](forward.csv) instead invert moments with
a two-point Gaussian rule for each axis, form the cell polynomials
from the nodal velocities, and differentiate the polynomials. Integrate
both matrices for both origins and all 13 settings. Compare the
undifferentiated velocity with the grid interpolator. Check the
[individual node products](weights.csv) by origin and path. Preserve
all addresses including zero entries. Constant and affine velocity
fields give zero derivative. Check all four affine moments, both
constant components, relabeling and a separate uniform velocity
shift. An independent [unit test](../../../tests/test_ring_tangent.py)
integrates a synthetic field with a discontinuous slope at a diameter.

[Identities](identities.csv) · [Moments](moments.csv) · [Refinements](refinements.csv)
The maximum difference between the two integrated weights in the
symmetry test is below 1.73 × 10⁻¹³ mm excluding the coarse four-point
rule. Arc bisection changes a converged vector by less than
7.49 × 10⁻¹⁴ mm. The two forward derivative formulas agree by component
within 8.50 × 10⁻¹³ mm²/s per cell coordinate excluding that rule.
The four-point differences enter the costs too. For example the
largest symmetry discrepancy then approaches 1.44 × 10⁻⁷ mm.
The forward and nodal products agree within 8.86 × 10⁻¹³ mm²/s per
cell coordinate including coarse quadrature.

## Uncertainty, projection and comparison

[Weight costs](weight_costs.csv) · [Radii](radii.csv) · [Forward costs](changes.csv) · [Product and final costs](uncertainty.csv) · [Implementation](../../../physics_first/ring_tangent_weights.py)
Apply the R383 numerical charges per cell coordinate. Keep a floor
of 0.000020 mm on each full weight vector and 0.000020 mm²/s on each
forward component. Add the last changes in source, radial, angular,
contour root and Gauss settings, independent path, relabeling and
drift. Use the larger subtotal across origins plus the full difference
between origins. The weight radius takes at least the original
outline's weight charge and adds the largest symmetry, independent
projection and subdivision errors over all trials. These are empirical
numerical allowances.

Let ρ denote that radius, V the largest absolute velocity component,
e the saved node sensitivity and b the full node charge. The product
cost is ρV + max(‖Q‖₁e, 2b) + ρe, rounding costs upward. Add b to
each forward component budget. Add the two components, take the
larger of this result and the product cost, then add both component
maxima for the divergence discrepancy and weighted-product residual.
Divide by H for the response in mm/s. The central sums use exact
rational products of archived binary64 inputs.

Use the [same vectors and radical bounds as R391](../r391/REPLAY.md).
For changes u and v in facing and far position, now in mm, the local
prediction for far minus facing net flow is

    S_f · u − S_b · v = (S_f + S_b) · (u − v)/2 + (S_f − S_b) · (u + v)/2.

Check closure via the original position, order reversal, and equality
of these two expressions. Charge each section directly using absolute
coordinates of the displacement. Combine identical coefficients
before charging. Keep the [three numerical costs](../r389/REPLAY.md)
for actual finite differences unchanged. Compare with their full
costs plus the cost of the prediction. Use both strict tests in both
directions, equivalent to clearing four times a symmetric cost. The
fourfold uncertainty on a derivative alone says nothing about the
remainder at a finite displacement.

[Vectors](vectors.csv) · [Sections](sections.csv) · [Assignments](assignments.csv) · [Comparisons](comparisons.csv) · [Summary](summary.csv) · [Comparison code](../../../physics_first/ring_tangent_compare.py)
In the vector table predicted is the local response and observed the
finite response, in mm/s. The flight and perpendicular targets are from
the [circular estimate](../RING_FLIGHT.md). Laboratory x and z are
compared to zero. In the other three tables, changes are in mm²/s.
The residual is observed minus predicted. The low and high columns
include the fourfold prediction allowance and upper_abs bounds the
residual magnitude with both direct allowances. For summary counts,
neither includes fixed identities, also counted under fixed. Only
the central factor 100K/|effect| from [R387](../r387/scales.csv) is
used for the illustrative conversion to percentage points. No
threshold, control or finite measurement verdict is changed.

## Clean replay

Run separately from the repository root of a clean export, in order.

    bash docs/physics-first/r392/replay.sh maps
    bash docs/physics-first/r392/replay.sh traces
    bash docs/physics-first/r392/replay.sh comparisons

[Script](replay.sh) · [Definitions](../r387/phases.sh). Path overrides
are WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON. Disk scratch,
one numerical thread, 1,536 MiB address space and 420 s per command.
Verify 6,729 prior entries, 29 interruption hashes, 432 inputs and
28 result hashes before and after every command. Reproduce 13 direct
tables, 146 R379–R391 products, 15 new tables and the new figure
byte for byte. Run 1,026 prerequisites and 1,057 targeted tests with
[method checks](../../../tests/test_ring_tangent.py) and [independent
recovery](../../../tests/test_ring_tangent_archive.py). Keep the
[stops](PLAN.md). [Next task](../../../SESSION_HANDOFF.md#next-task)
