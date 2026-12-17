# A rotating-water error that disappears on averaging

**R295 · 17 December 2026.** The water should begin turning in place with essentially zero radial acceleration. Averaging the new calculation back onto the old grid gives a reassuring **0.000472 m/s²** RMS. At the points where the solver actually stores momentum the error is **0.005537 m/s²**, 5.54 times the limit. The calculation stopped at release. A simple rotation with an exact force balance reproduces the failure even without a liquid equation of state.

![One square in uniform rotation has four outward error vectors on its spokes and zero error on its edges. In the water disk the measured spoke errors nearly coincide with the smooth control across the core.](r295/balance.png)

The left diagram shows the analytical error in one Cartesian square. The right side uses 1 mm annuli. The dashed line marks the limit for the **whole core**. The dotted curve uses smooth initial data sampled independently of the archived water state. [Measurements](r295/release.json) · [Fields and replay](r295/REPLAY.md)

## What failed

R294 validated viscous shear on a periodic grid. Here the fluid has to turn. Outward momentum transport in the Eulerian velocity equation and the inward force from increasing pressure must balance point by point. We used the same 200 mm disk, 10 mm peak radius, 0.1 m/s peak swirl and 35 mm Cartesian half-width as the [R292 corrected release](DISK_MASS_BALANCE.md). All measurements are instantaneous. The 12 ns comparisons remain pending.

For this prototype each original quadrilateral has four **spokes**, straight segments from its center to its corners. Each original edge and each spoke carries both Cartesian momentum components at its midpoint. This is an experimental extension of [R294](VISCOUS_WATER_2D.md#method-decision-and-one-next-experiment). A single normal component per face would require a separate reconstruction on skew cells. Storing full vectors makes the new interior samples independently observable.

| Sample in 0 < r ≤ 30 mm | Points | Radial RMS (m/s²) | Share of area-weighted squared error |
|---|---:|---:|---:|
| Original edge midpoints | 57,896 | 0.000616 | 0.41% |
| Spoke midpoints | 115,816 | 0.006767 | 99.59% |
| All momentum points | 173,712 | **0.005537** | 100% |

The first screen implemented the historical 0.001 m/s² criterion on the nodal reconstruction. Its pass flag missed the much larger midpoint value printed next to it. We retained that comparison and applied the same ceiling to the independent momentum samples before allowing a time step. For both screens the measured quantity is the area-weighted RMS of the radial component of (ṁ − u ρ̇)/ρ. For the nodal comparison we transfer the acceleration vector before taking its radial component. The new sample locations and reconstruction differ from SU2's. The failure concerns this specific discretization.

## A check with an exact answer

Consider an interior patch with constant density and solid rotation at angular speed Ω. Set u = Ω(−y, x), p/ρ = Ω²(x²+y²)/2. The exact acceleration at any fixed point vanishes. This check only evaluates the interior spatial forces. It needs no wall model, thermodynamic inversion, projection, or time integration.

On a square of side h with center C, linearly interpolating the corner values of x² gives slope 2Cₓ. The same holds for y². The center value in this scheme is the mean of the corners. The pressure term therefore supplies −Ω²C throughout the square. For the mixed product xy in the momentum flux, the two triangles touching a spoke give an average gradient of (y, x) at the spoke midpoint X. The advection term supplies +Ω²X there. The error is

**a(X) = Ω²(X − C)**, with magnitude **Ω²h/√8**.

The errors point away from each square's own center. Their contributions cancel when averaged onto the nodes of a uniform patch. On an original edge the two neighboring squares balance directly. The formula predicts a first-order local error that a nodal convergence study can miss.

For Ω = 10 s⁻¹ and h = 0.3125 mm the predicted magnitude is 0.0110485 m/s². Computed vectors matched it within 2.29 × 10⁻¹³ m/s². Original edge errors stayed below 9.32 × 10⁻¹⁴ m/s². The nodal radial RMS was 5.57 × 10⁻¹⁵ m/s² while the momentum-point radial RMS was 0.006380 m/s². [Tests on three additional spacings and both signs of rotation](../../tests/test_disk_staggered.py)

## How much does this explain in water?

The pressure and advection terms each have radial RMS close to 0.493 m/s². Their signed sum alone gives **0.00553666 m/s²**. The radial stress contribution is 0.00001024 m/s² and the density-rate term is below 10⁻¹⁸ m/s² RMS. The four vector terms reconstruct the measured acceleration within 2.04 × 10⁻¹⁴ m/s². The maximum absolute radial value is 0.03547 m/s² at one of the symmetry-related positions near (1.64, −1.64) mm.

As a separate check, sample the prescribed smooth swirl directly, form its momentum flux at constant density and integrate dp/ρ = uθ² dr/r with 32-point Gauss quadrature. Apply the same pressure and advection operators inside 30 mm. The radial RMS is **0.00551810 m/s²**, and the RMS of the pointwise difference from the archived-state calculation is 0.000505 m/s². The interior stencil alone suffices to produce the large imbalance.

There is also a distinct circulation issue. Measuring the instantaneous fractional change around each of the 3,560 strong original quadrilaterals gives a maximum pressure contribution of 2.69 × 10⁻¹² s⁻¹. The pressure differences telescope around an edge loop at constant density. The maximum advective contribution is **0.04376 s⁻¹**. The total differs by up to **0.04387 s⁻¹** from the inner constant-property viscous prediction 4ν(r²/a² − 1)/a², where a is the Gaussian width. This is an instantaneous diagnostic against smooth data. The historical 0.02 s⁻¹ comparison between time integrators remains unmeasured. These loops only use original edges and cannot detect the interior spoke error.

## Operator and conservation checks

The [spatial operator](../../physics_first/disk_staggered.py) divides each quadrilateral into four triangles. Pressure, density and shifted energy have one value per original vertex and extend linearly over each triangle using the vertex mean at the center. Each triangle contributes a third of its area to each midpoint weight W. If J interpolates nodal values to midpoints, nodal weights are V = JᵀW. The reverse transfer is V⁻¹JᵀW with diagonal weight matrices. It distributes midpoint kinetic energy consistently.

Each triangle contributes a third of its integrated gradient to each midpoint, giving B. The gradient is W⁻¹B and the zero-boundary-flux divergence is −V⁻¹Bᵀ. Their product with the free-point density supplies the sparse projection matrix. We solve for the smallest change in the density-weighted velocity norm that cancels the discrete mass divergence. The [release driver](../../physics_first/disk_staggered_check.py) uses the R293 incremental liquid EOS and R294 symmetric viscous stress with zero added bulk viscosity. The nodal momentum tensor uses the reverse-transferred velocity, pressure and viscous stress. Its divergence supplies the midpoint force. This test evaluates spatial rates only.

- **Geometry.** The 165,313 nodes and 989,632 momentum points cover the same polygon to within 1.39 × 10⁻¹⁷ m². The 896 wall chords use the archived geometry. Their integrated normals equal those of the corresponding circular arcs. The polygon falls short of the circular area by 2.89 × 10⁻⁷ m². Linear gradient and divergence errors stayed below 4.55 × 10⁻¹³, including the boundary trace. An irregular test pressure gave a maximum closed gradient integral of 1.11 × 10⁻¹⁵.
- **Remap.** Transfer only excess median-dual area to deficient corners of each quad, conserving density increment, Cartesian momentum and shifted internal energy. The largest density change was 6.40 × 10⁻¹² kg/m³. The pressure rise was 15.90541 Pa. Repacking with midpoint kinetic energy changed the integrated kinetic energy from 0.01207102 to 0.01206949 J/m. This initialization difference is much larger than the expected physical dissipation over 12 ns. A future run must measure changes relative to its own mapped release.
- **Mass correction.** Core density-rate RMS fell from 0.7411 to 2.61 × 10⁻¹¹ kg m⁻³ s⁻¹. The largest projection was 5.51 µm/s. Projection alone changed kinetic energy by −15.48 pJ/m. Relative to the archived release, angular momentum changed by +0.000772% and the four 5–30 mm square circulations by less than 2.0 × 10⁻¹³ fractionally.
- **Wall and energy.** Both wall velocity components and heat flux are fixed at zero. Wall traction includes the reaction from constraining the boundary momentum. Integrating its moment requires the endpoint variation of traction along each chord. Including that term reduced the torque discrepancy from 2.36 × 10⁻¹⁴ to 4.33 × 10⁻¹⁹ N. Each momentum-rate defect is below 4.61 × 10⁻¹⁸ N/m. Stress power and kinetic loss both give 166.942 µW/m, 0.093% below the [no-slip reference](ROTATING_REFERENCE.md). The integrated shifted energy rate is 9.41 × 10⁻¹⁵ W/m. These are release checks. Wall pressure correction during time evolution and heat conversion over a finite interval remain untested.

## One next experiment

Test a **constrained spoke reconstruction** at release only. Interpolate each spoke velocity from the two original edge midpoints adjacent to its corner. This is exact for linear velocity. Restrict forces by the weighted transpose of the same interpolation and retain the induced kinetic mass matrix. Derive the corresponding pressure projection. Check uniform rotation and smooth swirl first, including pressure circulation, torque and linear consistency. Then repeat the same water release, checking both independent and reconstructed samples and the local advection error. Keep the original tolerances. If balance or circulation fails, preserve the result and stop. A passing result would put the matched 12 ns comparison back on the agenda. [Current handoff](../../SESSION_HANDOFF.md#next-task)
