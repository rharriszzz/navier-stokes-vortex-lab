# Covering every translation between two samples

[Result](../RING_PHASE_CHORD.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Interpolation](../../../physics_first/ring_phase_chord.py) · [Comparison](../../../physics_first/ring_phase_chord_check.py) · [Resources](resources.txt)

## What stays fixed

Use the [same physical quantities and three controls](../r370/REPLAY.md#keep-the-same-width-in-both-directions) with true width and grid pitch h = 0.500 mm. The gap is 7 mm. At each common squared assumed width μ = (a/h)², the signed error is P = 100[K(F−B)−E]/E. The opposing flows F and B use the same grid. The partner effect E is negative. Positive P means overestimating the slowing. K is the fixed positive calibration.

Regenerate R370, including all 384 settings, direct controls, 192 split probes, 384 sectors, limits, crossings and decisions. Require equality with the archive and the same peak-origin samples at every phase knot. Retain the angular trapezoid and linear assignment charges. Only replace the earlier bound between knots, and add any new numerical sensitivities.

## Why a derivative jump costs at most one quarter of a bin

On a phase interval of length w = 1/32768 fix an angle and one mode of the [axis integral](../r370/REPLAY.md#integration-and-all-intermediate-phases). Its periodic cell polynomial is continuous. It can cross at most one seam. Subtract the signed derivative jump times the ramp (p−p₀)₊ at the crossing p₀. What remains has continuous derivative with Lipschitz bound c, the cell curvature limit. Its departure from the chord is at most cw²/8. For the ramp, the largest difference is attained at the bend and is y(w−y)/w ≤ w/4, where y is the distance from the left endpoint. At a knot itself the difference is zero.

Only angles whose projected position s(θ) in grid units falls inside a translate of this phase bin can meet the seam. If their total angular length is at most L, the axis interpolation charge is

    (2π w²/8) Σ U₀ c  +  (L w/4) Σ U₀ J,

where U₀ bounds the magnitude of each projected coefficient and J bounds the seam jump. The first term is numerically equal to the R370 linear assignment charge. Both are counted. Averaging the two ordered crossed products preserves this bound for the middle control. The trapezoid and assignment errors at the ends enter once by convexity. The argument interpolates the exact angular integral of the represented response. It does not assume that a discrete angular sum samples the crossing set in proportion to its length.

## A uniform angular length even at tangency

Write the scaled radius as R plus its nonconstant real Fourier series. For derivative order j from zero through two, define

    Dⱼ = Σₖ₌₁⁶⁴ (k+1)ʲ (|Re cₖ|+|Im cₖ|)/h.

Here cₖ are the [stored coefficients](harmonics.csv) in mm, with R = Re c₀/h. The product rule bounds the departure of each projected coordinate from its circular part by D₀, and the corresponding derivative departures by D₁ and D₂. Compute these sums as fractions of the binary64 inputs.

Split the circle into four quadrants centered alternately on extrema and zeroes of the circular projection relative to its center. On the two fast sectors the projected speed is at least V = 0.7R−D₁. On each of the other sectors, the second derivative has a fixed sign with magnitude at least A = 0.7R−D₂. We used 0.7 < 1/√2. Require both bounds to be strictly positive. There are at most N = 1+floor(2(R+D₀)+w) translated strips meeting the projected range. Thus the fast sectors contribute at most 2Nw/V.

Split the turn sectors at a critical point if present. There are at most four monotone branches. Orient each from its slow end. As a function of projected distance y from that end, the inverse speed is decreasing. A periodic strip mask χ with period 1 and width w in any translate or reflection obeys

    ∫₀ᵗ χ(y) dy  ≤  w t + min(w,t).

This follows by counting complete periods and a final partial one. Each superlevel set of the inverse speed on a branch is a prefix. Integrating this inequality over those levels bounds the intercepted angle by w times the branch length plus the angle traversed in its first w of projected distance. The latter is at most √(2w/A) since the projected distance after angle t is at least At²/2. The argument allows an integrable singularity at the turn. Together the sectors give

    L ≤ 2Nw/V + (22/7)w + 4√(2w/A).

The [geometry table](geometry.csv) also records the looser alternative that pays a square root for every strip. The better bound is below 0.02570 radians for both projections at both origins. The largest of [24 sampled bin lengths](lengths.csv) was below 0.00780 radians. These samples check implementation and are not used to set L.

## Independent checks and uncertainty

On two circles with displaced centers and both orientations, compare the angular cuts with inverse cosine differences for every translated strip. All [24 comparisons](controls.json) agree within 10⁻⁹ radians. On the actual sections, check all earlier phases and three additional pairs at midpoints in the bins containing the minimum and maximum projections, and crossing the periodic boundary. Split at actual grid contacts, integrate at 12 and 8 Gauss points and compare independently inverted cell moments, a constant drift and integer shifts. All [264 direct comparisons](probes.csv) lie within the applicable [analytic charges](charges.csv). The largest discrepancy is below 7.39 × 10⁻⁹ mm²/s.

Retain each R370 subtotal including the 0.00002 mm²/s floor. Add any increase in split, quadrature or drift discrepancy and the full new alternate discrepancy. Take the larger subtotal across the two origins, plus their shift. [Numerical sensitivities](uncertainty.csv) remain separate from analytic charges. Rebuild the [signed extrema](ranges.csv), [control limits](bounds.csv), [axis](axis_checks.csv) and [rim](rims.csv) checks. The [nine estimate controls](checks.csv) agree with earlier results within 1.50 × 10⁻⁸ mm²/s. All [ten direct endpoint intervals](endpoints.csv) are covered. Preserve the [comparison with known full width](matched.csv).

## What the boundary means

Apply the [same two strict inequalities](../r370/REPLAY.md#which-widths-suffice) to the three resulting margin controls with exact fractions. The larger root is in **[0.43297525675410, 0.43297525675414] mm**. Every width strictly above it through the true width is sufficient in this representation under the retained sensitivity test. Equality remains unresolved. The [root brackets](crossings.csv) and [501 decisions](decisions.csv) concern the bound. The [numerical change in the upper limit](comparison.csv) from R370 is small compared with the sum of both studies’ full sensitivities. The underlying physical response has not changed. Preserve the [R291 limits](../r291/PROTOCOL.md).

## Replay

Run `bash docs/physics-first/r371/replay.sh` at the repository root in the [recorded environment](resources.txt). The [script](replay.sh) checks R339–R370, 147 inputs, 435 prerequisites and all 444 tests. It regenerates 16 CSVs, controls and the figure for byte comparison in fresh disk scratch. WATER_PYTHON and WATER_SCIPY_PATH allow equivalent local paths.
