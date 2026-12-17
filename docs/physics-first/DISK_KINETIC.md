# The grid pushes tilted layers sideways even as the curl improves

**R298 · 17 December 2026 · Requests R302–R303.** Imagine a stack of parallel layers sliding past one another. With viscosity switched off and uniform pressure, each layer should keep its velocity. The [proposed force and energy pair](CIRCULATION_REVIEW.md#revised-next-experiment) gives exactly zero acceleration when the layers follow the grid. Tilt them and a false sideways force returns. At 512 cells per side its RMS acceleration is **5.14 times R297’s**, while its curl is **266 times smaller**. The leading error acts like a pressure gradient. A circulation check misses it.

![Across five grids the candidate acceleration exceeds R297 while its curl decreases faster. Both errors should vanish in this steady parallel flow.](r298/shear.png)

**Decision.** The pair passes the stipulated algebra and rigid-rotation checks. Keep it as a diagnostic. Before using it in the rotating disk, review whether the energy sum and the force on general tilted layers can agree. The reported improvement in curl concerns a manufactured shear. The [476 wrong signs in R297](DISK_CIRCULATION.md) remain unresolved. We stopped after this static comparison. [Measurements](r298/controls.json) · [Tests, timing and replay](r298/REPLAY.md)

## A test that pressure projection could hide

Use the unit periodic square, unit speed amplitude, constant density and constant pressure. Set ξ = 2π(mx + ny), κ = 2π√(m²+n²) and (a,b) = (m,n)/√(m²+n²). The velocity (−b,a) sin ξ is perpendicular to the wavevector, so a particle moving with it sees constant ξ. Both the exact material acceleration and the divergence vanish. Modes (0,5) and (3,4) have the same wavelength. Only the orientation changes.

All three formulas receive the **same exact transverse face means** on each grid. For the horizontal component, evaluate the sine at the edge midpoint and multiply by sinc(πnh). For the vertical component use sinc(πmh), with sinc(t) = sin(t)/t and grid spacing h = 1/N. Independent integration along each face checks these inputs. The largest measured discrete divergence was 4.62 × 10⁻¹³. R297 here means the original stencil on these inputs. Its published vortex used point samples. There is no pressure projection. The following RMS values are dimensionless. Acceleration RMS combines both staggered components as √[h² Σedges A²].

| Cells per side | R297 acceleration | R298 acceleration | R297 curl | R298 curl of load | R298 curl of acceleration |
|---:|---:|---:|---:|---:|---:|
| 32 | 0.58887 | 2.08072 | 33.871 | 29.684 | 16.038 |
| 64 | 0.17115 | 0.80665 | 10.522 | 2.4798 | 2.2058 |
| 128 | 0.044410 | 0.22352 | 2.7753 | 0.16627 | 0.16253 |
| 256 | 0.011206 | 0.057322 | 0.70314 | 0.010575 | 0.010520 |
| 512 | 0.002808 | 0.014422 | 0.17637 | 0.00066381 | 0.00066297 |

On the last refinement the candidate acceleration converges at order 1.99 and its curl at order 3.99. Both R297 quantities converge at order 2. The candidate reduces the rejected filter’s acceleration of 0.018455 at N = 512. It still loses to the original formula on every tilted grid. On the axis the candidate acceleration stays below 3.65 × 10⁻¹⁴ throughout.

## What passed

The [review’s example](CIRCULATION_REVIEW.md#an-exact-check-on-the-proposed-filter) uses u = y², h = 1 and the adjacent face means 1/12 and 13/12. Rational arithmetic on the actual stencils gives the following vectors at the shared midpoint. The old and rejected operators use identity mass. The corrected load vanishes everywhere, so its acceleration also vanishes.

| Flow | R297 | Filter with old potential | R298 |
|---|---|---|---|
| Along x | (0, 0) | (0, −1/3) | (0, 0) |
| Along y | (0, 0) | (−1/3, 0) | (0, 0) |

The baseline and correction both cancel exactly in all ten tests, including flow reversal, a constant offset and a nonuniform periodic profile and its reflection. Each uses 13 rows and 9 samples along the flow, transposed for the other direction. After floating-point mass inversion, the largest acceleration divided by max(1, peak speed²) was 3.19 × 10⁻¹⁶. The check treats a missing −1/3 as a broken test.

| Candidate check | Measured maximum or relative defect | Limit |
|---|---:|---:|
| Affine gradient, divergence, curl and mass | 3.27 × 10⁻¹³ | 10⁻⁹ |
| Dimensionless pressure loop after inversion, 28,968 cells | 5.68 × 10⁻¹⁶ | 10⁻⁹ |
| Relative change in pressure acceleration, finite and periodic | 8.28 × 10⁻¹⁷ | 10⁻¹³ |
| Rotational work after inversion | 6.43 × 10⁻¹⁸ | 10⁻¹³ |
| Full inviscid work | 1.77 × 10⁻¹⁸ | 10⁻¹³ |
| Relative mass solve residual | 4.44 × 10⁻¹⁶ | 10⁻¹³ |
| Rigid acceleration at Ω = ±10 s⁻¹ | 7.33 × 10⁻¹⁴ m/s² | 10⁻¹⁰ m/s² |

Both alternating pressure waves closed exactly. The irregular wave set the reported maximum. The finite test kept the original 225 × 225 vertices, 0.3125 mm spacing and 30 mm core. For rigid rotation, four extra rows of analytic data on each side supply all neighbors before cropping the load to the original edges. No stencil used a wrapped rigid velocity. The open mass solve uses the finite incidence matrix. The full periodic work test uses every sample on a separate 225 × 225 grid. The original R297 prerequisites also passed.

## Why the sums agree

Use the [R297 signs](DISK_CIRCULATION.md#operator-and-checks-chosen-before-the-smooth-comparison) for gradient G, divergence D = −Gᵀ, curl C, velocity e and opposing-edge average A. For each component let T denote the undivided second difference in its transverse direction. Write S = h C and L = SᵀS. Omitting the common ρh², the [tested equations](../../physics_first/disk_kinetic.py) are

```text
M = I + L/12 + L²/18                       q = C (I − T/12) e
B = A (I − T/6)                             (U,V) = B e
R = Bᵀ(q V, −q U)                          M ė = −G(p/ρ + K) + R
```

Each eigenvalue of L is nonnegative. Thus M ≥ I. Since SG = 0, MG = G and pressure still accelerates by −G(p/ρ). For three consecutive transverse values l, w, r put

```text
Kₛ = [l² + 106w² + r² − 22w(l+r) + 8lr]/144.
```

The [one-dimensional difference identity](CIRCULATION_REVIEW.md#why-changing-one-potential-is-insufficient) cancels the filtered shear force. Give half of each Kₛ to each endpoint of its edge. Summed on a periodic grid this gives ½‖e‖² + (‖δᵧu‖² + ‖δₓv‖²)/24 + ‖T e‖²/36, where δ is an undivided forward difference. Two local contributions complete K.

1. Share −2(δᵧu)(δₓv)/24 equally among the four cell corners. This completes the square ‖S e‖²/24.
2. Share [(L e)² − (T e)²]/36 equally between the endpoints of each edge. This replaces the last squared norm by ‖L e‖²/36.

Both terms vanish for a unidirectional axial shear. For rigid rotation the corrections to ½Ω²r² are constant and drop out of the gradient. Summing and using the symmetry of L gives

```text
Σ K = ½‖e‖² + ‖S e‖²/24 + ‖L e‖²/36 = ½ eᵀM e.
eᵀR = Σ q(UV − VU) = 0.
ρh² eᵀM ė = h² Σ (p + ρK) D e.
```

The last equality follows by transferring G to the velocity. It holds for arbitrary inputs, including nonzero divergence. The energy sum is positive for nonzero e. **Individual values can be negative.** The triple (1,0,−1) gives −1/24. Even the smooth axial sine at N = 512 gave 3,072 negative vertices, with minimum −0.00015663. The random work check had 87 negative values among 50,625 vertices. K can serve as a force potential. Using it locally as kinetic energy in a water equation of state would require a different reconstruction.

### What the inverse changes

For load F solve with M⁻¹F = F − Sᵀ f(SSᵀ) S F, where f(t) = (1/12 + t/18)/(1 + t/12 + t²/18). Multiplication by M verifies the identity. A Fourier transform diagonalizes SSᵀ on a periodic grid. The original finite edge lists instead give a five-point cell operator with exterior zeros, diagonalized by a sine transform. Both solves agree with independent dense systems.

For a mode with phase increments X and Y, define λ = 4[sin²(X/2) + sin²(Y/2)] and μ = 1 + λ/12 + λ²/18. The curl of the acceleration equals the curl of the load divided by μ at the **output** frequency. Quadratic products here generate twice the input frequency and a constant. K drops out of the curl before and after inversion. This explains why the rejected and corrected loads have identical curls even though their accelerations differ. The measured median cost of one periodic solve on 512² was [3.34 ms](r298/inverse.txt), including construction of the multiplier.

## Why a tilt changes the answer

Direct quadrature gives energy ¼ for both sines. Let z = κh, X = az, Y = bz and s = a²b². The face averages give the ratio of the original energy to the integral as

```text
b² sinc²(Y/2) + a² sinc²(X/2) = λ/z².
```

These face means are discretely divergence free, so L acts as λ on this mode. The candidate energy ratio is μλ/z² at the **input** frequency. Expanding gives 1 + s z²/6 + O(z⁴). The quadratic error vanishes on the axes, where the leading excess is 2z⁴/45. This directional bias follows from M and the input convention. Redistributing K while preserving its sum cannot remove it.

| Cells per side | Axial energy error | Tilted energy error | Tilted R297 energy error |
|---:|---:|---:|---:|
| 32 | +3.10064% | +7.64167% | −4.25193% |
| 64 | +0.240525% | +1.19944% | −1.07773% |
| 128 | +0.015848% | +0.248916% | −0.270364% |
| 256 | +0.001004% | +0.058937% | −0.067649% |
| 512 | +0.000063% | +0.014527% | −0.016916% |

The last refinement gives measured orders 4.00 and 2.02 for the axial and tilted candidate energies. The acceleration error has a related explanation. Expand K at a vertex, writing u and v for the continuous velocity. Transverse face averaging contributes h²uᵧᵧ/24 to u. In Kₛ that combines with the triple to give −h²(u²)ᵧᵧ/48 beyond u²/2. Sharing onto endpoints adds h²(u²)ₓₓ/16. Interchanging coordinates gives the v contribution. The cell correction adds −h²uᵧvₓ/12 and the remaining edge correction starts at order four. For the sine this yields

```text
K = (1 − cos 2ξ)/4 + z² [s + (9s − 1) cos 2ξ]/24 + O(z⁴).
```

At cell centers the two filters remove the order-two errors in q, U and V. The return to horizontal edges multiplies the continuous product by 1 + b²z²/6 to this order. The endpoint gradient on the double frequency multiplies the continuous derivative by 1 − a²z²/6. Thus at the horizontal edge

```text
Rₓ    = κ a sin(2ξ)/2 [1 + b²z²/6]             + O(κz⁴)
(GK)ₓ = κ a sin(2ξ)/2 [1 − (a² + 9s − 1)z²/6] + O(κz⁴).
```

Swap a and b for the other component. The residual already starts at order two, so M⁻¹ leaves that leading term unchanged. At the respective edge midpoints the prediction is

```text
ė = (3/4) s κ z² (a,b) sin(2ξ) + O(κz⁴).
```

This term points across the layers and equals the gradient of −3s z² cos(2ξ)/8. On the tilted wave at 512² the predicted RMS is 0.0144523 against 0.0144218 measured. The RMS of the **signed vector difference** is 0.00003195, or 0.222% of the measured norm. It fell by a factor of 15.95 on the last doubling. No parameter was fitted. The formula explains a second-order force error alongside a fourth-order curl error.

## One next experiment

**Check whether a single local potential can balance arbitrary parallel layers while retaining this kinetic sum.** Keep M, the filtered rotation, face means and constant pressure fixed. Replace sin ξ by a general smooth periodic profile f(ξ). Derive the order-h² potential gradient required to cancel the rotational load. Compare its primitive, including any spatial constant, with the periodic energy sum. Ask whether a translation-invariant local quadratic formula can supply that constant without knowing the entire profile.

Use the single sine as a control and f(ξ) = sin ξ + ⅓ sin 2ξ as the discriminating case. A term proportional to f′² − f f″ is constant for a sine and can vary for the mixture. Check the coefficients independently and retain the axial identities. Stop at an explicit incompatibility or a verified construction for review. Keep the [later vortex comparison](CIRCULATION_REVIEW.md#what-a-later-vortex-comparison-would-need), curved wall, archived release and time advance deferred. Conservative mass, momentum and total energy in compressible water remain open. [Current handoff](../../SESSION_HANDOFF.md#next-task)
