# Retaining signed contributions while the reading width changes

[Scientific R378](../RING_SIGNED_TRANSFER.md) · [Frozen plan](PLAN.md) · [Inputs](inputs.sha256) · [Timings and checksums](resources.txt)

## What changed

[R377](../r377/REPLAY.md) bounded how fast the estimated effect changes with the averaging width. Bounding the size of each part of the derivative independently left four margins open. We keep the same full-square correction and take two sums with their signs intact. The first adds contributions around each outline. The second subtracts the far side from the facing side **at the same shift**. We bound what is left after these sums.

Only the 1.8 mm core and the 25° and 35° tilts at an 8 mm gap enter this comparison. Keep the original signed outlines enclosing half the initial circulation, velocity patches, outward fluxes F and B, partner effect E < 0 and nominal calibration K with its original interval. The [signed error](../r377/REPLAY.md#quantity-and-scope) in percent is

    P = 100 [K(F−B)−E] / E,      S = 100 K / E < 0.

Use the two velocity components in the section at release. Both sections share an aligned grid of pitch h = 0.500 mm, arbitrary shifts p,q modulo one and a common actual width w. Set λ = (w/h)² between 0 and 1. The inverse always assumes w = h. Its two one-axis controls are (1,1), product index 2. This index is distinct from the **true** width index.

## Reproduce the old bounds first

Run [R377](../../../physics_first/ring_fixed_transfer.py) again on each of these releases. [Recovery records](recovery.csv) cover 22 tables and one control file per release. Match all fields against the earlier rows, including both contour origins, patch checks, full-square endpoint at matched index 16, floating and protected derivatives, validation, integration and direct observations. Rebuild each summary and require the same four open margins. They were both limits at 1.8 mm, the upper at 25° and the lower at 35°, all at point width.

The [shared controls](controls.json) repeat the affine, disk, mode and axis checks. They reproduce 2,112 mode rows, 1,088 coefficient rows, 272 product weights and 2,112 centered differences. Preserve all six high-precision and 36 quadrature rows of the [zero-width fixture](../r374/REPLAY.md#resolving-the-zero-width-test). The original subtraction still falls outside at indices 0 and 1 for the first independent 12-node trial. Direct integration of the centered product tests that small quantity without subtracting two larger integrals. Both the historical discrepancy and this check remain visible.

## Separate the two shifts from the remainder

Differentiate the represented polynomial at fixed p,q. Let C be the translated velocity tensor contracted with the outward normal times arc speed. Write Aⱼ = aⱼ + Xⱼ for the reconstruction row and Dᵢ = dᵢ + Yᵢ for its derivative, each split into its stored center and its departure. The derivative integrand on a rim is Dₓᵀ C A_z + Aₓᵀ C D_z. Use the [point-width reference](../r374/REPLAY.md#keep-the-sign-around-the-outline) for both one-direction contributions

    x(p)    integral of Y₀ₓᵀ C a₀_z + X₀ₓᵀ C d₀_z
    z(q)    integral of d₀ₓᵀ C X₀_z + a₀ₓᵀ C Y₀_z.

These are constant in λ. Retain the signed center at every true index k = i+j from 0 through 31. Combine degree 15 and 16 controls with the exact weights binom(15,i) binom(16,j) / binom(31,k). The weights sum to one at each k. Use the **same k** when forming the signed contrast between rims.

Let rⱼ,sᵢ bound the absolute departures Xⱼ,Yᵢ, and Δrⱼ,Δsᵢ bound their differences from index zero. Use the [prior difference polynomials](../r374/differences.csv) with the subtraction performed before bounding the result. With M = RMS(C) + RMS(C)ᵀ the [remaining radius](remainder.csv) uses 2π times the weighted sum of

    Δsᵢᵀ M |aⱼ| + s₀ᵀ M |aⱼ−a₀| + |dᵢ|ᵀ M Δrⱼ + |dᵢ−d₀|ᵀ M r₀ + sᵢᵀ M rⱼ.

The first four terms bound the changes away from the reference. Only the last, mixed product remains at index zero. Cauchy–Schwarz bounds the angular mean of each absolute coefficient by its RMS.

[Recompute](../../../physics_first/ring_signed_remainder.py) the four positive contractions with integers for the stored binary inputs. Retain the larger floating or protected term, the [R377 signed center guard and mixed product](../r377/REPLAY.md#signed-derivative-at-the-fixed-correction) and at least the [R375 outward sum](../r375/ROUNDING.md). Check the two endpoints strictly against the exact sum including the guard at all 4,992 controls across [156 settings](refinements.csv). For the 384 fine controls the largest radius is below 0.001278 mm²/s per unit λ and each is below 2.933% of its R377 radius.

For each refinement keep the largest change in either endpoint over the original, corrected and protected versions. Add the larger subtotal across origins and their maximum difference to the entire previous derivative sensitivity. That retains its floor and split and integration changes. The largest [new side sensitivity](sensitivity.csv) is below 0.00003695 mm²/s per unit λ. [Signed controls](signed.csv) · [Residual extrema](residual_limits.csv)

## Bound positions between samples

Compute each series by [cyclic correlation](../r374/REPLAY.md#position-angles-and-cell-boundaries) through mode 31. Use 8,192 angular samples and an independent projection on 16,384 displaced samples, with supported degree at most 4,095. Integrate with T = 65,536 angles at N = 32,768 phase knots. Retain both origins. [Geometry](geometry.csv) and [72 length checks](lengths.csv) apply the earlier [projection bound including tangencies](../r371/REPLAY.md#a-uniform-angular-length-even-at-tangency). Use the actual 14 or 16 possible contacts H and the arc-length bound L for each curve.

Bound each coefficient function and its first two derivatives by U₀,U₁,U₂. Sum absolute real and imaginary parts of the stored harmonics with integer weights for frequency powers 0, 1 and 2. Double nonconstant frequencies. With V,A the speed and acceleration bounds in grid coordinates and r,b,c,J the centered radius, slope, curvature and seam derivative jump, use

    angular      (2π/T)² [2π Σ(U₂r + 2 U₁bV + U₀(cV²+bA)) + H V Σ U₀J] / 8
    assignment   2π Σ U₀c / (8 N²)
    between      assignment + L Σ U₀J / (4 N).

Keep at least the old charges. Sum all three for arbitrary phases. At knots only the first two enter. The [1,440 mode contributions](mode_charges.csv) give [24 totals](charges.csv) below 3.984 × 10⁻⁸ mm²/s per unit λ. Use the original, tighter thresholds for the independent split comparisons.

The [360 split checks](probes.csv) cover eight prior positions, two near turns, the wrap and the four direct sites. Compare independent and original projections, 8 and 12 Gauss nodes per arc, constant drift and integer relabeling separately and together. The largest split discrepancy is below 3.072 × 10⁻¹⁰ mm²/s per unit λ. Every discrepancy is below 1.129% of its assigned limit. Keep [384 settings](budgets.csv), comparing shared knots only. Include the final changes in source, radial, angular, level precision, polynomial order, integration angles, phase knots and independent projection, plus all split checks and a 0.00002 mm²/s floor per side and axis. Add the shift between origins to the larger subtotal. [Numerical sensitivities](uncertainty.csv)

Subtract at corresponding knots before taking extrema in [64 sectors per axis](sectors.csv). Apply both sides’ numerical costs and analytic charges. Negative S reverses the extrema. Add the [two signed ranges](ranges.csv) to the residual limits, allowing both axes their full ranges. This produces the [derivative limits](slopes.csv) d,e in percentage points per unit λ.

## Independent checks and strict decisions

Check [192 split derivatives](reconstruction.csv) at λ = 0, ¼, ½ and 1 against the relevant residual polynomial and the total reconstruction. Test [48 centered products](centered.csv) at zero against the original mixed radius before additional protection. The largest disagreement between integrations is below 3.332 × 10⁻¹⁴ mm²/s per unit λ. For [48 integrated changes](integrals.csv) compare 16-node Gauss integration to full minus point and also integrate the bounds using the exact basis integral 1/32. The largest Gauss discrepancy is below 1.008 × 10⁻¹³ mm²/s. All [96 rate and 24 integral contrasts](checks.csv) fit after including the signed scale and side sensitivities.

Start from the [R377 full-square limits](../r377/REPLAY.md#full-square-starting-limits) L,U including their rounding guard, separate value validation and one uniform spatial allowance per rim. Only the polynomial moves. Never differentiate the spatial allowance or charge it twice. For t = 1−λ the two margins are

    lower    1 + L − t e
    upper    1 − U + t d.

For each center m with limits l,u require **both** 4l−3m > 0 and 5m−4u > 0. This requires m to exceed four times either numerical deviation. These inequalities are affine in t so both endpoints suffice without assuming either derivative sign. Check [all 12 margins](conditions.csv) with exact fractions of the rounded inputs. The positive derivative lower limits are an outcome. All 24 inequalities pass, and the full-square margins agree exactly with R377.

Compare [all 15 direct intervals](comparison.csv) at their own widths. Per release use point readings at (0,0), (0,½), (½,0), (½,½) and full squares at (0,½). The [three transfers](transfer.csv) account for [four previously open margins](changes.csv). Copy the six other decisions unchanged into the [nine-case table](summary.csv). A loose enclosure alone never establishes a measured miss. Earlier failures and unresolved results under other rules still stand.

## Replay

From the repository root on the recorded Linux stack run

    bash docs/physics-first/r378/replay.sh

The [script](replay.sh) uses fresh disk storage in the printed directory. Set `WATER_PYTHON`, `WATER_SCIPY_PATH` and `WATER_PLOT_PYTHON` if needed to match the [recorded environment](resources.txt). Use one numerical thread, a 1,536 MiB address-space limit and 420 s per command. Each release runs in its own process at each stage. Byte identity depends on the numerical and plotting stack.

Verify 2,669 earlier entries, the 29 R374 interruption hashes, 214 inputs and 43 result hashes. Run 556 prior tests and the shared controls. Rebuild the three older calculations, compute the signed derivatives and collect the results. Regenerate and compare all 25 CSVs, one JSON file and the [figure](signed_transfer.png) byte for byte. Run 587 targeted tests including [11 method tests](../../../tests/test_ring_signed_transfer.py) and [20 independent archive tests](../../../tests/test_ring_signed_transfer_archive.py). Recheck all hashes.

The first method-test run exposed two mistakes in synthetic fixtures. One omitted the earlier radius. Another expected exactly ¾ after multiplying an upward-rounded sum of two eighths by three. Supply the missing field and check the scaled guard against the exact fractional calculation. These fixes changed only the tests. No scientific result, threshold or independent control was changed.

The arithmetic checks concern specified operations on the stored numbers. Numerical refinements assess the remaining representation and quadrature errors. This is neither a proof of every floating operation nor an instrument specification. Stop with this comparison. The [R291 limits](../r291/PROTOCOL.md) and prior physical and resource stops remain in force.
