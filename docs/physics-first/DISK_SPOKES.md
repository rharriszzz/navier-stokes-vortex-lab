# Radial balance improves, but 23% of strong cells predict the wrong sign of vorticity change

**R296 · 17 December 2026.** Constraining the spoke velocities reduced the smooth disk's radial acceleration RMS from **0.005518 to 0.000405 m/s²**, below the 0.001 limit. Yet the calculation predicts increasing vorticity where it should decrease in 384 cells, and decreasing vorticity where it should increase in 436. That is **820 of 3,560 strong cells**. A separate pressure test failed the closed-loop requirement even in the square interior. We stopped at the [R295 prerequisite controls](DISK_STAGGERED_RELEASE.md#one-next-experiment), before applying this method to the archived [R292 water release](DISK_MASS_BALANCE.md).

![The smooth reference has a decaying center and a thin annulus of growing vorticity. Constrained spokes produce four lobes of false growth and four of false decay.](r296/signs.png)

Each square in the first two panels shows one instantaneous fractional rate. Gray in the last panel means agreement on sign. The sampled momentum tensor uses the prescribed smooth swirl directly. Rebuilding it from the constrained velocity gave the same counts. These are spatial errors at constant density. They give no evidence that water actually develops these lobes. [Measurements](r296/controls.json) · [Fields, tests and replay](r296/REPLAY.md)

## What improved

The 200 mm disk, 0.1 m/s peak swirl at 10 mm, 0.3125 mm Cartesian spacing, 35 mm half-width and core masks are unchanged. The original edges carry independent Cartesian velocities. Each center-to-corner spoke now takes the mean of the two perimeter velocities adjacent to that corner. The force calculation uses the same weights in reverse, followed by a coupled mass solve.

| Radial RMS in 0 < r ≤ 30 mm, m/s² | 57,896 edges | 115,816 spokes | Combined |
|---|---:|---:|---:|
| R295 smooth pressure and advection | 0.00035750 | 0.00675330 | 0.00551810 |
| Same input after the constraint | 0.00070160 | 0.00001976 | **0.00040536** |
| With viscous stress | 0.00070160 | 0.00001976 | 0.00040536 |
| Transferred velocity tensor with stress | 0.00075752 | 0.00028756 | 0.00049637 |

The combined error fell by a factor of 13.6. The independent edge error nearly doubled. The comparison uses the [R295 smooth control](r295/release.json), distinct from its archived-water value of 0.005537 m/s². The core covers the same points, with the same triangle area weights, in both experiments.

Solid rotation at 10 s⁻¹ gives an even cleaner result. The four adjacent spoke errors in R295 point away from their respective square centers. For an interior perimeter edge the weighted contributions cancel in pairs. The combined radial RMS fell from 0.006380 to 1.07 × 10⁻¹⁴ m/s². The largest remaining vector in the core is 9.78 × 10⁻¹⁴ m/s². The inverse mass also couples distant cells, an effect visible in the [coarser test](r296/REPLAY.md#reading-the-fields).

The smooth control holds density at 998.20715 kg/m³ and dynamic viscosity at 0.001001596 Pa s. Integrating the prescribed swirl squared divided by radius gives a 15.905316 Pa pressure rise to 30 mm, within 0.05 Pa of 15.90531581. Both wall velocities vanish. Stress power and frozen-density kinetic loss agree at 166.99974 µW/m, 0.058% below the [167.09708 µW/m reference](ROTATING_REFERENCE.md) and within 5%. These checks use prescribed thermodynamic data. The mapped release, its mass correction, EOS recovery, conservative density rate, energy budget and time evolution remain untested for this method.

## One square proves a pressure error

At constant density a pressure gradient must have zero integral around a closed loop. In R295 the component along each original edge integrates to the endpoint difference. Applying the new mass solve to the same gradient breaks this identity. With R295's irregular scalar field, the maximum absolute loop integral rose from 1.11 × 10⁻¹⁵ to **0.65384** against the **10⁻⁹** limit. The maximum inside 30 mm was 0.61692. The test leaves the wall unpinned to isolate the gradient.

An exact example uses the dimensionless nodal field p(i,j) = (−1)ⁱ cos(πj/2) on a square lattice. Follow one cell counterclockwise, starting at the lower left. The corner values are 1, −1, 0, 0.

| Integral of the positive gradient | Bottom | Right | Top | Left | Sum |
|---|---:|---:|---:|---:|---:|
| Endpoint differences | −2 | 1 | 0 | 1 | 0 |
| After the constrained solve | −2.5 | 1 | 0 | 1 | **−0.5** |

To see the factor 1.25, divide by the common midpoint weight and use unit density. Each interior edge mass has diagonal 2 and coupling ¼ to each of four perpendicular neighbors. Write D for a horizontal pressure difference divided by the spacing. On the two spokes touching that edge from the square above, the x gradient is (3D + D₊)/4, where D₊ is the horizontal difference quotient one row up. The square below contributes (3D + D₋)/4. Restricting each spoke with weight ½ gives a horizontal load of D + (6D + D₊ + D₋)/4 = 2.5D because D₊ + D₋ = 0. For a vertical difference quotient E, the alternating columns give a spoke y gradient E/2 and a vertical load 2E. The cross contributions cancel by the same column alternation. Dividing by 2 leaves **1.25D horizontally and E vertically**.

The predicted signed integral is −¼ times the mixed undivided difference. All 28,968 core cells gave ±0.5 within 1.09 × 10⁻¹⁴. The relative mass-equation residual was 1.03 × 10⁻¹⁵. This is a dimensionless operator test. The next section measures the size of the effect for smooth rotating water.

## Which force changes the sign?

For each original quadrilateral with center vorticity above one quarter of the peak, integrate each acceleration along the four perimeter edges and divide by the initial circulation. For smooth axisymmetric swirl, pressure and advection are radial and each has zero continuum circulation. Viscosity gives a fractional rate of 4ν(r²/a² − 1)/a² at radius r, where a is the Gaussian width. The pressure, advection and stress below all use the constrained mass solve.

| Maximum absolute rate error, s⁻¹ | Sampled tensor | Tensor from transferred velocity |
|---|---:|---:|
| Advection | 0.072186 | 0.072079 |
| Pressure | 0.006615 | 0.006615 |
| Viscosity against R295 center value | 0.000167 | 0.000167 |
| Combined against center value | 0.065650 | 0.065543 |
| Combined against cell integral | 0.065632 | 0.065525 |

For the cell comparison we integrated diffusion over each square. For f(x) = exp(−x²/a²), the x contribution is ν times the difference of f′ at the endpoints divided by the integral of f between them. Add the same expression in y. This changes the reference by at most 0.00001825 s⁻¹ and preserves the sign count. The maximum viscous error against the integral is 0.000149 s⁻¹. Independent area quadrature checks this formula.

At cell 27695, centered at (9.84375, 3.59375) mm, the expected rate is **+0.01913 s⁻¹**. The measured viscous contribution is +0.01907. Advection contributes −0.07219 and pressure +0.00662, giving **−0.04650 s⁻¹**. Advection dominates the reversal. Repairing pressure circulation alone would leave a significant error. The historical 0.02 s⁻¹ criterion compares time integrators. These static errors cannot substitute for that comparison.

## Kinetic mass and pressure projection

Let T reconstruct all midpoint velocities from 330,176 perimeter vectors. Its edge rows form the identity and each of its 659,456 spoke rows has two entries of ½. Remove the 896 wall columns to form F for the fixed-wall test. Write W for the diagonal midpoint areas, R for the diagonal midpoint densities, and Bₖ for the [R295 integrated scalar gradients](../../physics_first/disk_staggered.py). For either component u = Fv, the kinetic mass and weighted fit are

```text
M = Fᵀ W R F                       K = ½ Σₖ vₖᵀ M vₖ
fit(a) = F M⁻¹ Fᵀ W R a
M v̇ₖ = Fᵀ W (ṁₖ − Ṙ uₖ)           pressure load = −Fᵀ Bₖ p
```

The identity rows and positive weights make M positive definite. The [implementation](../../physics_first/disk_spokes.py) uses diagonal scaling and conjugate gradients on the full mass. The fit preserves work against every admissible velocity. That property alone permits the pressure-loop failure above.

For a minimum kinetic correction to mass flux at fixed density, set Dₖ = Fᵀ R Bₖ. Integrated negative divergence is Σₖ Dₖᵀ vₖ. Minimizing ½ Σₖ δvₖᵀ M δvₖ subject to zero corrected divergence gives

```text
(Σₖ Dₖᵀ M⁻¹ Dₖ) λ = Σₖ Dₖᵀ vₖ
vₖ corrected = vₖ − M⁻¹ Dₖ λ
```

Fix one scalar gauge. The factor R in D belongs to the mass-flux constraint. The physical pressure load above has no such factor. On a small distorted mesh with variable density, a direct minimization over the full divergence-free subspace agreed with the projection to 10⁻¹⁰ absolute tolerance. The prescribed smooth control uses no projection.

## Outer mesh and wall torque

For successive corners A, B, C, D, the mean of the two edge midpoints touching A differs from the true spoke midpoint by (B + D − A − C)/8. It vanishes on parallelograms. On the outer disk 458,752 spokes miss by more than a picometre, up to **0.749 µm**. The perpendicular distance to the line through the two parents reaches 0.485 µm. Changing two scalar weights cannot generally make this interpolation affine exact. The integrated linear divergence and fitted linear gradient nevertheless passed with errors below 4 × 10⁻¹³.

A manufactured symmetric momentum tensor with off-diagonal (x² − y²)/Rwall² Pa and zero diagonal gives a nonzero wall torque. We integrated the linear traction trace and added the wall columns of Tᵀ times the weighted momentum residual, including the supported spokes. The largest Cartesian impulse defect was 4.27 × 10⁻¹⁶ N/m. The physical torque minus wall torque was −4.6735 × 10⁻¹³ N on a −0.03129 N load. Taking the moment of that residual about the true positions minus their reconstructed positions predicts −4.6732 × 10⁻¹³ N. This small geometric defect is separate from the square-grid pressure error.

## One next experiment

Test one **Cartesian staggered circulation calculation** on the smooth interior only. Keep the original nodal pressure. Put one velocity component along each original edge, the normal component for the corresponding dual face. Use endpoint differences for pressure and kinetic potential, cell circulation for vorticity, and a skew-symmetric coupling for the rotational term in the identity (u·∇)u = ∇(|u|²/2) + ω × u. Check pressure telescoping, kinetic work, rigid rotation and the same signed smooth rates. This separates the dominant advection error from curved-wall interpolation. It would still need a conservative compressible formulation and a wall treatment before a disk release. [Gates and stopping point](../../SESSION_HANDOFF.md#next-task)
