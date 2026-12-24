# Separating width assumptions from the grid position

[Result](../RING_WIDTH_SITES.md) · [Plan](PLAN.md) · [Inputs](inputs.sha256) · [Calculation](../../../physics_first/ring_width_sites_check.py) · [Decision rules](../../../physics_first/ring_width_sites.py) · [Resources](resources.txt)

## Inputs and independent measurements

Use the [same reference](../r367/REPLAY.md#fixed-readings-and-reference) at a gap of 7 mm. In the laboratory x,z plane write F and B for the signed outward fluxes on the known facing and far half-circulation outlines of the left ring, in mm²/s. Use the original K and negative E with their uncertainties. The estimate M = K(F−B) has signed error P = 100(M−E)/E, positive for overstated slowing. Separately compare M to the ideal map using the same denominator E. Keep uncertainties for repeated quantities.

With h = 0.500 mm and grid centers h(i+p,j+q), the phases p,q for the lower and upper sites are (17144,31758)/32768 and (956,15608)/32768. Repeat their selection from the [R364 sectors](../r364/sectors.csv) at known full width. Compare to the original (0,1/2) site. Both sides share the same grid and assumed width at each site.

Repeat the [direct measurement](../r365/REPLAY.md#direct-square-means) at 440 nodes. All twelve [axis and vector digests](nodes.csv) reproduce R365 at 128, 256 and 512 sources. All [polynomial node means](polynomial_nodes.csv) agree to within 3.71 × 10⁻¹³ mm/s in vector norm. For the direct means retain the original numerical and Taylor charges. For polynomial means recompute the [R362 allowance](../r362/REPLAY.md#continuity-and-stability) with squared amplification (17/12)² in place of (5/4)². This covers all assumed widths and all power and Bernstein controls. Add both charges on each signed control. The largest sum was below 5.31 × 10⁻⁸ mm²/s. [Array identities and charges](identity.csv)

Use [R367 signed integration](../r367/REPLAY.md#three-coefficients-from-one-set-of-readings) on the direct means. The two axis weights are each affine in μ = (a/h)², where a is the assumed width. Their product gives three terms. Integrating each term on the fixed outlines therefore gives the full quadratic in μ. Convert A,B,C in the power basis to A,A+B/2,A+B+C before computing differences across settings. The Bernstein weights (1−μ)², 2μ(1−μ), μ² form a convex combination. A signed difference for any μ is bounded by the same combination of absolute changes of the controls.

Keep the signed floor of 0.00002 mm²/s, origin shift, independent Cartesian moments, drift and all last changes, including integration. Verify both signs on the displaced polynomial disk. [Controls](controls.json) · [576 settings](settings.csv) · [Sensitivity](sensitivity.csv) · [Integrals](integrals.csv)

Rebuild both sets of square means at five fixed assumptions with the full [R362 reconstruction](../r362/REPLAY.md#invert-averaging-on-the-cubic-space), including reindexing, moments at the actual assumed width, sign cuts, one-way fluxes and root checks. Each measurement uses its own node charge. Repeat the original area, level, separation, geometry, source and integration controls. Full correction on the direct readings reproduces the archived R365 signed integrals and estimates exactly. The 80 comparisons of signed integrals to the continuous calculation differ by less than 2.51 × 10⁻¹² mm²/s. Both percentage errors in all 20 estimates agree within 2.47 × 10⁻¹² points.

[880 settings](budgets.csv) · [Full sensitivity](uncertainty.csv) · [Raw](rims.csv) · [With charges](charged.csv) · [Signed checks](checks.csv) · [Measurements](comparison.csv) · [Predictions](probes.csv)

## Why there are no missing crossings

The [power coefficients](powers.csv), rounded for display, give

    Lower    P ≈ 0.962199759 − 0.060823847 μ − 0.000058101 μ²
    Upper    P ≈ 1.021988181 − 0.048155602 μ − 0.000019137 μ²

The last coefficient has unresolved sign at both sites. Even taking the highest possible linear and quadratic coefficients in the sensitivity intervals, the derivative in μ stays strictly negative. Independently, all three [Bernstein percentage controls](bernstein.csv) are positive and each successive difference is negative under the strict quarter rule. The derivative in μ is twice a convex combination of those differences. Thus P never changes sign or turns around. Its derivative with respect to a vanishes only at a = 0.

For the margin m = 1−|P| use the exact fractions of the three outward interval controls as stored. Let d₁ and d₂ be the distances of m from its two endpoints. Following [R367](../r367/REPLAY.md#strict-boundaries), both m−4d terms must be strictly positive for a pass and both m+4d terms strictly negative for a miss. The central and four strict polynomials each have increasing controls. Check for no root, a root at either endpoint or a unique interior root before bisection. The lower site has all five tests positive even at a = 0. The other two sites have five interior roots each. The first miss boundary and last pass boundary are active at each. Equality there is undecided.

| Site | End of miss (mm) | Central 1% (mm) | Start of pass (mm) |
|---|---:|---:|---:|
| Lower | None | None | Entire interval |
| Original | 0.28569845 | 0.33584762 | 0.37941750 |
| Upper | 0.28796780 | 0.33783284 | 0.38122254 |

The [exact tests and brackets](crossings.csv) reproduce all five R367 brackets. The [limiting root](common.csv) lies between 0.38122253821092 and 0.38122253821095 mm. The [decimal steps](decisions.csv) use exact fractions j/1000 before classification. Positive pass slack means a resolved pass, positive miss slack a resolved miss. The printed decimals describe numerical decisions for a particular sensitivity budget. Preserve the [R291 limits](../r291/PROTOCOL.md), earlier misses and unresolved signs.

## Reproduce from the repository root

Run `bash docs/physics-first/r368/replay.sh` in the [recorded environment](resources.txt). The [script](replay.sh) checks every prior input and resource list from R339, the 397 prerequisites, all 77 fixed inputs here and the final 412 tests. It creates fresh disk scratch and compares all 18 CSV files, the JSON controls and the figure byte for byte. Override WATER_PYTHON and WATER_SCIPY_PATH for equivalent local installations. The plotting interpreter is the system python3 on daisy. Use the same numerical libraries and fonts for byte comparisons.
