# Pressure cancels around every square. The grid still reverses vorticity change in 476 cells

**R297 · 17 December 2026.** In a smooth circular vortex the water moves along circles of constant vorticity. Advection should leave the vorticity unchanged at each point. Viscosity weakens the center and strengthens a thin ring around it. Our new calculation gets the direction of that change wrong in **476 of 3,560 strong cells**, down from [820 with constrained spokes](DISK_SPOKES.md). A formula derived from the square grid and the prescribed swirl predicted **exactly which 476** before any adjustment to the operator.

![Two maps show the reduction in false growth and decay. On a circle of radius 10 mm the measured advection error follows the predicted four oscillations per revolution.](r297/angles.png)

The maps compare the same cells. Blue marks predicted decay where the vorticity should grow. Orange marks the reverse. The line joins predictions at the 116 cell centers within 0.1 mm of the peak-speed radius. The dots come from the computed accelerations. The four alternating pairs of lobes follow the grid axes. This is an instantaneous spatial error in the numerical method. We advanced no water in time. [Measurements](r297/controls.json) · [Fields, checks and replay](r297/REPLAY.md)

## What changed

We replaced two velocity components on each edge and reconstructed spokes with one component along each original Cartesian edge. The pressure force now uses only the pressure difference between its endpoints. Walking around any square returns to the starting pressure. On the [R296 alternating wave](DISK_SPOKES.md#one-square-proves-a-pressure-error), the false ±0.5 loop became exactly zero in all 28,968 core cells for both wave orientations. The irregular test gave a maximum of 5.68 × 10⁻¹⁶, below 10⁻⁹. Neither the pressure potential nor the kinetic potential produces appreciable circulation.

| Smooth comparison | R296 sampled tensor | R297 Cartesian edges |
|---|---:|---:|
| False growth | 384 | 176 |
| False decay | 436 | 300 |
| Wrong sign | 23.0% | 13.4% |
| Largest absolute pressure rate, s⁻¹ | 0.006615 | 2.80 × 10⁻¹⁴ |
| Largest absolute advection rate, s⁻¹ | 0.072186 | 0.021047 |
| Largest viscous error, s⁻¹ | 0.000149 | 0.0000348 |
| RMS total error, s⁻¹ | 0.024493 | 0.007785 |
| Largest total error, s⁻¹ | 0.065632 | 0.021065 |
| Cells with absolute error above 0.02 s⁻¹ | 1,284 | 24 |

For each cell, divide the counterclockwise integral of each acceleration by the initial circulation. The pressure and advection references are zero. For viscosity and the total, use the [Gaussian diffusion integral over the square](DISK_SPOKES.md#which-force-changes-the-sign). All 344 corrections were in previously wrong cells. No new sign errors appeared. All remaining wrong signs lie between radii 8.043 and 10.479 mm. The 0.02 s⁻¹ scale comes from the [comparison of time integrators](DISK_MASS_BALANCE.md). **That comparison is still unmeasured here.**

The old worst cell, 27695 at (9.84375, 3.59375) mm, illustrates the problem. Its reference rate is **+0.0191315 s⁻¹**. The new pressure rate is zero and viscosity gives +0.0191137 s⁻¹. Advection contributes −0.0210467 s⁻¹. The resulting **−0.0019330 s⁻¹** is much closer than the old −0.0465003 s⁻¹ but still predicts decay. Viscosity on its own gave the right sign in every cell.

## What passed and what remains open

The RMS radial acceleration on 57,896 original edges was **0.00026055 m/s²**, below 0.001. The maximum was 0.00103342 m/s² and 236 edge locations exceeded 0.001 individually. The prescribed criterion is an RMS. With pressure and advection alone, RMS was 0.00026055 radially and 0.00018809 in the stored components. With stress the latter rose to 0.00085165 because those components also sense tangential slowing. R296 measured 0.00070160 m/s² radial RMS on its original edges using full vectors. R297 reconstructs the transverse component as described below, so the radial diagnostics differ. The signed cell comparisons need no such reconstruction.

The largest linear-field error was 3.27 × 10⁻¹³. The relative rotational work defect was 1.59 × 10⁻¹⁸. The largest absolute acceleration component on the rigid-rotation core was 7.49 × 10⁻¹⁴ m/s² for both signs. These and the pressure and radial checks passed. The false signs limit how we can interpret a local change in vortex strength. We stopped here before the curved wall, archived compressible release or any time step. A water solver still needs conservative mass, momentum and total energy, the wall torque balance and the R292 release checks.

## Operator and checks chosen before the smooth comparison

Use only the original 225 × 225 Cartesian vertices, separated by h = 0.3125 mm. Scalars live on vertices. Horizontal edges carry u to the right and vertical edges carry v upwards, sampled at midpoints. Each is also the normal velocity on the perpendicular dual face. Write e = (u,v). Constant density ρ gives the kinetic inner product ρh² Σedges e·f per unit depth. Scalars use h² Σvertices and cell quantities use h² Σcells. Use the full square for algebraic identities with transposes over the finite lists of samples. Measure physical quantities only within 30 mm. There are 16 intervals between this radius and the nearest edge of the square, so no measured stencil uses its boundary.

Let G take the forward endpoint difference divided by h. Summing the two endpoint contributions of each edge gives D = −Gᵀ, the outward minus inward flux divided by h. For circulation take C e = (u_bottom + v_right − u_top − v_left)/h, so Γ = h² C e. Endpoint differences telescope, hence CG = 0. Use the nodal kinetic potential K = ¼ Σincident e². Counting each edge twice gives ρh² Σnodes K = ½ ρh² Σedges e².

Average opposing edges in each cell, A e = (U,V) = ((u_bottom + u_top)/2, (v_left + v_right)/2). Each cell returns half its load to each corresponding edge. With q = C e the acceleration terms are

```text
pressure       −G(p/ρ)
advection      −G K + R(q)e                 R(q)e = Aᵀ(q V, −q U)
stress          ν (4/3 G D e − Cᵀ C e)       ν = μ/ρ
```

The sign of R corresponds to moving (e·∇)e to the right of the velocity equation. At fixed q, R is skew since the two averaging maps are transposes and the cell rotation is skew. Every cell contributes q(UV − VU) = 0 to the rotational work. Moving the differences to their adjoints gives the instantaneous constant-mass power per depth

```text
ρh² Σedges e·a = h² Σnodes (p + ρ K) D e − μh² (4/3 Σnodes (D e)² + Σcells q²).
```

The viscous term equals ν times the five-point velocity Laplacian plus ν G D e / 3 on interior edges. This retains the same constant-viscosity stress convention as [R295](DISK_STAGGERED_RELEASE.md). The finite-square identity is a stencil test. Neither a circular wall nor a boundary energy flux is represented. Point samples of a smooth incompressible flow can have nonzero discrete divergence. Only the rotational part is required to do zero work for every input.

In rigid rotation e = Ω(−y,x), q = 2Ω and K = Ω²r²/2 exactly on the interior vertices. The two potentials each accelerate by −Ω² times the corresponding edge coordinate. The cell term returns twice the opposite acceleration. D e and stress vanish. Require linear gradient, divergence and curl errors and the dimensionless pressure loops below 10⁻⁹, normalized work defects below 10⁻¹³ and maximum rigid acceleration below 10⁻¹⁰ m/s². Test both rotation signs, the irregular R296 potential and both orientations of its alternating wave before the smooth comparison.

A single edge supplies one component. To take a radial dot product keep that component and average the four nearest perpendicular accelerations for the other. Use equal weights on the original edges with 0 < r ≤ 30 mm. Report the native components separately to expose cancellation. Apply the 0.001 m/s² ceiling to radial RMS. No interpolation enters the circulation rates. Retain the R296 quarter-peak mask and integrated diffusion rates. Count both directions of sign error and compare absolute errors to 0.02 s⁻¹ only for scale. The historical time-integrator gate requires two time-dependent solutions.

## Why an error can survive exact pressure cancellation

Taking the circulation of advection removes K too. The remaining curl is exactly the negative centered divergence of (q U, q V) on cell centers. For smooth circular flow (u,v) = (−y f(s), x f(s)), s = x²+y² and g = 2(f+s f′) is the true vorticity. The continuum divergence of g(u,v) vanishes. Primes below differentiate with respect to s. Expanding the discrete factors gives

```text
q = g + h² [f′/2 + s f″ + (x⁴+y⁴) f‴/3] + O(h⁴)
U = u − h² y (6 f′ + 4 y² f″)/8 + O(h⁴)
V = v + h² x (6 f′ + 4 x² f″)/8 + O(h⁴).
```

Combine the three errors from vorticity, transverse averaging and the centered derivative. The predicted fractional advection rate at (x,y) is

```text
h² x y (x²−y²) [4 f f‴/3 − (g f″)′ + 4 (g f)‴/3] / g + O(h⁴).
```

The angular factor is r⁴ sin(4θ)/4. It changes sign every 45° and vanishes on the axes and diagonals. For the Gaussian core, f = F φ(s/a²), F = Γ∞/(2πa²), φ(z) = ∫₀¹ exp(−tz) dt. Evaluate φ and its first three derivatives by integrating (−t)ⁿ exp(−tz). This prediction uses only the prescribed profile and grid spacing, with no fit to measured rates.

Across the 3,560 cells the leading term differs from measured advection by at most **0.0000396 s⁻¹**. The norm of the residual divided by the norm of measured advection is **0.209%**. Adding just this prediction to the integrated viscous reference reproduces the sign of the numerical total in every cell. An [independent series evaluation](../../tests/test_disk_circulation.py) checks the derivatives. This tests a prediction at one spacing. A convergence order still requires refinement.

## One next experiment

Test a single change to the interior advection calculation, preserving the skew return of forces. The aim is to remove the leading fourfold error **without using the analytic vortex in the operator**. Use true normal velocity averages over the dual faces. Thus a horizontal edge stores u averaged over a vertical segment of length h. Compare to the present midpoint calculation. Distinguish the resulting discrete circulation from the true line integral.

For a proposed stencil let δ² be the undivided second difference transverse to each velocity component. For u this acts in y and for v in x. Try

```text
B = A (I − δ²/6)
q* = C (I − δ²/12) e
(U*,V*) = B e
R* e = Bᵀ (q* V*, −q* U*).
```

The face mean adds h²/24 times the transverse second derivative and A adds h²/8. The first filter should remove their sum. The mean and the staggered difference in C each contribute h²/24, motivating the second filter. The transpose preserves zero rotational work. Taking C of the returned force should give the fourth-order centered divergence of the two products. Derive and independently verify these predictions first, including the effect of changing the stored velocity on the circulation denominator. Keep the original pressure, kinetic potential, stress and unfiltered loop diagnostic. A point-sampled control can separate the input change from the new stencil.

Repeat the linear, work, pressure, rigid and radial checks. Compare signed rates, initial circulation bias and sign errors on the original masks. Check the order of the advective curl on a finer smooth grid at matched physical locations. Stop at a failed prerequisite or after this static comparison for review. No release or time step is implied. [Current handoff](../../SESSION_HANDOFF.md#next-task)
