# R375 · Rounding the five contributions to the residual

The [first calculation](arithmetic.txt) stopped before the width decision.
All four direct sites, both signed projections and both origins agreed.
The internal sum check identified a defect in applying the binary64
addition used at 7 mm to a new set of terms. The output directory was
empty. Reconstructing just the 9 mm angular moments and applying the
unchanged [R374 function](../../../physics_first/ring_slope_axes.py) gave
the [original 128 records](original_sums.csv). The R374 result and all
its source files remain unchanged.

For the far outline, peak origin, assumed index 2 and true index 5, use
2⁻⁷¹ mm²/s as one unit. The five stored nonnegative contributions sum to
exactly 227648596006912529 units. Left-to-right addition followed by one
step upward gave 17 units too few. Rounding the two endpoints outward
left 63 units of clearance below but **one unit missing above**. That
unit is about 4.24 × 10⁻²² mm²/s. The shortfall can be reproduced with
the five hexadecimal numbers alone. Six intermediate radii were below
their exact sums. Only this one endpoint failed.

## Correction and required checks

For this comparison form the sum of the five stored terms as an exact
fraction. Round upward before adding to or subtracting from the signed
center. Keep at least the original radius. Round both resulting endpoints
outward as before. Apply this rule to both origins and every refinement,
keep the larger of the old and corrected changes, and require strict
containment against the same exact sum. Preserve all five terms, the
earlier sensitivities, all thresholds and the original failed row.
Check the corrected sums by independent integer arithmetic and rerun
all controls before using any bound. Do not change a physical input or
add an empirical tolerance to the failed check.
