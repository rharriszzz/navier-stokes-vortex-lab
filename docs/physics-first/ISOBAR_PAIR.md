# Can mass and energy move together without changing pressure?

**Scientific R322 · Request R342 · 18 December 2026**

**Yes, at the initial instant of uniform translation.** At the face between 18 and 22 °C water, increasing the mass flux from **62.38663 to 62.38962 kg/m²/s** makes it possible for one energy transfer to satisfy both cells. In the [three-column example](ISOBAR_BUDGET.md), the middle column now supplies exactly what the two outer ones need. The **952.15 W per metre of depth** shortfall disappears. The initial pressure rate is zero in every cell.

**Decision.** Carry this pair forward to a [separate momentum study](ISOBAR_MOMENTS.md). Mass crossing a face differs from the momentum stored there. Using the old mass transfers for momentum alone would produce a false acceleration of **2.12 × 10⁻⁶ m/s²** in this example. The production solver is unchanged.

![The two constant-pressure tangents intersect at 998.2339 kg per cubic metre, to the right of the arithmetic mean. The two outer columns gain exactly what the middle column loses.](r322/pair.png)

[Fixed plan](r322/PLAN.md) · [Measurements and exact controls](r322/controls.json) · [Checks and replay](r322/REPLAY.md)

## What crosses each face?

Use three identical rows in a periodic square of side 0.10 m. The water moves at (1/16, 1/32) m/s, with initial pressure 101325 Pa. Use the [R320 point states](WATER_TRANSLATION.md) without viscosity or heat conduction. A water parcel should keep its pressure as the temperature pattern translates.

Write **M** for mass flux divided by normal speed and **J** for shifted internal energy flux divided by the same speed. The pressure and kinetic contributions are separate. Read the faces in the direction of travel, including the return from 22 to 18 °C.

| Face (°C) | Mean density (kg/m³) | M (kg/m³) | M minus mean (kg/m³) | J (J/m³) |
|---|---:|---:|---:|---:|
| 18 → 20 | 998.402892 | 998.415050 | +0.012158 | −4,206,142.71 |
| 20 → 22 | 997.990320 | 998.002104 | +0.011784 | +4,148,422.61 |
| 22 → 18 | 998.186061 | 998.233948 | +0.047887 | −110,589.13 |

The density rate of each column is incoming minus outgoing M times the horizontal speed divided by the spacing. Apply the same operation to J for internal power per volume. The equal vertical transfers cancel. Each column occupies 1/300 m² per metre of depth.

| Column | Density rate (kg/m³/s) | Internal power (MW/m³) | Whole column (kW/m) |
|---|---:|---:|---:|
| 18 °C | −0.339566 | +7.679163 | +25.597 |
| 20 °C | +0.774273 | −15.664810 | −52.216 |
| 22 °C | −0.434707 | +7.985647 | +26.619 |

The power entries depend on the energy datum. Their sum and every pressure rate are exactly zero in rational arithmetic on the printed states. With centered mass transport [R321](ISOBAR_BUDGET.md#what-conservation-requires) proved that no redistribution of energy could achieve this result.

## Why one intersection suffices

Let r denote density, s = e − e₀ the shifted specific internal energy, and G(r) = rs along the isobar. Its slope is q = s − r pᵣ/pₑ. Here pᵣ holds e fixed and pₑ holds r fixed. The [pressure differential](WATER_TRANSLATION.md#why-exact-pressure-work-leaves-an-error) requires the internal power density to equal q times the density rate.

Take consecutive states L, L, R, R at a common nonzero normal speed w. At an identical pair consistency fixes (M,J) to (r,G). The other face of each central cell is the shared L,R face. The two cells therefore require

```text
J − G_L = q_L (M − r_L)
J − G_R = q_R (M − r_R).
```

These are the two tangents in the figure. Subtracting the same straight line from the energy curve and both tangents makes their intersection visible without changing its density. J is a transfer coefficient. The intersection need not itself represent a thermodynamic state.

The requirements are also sufficient. For any cell, subtract its equations for opposite faces. The cell's own G and r cancel, leaving the required tangent relation for that axis. Add the axes. At zero normal speed both fluxes vanish by the speed factor.

Use Δ for right minus left and an overbar for the arithmetic mean. With distinct slopes the unique solution is

```text
δ = (q̄ Δr − ΔG) / Δq
M = r̄ + δ
J = Ḡ + q̄ δ − Δq Δr / 4.
```

Exchanging the two states leaves both coefficients unchanged. Adding c to s adds cr to G and c to q. This leaves M unchanged and adds cM to J, as required for conservative transport of shifted energy.

- **Identical states** require (r,G) by consistency.
- **Equal slopes at distinct densities** give coincident tangents if ΔG = q Δr. Any M with J on that line satisfies both cells. We choose the mean. Otherwise the lines are parallel and no solution exists. For G = (r−2)³ at 1 and 3, both slopes are 3 but ΔG = 2 and q Δr = 6.
- **Polynomial controls** use G = 5 + 3r plus zero, r² or r³. The affine case admits the centered choice. With x and y the two densities, the quadratic forces M = (x+y)/2 and J = 5 + 3M + xy. The cubic forces M = 2(x²+xy+y²)/[3(x+y)] and J = 5 + 3M + 2x²y²/(x+y). The cubic example at 1, 2, 4 changes the required power sum from 9 to zero.

### Existence between samples

The same M is the ratio of two integrals. Differentiate rq − G and q with respect to r and take differences between x and y.

```text
M = ∫ r G″(r) dr / ∫ G″(r) dr                 both integrals from x to y
δ = [G‴(r̄) / (12 G″(r̄))] (Δr)² + O((Δr)⁴)
```

When G″ has one strict sign, M lies strictly between unequal densities and approaches r at equality. The expansion follows by integrating around the midpoint for a smooth curve with nonzero curvature there. The cubic gives δ = (Δr)²/24 at midpoint 2, verified down to a jump of 10⁻⁶⁴. The expansion offers no general guarantee at a point of zero curvature.

The [interval calculation](r322/REPLAY.md#checking-the-continuous-isobar) bounded G″ between **−14.0 × 10⁶ and −1.05 × 10⁶ J m³/kg²** on the 18–22 °C isobar of the installed water model. The two tangents therefore intersect uniquely throughout that interval. This sign ensures the bracket. Which side of the arithmetic mean contains M depends on how the curvature varies.

## How small a correction can we resolve?

All **16,641 ordered pairs** in the [table](r320/isobar.csv) passed both tangent equations, symmetry, consistency and the energy shift test. On the 8,256 distinct unordered pairs, M lay between 50.00077% and 55.80342% of the way from lower to higher density. The smallest displacement from the mean was **1.053 × 10⁻⁹ kg/m³**. The largest occurred between 18 and 22 °C. A separate 60-digit intersection using the tabulated constant-pressure slopes agreed within 2.03 × 10⁻¹⁶ kg/m³ and 4.58 × 10⁻⁹ J/m³. Its largest single-face pressure discrepancy was below 9.80 × 10⁻¹¹ Pa/s on the three-column scale.

For close states the numerator of δ is cubic in the jump. Even the centered expression subtracts two terms of first order. The following tests compare δ with the rational result.

| Calculation | Largest absolute difference (kg/m³) | Lost positive signs |
|---|---:|---:|
| Binary64 subtraction of line intercepts | 2.13 × 10⁻⁹ | 1 |
| Binary64 centered expression | 1.19 × 10⁻⁹ | 1 |
| Form both jumps exactly, then round them to binary64 | 1.66 × 10⁻¹⁵ | 0 |
| Separate binary64 HEOS states and slopes, then 60-digit intersection | 2.87 × 10⁻⁷ | 5 |

High precision in the intersection cannot restore information lost in the inputs. With the [independent perturbations](r322/REPLAY.md#reading-the-pair-checks) the sign remains unresolved on **249 pairs**, including all 128 adjacent ones. The large three-column differences are resolved. A practical formula for small jumps still needs a precision study. The production midpoint pressure approximation differs from the imposed pressure by −54.56 to +53.12 Pa across the table. No recovered pressure entered these transfers.

## What must happen to momentum?

Keep the [R294 staggered storage](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations). For velocity component i, Bᵢ averages neighboring cells to its positive face. The face stores density Bᵢr and momentum Pᵢ = wᵢ Bᵢr. The new mass flux is Fᵢ = wᵢ Mᵢ. At the 22 → 18 °C face the difference Fₓ − Pₓ is **0.00299291 kg/m²/s**. Setting the stored momentum equal to this new mass flux would change the initial velocity.

Instead supply the [dual mass cuts](PRESSURE_WORK.md#kinetic-transport-with-unequal-masses) for component i with BᵢFⱼ in direction j. The average commutes with the flux difference, so the dual density rate is Bᵢṙ. At uniform velocity the momentum and kinetic transfers on that cut are wᵢ BᵢFⱼ and wᵢ² BᵢFⱼ/2. The pressure gradient vanishes. Hence

```text
Ṗᵢ = wᵢ Bᵢṙ                     ẇᵢ = 0
d[Pᵢ²/(2 Bᵢr)]/dt = wᵢ Ṗᵢ − wᵢ² Bᵢṙ/2 = wᵢ² Bᵢṙ/2.
```

Share each kinetic transfer equally between adjacent cells and sum the two components to obtain Cⱼ. The shifted total energy flux is Cⱼ + wⱼ Jⱼ + wⱼ p. Absolute pressure work has zero divergence for this translation. Subtracting the local kinetic rate leaves precisely the internal transfer tested above. Every interior cut has equal and opposite receipts, including on periodic seams.

Using the old mass only on dual cuts would give ẇᵢ = wᵢ Bᵢ(ṙold − ṙ)/(Bᵢr). The peak spurious acceleration is 2.12009 × 10⁻⁶ m/s² on the three columns and 3.16848 × 10⁻⁶ m/s² on the two-dimensional seam test. The [unchanged solver routines](../../physics_first/liquid_imex_2d.py) independently reproduced these values when paired with the new density rates.

All 28 periodic cases passed the matched checks on 280 cells, repeated after shifting the datum. This establishes a thermodynamic identity at one inviscid instant. The [subsequent momentum study](ISOBAR_MOMENTS.md) finds a false torque and incorrect motion of the excess mass. General velocity fields, pressure recovery, stability and time accuracy remain open. [Next task](../../SESSION_HANDOFF.md#next-task)
