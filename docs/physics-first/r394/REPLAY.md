# Circulation with full numerical costs

[Report](../RING_SIGNAL.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_signal_check.py) · [Checks and timings](resources.txt)

## One signed rotation

In laboratory coordinates (x,z), the [outward normal times the length
element](../r386/REPLAY.md) is dn = σ(−dz,dx). We use σ = +1 on
the facing section and −1 on the far section. Each traversal follows
the local swirl. Write v = σ(−u_z,u_x). The flux of v through the
outline is exactly the circulation Γ of u, in mm²/s,

    v · dn = u_x dx + u_z dz.

Transforming a normal weight (w_x,w_z) to σ(w_z,−w_x) gives the same
product with the original u. The signed permutation preserves the sum
of absolute weights and the maximum absolute velocity component. It
does not change any node address, displacement direction or contour.
In the plane the divergence of v is σ(∂_z u_x − ∂_x u_z). Thus the
[translation derivative](../r392/REPLAY.md) also checks the integral
of this signed curl times the corresponding normal component against
the integral of the velocity derivative along the tangent.

[Orientation code](../../../physics_first/ring_signal.py) · [Manufactured disks](circles.csv)
For each sign and both angular and Cartesian paths, check the slope
and both remainder terms on all four shifts. The asymmetric cubic of
[R383](../r383/REPLAY.md) gives signed curl with linear part
σ(4x+2z) and quadratic part σ(3x²+6z²). The averaging correction
modifies its constant term. For a unit disk multiply the gradient
by πH and the diagonal second derivatives by πH², where H = 0.5 mm.

For a separate check take u = (z,−x)(3−x²−z²). The full-square
average adds −H²/3 inside the parentheses. The reconstruction recovers
the original polynomial. The signed curl is σ(6−4r²), constant on
the unit circle. The derivative vanishes, the change under translation
by h mm is −4σπh² and the grid-line term is zero. For a slope jump,
turn the column test of [R393](../r393/REPLAY.md) back by a quarter
turn. Its signed local response is σ times the R393 analytic answer.
All 336 checks include the actual change by direct tangent integration
on the two endpoints. The largest difference in the normalized slope
or either curvature is below 2.69 × 10⁻¹⁰. The largest discrepancy
in the finite change is below 3.70 × 10⁻¹² mm²/s.

## What is charged

[Geometry](geometry.csv) · [Evaluation](../../../physics_first/ring_signal_measure.py)
Recover all 13,068 geometry records of the two calculations, including
9,020 node rows. Require equality with the saved coefficients, moment
checks, refinements and radii. Use the original resolutions, two origins,
four point repeats and ten maps with no new samples. Comparisons of
positions on each map reuse the original velocities. A calculation
using independent endpoint costs remains available separately.

[Derivative products](slope_forward.csv) · [Changes](slope_changes.csv) · [Derivative costs](slope_uncertainty.csv)
In grid coordinates use the same [R392 derivative budget](../r392/REPLAY.md).
Compare the rotated field integral with the original gradient dotted
into dl on each actual path. Compare the original tangent weights
with the rotated normal weights using exact products on the stored
binary64 numbers. The component column refers to v and the original
column to u. The sign enters once. In the table response means the
negative derivative of Γ per mm, consistent with the R392 convention.
For a physical displacement d, multiply response by −d in mm.

[Curvature products](forward.csv) · [Changes](changes.csv) · [Costs](uncertainty.csv) · [Joint comparison](moves.csv)
Use both [R393 numerical budgets](../r393/REPLAY.md#numerical-allowances)
for the smooth term and the change of slope at grid crossings. Keep
the two endpoint and derivative radii, refinement and drift costs, full
node, product and velocity charges and both 0.000020 floors. Check dl
directly on the joined partition. For each of the slope and the two
curvature terms add the sum of the largest extra tangent discrepancy
on each component over both origins and all settings. All 10,400 such
discrepancies are zero here. Retain the disagreement between signed
curl and derivative calculations, including the coarsest path, with
a maximum below 3.09 × 10⁻¹⁰ per cell. The forward versus node product
differences are below 6.10 × 10⁻¹³ for the derivative and 1.63 × 10⁻¹²
for the two curvature terms in their respective grid coordinates.

Each original-to-moved remainder is the observed change less the local
term. For t = ±1/500 use the two triangular integrals A and B and

    Γ(t)−Γ(0) = t Γ′(0) + (t²/2)(A+B).

Retain the full amplification of the weight discrepancies, the scale
t²/2 = 1/500,000 and the joint identity discrepancy with the original
integrations. The largest scalar discrepancy is below 2.19 × 10⁻¹³
mm²/s. A change between two displacements uses the difference vector
for the linear term and the difference between the two remainders.
Take the absolute sum of their costs. Identical positions give an exact
zero. Keep zero as distinct from a nontrivial difference with unknown
sign. Add the complete R387 comparison residual for both circulation
and outward flow on each nonidentical edge. The latter uses the full
R393 flow charge. Test signs strictly against four times each symmetric
charge. Equality is unresolved.

## Decision checks

[Code](../../../physics_first/ring_signal_compare.py) · [Sections](sections.csv) · [Assignments](assignments.csv) · [Comparisons](comparisons.csv) · [Summary](summary.csv) · [Transitions](transitions.csv)

Keep all 200 section edges, 250 assignments and 3,000 distinct unordered
pairs per the [R387 indexing](../r387/REPLAY.md). Assignment 5f+b uses
facing position f and far position b. Positions 0 to 4 mean original,
left, right, down and up. The displacement length from the original
is 1 µm for the last four positions. All differences mean second minus
first. A fixed side never counts as a resolved change.

For an assignment let X equal far minus facing outward flow. For two
assignments the change D = Y−X is the far change minus the facing
change. Add the two section costs for its radius. With the original
calibration and model effect, retain the [R387 scale propagation](../r387/REPLAY.md),
including both reference intervals, their product terms, the absolute
section contributions, common-path residual and 48,000 corner checks.
The two-point test compares the magnitude of the percentage change
with 2. Independently, with the sum T = X+Y, test

    100 |D| − T

using the separate [R388 absolute reading radii](../r388/readings.csv)
for T. Check both linear inequalities and [the minimax ratio](../r388/REPLAY.md)
at 12,000 corners and any interior zero. The sum of costs is conservative.
No prior nominal reading or decision is overwritten.

The outcomes column keeps the paired assignment decisions from R387.
The separate_outcomes column keeps the original separate decisions,
which differ in 2,731 comparisons. The three earlier columns for each
test refer to separate endpoints, paired paths through the original,
and direct comparisons of nonzero endpoints. Old group counts in
the summary use the direct calculation for pairs and R386 for the
original comparison. Hold the new group fixed when reading those
columns. Transitions instead show all old-by-new combinations separately,
including empty groups. Gained and lost refer to gaining or losing a
clear change on at least one side.

Two audit implementation errors are recorded in the resource notes.
The first passed an incomplete key to the older coefficient reader.
The second compared the paired accuracy labels with the separate
labels. After checking each against its own archive we made both visible
in the comparisons table. All existing fields and results were identical
on regeneration. No scientific control or allowance was changed.

## Clean replay

Use a clean export. Run each command separately from the repository
root. The last two phases divide the comparison work into groups so
that each stays inside the command limit.

    bash docs/physics-first/r394/replay.sh maps
    bash docs/physics-first/r394/replay.sh traces
    bash docs/physics-first/r394/replay.sh comparisons
    bash docs/physics-first/r394/replay.sh response

[Replay](replay.sh) · [Common definitions](../r387/phases.sh). Path
overrides are WATER_PYTHON, WATER_SCIPY_PATH and WATER_PLOT_PYTHON.
Use disk scratch, one numerical thread, 1,536 MiB address space and
420 s per command. Verify 7,681 earlier entries, 29 interruption hashes,
493 inputs and 27 result hashes before and after each phase. Run 1,088
prerequisite and 1,117 targeted tests including [method checks](../../../tests/test_ring_signal.py)
and [standard-library checks](../../../tests/test_ring_signal_archive.py).
Reproduce 13 direct tables, 179 earlier products and 14 new tables
plus the figure byte for byte. Preserve all [stops](PLAN.md).

[Next task](../../../SESSION_HANDOFF.md#next-task)
