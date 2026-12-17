# How much can the grid turn a smooth water vortex?

**Scientific R305 · Request R322 · 17 December 2026.** At the original 0.3125 mm grid spacing, the [two-interval rule](TWO_INTERVAL.md) removed angular momentum at a fractional rate of **0.000230 s⁻¹** when the major axis tilted up by 22.5°. Tilting it down by the same angle made the grid add angular momentum just as fast. In both cases the water was turning counterclockwise and the correct net torque was zero.

![Counterclockwise elliptical streamlines with opposite tilts. The two-interval rule gives equal and opposite errors. On successively finer grids their magnitude falls from 7.174% to 1.824% to 0.458% of the Gaussian diffusion scale.](r305/torque.png)

The sketches show the streamlines and the major axis against a schematic grid. Each bar compares the instantaneous fractional rate with a fixed diffusion rate. **1.824% describes a ratio of rates.** No time step ran, so the calculation gives no accumulated change in spin.

[Signed measurements](r305/controls.json) · [Tests and replay](r305/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What changed under refinement?

The measured angular momentum per depth L was **+1.04128483 × 10⁻⁴ kg m/s** throughout. Positive torque T adds angular momentum. Torque per unit depth has units N m/m = N. These six cases had a measurable torque.

| Spacing (mm) | Tilt | T (N) | T/L (s⁻¹) | Fraction of diffusion scale |
|---:|---:|---:|---:|---:|
| 0.625 | +22.5° | −9.417993 × 10⁻⁸ | −9.044589 × 10⁻⁴ | −7.174% |
| 0.625 | −22.5° | +9.417993 × 10⁻⁸ | +9.044589 × 10⁻⁴ | +7.174% |
| 0.3125 | +22.5° | −2.394657 × 10⁻⁸ | −2.299713 × 10⁻⁴ | −1.824% |
| 0.3125 | −22.5° | +2.394657 × 10⁻⁸ | +2.299713 × 10⁻⁴ | +1.824% |
| 0.15625 | +22.5° | −6.012000 × 10⁻⁹ | −5.773637 × 10⁻⁵ | −0.458% |
| 0.15625 | −22.5° | +6.012000 × 10⁻⁹ | +5.773637 × 10⁻⁵ | +0.458% |

The other 18 cases comprised both symmetric orientations (0° and 45°) with two intervals and **all four angles with one interval**, on each grid. The largest absolute T was 2.23 × 10⁻²⁰ N or less, with |T/L| below 2.14 × 10⁻¹⁶ s⁻¹. Testing only an aligned or diagonal ellipse would have missed the defect.

The [independent prediction](#signed-prediction-before-measurement) gives equal and opposite limits for T/h². Each halving of h reduced the torque magnitude by nearly four. The order is log₂ of the ratio of consecutive magnitudes. The last two columns are the same for either tilt to the precision shown.

| Spacing (mm) | T/h² at +22.5° (N/m²) | T/h² at −22.5° (N/m²) | Order | Shortfall in magnitude from limit |
|---:|---:|---:|---:|---:|
| 0.625 | −0.24110063 | +0.24110063 | — | 2.230% |
| 0.3125 | −0.24521285 | +0.24521285 | 1.976 | 0.562% |
| 0.15625 | −0.24625154 | +0.24625154 | 1.994 | 0.141% |
| Analytic limit | −0.24659872 | +0.24659872 | 2 | — |

## The physical reference

Prescribe one instant of counterclockwise flow in uniform water. No momentum reaches the boundary. Pressure is constant and there is no applied stress. Regardless of whether the ellipse would keep its shape, advection should leave total angular momentum unchanged. A torque here measures an error of the spatial transport rule. All integrals are per unit depth.

Let θ be the counterclockwise angle from the grid x axis to the major axis. Use semiaxes a = 24 mm, b = 16 mm and

```text
X = x cos θ + y sin θ          Y = −x sin θ + y cos θ
q = (X/a)² + (Y/b)²            ψ = −C max(1−q, 0)⁸
u = −ψ_y                        v = ψ_x .
```

The vorticity at the center is Δψ(0) = 16 C (a⁻² + b⁻²). Set it equal to 2F = 35.12862417 s⁻¹ from the [R303 Gaussian](CIRCULAR_TRANSFER.md#prediction-before-measurement). This fixes C = 0.000389117068 m²/s. The two profiles share a central vorticity. The ellipse has compact support and zero total circulation around its exterior.

Independently of the grid, integration by parts removes the derivatives in the angular momentum. The boundary term vanishes. In elliptical coordinates an annulus has area πab dq, so

```text
L = ρ ∫ (xv − yu) dA = −2ρ ∫ ψ dA = 2πρCab/9.
```

At the R303 density of 998.2071505 kg/m³ this is **+0.000104128483 kg m/s**. The [water properties](../../physics_first/liquid_imex.py) at 293.15 K and 101325 Pa give ν = μ/ρ. Use ν divided by the **Gaussian** width squared (8.921351 mm)² as a reference rate, 0.01260697 s⁻¹. This sets a diffusion scale only. Internal viscous stresses can redistribute angular momentum without changing the total. No viscosity enters this transport measurement.

## Signed prediction before measurement

The [R304 corner identity](ISOLATED_TORQUE.md#when-the-two-contributions-cancel) gives T = ρλh² Σ (U ΔₓV − V ΔᵧU)/2. Each undivided second difference contributes h² times a second derivative. The corner velocities approximate u and v through errors of order h². Replacing the area sum by the integral and integrating once by parts gives

```text
T = (ρλh²/2) ∫ (u v_xx − v u_yy) dA + O(h⁴)
  = (ρλh²/2) ∫ ψ_xy (ψ_xx − ψ_yy) dA + O(h⁴).
```

Write D = ψ_XX − ψ_YY and B = ψ_XY. Rotating the Hessian gives

```text
ψ_xy = ½ sin(2θ) D + cos(2θ) B
ψ_xx − ψ_yy = cos(2θ) D − 2 sin(2θ) B.
```

The integral of DB vanishes by parity. The surviving product is sin(4θ)(D² − 4B²)/4 under the integral. Two integrations by parts give ∫ ψ_XX ψ_YY dA = ∫ B² dA. In unit disk coordinates ξ = X/a, η = Y/b let K be the integral of ψ_ξη². Rotational symmetry gives ∫ ψ_ξξ² = ∫ ψ_ηη² = 3K, since rotating the ξ axis by 45° leaves the integral of the squared directional second derivative unchanged. Thus

```text
∫ (D² − 4B²) dA = 3ab K (a⁻² − b⁻²)²
ψ_ξη = −224 C ξη (1−q)⁶                   inside the unit disk
K = (224 C)² (π/8) ∫₀¹ q² (1−q)¹² dq = 896π C²/195.
```

The signed coefficient follows without fitting a velocity or torque.

```text
T/h² = (3ρλab K/8) (a⁻² − b⁻²)² sin(4θ) + O(h²)
T/L  = (504λ/65) C (a⁻² − b⁻²)² h² sin(4θ) + O(h⁴).
```

At λ = −1/6 and +22.5°, expect **T/h² → −0.246598715 N/m²**, or T/L ≈ −0.000231271 s⁻¹ at the original h. Halving h should reduce the magnitude about fourfold. At −22.5° the sign reverses. Reflecting the geometry and reversing velocity preserves positive L and reverses T, which is quadratic in velocity. The axis and diagonal orientations are their own mirror images under grid symmetries, so at 0° and 45° the **whole** torque should vanish. The one-interval rule gives zero at every angle.

## Comparison fixed before measurement

- Repeat [R304 and its prerequisites](r304/REPLAY.md) unchanged. Keep the [R297 centers](../../physics_first/disk_circulation_check.py) from −35 to +35 mm on both axes, at h = 0.625, 0.3125 and 0.15625 mm. Sample each positive face by the signed difference of ψ at its endpoints divided by h. Require four exactly empty input layers and one empty layer on all rates and cuts. No periodic seam may contribute.
- Compare λ = 0 and −1/6 at 0°, +22.5°, −22.5° and 45° on each grid. Take L and T from the actual face moments. Also check L against −2ρh² Σψ by summation by parts. Allow 10⁻¹⁰ relative for quadrature against continuum L. Use the sampled L for each reported T/L.
- Use the analytic peak speed W = (16C/b) (14/15)⁷/√15 = 0.061986 m/s. Require scaled roundoff residuals below 10⁻¹³. Scale divergence by W/h and cut mass by ρW. Scale local continuity, momentum and kinetic rates by ρW/h, ρW²/h and ρW³/h. Scale total mass, momentum and kinetic rates by ρWa, ρW²a and ρW³a. Use continuum L for moment checks and ρW²a² for torques, including origin shifts, twice-counted long transfers, each integrated cross flux, the independent corner prediction, symmetry zeros and reflection. Use absolute residuals before scaling, including at zero torque.
- Stop on a failed control. Otherwise report the signed rates, convergence and comparison to the diffusion scale, then stop for review. No fitted correction, wall, water release, time step, 3D or FEM.

## Cross-checks and decision

All 24 cases passed. At +22.5° on the original grid, the [conservative momentum rates](../../physics_first/flux_work.py), the [finite sum over crossed interfaces](../../physics_first/isolated_torque.py) and the R304 corner differences each gave −2.3946567657 × 10⁻⁸ N. Across all cases the largest discrepancy from the direct rate was below 2.84 × 10⁻²⁰ N for the cuts and 2.23 × 10⁻²⁰ N for the differences. All margins were empty. Moving the origin to the lower left corner changed the result by less than 1.51 × 10⁻¹⁶ of the torque scale.

The peak absolute divergence inferred from mass balance was below 9.12 × 10⁻¹⁴ s⁻¹. The largest net mass rate, component force and kinetic power per depth were below 6.03 × 10⁻¹⁸ kg/(m s), 5.69 × 10⁻¹⁸ N/m and 5.21 × 10⁻²⁰ W/m. All scaled roundoff errors, including the local balances on the staggered volumes, were below 1.08 × 10⁻¹⁵. The angular momentum differed from the continuum integral by less than 1.61 × 10⁻¹³ relative. Independent [quadrature tests](../../tests/test_elliptic_torque.py) also checked the Cartesian derivatives in the torque coefficient, the initial angular momentum and normal face velocities.

**The [R304 failure](ISOLATED_TORQUE.md) persists on resolved flow and decreases at second order.** The grid favors neither gain nor loss across these opposite tilts. A changing orientation could change the sign during an evolution. This single instant cannot establish cancellation over time or determine how concentrated the vorticity becomes.

Stop for review. The [next proposed check](../../SESSION_HANDOFF.md#next-task) compares artificial changes in the integral of squared vorticity with the actual viscous loss for this ellipse. The [76 circular-vortex sign errors](CIRCULAR_TRANSFER.md), stability, wall treatment and compressible energy transport remain open.
