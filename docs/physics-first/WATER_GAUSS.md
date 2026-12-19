# Can two pressure samples bring the extra acceleration below the averaging error?

**Scientific R334 · Request R357 · 19 December 2026**

**Yes, on all three grids.** On 256² cells, replacing one solved midpoint with two Gauss samples cut the extra acceleration from **7.011 to 0.0000329 m/s² RMS**. That leaves an error about 213,000 times smaller. Treating each cell as uniform still gives **1.170 m/s² RMS** even with full pressure inversion. The actual water should have zero acceleration.

At the [vertical face between phases 95 and 97](WATER_ATTRIBUTION.md), full inversion gave 1.495957 m/s² downward. One sample added 9.061927 m/s² upward, reversing the direction. Two samples added just 0.0000377 m/s² upward. The resulting 1.495920 m/s² downward closely follows full inversion, including its error.

![On a logarithmic scale, the averaging error drops about fourfold per refinement. The one-sample error holds near 7 m/s² and the two-sample error near 0.000033 m/s². The vertical two-sample error closely tracks the separate point prediction.](r334/pressure.png)

[Fixed plan](r334/PLAN.md) · [Signed profiles](r334/phases.csv) · [Measurements](r334/controls.json) · [Checks, tables and replay](r334/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## The comparison on each grid

The first three numerical columns give RMS acceleration in m/s². Each sampling error is the signed difference from full inversion at each face before taking RMS. The last two columns count changes of direction relative to full inversion, with one copy of each phase on each face grid.

| Cells | Averaging alone | One sample, added | Two samples, added | Two as % of averaging | Reversals with one | Reversals with two |
|---:|---:|---:|---:|---:|---:|---:|
| 64² | 18.553790 | 6.927290 | 0.00003223 | 0.000174% | 0 / 126 | 0 / 126 |
| 128² | 4.671912 | 6.994287 | 0.00003275 | 0.000701% | 88 / 254 | 0 / 254 |
| 256² | 1.170078 | 7.011162 | 0.00003288 | 0.002810% | 240 / 510 | 0 / 510 |

Two vertical faces join symmetric cells and have unresolved signs on each grid. At the finest spacing the small two-sample contribution itself is unresolved on four additional faces. The **total** direction is resolved there. Matching full inversion means reproducing which way the calculation would push, even though the physical pressure is constant.

## What the pressure samples measure

In a 10 cm periodic square, water moves uniformly at (62.5, 31.25) mm/s. Its temperature is 293.15 + 2 cos θ K, with θ = 2π(x + 2y)/L. At this instant the pressure is 101325 Pa everywhere. With viscosity and heat conduction omitted the physical acceleration is zero.

The [exact cell means](WATER_AVERAGES.md) are density R and shifted internal energy per volume J. To obtain J, subtract R times half the squared speed from the shifted total energy per volume. The ambient density ρ₀ and specific energy e₀ are for 20 °C water at the same pressure. Use a = R − ρ₀ and b = J/R. Treating the cell as uniform already causes an [averaging error](WATER_FORCE.md), even when the liquid pressure is evaluated very accurately.

To compute a pressure difference, follow the straight segment in density and specific energy from ambient to this cell. The parameter s labels a thermodynamic state, with no time stepping. Solve for temperature T(s) from energy at every sample.

    ρ(s) = ρ₀ + sa                 e(ρ(s), T(s)) = e₀ + sb
    P(s) = p(ρ(s), T(s))          P′(s) = p_ρ a + p_T (b − e_ρ a)/cᵥ

Subscripts denote partial derivatives in density and temperature. The slope uses the **full** increments a and b at every s, even near the beginning of the segment. Integrating this slope from zero to one gives the pressure change.

| Reading | Pressure above ambient |
|:---|:---|
| F, full inversion | P(1) − P(0) |
| H, one solved midpoint | P′(½) |
| G, two Gauss samples | [P′(½ − 1/(2√3)) + P′(½ + 1/(2√3))]/2 |

[R333](WATER_ATTRIBUTION.md) separated H from the existing approximation that estimates the midpoint temperature. Here both H and G solve for temperature. Comparing **H − F** and **G − F** isolates the effect of sampling. The signed change from one to two is **G − H**.

## Why two samples help

Shorten both increments by a common factor ε. Written using the original path, the integral now has integrand εP′(εs). The two equally weighted nodes integrate 1, s, s² and s³ exactly. For s⁴ their average is 7/36, short of the integral 1/5 by 1/180. Multiplying by the fourth Taylor coefficient of P′ gives the first missed term. A single midpoint already misses the second moment by 1/12.

    H(ε) − F(ε) = −ε³ P‴(0)/24    + O(ε⁴)
    G(ε) − F(ε) = −ε⁵ P⁽⁵⁾(0)/4320 + O(ε⁶)

We [computed the coefficients](../../physics_first/water_gauss.py) from pressure and energy series at ambient, independently of the node readings. At each degree m the only term involving the unknown temperature coefficient Tₘ in the energy series is cᵥ Tₘ. Solving for it successively through degree five yields the pressure coefficients. The cubic prediction also agrees with R333's separate analytic calculation.

For a check, shorten the segment toward each of the two extreme [point states](WATER_TRANSLATION.md#separating-pressure-recovery-from-transport). An intermediate endpoint can be off the isobar. Use its own full pressure for F. The table gives the measured error divided by the predicted power of ε.

| Direction and scaled error | ε = 1 | ½ | ¼ | ⅛ | Ambient prediction |
|:---|---:|---:|---:|---:|---:|
| Hot, (H − F)/ε³ in Pa | 64.850 | 65.031 | 65.123 | 65.169 | 65.215 |
| Cold, (H − F)/ε³ in Pa | −68.046 | −67.818 | −67.705 | −67.649 | −67.593 |
| Hot, (G − F)/ε⁵ in µPa | 181.644 | 211.057 | 226.769 | 234.887 | 243.186 |
| Cold, (G − F)/ε⁵ in µPa | −354.433 | −316.706 | −299.008 | −290.437 | −282.048 |

Each scaled error approaches its prediction. The fifth-order coefficient alone would give an appreciably different magnitude over the full 2 K excursion. The grid comparison uses the actual pressure readings.

## Why the small error survives refinement

With the wave amplitude held fixed, smaller cells approach the point states. Full inversion then recovers constant pressure. The two-sample error goes from **+181.644 µPa at 22 °C** to **−354.433 µPa at 18 °C**. The pressure must cover that difference twice per wavelength. The RMS of its slope is at least the mean absolute slope. Using the [density ceiling](r322/REPLAY.md#checking-the-continuous-isobar) of 998.7 kg/m³ and the (1, 2) direction of the wave gives the [lower bound](WATER_MIDPOINT_FORCE.md#a-bound-independent-of-the-grid-study)

    limiting RMS acceleration ≥ 2√5 |G(hot) − G(cold)| / (998.7 L) ≈ 0.0000240 m/s².

This establishes a residual from two samples even without extrapolating the three grids. The averaging error falls toward zero. The ordering of these errors on the grids tested here cannot persist indefinitely.

The [point prediction](WATER_MIDPOINT.md#what-the-smooth-expansion-predicts) uses a cosine series of density and pressure error on 256 phases. For direction m = 1 or 2 the limiting acceleration is −m(2π/L) times the pressure derivative with respect to phase, divided by density. This gives 32.922 µm/s² RMS. The discrepancy computed face by face was 2.367%, 0.588% and 0.147% of the measured two-sample RMS on successive grids.

## What changes around a loop

For each pressure field take the pressure drop across a face divided by the spacing h, then divide by the mean density on that face. At fixed density both operations are linear. The signed sums carry through to the forces, accelerations and [counterclockwise loops](WATER_FORCE.md#why-the-two-loops-differ). RMS values require the cross term, twice the mean product, on each face grid separately.

On 256² cells the averaging and two-sample accelerations opposed each other on 252 faces and reinforced on 254, with six unresolved pairs. Their combined cross term was −1.991 × 10⁻⁵ m²/s⁴. This explains why the total RMS acceleration with two samples was very slightly smaller than for full inversion alone, 1.170069 against 1.170078 m/s². For curl the cross term was positive. [All signed comparisons and orders](r334/REPLAY.md#signed-extrema-and-rms)

The four pressure drops around a square cancel. Dividing by four different face densities leaves a small circulation rate. Because the continuous pressure error and density share one spatial phase, their gradients are parallel and the continuous acceleration curl vanishes. The [edge expansion](WATER_MIDPOINT.md#what-the-smooth-expansion-predicts) predicts fourth-order decay of the added circulation rate and second-order decay of its quotient by h², the curl.

| Cells | Added rate with two (m²/s² RMS) | Added curl with two (s⁻² RMS) | Curl prediction gap | Loop reversals with one | Loop reversals with two |
|---:|---:|---:|---:|---:|---:|
| 64² | 1.922 × 10⁻¹⁴ | 7.871 × 10⁻⁹ | 3.843% | 6 / 64 | 0 / 64 |
| 128² | 1.232 × 10⁻¹⁵ | 2.018 × 10⁻⁹ | 0.951% | 58 / 128 | 0 / 128 |
| 256² | 7.746 × 10⁻¹⁷ | 5.076 × 10⁻¹⁰ | 0.237% | 126 / 256 | 0 / 256 |

On the last refinement the observed orders were 3.991 for circulation rate and 1.991 for curl. Twelve added curl signs were unresolved. All 256 total signs could be compared with the averaging reference.

## Decision and limits

**Keep full inversion as the reference and investigate the averaging error.** Two samples are accurate enough for this comparison. Both samples require a liquid temperature solve. There is no demonstrated speed advantage. In the hottest 256² cell the two slopes were about −26,375.5946 and +26,375.5933 Pa. Their average was only −0.000665 Pa. This cancellation makes the arithmetic worth checking separately in any practical implementation.

The [precision and path checks](r334/REPLAY.md#numerical-checks) used independent derivatives and liquid inversions. The measured fields use decimal arithmetic. The unchanged production routine still fails the [10 µPa check](WATER_REPACKING.md) at phases 62 and 66 on 128². Retain the [volume baseline](WATER_ENERGY.md) and [R323 rejection](ISOBAR_MOMENTS.md). We stopped at one instant. [R335](WATER_COVARIANCE.md) then used the four neighboring cells to explain the leading averaging force. Pressure feedback, stability and behavior over time remain open. [Next task](../../SESSION_HANDOFF.md#next-task)
