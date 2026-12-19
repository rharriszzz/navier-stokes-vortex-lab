# Would the correct midpoint temperature remove the false force?

**Scientific R333 · Request R356 · 19 December 2026**

**No. Solving for that temperature alone would make the error larger on this wave.** On 256² cells, sampling the pressure slope once at the correct halfway state added **7.011 m/s² RMS** of acceleration relative to full inversion. Estimating the temperature introduced a second error of **1.333 m/s² RMS** in the opposite direction on every resolved face. The combined error was **5.680 m/s² RMS**. Removing the temperature error alone would raise the added acceleration by **23.44%**.

At the [vertical face between phases 95 and 97](WATER_MIDPOINT_FORCE.md), the single sample contributed **9.062 m/s² upward**. The temperature estimate contributed **1.791 m/s² downward**. That leaves 7.271 m/s² upward. Full inversion of the cell averages already gave 1.496 m/s² downward, so the original midpoint formula gave 5.775 m/s² upward. The actual water should have zero acceleration.

![Vertical acceleration along the wave. The one-sample contribution and the smaller temperature contribution point in opposite directions. A signed example at face 96 and RMS results on three grids show partial cancellation.](r333/pressure.png)

[Plan](r333/PLAN.md) · [Signed profiles](r333/phases.csv) · [Measurements](r333/controls.json) · [Checks and replay](r333/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Three readings of the same cell

Water at 101325 Pa moves uniformly through a 10 cm periodic square. At this instant its temperature varies from 18 to 22 °C as 293.15 + 2 cos θ K, with θ = 2π(x + 2y)/L and L = 0.10 m. We omit heat conduction and viscosity. The [exact cell means](WATER_AVERAGES.md) give density R and internal energy per volume J relative to the ambient specific energy e₀ at 20 °C. The calculation subtracts the exact mean kinetic energy R|**w**|²/2 with **w** = (1/16, 1/32) m/s.

Write a = R − ρ₀ and b = J/R. Follow the straight line from ambient to the cell in **density and specific internal energy**. Its parameter s runs from zero to one. This path describes a calculation of the pressure difference. No water moves along it.

    ρ(s) = ρ₀ + sa                e(ρ(s), T(s)) = e₀ + sb
    P(s) = p(ρ(s), T(s))         T′(s) = (b − e_ρ a)/cᵥ
    g(ρ,T) = p_ρ a + p_T (b − e_ρ a)/cᵥ

Here ρ subscripts hold temperature fixed, T subscripts hold density fixed, and cᵥ = e_T. Thus P′(s) = g(ρ(s), T(s)) in Pa. Hold both increments fixed when evaluating g.

| Reading | Formula | Meaning |
|:---|:---|:---|
| F | P(1) − P(0) | Full inversion of the mean state, including the [averaging bias](WATER_FORCE.md) |
| H | g(ρ(½), T(½)) | One sample with the temperature solved from the halfway energy |
| M | g(ρ(½), T(0) + T′(0)/2) | [Existing formula](WATER_MIDPOINT.md#two-sources-of-error-in-the-midpoint-formula) with the tangent estimate |

H applies the halfway slopes to the **full increments**. For example, in the hottest 256² cell the actual halfway pressure was 11420.98 Pa below ambient, while H was **+64.825 Pa**. The slope at the halfway point and the pressure change up to that point answer different questions.

Subtract the readings in this order. The **temperature contribution A = M − H** changes only the location of the slope evaluation. The **one-point quadrature contribution B = H − F** measures the error from replacing the integral of the slope by one sample. Their sum M − F recovers the extra pressure from [R332](WATER_MIDPOINT_FORCE.md). The largest absolute temperature error on 256² cells was just 0.2661 mK, at the cold end. There A was +13.479 Pa and B was −68.020 Pa.

## Why the force survives refinement

For each pressure use the same [face rule](WATER_FORCE.md#why-there-is-a-force-before-any-transport-error). Subtract the next pressure from the current pressure and divide by grid spacing h for force per volume. Divide again by the mean adjacent density for acceleration. At fixed densities these operations are linear, so the two signed contributions add at each face.

| Grid | A RMS (m/s²) | B RMS (m/s²) | Combined RMS (m/s²) | Opposing faces | Unresolved | Cross term (m²/s⁴) |
|---:|---:|---:|---:|---:|---:|---:|
| 64² | 1.317292 | 6.927290 | 5.611847 | 126 | 2 | −18.22977 |
| 128² | 1.330065 | 6.994287 | 5.666103 | 254 | 2 | −18.58439 |
| 256² | 1.333282 | 7.011162 | 5.679770 | 510 | 2 | −18.67425 |

Counts use one copy of each phase per face direction. Each occurs n times on the n × n square. Both unresolved vertical faces straddle temperature extrema. There were no reinforcing resolved faces on any grid. The combined acceleration always had the sign of B where resolved. The combined mean square equals the two mean squares plus twice the mean product, summed over the separate x and y face grids. The last column records that cross term. The cancellation varies from face to face, so subtracting RMS magnitudes would give a different answer.

Shrinking the cells leaves the 2 K excursion from ambient intact. At the [point states](WATER_TRANSLATION.md#separating-pressure-recovery-from-transport) the full pressure bias vanishes, yet B goes from **+64.850 Pa** at 22 °C to **−68.046 Pa** at 18 °C. It must cover that 132.896 Pa difference twice per wavelength. The [R332 bound](WATER_MIDPOINT_FORCE.md#a-bound-independent-of-the-grid-study) uses the mean absolute pressure slope, the density ceiling 998.7 kg/m³ and the two directions of the wave. For B alone it gives

    limiting RMS acceleration ≥ 2√5 × 132.89575 / (998.7 L) = 5.9510 m/s².

This rules out a vanishing force even without a fit or an extrapolation of the grid results. A goes from −11.728 Pa to +13.484 Pa and gives a separate bound of 1.1290 m/s². The point profiles predict limiting RMS accelerations of 7.0168 for B and 1.3344 m/s² for A. On 256² cells the RMS of the face-by-face discrepancy was below 0.090% of each measured RMS.

## How the two errors shrink with the excursion

Scale both increments by ε at **fixed direction** (a,b). Use T, P and g defined on the original segment. The true midpoint temperature is T(ε/2). The tangent estimate misses its quadratic term, so the estimate minus the true value is −ε² T″(0)/8 + O(ε³). The differential itself scales with ε. Meanwhile the one-sample error is εP′(ε/2) − [P(ε) − P(0)]. Expanding both gives

    A(ε) = −ε³ T″(0) g_T(ρ₀,T₀)/8 + O(ε⁴)
    B(ε) = −ε³ P‴(0)/24             + O(ε⁴).

The [calculation](../../physics_first/water_attribution.py) uses ambient Helmholtz derivatives for both coefficients. With u = T′(0), w = (a,u) and Dʲ the jth derivative in (ρ,T), the energy constraint gives

    v = T″(0) = −D²e[w,w]/cᵥ
    g_T = a p_ρT + u p_TT − (p_T/cᵥ)(a e_ρT + u e_TT)
    P‴(0) = D³p[w,w,w] − (p_T/cᵥ) D³e[w,w,w] + 3v g_T.

For a check, shorten the segments toward the two extreme point states. Intermediate endpoints can have pressures different from ambient. Each comparison uses full inversion at its own endpoint. The table shows measured errors divided by ε³, in Pa.

| Direction and error | ε = 1 | ½ | ¼ | ⅛ | Cubic prediction |
|:---|---:|---:|---:|---:|---:|
| Hot, A | −11.7281 | −11.6331 | −11.5847 | −11.5603 | −11.5358 |
| Hot, B | 64.8499 | 65.0313 | 65.1229 | 65.1690 | 65.2152 |
| Cold, A | 13.4838 | 13.5745 | 13.6189 | 13.6409 | 13.6628 |
| Cold, B | −68.0458 | −67.8176 | −67.7050 | −67.6491 | −67.5933 |

The scaled discrepancies roughly halve each time. This tests a shorter thermodynamic path. The three spatial grids above all keep the same physical temperature wave.

## What happens around a loop

The four pressure jumps telescope. Once divided by their different face densities, their sum gives the counterclockwise circulation rate. Dividing by h² gives the curl of acceleration. Both pressure contributions depend on one common spatial phase, so each continuous curl is zero. The [discrete loop expansion](WATER_MIDPOINT.md#what-the-smooth-expansion-predicts) predicts fourth-order circulation and second-order curl for each.

| Grid | A circulation | B circulation | A curl | B curl | Combined curl | Loops opposing / reinforcing |
|---:|---:|---:|---:|---:|---:|---:|
| 64² | 712.320 | 3756.958 | 291.766 | 1538.850 | 1247.513 | 64 / 0 |
| 128² | 45.196 | 238.373 | 74.048 | 390.551 | 316.614 | 126 / 2 |
| 256² | 2.835 | 14.954 | 18.582 | 98.006 | 79.452 | 254 / 2 |

Circulation columns are RMS rates in 10⁻¹² m²/s² and curl columns are RMS in 10⁻⁶ s⁻². On the final refinement each contribution had order 3.995 for circulation and 1.995 for curl. All loop signs were resolved. On 256² cells the two contributions reinforced at lower-left phases 84 and 169. Both were clockwise there. B determined the combined sign on every loop. The signed curl predictions agreed within 0.126% in RMS for both contributions.

**Keep full inversion as the reference.** A better temperature estimate alone cannot address the dominant error. The [production precision failure](r329/failure.txt) still occurs at phases 62 and 66 on 128². This attribution used offline decimal pressures. The [volume baseline](WATER_ENERGY.md) and [R323 rejection](ISOBAR_MOMENTS.md) stand. We measured only the initial instant. The [two-sample comparison](WATER_GAUSS.md) brought the added acceleration below the averaging error on all three grids. Stability and pressure feedback remain open. [Next task](../../SESSION_HANDOFF.md#next-task)
