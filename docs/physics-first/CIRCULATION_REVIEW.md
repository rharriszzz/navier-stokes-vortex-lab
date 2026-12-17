# A sideways force that passes the vortex checks

**Literature review after R297 · 17 December 2026 · Request R301**

**Change the next experiment.** Before testing a new vortex calculation, test parallel layers of water sliding past each other. Each layer moves straight ahead. In the inviscid, constant-pressure test there should be no acceleration in either direction. The proposed R297 filter with the old kinetic potential pushes the layers sideways. The force has zero curl and does zero work, so two of our best checks would miss it.

This is an algebraic result about the **proposed** modification. The [published R297 calculation](DISK_CIRCULATION.md) uses the original averaging rule and passes this shear identity. Its 476 false signs in the rotating test and the [R295](DISK_STAGGERED_RELEASE.md) and [R296](DISK_SPOKES.md) failures stand. No new flow simulation was run.

## Which evidence changed the plan?

The closest precedent is Robert Sadourny’s [1975 paper, p. 683, equation (3)](https://www.coaps.fsu.edu/pub/eric_back/OCP5930/Papers/DynamicsFD-SWE.JAS32.i1520-0469-32-4-680.pdf#page=4). Set the layer thickness constant, remove planetary rotation and use equal spacings. The thickness factors cancel between potential vorticity and mass transport. Average the perpendicular velocity to the vorticity location, multiply there, then average back to the velocity location. That is the interior rotational coupling used in R297. Equation (4) changes the averaging and preserves a different integral. The analogy concerns this spatial term. The paper treats shallow water, while the project ultimately needs liquid water with variable density, stress and total energy.

**The decisive warning comes from the kinetic term.** In [Suarez and Takacs, ARIES/GEOS version 2, §6.5.4](https://ntrs.nasa.gov/api/citations/19950018346/downloads/19950018346.pdf#page=40), the authors reduce the problem to flow in one direction that varies across it. A mismatch between the kinetic-energy gradient and the rotational force supplies spurious momentum. They change the kinetic term to recover cancellation in a linearization about uniform flow. [Bell, Peixoto and Thuburn](https://doi.org/10.1002/qj.2950) analyze how this mismatch can lead to instability in particular stratified models, and how the result depends on the coordinates. Their work suggests a test for us. Our static calculation establishes a force defect only. It cannot establish a growing instability in liquid water.

| Question | What the literature supports | Consequence here |
|---|---|---|
| Is it worth keeping the transpose in the force calculation? | [Verstappen and Veldman, §2](https://pure.rug.nl/ws/files/3005906/2003JCompPhysVerstappen.pdf) preserve the symmetries of convection and diffusion in incompressible flow. [Palha and Gerritsma](https://arxiv.org/abs/1604.00257) treat conservation of energy, enstrophy and vorticity explicitly in two dimensions. | Retain skew symmetry and the pressure-work identity. Test the local vector force independently. A small global energy error leaves room for a wrong local vorticity rate. |
| Does a fourth-order curl imply fourth-order momentum? | [Abramopoulos (1991)](https://www.giss.nasa.gov/pubs/abs/ab01000b.html) gives a C-grid example with fourth-order accuracy in the nondivergent limit and second order in general. | Measure the curl, the force itself and the initial circulation separately. A pressure or kinetic gradient drops out of the curl identically. |
| Can the same number stand for a point velocity, a face flux and a line integral? | [McCorquodale and Colella, equations (17)–(20)](https://msp.org/camcos/2011/6-1/camcos-v6-n1-p01-s.pdf#page=5) convert between face averages and point values when evaluating nonlinear fluxes. [Beltman, Anthonissen and Koren, §§2.1–2.2](https://ir.cwi.nl/pub/29295/29295.pdf) distinguish integration through a face from integration along an edge and construct a metric map between representations. | A vertical average of u is a natural flux through a vertical face. The circulation on the horizontal edge samples u in a different direction. Compare both against independent integrals. |
| Will a square-grid success transfer to the curved mesh? | [Zhang, Schmidt and Perot](https://www.ecs.umass.edu/tcfd/files/2021/03/USM_3D.pdf) obtain conservation in a rotational discretization while reporting different spatial orders on regular and irregular meshes. | Keep the wall and the R296 torque defect separate. A Cartesian result cannot qualify the disk boundary. |

This is a targeted review of the immediate spatial error. The filters and calculations below are our own proposals. None of these papers validates them for the archived water release.

## What ai-works added

I checked the [calendar index](https://github.com/rharriszzz/ai-works/blob/2cf154509946136c036719da050e55baee51e6c9/data/digest.json), dated reports and recovered history on main at 2cf1545, then returned to the underlying papers. Three leads affect experimental design.

- **Hold the input fixed.** The [December 15 report](https://github.com/rharriszzz/ai-works/blob/2cf154509946136c036719da050e55baee51e6c9/reports/late-2026-12-15.md) points to [Litvinov et al., Table 1](https://arxiv.org/html/2612.20283v1). This preprint challenges a flow-control comparison after matching the upstream forcing. We need no verdict on that dispute to apply the lesson. Compare old and new operators on identical arrays before attributing any improvement to the filters.
- **Move the flow relative to the grid.** The [December 16 digest](https://github.com/rharriszzz/ai-works/blob/2cf154509946136c036719da050e55baee51e6c9/reports/digest-2026-12-16.md) suggests rotating a perturbation. [He, Deguchi and Blackburn, text following Figure 2](https://arxiv.org/html/2612.24371v1#S0.F2) actually report applying azimuthal shifts to their velocity fields and retaining their conclusion. For our circular vortex, rotating the unperturbed input changes nothing. We need a known directional signal.
- **Measure the mode as well as its size.** The [December 17 digest](https://github.com/rharriszzz/ai-works/blob/2cf154509946136c036719da050e55baee51e6c9/reports/digest-2026-12-17.md) led to [Furusawa’s polar-jet preprint](https://arxiv.org/abs/2612.26100). The selected angular mode varies with the jet and vortex parameters. Here the specific prediction comes from R297’s grid calculation. Measure both the sine and cosine coefficients at mode four. The planetary mechanism is unrelated to this water test.

Two other leads fall outside this decision. [Kerr’s trefoil calculation](https://arxiv.org/abs/2610.05408) concerns three-dimensional decaying turbulence in a periodic domain. [Huang and Meng](https://arxiv.org/abs/2612.21301) impose radial data and a special relation between density-dependent viscosities. Neither tests advection of this smooth azimuthal water velocity. The preprints supplied leads and experimental controls. I did not replicate their results.

## An exact check on the proposed filter

Take the interior flow (u(y), 0) with constant pressure and density. Switch viscosity off to isolate advection. Let wⱼ be the horizontal velocity averaged across the vertical face of length h centered at yⱼ. Write Δ²wⱼ = wⱼ₋₁ − 2wⱼ + wⱼ₊₁. For the [proposed R297 filters](DISK_CIRCULATION.md#one-next-experiment) define P = I − Δ²/12 and Q = I − Δ²/6. P acts before curl and Q before the average to the cell center. The transpose that returns the vertical force acts in x, where everything is constant.

At the vertical velocity point midway between rows j and j+1, the proposed transverse acceleration is

```text
h aᵧ = [(Pw)ⱼ₊₁ − (Pw)ⱼ] [(Qw)ⱼ₊₁ + (Qw)ⱼ]/2 − (Kⱼ₊₁ − Kⱼ)
Kⱼ = wⱼ²/2.
```

With P = Q = I the first product is a difference of squares and cancels exactly for every profile. For a quadratic u(y) = A + b y + c y², the true face average is u(yⱼ) + c h²/12. At the midpoint Y the filtered product divided by h is u(Y) u′(Y). The old potential difference divided by h is [u(Y) + c h²/3] u′(Y). The resulting acceleration is

**aᵧ = −c h² u′(Y)/3.**

For a dimensionless example set h = 1, u = y² and take rows 0 and 1. Their face means are 1/12 and 13/12. The rotation term gives +1/4 and the potential contributes −7/12, leaving **−1/3** instead of zero. The force points across the flow and varies only in y. Its work and curl both vanish. Pressure projection could mask this error, so measure the force before any projection.

## Why changing one potential is insufficient

For three successive row values a, b, c, the following local scalar cancels the filtered product exactly for arbitrary shear. The letters here denote samples.

```text
Kₛ(a,b,c) = [a² + 106 b² + c² − 22 b(a+c) + 8 ac]/144.
```

Expanding Kₛ(b,c,d) − Kₛ(a,b,c) gives (a − 15b + 15c − d)(−a + 7b + 7c − d)/144, precisely the product above. But summing over periodic rows gives

```text
Σⱼ Kₛ − ½ Σⱼ wⱼ² = Σⱼ (wⱼ₊₁ − wⱼ)²/24 + Σⱼ (Δ²wⱼ)²/36.
```

The right side is positive for every nonconstant periodic shear. A single unit entry surrounded by zeros gives 3/4 instead of 1/2. A spatially constant adjustment can restore a sum on a chosen domain, but would require knowing the whole field. This conflicts with interpreting that same local potential as the old kinetic-energy density. It does **not** prove an energy drift at constant density, where the gradient does no global work on a divergence-free velocity. There is a separate local warning. For (a,b,c) = (1,0,−1), Kₛ is −1/24. Treat it as a force potential only. Using it directly as a physical kinetic-energy density in an equation of state would be inappropriate. A future conservative water formulation needs a separate, nonnegative energy reconstruction and a consistent work budget.

I checked the quadratic calculation with exact rational arithmetic at seven locations, three spacings and three profiles. I also checked the local difference and periodic sum identities for all 625 quadruples over {−2,−1,0,1,2}. The polynomial expansions establish the identities beyond those samples.

## Revised next experiment

**Test one compatible pair of force and kinetic energy on a periodic Cartesian grid, then stop for review.** The old proposal is the negative control. The new question is whether the exact shear cancellation can coexist with the work identity and a credible measure of the kinetic energy of water. Keep the geometry simple enough to test the algebra without a wall solver.

1. **Reproduce the discrepancy first.** Use exact face averages and the same arrays for both operators. Recover the unfiltered zero and the filtered −1/3 in the example above. Check both coordinate directions, reversed profiles, a constant offset, and a periodic nonuniform row profile. Require cancellation to roundoff for the corrected pair. Measure the full vector before projection. Include a periodic check with enough rows to keep distinct stencil locations separate. Keep the R297 linear, pressure-loop, rigid and work checks on their original interior or algebraic domains. A linear rigid rotation cannot be made periodic by wrapping its edges.
2. **Check one specific mass matrix.** Let C be the R297 curl per area, G the endpoint gradient, D = −Gᵀ, L = h² CᵀC and M = I + L/12 + L²/18. Omit the common ρh² factor. For parallel layers, L reduces on the moving component to −Δ². Thus ½ eᵀM e gives precisely the sum derived above. M is positive definite, and CG = 0 gives MG = G. Try the constant-density inviscid equation M ė = −G(p/ρ + K) + R*e, with the [R297 filtered rotational load](DISK_CIRCULATION.md#one-next-experiment). The transpose in R* gives zero rotational work. Verify that the actual pressure acceleration is still −G(p/ρ) and that the full work is h² Σ (p + ρK) D e. Check the equations against small independent matrix calculations.
3. **Make K local and check what it measures.** Begin with Kₛ on transverse triples of each component, averaging its two incident values per component onto each vertex. For general fields its sum must account for the cross terms in C. One construction adds the local difference between the squared curl and the sum of the two squared transverse derivatives, weighted by h²/24, sharing each cell equally among its corners. Also add the difference between the squared components of Le and the squared transverse second differences of e, weighted by 1/36, sharing each edge equally between its endpoints. Both additions vanish on pure shear. Verify Σ K = ½ eᵀM e, inspect local values, and test rigid balance. Compare the summed energy to direct quadrature for smooth axial and oblique divergence-free waves under refinement. The mass matrix is a hypothesis. Matching a shear sum alone gives no guarantee of physical accuracy in two dimensions.
4. **Stop at a failed identity or after this compatibility test.** Record any cost of applying M⁻¹ and distinguish the curl of a load from the curl of the acceleration after inversion. Retain the R297 tolerances of 10⁻⁹ for linear and pressure-loop checks, 10⁻¹³ for relative work and 10⁻¹⁰ m/s² for rigid acceleration. No tuning, curved wall, archived water release or time advance is part of this step.

### What a later vortex comparison would need

If the pair survives review, separate **input sampling** (midpoint or exact face mean) from **force calculation** (R297 or the candidate) in all four combinations. Use the same continuous vortex and the same cell positions. Compare the signed circulation numerator and initial circulation separately to high-accuracy line integrals. Use matched physical locations across at least three spacings for convergence. Keep the original 0.3125 mm, 30 mm radial mask, 0.001 m/s² RMS check and 3,560-cell sign map. Report all signed terms and the 0.02 s⁻¹ scale separately from time integration.

A useful rotation control is to add a small, known potential velocity ∇Φ to the smooth swirl, with Φ = ε U R (r/R)⁴ cos[4(θ−α)]/4 on the interior patch. This harmonic polynomial adds neither divergence nor vorticity. For the Gaussian ω proportional to exp(−r²/a²), the exact additional pointwise advective rate −∇Φ·∇ω/ω is 2 ε U r⁴ cos[4(θ−α)]/(R³ a²). Use its vorticity-weighted cell integrals. Rotating α by 45° reverses the imposed signal and leaves the unperturbed grid error fixed. Check the half-difference against the known signal and the half-sum against the unperturbed run, allowing for terms even in ε. This is a manufactured instantaneous control. It supplies no evidence of a physical instability.

[Active handoff](../../SESSION_HANDOFF.md#next-task) · [Published R297 fields and replay](r297/REPLAY.md)
