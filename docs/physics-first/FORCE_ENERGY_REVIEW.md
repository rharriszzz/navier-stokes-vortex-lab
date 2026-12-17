# Which kinetic energy belongs in the force?

**Wider literature review after scientific R299 · 17 December 2026 · Request R307**

**Keep the proposed split as a diagnostic. Change the test of compressible work.** A local, nonnegative way to distribute kinetic energy is useful for the water equation of state. The scalar whose gradient enters the force has a second obligation. It must account for the kinetic energy gained or lost when mass moves between cells. The papers closest to our problem derive the mass flux and the force potential from the **same energy**. That gives us a way to predict the sign of a defect before running the proposed test.

The [R299 counterexample](TILTED_SHEAR.md#a-counterexample-with-a-motionless-region) still applies with its stated assumptions. I found no paper that resolves the tilted-layer conflict while keeping the R298 face means, mass, filtered rotation, locality and kinetic sum all fixed. I also found no validation of this pair for liquid water. There are credible ways to change those assumptions.

**Reading route.** Start with [Korn’s theorem](#what-the-closest-theorem-says), then [the older numerical comparison](#three-independent-routes-to-the-same-check) and [the proposed sign test](#one-static-test-with-a-predicted-sign). The [wider evidence](#what-to-use-after-the-static-test) covers local conservation, real-fluid pressure, low Mach number vortices and the eventual ring experiment.

## What the closest theorem says

Peter Korn’s [arXiv preprint, version 4, revised 10 December 2026](https://arxiv.org/abs/2605.16554v4) addresses the vector-invariant form of compressible barotropic flow. It is the closest new lead. Its two principal energy results answer a different question from R299.

- [Theorem 2.4 and Remark 2.5, page 9](https://arxiv.org/pdf/2605.16554v4#page=9) give a counterexample for each permitted density interpolation. The C-grid theorem specifies three dimensions, a positive diagonal density-independent matrix used for volume flux, velocity inner product and kinetic energy, a continuity flux with face density depending only on density, an integration-by-parts identity and a particular local quadratic positivity condition. At sufficiently low Mach number, even initially uniform density and a small divergence bound allow a nonzero energy derivative. Reversing the velocity can give energy growth.
- [Definition 2.2 and equations (4)–(9), pages 6–7](https://arxiv.org/pdf/2605.16554v4#page=7) build a density-weighted alternative. Differentiation with respect to velocity gives the mass flux. Differentiation with respect to cell mass gives the specific kinetic contribution to the Bernoulli potential. The rotational coupling is skew in the corresponding weighted pairing. [Theorem 2.6 and its proof](https://arxiv.org/pdf/2605.16554v4#page=53) give the inviscid energy identity and, under the stated hypotheses, a balance with viscous dissipation.
- [R298](DISK_KINETIC.md#why-the-sums-agree) uses a **nondiagonal** polynomial in the curl operator on a two-dimensional square. Its stored face means, volume flux and velocity inner product play different roles. R299 asks for cancellation of a spatial force on arbitrary parallel layers at fixed density. Korn studies energy as density evolves. Neither theorem implies the other. The barotropic balance also leaves out the separate thermal energy, conduction and heat production needed for [our water model](PHYSICAL_MODEL.md).

A direct transplant would be risky. If W is diagonal with varying face densities and M couples neighboring edges, WM need not be symmetric. Differentiating ½eᵀWM e in e produces (WM + MW)e/2. Substituting WM e as the flux without checking that derivative can introduce a new inconsistency. This is a consequence of our matrix choice.

## Three independent routes to the same check

| Source and location | Finding relevant to the lab |
|---|---|
| [Gassmann and Herzog, 2008, pp. 1606–1608 and §6, especially Figs. 2–3](https://pure.mpg.de/rest/items/item_994156/component/file_994155/content#page=11) · [journal article](https://doi.org/10.1002/qj.297) | An unusually useful negative control. In a one-dimensional atmospheric test they exchange the time treatments of mass flux and specific kinetic energy between two compatible choices. The crossed variants lose energy conservation. One consistent variant still shows velocity noise. Compare crossed and matched formulas and inspect the field as well as the total. |
| [Bell, Peixoto and Thuburn, equations (54)–(56)](https://users.ime.usp.br/~pedrosp/papers/BellPeixotoThuburn-2016-QJRMS.pdf#page=6) · [original scope of our review](CIRCULATION_REVIEW.md) | Re-reading the modification matters. The layer averaging in the kinetic term also goes into the continuity flux. Their linear stability results depend on the coordinate and shallow-water model. The transferable check is whether a changed kinetic gradient still has the right companion transport. |
| [Eldred and Randall, 2017, equations (39)–(41)](https://gmd.copernicus.org/articles/10/791/2017/gmd-10-791-2017.pdf#page=6) · [Eldred and Bauer, §5.1](https://arxiv.org/pdf/2210.07476#page=20) | In a shallow-water discretization, differentiating the discrete energy determines both Bernoulli potential and flux. The latter paper distinguishes geometric maps from topological differences. For our square grid keep the exact closed pressure loop, then test the separate metric and product choices. |

The same principle reaches beyond shallow water. [Ricardo, Lee and Duru, §1.2, equations (16)–(18), and §4](https://arxiv.org/pdf/2305.12343#page=5) show the mass, velocity and thermal derivatives for compressible atmospheric Euler. Their numerical results distinguish the space discretization from time-splitting errors. [Gawlik and Gay-Balmaz, Proposition 3.2](https://arxiv.org/pdf/2211.08745#page=20) give a fully discrete balance for viscous heat-conducting fluids, with mass conservation and a cellwise entropy condition. These are different finite element models. Their separate mechanical and heat budgets are useful checks for the later water formulation.

## What follows for R299

The following argument and sign test are specific to this project. They use the papers’ derivative principle and the [R299 result](TILTED_SHEAR.md#what-the-energy-sum-requires). They have not been tested numerically here.

Let r be the **density in each control volume centered at a grid vertex**, e the stored edge velocities, and T(r,e) the integrated discrete kinetic energy per unit depth on the unit periodic square. Include h² in T. Use velocity and density as independent variables for this calculation. Define

```text
F = (∂T/∂e)/h²                   K_ρ = (∂T/∂r)/h²
T(ρ 1,e) = ρ h² eᵀM e/2          for every nearby uniform density ρ.
```

Differentiating along the uniform density direction gives **Σ K_ρ = eᵀM e/2**. Differentiating in velocity there gives F = ρ M e. R298 has M G = G and D = −Gᵀ, so D M = D. Choose ṙ = −D F for this test. Then ṙ = −ρ D e at this instant. The face flux F can differ from ρe by a divergence-free field. The instantaneous calculation cannot select between these fluxes for transport at varying density.

The R299 sum survives density weighting. A differentiable density weighting with that uniform limit still requires the R299 sum for its density derivative. If K_ρ is local, zero on a motionless neighborhood, and used unchanged as the force potential, the motionless-region contradiction survives. A different redistribution of the energy values alone cannot fix it. Changing the rotation, the uniform-density kinetic norm, locality or the equations being paired may change the conclusion.

**Specify the extension before measuring work.** For the first diagnostic take T(r,e) = h² Σ rᵢ K_E,i(e), where K_E distributes the positive terms of the R298 norm. Then K_ρ = K_E. With some other density dependence, K_ρ must be derived again. Storing momentum as the independent variable changes the derivative as well.

At an instant of uniform pressure and density, isolate inviscid advection with M ė = R − G K_F and eᵀR = 0. Keep the continuity tendency even though the starting density is uniform. The chain rule gives

```text
Ṫ = h² (Fᵀė + K_ρᵀṙ)
   = ρ h² Σ (K_F − K_ρ) D e  = W(e).
```

Uniform pressure contributes zero integrated work on this periodic grid. This is an instantaneous test of the proposed kinetic and continuity terms. It cannot establish a local conservative total-energy law. If an implementation freezes r when differentiating, it loses the entire second term.

## One static test with a predicted sign

Keep the [R299 proposed force and nonnegative energy comparison](TILTED_SHEAR.md#one-next-test). Add the following controlled challenge to its work measurement. Use the dimensionless unit square, both flow directions, the original R298 tolerances and the single and mixed tilted profiles. Preserve the earlier negative controls. Derive the mixed-difference coefficient before measuring anything.

1. Verify K_E ≥ 0 and its sum, the original affine, pressure, work and rigid controls, exact axial cancellation, and the signed pre-projection force and curl under refinement. Distinguish the original rotational and work identities from the new compatibility question. Stop at a failed prerequisite.
2. Use the exact face means of the mixed tilted shear e₀. Confirm D e₀ is zero to roundoff. Put Δ₀ = K_F(e₀) − K_ρ(e₀), g = G Δ₀ and η = √(h² gᵀg). Report η and both potentials. If η is indistinguishable from zero, do not normalize. Report that the probe is insensitive on this field.
3. Hold w = −g/η **fixed**. Evaluate both e₀ + εw and e₀ − εw with the potentials and rotation recomputed at each input. The direction w has unit RMS and zero discrete curl. Its divergence probes the missing work without changing the initial discrete vorticity. The precise signed prediction follows from D = −Gᵀ and D e₀ = 0.

```text
dW(e₀ + εw)/dε at ε=0 = ρ h² Δ₀ᵀ D w = −ρ h² gᵀw = +ρ η.
```

4. Compare the centered slope to +ρη under amplitude halving. For quadratic potentials W has degree at most three. A nonzero cubic term makes the slope error fall fourfold with each halving until roundoff dominates. Use the even part as a separate diagnostic. For an independent check compute ṙ from continuity and ė from the actual load and mass solve, then differentiate the **scalar** T(r ± τṙ, e ± τė) by centered differences with τ refinement. Keep both tendencies fixed during that difference. Use a positive-density range. These are directional evaluations, with no trajectory or time advance.
5. Include a matched control K_F = K_ρ, with the same input perturbations as the split case. Its work should close to roundoff. Report its shear error too. A nonzero slope for the split case is evidence of direct incompatibility under the stated assumptions. An incorrect sign or a failed matched control requires debugging. Stop after the comparison. Do not move the residual into heat without a derivation.

This choice also maximizes the magnitude of the first-order signal among unit RMS disturbances, by Cauchy–Schwarz. The derivative of Δ makes no contribution to this slope because it multiplies D e₀. Thus a nonconstant mismatch on even one exactly divergence-free shear implies there are arbitrarily nearby velocity fields of either work sign. The sign test is deliberately sensitive to the proposed mismatch. It does not estimate how frequently those fields occur in a tank.

[Active handoff](../../SESSION_HANDOFF.md#next-task) · [R298 measurements](r298/controls.json) · [R299 checks](r299/REPLAY.md)

## What to use after the static test

These are separate leads for later decisions. None changes the stop at the signed work comparison. Section and page references below identify the material checked. Unversioned arXiv links may lead to later revisions.

### If the separated formulas fail the work test

| Evidence | Useful next question |
|---|---|
| [Herbin, Latché, Minjeaud and Therme, Lemmas 5.1 and 8.2](https://arxiv.org/pdf/1910.03998#page=15) · [Mathematics of Computation](https://doi.org/10.1090/mcom/3575) | They derive a dual-volume kinetic balance, transfer it to the primary cells and account for a residual in the internal-energy equation. Can we reconstruct a face-by-face energy flux and distinguish a divergence from a source? Their correction has a derivation tied to their scheme. It gives no license to turn a sign-changing defect into viscous heat. |
| [Coppola and Veldman, JCP 2023](https://doi.org/10.1016/j.jcp.2022.111879) · [Appendix A, especially Lemma A.1](https://arxiv.org/pdf/2208.14067#page=34) | They relate matrix conservation conditions to a local flux form for Cartesian transport operators. Try deriving an explicit flux for each primitive load before mass inversion. Their cell-centered framework requires a new argument for the staggered graph and the inverse of M. A flux difference and a vertex potential with a prescribed sum are distinct objects. |
| [van ’t Hof and Vuik, 2019](https://arxiv.org/abs/1901.02264) · [Olshanskii and Rebholz, 2023](https://arxiv.org/abs/2309.05585) | The first paper constructs symmetry-preserving staggered operators on curvilinear grids and leaves boundaries and time integration open. The second studies local linear and angular momentum balances in incompressible Galerkin flow. Use the balances as independent diagnostics for a later wall design, including the [R296 torque problem](DISK_SPOKES.md). |

A useful fallback is already in the repository. In [R294](VISCOUS_WATER_2D.md) the momentum transport uses a shared mass flux on dual faces, and the energy calculation includes the work of the same stresses. If the present rotational route fails, compare its signed residual with that flux formulation on identical inputs before selecting a new solver. The earlier transverse wave does not establish oblique accuracy.

### Pressure, sound and heat in water

A uniform-velocity density wave, a constant-pressure shear and a rotating pressure equilibrium are three different tests. The last requires a **nonzero** pressure gradient. A method that preserves a transported contact can still accelerate a tilted shear or misbalance the disk.

- **Pressure equilibrium.** [DeGrendele et al., sections on exact and approximate schemes](https://arxiv.org/pdf/2512.04450) and the [NASA Ames seminar record](https://www.nas.nasa.gov/pubs/ams/2025/12-18-25.html) distinguish spatially exact pressure equilibrium from a high-order approximation for general equations of state. [Coppola, Aiello and De Michele, equations (26)–(27) and conclusions](https://arxiv.org/pdf/2605.03617#page=8) discuss trouble with nearly uniform states and some thermodynamic derivatives. [Chan et al., §4](https://arxiv.org/html/2608.14506v1#S4) give a further flux construction for non-ideal equations of state. If adapting one, test equal states and vanishing jumps from both directions before finite jumps. Small water signals make cancellation especially consequential.
- **Entropy.** [Aiello, De Michele and Coppola, §8](https://arxiv.org/pdf/2408.01235#page=15) discuss a kinetic-energy-preserving entropy-conserving construction for arbitrary equations of state and difficulties at certain uniform states. Real-gas demonstrations do not establish accuracy for our water closure. Use [IAPWS-95, Tables 6 and 7](https://iapws.org/public/documents/k3PSK/IAPWS95-2018.pdf) for Helmholtz derivatives and thermodynamic reference values. Keep [R293’s incremental water tests](LIQUID_IMEX.md) for the small differences that matter here.
- **Perturbations.** [Ranocha and Gassner](https://arxiv.org/pdf/2009.13139) show why pressure equilibrium alone leaves local linear stability open for their density wave. [Bercik and Zingg, 8 December 2026, Definition 4 and Theorem 1](https://arxiv.org/pdf/2612.13441#page=18) identify a sufficient acoustic-energy condition for the linearization of a periodic one-dimensional Euler flux-differencing scheme. Their discussion on page 24 distinguishes sufficiency from necessity. For a later water test, measure a small perturbation about a transported state with the liquid thermodynamic derivatives. Keep the original [10 Pa and 100 Pa controls](ACOUSTIC_100PA.md). The gas norm cannot simply be copied.
- **Large steps.** [Orlando and Bonaventura, JCP 2025](https://doi.org/10.1016/j.jcp.2025.113889) analyze implicit-explicit time integration at low Mach number with a general equation of state and demonstrate stiffened and cubic gas examples. Their [§5.5, Figure 13 and Table 8](https://arxiv.org/pdf/2402.09252#page=31) provide a specific water comparison. The Gresho vortex at Mach 10⁻⁴ retained 0.999977 of its initial kinetic energy after three turns with a stiffened-gas fit to water. This is a useful benchmark for rotational damping. It gives no local vorticity-error bound or IAPWS-95 validation. Asymptotic behavior at low Mach number does not quantify the phase or amplitude of a resolved sound wave. Retain the [separate slow-time and acoustic checks](WATER_SLOW_TIME.md).

### How to challenge a future vortex result

| Source | Consequence for the disk |
|---|---|
| [Barsukow, §5.1](https://arxiv.org/pdf/2103.02621#page=20) · [Bernardelli, Gaburro and Dumbser, revised 6 November 2026, §§4.1, 4.3](https://arxiv.org/pdf/2604.21906#page=28) | Both use a stationary Gresho vortex. The latter shows velocity, pressure and kinetic energy at Mach 10⁻⁵ on triangles and also uses the Taylor–Green vortex. Add an independent stationary swirl when the operator is ready. Separate Gresho’s derivative jumps from the smooth Gaussian convergence study. Their weakly compressible example does not use our thermal water model. |
| [Gauger, Linke and Schroeder, §6](https://arxiv.org/pdf/1808.10711#page=21) · [Berberich, Chandrashekar and Klingenberg, Theorem 4.1](https://arxiv.org/pdf/1903.05154#page=6) | Translating a Gresho vortex challenges pressure robustness. Preserving a supplied target equilibrium is also possible by evolving deviations. A supplied-target calculation can isolate startup error. It would be circular evidence for discovering the untuned force of that same vortex. Keep the pre-projection vector and use a displaced or translated case. |
| [Lapolli, Peixoto and Korn, operator and stability comparisons](https://arxiv.org/pdf/2309.12832#page=31) · [Dumbser et al., §4.1 and the algorithm before it](https://arxiv.org/pdf/2609.25935#page=18) | Mesh choice and kinetic-energy reconstruction deserve independent checks. In the latter continuum model the curl constraints apply to distortion and thermal impulse under specific source conditions. They do not imply accurate velocity curl for R297. Retain the [signed 3,560-cell map](DISK_CIRCULATION.md) and the [rotated perturbation](CIRCULATION_REVIEW.md#what-a-later-vortex-comparison-would-need). |
| [Gao, Pan, Xin and Zhao, 9 December 2026, problem (1.1) and Theorem 1.1](https://arxiv.org/pdf/2612.14555#page=2) | A heat-conducting ideal gas in a driven disk has a steady rotating interior selected together with a viscous and thermal wall layer. It is a useful reminder to specify wall temperature, velocity and total mass together. The unsteady liquid release with a stationary wall is a separate problem. |

### The physical question beyond the disk

The ultimate question is how tightly water can concentrate vorticity. Numerical diagnostics can change the physical conclusion.

- [Yao and Hussain, JFM 2020, abstract](https://doi.org/10.1017/jfm.2020.58) report flattening, stripping and bridge formation in direct simulations of approaching slender rings. [Moffatt and Kimura, Part 3, discussion after (1.2)](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/towards-a-finitetime-singularity-of-the-navierstokes-equations-part-3-maximal-vorticity-amplification/EB8BDB2188734A7FF788E44C1BD7ACD3) describe where the earlier scale separation fails. Retain [whole-section area and fixed-circulation radii](CONCENTRATION_AND_WATER_STEP.md) alongside peak vorticity and core aspect ratio.
- [Harikrishnan, Lopez and Dubrulle, JFM](https://doi.org/10.1017/jfm.2025.10900) use a sparse logarithmic Fourier lattice to study oblique reconnection. [Harikrishnan et al., October 2026, §2.2](https://arxiv.org/html/2610.14316v1#S2.SS2) propose tracking enstrophy transfer relative to local reconnection planes. One later diagnostic would separate motion or tilting of the core from transfer into bridges. A sparse lattice and a turbulent experiment have different evidential limits from a resolved water-ring pair.
- [McKeown et al., Figures 4–6](https://arxiv.org/pdf/1802.09973#page=6) compare head-on ring collisions in a water tank with a computation that follows both dye and vorticity. A flattened sheet can split into daughter filaments or curl back up. Track the circulation of each daughter and their sum before interpreting a smaller visible structure as concentration of the original ring. The dye and vorticity have different diffusivities in the experiment.
- [Huttunen, Bessa and Backholm, water-drop experiments](https://arxiv.org/pdf/2607.07214#page=3) show that formation timing changes ring interaction and describe the limits of planar particle-image velocimetry. Record the timing and initial geometry of each ring separately. Their capillary-wave mechanism and timing thresholds belong to the drop apparatus.
- Rechecking the [earlier hydrofoil lead](INDEPENDENT_REVIEW.md) adds a control on interpretation. [Knister, Ganesh and Ceccio](https://doi.org/10.1017/jfm.2026.11120) measured the dynamics of two unequal trailing vortices. [Knister and Ceccio, Figure 3 and conclusions](https://doi.org/10.1017/jfm.2026.11441) link the inferred pressure reduction to secondary-core narrowing and show that the available bubble nuclei can change even with the same sealed water. Save the pressure history, residence time at low pressure and local core geometry together. Retain the [single-phase stop rule](PHYSICAL_MODEL.md). Its pressure threshold cannot predict a bubble count.

### A check on the mathematical claim

I revisited the unforced incompressible claim in the [earlier review](INDEPENDENT_REVIEW.md). The [authors’ repository description](https://github.com/tristanbuckmaster/navier-stokes/blob/ad53419de079eb8f95f60313473374624a348546/README.md) says the formalization omits the numerical certificate and the interval computation checking it. This describes the scope of that repository. I have not established whether every required artifact is available elsewhere. The [Clay Mathematics Institute’s 4 December update](https://www.claymath.org/news/millennium-prize-problems-update/) describes ongoing scrutiny. I draw no conclusion here about the proof. Even a confirmed mathematical result for that model would leave the water pressure, temperature, phase and preparation questions open.

## Search scope and limits

This review cites 25 distinct arXiv papers as well as journal articles, measurements, standards and project updates. On 17 December 2026 I used arXiv literature and web searches, publisher articles, author manuscripts, Max Planck, NASA Ames, Copernicus, IAPWS and the earlier [R301 source trail](CIRCULATION_REVIEW.md). I looked specifically for recent revisions and contrary examples, as well as older work behind the C-grid constructions.

Search families included “vector invariant” with “density weighted”, “Bernoulli” and “mass flux”, “Hollingsworth” with “kinetic energy gradient”, staggered dual-cell work and local total-energy conservation, discrete Hamiltonians and variational derivatives, oblique stationary shear, low Mach and moving Gresho vortices, real-fluid pressure equilibrium and acoustic energy, heat-conducting rotating disks and oblique ring reconnection. I checked selected equations, theorem statements, experiments and conclusions, with abstract-only evidence labeled where used. The search is selective. I did not enumerate every citation, independently verify the proofs or reproduce external results. No new solver run, numerical experiment or model change accompanied this review.
