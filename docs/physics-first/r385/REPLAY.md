# Replaying all 25 outline pairs

[Report and figure](../RING_PAIRS.md) · [Frozen plan](PLAN.md) · [Inputs](inputs.sha256) · [Driver](../../../physics_first/ring_pairs_check.py) · [Checks and timings](resources.txt)

## What is paired

Use the [ten measurements](../r375/direct_observations.csv) of the 9 mm
release, with the 2 mm core scale, 30° tilt and 3,600 mm²/s circulation
per ring. The [four point repeats](../r376/direct_observations.csv) are
four of these ten. Keep the signed half-circulation outlines on the
facing and far sections of the left ring. A translated copy can enclose
a different circulation. We leave its shape and size alone.

Read the [summary](summary.csv) by case, actual square width in mm, two
displacements and uncertainty model. The two columns dx_um and dz_um
give the facing displacement a in micrometres. The far columns give b.
Positive x is right and positive z is up. The mean is (a+b)/2 and
the relative shift is a−b. Neither quantity changes the gap between
rings. Each side has five positions, zero and ±1 µm along one axis
at a time. The original cell is common to the [equal](../r383/summary.csv)
and [opposite](../r384/summary.csv) comparisons. The [pair counts](pairs.csv)
include it once. The figure uses the paired model.

Recover 13 R375 and R376 direct tables and 82 files from R379 through
R384. Require the same 902 weight addresses at four placements, 2,266
velocity pairs on the ten maps and 60 source digests. The recorded
widths are zero, 0.1875, 0.46875 and 0.500 mm. At each recorded
placement and width keep the original samples, pitch h = 0.500 mm and
[full-square correction](../r362/REPLAY.md#invert-averaging-on-the-cubic-space).
No additional velocity error enters. The [input routines](../../../physics_first/ring_opposite_inputs.py)
rebuild the geometry and weights and verify each signed section and
its numerical charges. Recover every field of the earlier response,
summary and decision tables for the nine distinct prior assignments,
including the two unresolved equal shifts and the matched controls.

## Subtracting the sections

Let F(a) and B(b) be the signed outward flows in mm²/s. Write

    N(a,b) = F(a) − B(b)
    X = F(a) − F(0)      Y = B(b) − B(0)
    N(a,b) − N(0,0) = X − Y.

Moving the facing trace must have the same effect at any fixed far
position. Subtract the result with that trace fixed, then subtract
the same difference at the original far position. This gives

    N(a,b) − N(0,b) − N(a,0) + N(0,0) = 0.

The identity follows from using two separate curves on a fixed field.
It does not require F or B to vary linearly or symmetrically with
displacement. The driver forms the complete matrix first. It checks
the identity on the exact signed products and the forward integrals.
Of the 25 checks per matrix, 16 have changes on both sides. The
other nine include a repeated corner.

**Signed products.** Rebuild both origins (peak and geometric line)
and both projections (angular and Cartesian spline). For each velocity
address i, combine the two vector weights before taking the scalar
product with the velocity there.

    N(a,b) = Σᵢ [W_F,i(a) − W_B,i(b)] · uᵢ

Use zero for a section absent at i. Where both contribute, require one
velocity. Use exact fractions of the stored binary64 inputs. In all
[1,000 projections](projections.csv), the result agrees exactly with
the difference of the [two archived section products](../r383/integrals.csv).
All four-corner residuals vanish exactly.

**Divided weights.** The signed step t(d) in cells is zero or ±1/500.
Each side uses its own nonzero coordinate and sign in the [divided
vector Q](../r383/REPLAY.md#checking-cancellation-before-integration).
Require a zero vector on the unchanged side. At the primary projection
compare the change of the combined weights with

    t(a) Q_F(a) − t(b) Q_B(b).

This includes differences, sums and changes on only one side. In the
[250 checks](divided.csv) the largest sum of absolute coefficient
discrepancies stays below 9.083 × 10⁻¹⁴ mm. The largest difference
after applying the velocities is below 8.567 × 10⁻¹⁴ mm²/s.

**Forward interpolation.** The [forward checks](../../../physics_first/ring_pairs_forward.py)
reconstruct the cubic by [finite differences of four means](../r384/REPLAY.md#three-independent-ways-to-check-the-subtraction)
along z and then x. Integrate u·dn and u·dl on each section's own
arcs, with dl = (dx,dz), dn = σ(−dz,dx), σ = +1 for clockwise facing
and −1 for counterclockwise far. Keep the knots, grid crossings and
seam on each curve. Verify all [960 support records](../r383/support.csv)
and retain the independent cut limit of 2 × 10⁻⁵ rad. The complete
4 by 4 stencil has over 0.012649 mm clearance.

Keep the source 128/256/512, radial 8/12/16, angular 32/64/128, level
digits 5/9/14, Gauss 4/8/12 and square averaging 4/6/8 checks. Integrate
each distinct section once per reading, position, origin and setting.
Combine all 2,400 individual measurements into [6,000 forward pairs](forward.csv).
The largest difference from the earlier forward contrast is below
1.825 × 10⁻¹³ mm²/s. Even after rounding each of the four reported
contrasts to binary64, the mixed difference is zero on these data.
The largest individual loop discrepancy stays below 1.137 × 10⁻¹² mm²/s.

For the four projections also merge the cuts for each shifted curve and
its own original. Subtract the two interpolated velocities before
integrating along the shared tangent. Compare the two resulting
changes with the weight calculation and the R383 common-arc values.
The largest net, forward change and common-arc change discrepancies
from the weights are below 2.624, 3.649 and 3.602 × 10⁻¹³ mm²/s,
respectively. All agreement tests retain the 10⁻⁸ limit in the
corresponding units.

## Controls on translations and shared addresses

In the [matched control](translations.csv), one displacement translates
both curves, all nodes and their sampling windows together. Local cell
coordinates and line elements stay the same. The largest difference
between the translated and original forward contrasts is below
3.420 × 10⁻¹⁴ mm²/s. A common drift of (250,−125) mm/s changes the
individual integrals by less than 2.630 × 10⁻¹³ mm²/s. Relabeling by
(3,−2) cells leaves the integrals unchanged.

Use the [manufactured polynomial](../r383/REPLAY.md#manufactured-translations)
with its field sign fixed at +1 and traverse the same unit circle in
opposite directions. Share all 81 addresses. Let (x,z) and (u,v)
be the two translations in mm. For X = x−u, Z = z−v, A = x²−u² and
B = z²−v² the exact flux difference and circulation sum are

    π [2 X − 4 Z + 3(A+B)]
    π [4 X + 2 Z + 3 A + 6 B].

Reversing traversal flips circulation. The common disk and square
variance terms drop out. Even terms can survive, especially for one
shift alone. The [circle checks](../../../physics_first/ring_pairs_controls.py)
cover both curves, four widths and 25 assignments. Keep four tangencies
at zero and two on a shifted circle. All [200 pairs](circles.csv)
agree to within 7.228 × 10⁻¹³ mm²/s.

## Keeping the numerical uncertainty

Use the original [section charges](../r383/uncertainty.csv) at the
actual position of each side. A fixed side has exactly zero **added**
cost. Its original interval remains in the calculation. Preserve
the [R383 accounting](../r383/REPLAY.md#two-ways-to-charge-the-change)
including last refinements, independent projection, origin shift,
drift, relabeling and the 0.00002 mm and 0.00002 mm²/s floors. With
weight norm W and radius R, maximum component speed U, velocity
radius V and node charge A, keep the full product cost

    R U + max(W V, 2 A) + R V.

- **Paired** uses the divided product cost multiplied by the absolute
  step, both unscaled forward charges, another 2 A and the two
  discrepancies in the change. This uses the same velocity array and
  translated copies of one curve on each side.
- **Separate** keeps the larger of the absolute product, forward and
  earlier R380 charges at each endpoint and adds them. This allows
  unrelated numerical errors in the endpoint weights.

The [signed reference](../r375/REPLAY.md#keep-the-physical-reference-fixed)
is E = −8.281259801078473 mm²/s. The fixed calibration K is
1.069494664134831 and S = 100 K/E is negative. The summary reports
the signed estimate. The positive slowing in the report is its negative.
For M = K use M(X−Y) as the change to the signed estimate. For M = S
use the same expression as the change to the percentage error.
Let T be the outward sum of both section costs, M′ range over the
original scale interval and D be the R383 common-arc change on the
facing section less the corresponding far change. Add the following
[uncertainty](response.csv) to the original interval on each side.

    max |M′| T + max |M′−M| (|X|+|Y|) + |M(X−Y)−M D|

Round the terms and their sum outward. There is no cancellation of
the absolute charges. At zero retain the original interval exactly.
The [independent archive tests](../../../tests/test_ring_pairs_archive.py)
reconstruct all terms and check 64 combinations per row of the limits
on K, E, both initial fluxes and both flux changes. This gives 32,000
checks, including repetitions when one side is fixed.

## Decisions and cancellation

For error P use both margins 1+P and 1−P. Preserve the original
rounding, add or subtract the signed change and widen by the
corresponding cost. For a center m and limits l,u use exact fractions.

    Pass a margin if 4l−3m > 0 and 5m−4u > 0.
    Fail a margin if 3m−4u > 0 and 4l−5m > 0.

Both must pass for acceptance. Either resolved failure is a miss.
Keep all other results open, including ties. In [conditions.csv](conditions.csv)
there are 1,000 margins. In the summary, strict_remaining gives
the smallest forward test. The decision_clearance uses the tests
supporting the actual conclusion and is blank when unresolved.

For the 160 new cases with paired charges, the smallest clearance of a
pass exceeds 0.26798 percentage points. It occurs at Lower with point
readings, facing left and far down. The closest miss at Upper with
full squares, facing right and far up, clears by over 0.07083 points.
In the separate calculation 31 of the 160 pass, 25 miss and 104
remain open. No resolved sign reverses.

The [cancellation table](cancellation.csv) keeps the contributions
S X and −S Y. Check them against the two individual moves on the
same map and under the same uncertainty model. Their sum must equal
the exact percentage change for the pair. For a pass, hides_single_miss
requires a resolved miss from one move alone. Keep unresolved single
moves distinct. For hides_large_change require the magnitude of the
change minus four times its cost to exceed one percentage point and
check that the shift opposes the original bias. The magnitude fields
use both fourfold limits. These diagnostics never select a new shift
or alter a decision. [Method tests](../../../tests/test_ring_pairs.py)
include exact ties, very small mixed differences and missing or
incorrect signed products.

## Replay

From the repository root on the [recorded stack](resources.txt), run

    bash docs/physics-first/r385/replay.sh

The [script](replay.sh) creates fresh disk scratch. WATER_PYTHON,
WATER_SCIPY_PATH and WATER_PLOT_PYTHON override the numerical interpreter,
SciPy path and plotting interpreter. Keep one numerical thread, 1,536 MiB
address space and 420 s per command. Verify 4,155 earlier entries, 29
interruption hashes, 276 inputs and 23 result hashes before and after.
Run 803 prerequisite tests. Compare all 82 previous files and the ten
new tables and [figure](pairs.png) byte for byte. Run all 843 targeted
tests. Byte identity depends on the recorded software stack.

Stop at these assignments on the ten maps. Keep the [R291 limits](../r291/PROTOCOL.md),
deferred pressure study, all earlier scientific stops and spent allocations.
The [next comparison](../../../SESSION_HANDOFF.md#next-task) is separate.
