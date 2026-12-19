# Can four neighboring cells explain the false pressure force?

**Scientific R335 · Request R358 · 19 December 2026**

**Yes, on this translating water wave.** The pressure in the water is uniform. Treating each square as one uniform state nevertheless gave **1.17008 m/s²** of false acceleration on the finest grid. Estimating the variation within each square from its four neighbors brought that down to **0.000792 m/s² RMS**, a **99.93% reduction**. The estimate used only stored density and internal energy means and the water equation of state.

The test also explains how the error changes with cell size. **Halving the cell width reduced the remaining acceleration about sixteenfold** at both refinements. The original error fell about fourfold. The neighbors account for the leading error from treating a nonuniform cell as uniform.

![The original RMS acceleration falls roughly fourfold on each refinement and the residual falls sixteenfold. On the finest grid the two signed vertical contributions nearly cancel. The remaining peak is about one millimetre per second squared.](r335/pressure.png)

[Plan](r335/PLAN.md) · [Signed profiles](r335/phases.csv) · [Controls](r335/controls.json) · [Tables and replay](r335/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## What happens at one cell

At x = 1.25 cm on the bottom row of the 256² grid, the pressure from the [uniform cell](WATER_FORCE.md) is **5.74834 Pa too low**. Variation across the horizontal pair of neighbors accounts for 1.14928 Pa and the vertical pair for 4.59439 Pa. Adding the two contributions leaves a deficit of 0.00468 Pa. The temperature wave varies twice as quickly per metre vertically, so its squared gradient contributes about four times as much there.

At the right face of that cell the uniform reading would accelerate water to the right at 0.731990 m/s². The neighbor estimate contributes 0.731498 m/s² to the left, leaving **0.000492 m/s² to the right**. There is no physical acceleration in either direction.

## What remains across the square

The acceleration columns give root mean square (RMS) values in m/s². We added the pressure fields with their signs and differenced them at each face before computing RMS. The last two columns measure the remaining false turning of the water.

| Cells | Uniform cell | Estimate alone | Remaining | Remaining fraction | Circulation rate (m²/s²) | Curl (s⁻²) |
|---:|---:|---:|---:|---:|---:|---:|
| 64² | 18.553790 | 18.353845 | 0.199988 | 1.078% | 5.77432 × 10⁻¹¹ | 2.36516 × 10⁻⁵ |
| 128² | 4.671912 | 4.659279 | 0.012636 | 0.2705% | 2.28452 × 10⁻¹³ | 3.74295 × 10⁻⁷ |
| 256² | 1.170078 | 1.169286 | 0.000792 | 0.06768% | 8.95235 × 10⁻¹⁶ | 5.86702 × 10⁻⁹ |

**The two accelerations opposed each other on all 510 resolved faces of the finest grid.** In two places the estimate slightly overshot. On the y face joining phases 64 and 66 the original acceleration was 0.0246834 m/s² downward. The estimate contributed 0.0246952 m/s² upward, leaving 0.00001184 m/s² upward. The reflected face at phase 190 did the opposite. Two other faces joined symmetric cells, giving no resolved acceleration. Counts use one copy of each phase on each face grid.

**The false turning also shrank.** On 256² cells the curl fell from 8.67483 × 10⁻⁶ to 5.86702 × 10⁻⁹ s⁻² RMS. The estimate opposed the original circulation rate on all 256 loops. Two residual loop signs reversed relative to the original and four fell below resolution. Both signs of the original error are unphysical here.

On the last refinement the remaining pressure, force and acceleration fell at orders 3.998, 3.996 and 3.996 respectively. Curl fell at order 5.995 and circulation rate at 7.995. Both refinements met the [predictions fixed before measurement](r335/PLAN.md#predictions-before-measurement). The largest remaining pressure deficit was 0.00883 Pa, down from 11.76 Pa.

## What the four neighbors tell us

The water moves at 62.5 mm/s to the right and 31.25 mm/s upward through a periodic square 10 cm across. At this instant its temperature is 293.15 + 2 cos θ K with θ = 2π(x + 2y)/(0.10 m). Pressure is 101325 Pa everywhere. With no viscosity or heat exchange there is no physical force to accelerate this wave.

A square of width h holds two means, density R in kg/m³ and internal energy density J in J/m³ relative to a fixed energy datum e₀. Uniform velocity **w** makes the mean kinetic energy density exactly R|**w**|²/2. We subtract that amount from the shifted total energy. The [full liquid calculation](WATER_AVERAGES.md) solves for temperature at density R and specific energy e₀ + J/R. It gives the pressure of a uniform cell with the correct mass and energy.

Let u be the local pair of density and shifted internal energy density, U its mean and δ = u − U. Expand p(U + δ) about U. The first derivative contributes zero on averaging because ⟨δ⟩ = 0. A centered square has ⟨x²⟩ = ⟨y²⟩ = h²/12 and ⟨xy⟩ = 0 in local coordinates. Odd spatial terms cancel. For a smooth field this gives

    ⟨δ δᵀ⟩ = h²/12 Σᵢ (∂ᵢu)(∂ᵢu)ᵀ + O(h⁴)
    ⟨p(u)⟩ − p(U) = E + O(h⁴)
    E = h²/24 Σᵢ (DᵢU)ᵀ H (DᵢU),     H = ∂²p/∂U².

Here i runs over x and y. DₓU is the east mean minus the west mean divided by 2h. DᵧU uses north and south. Each differs from the corresponding center derivative by O(h²), small enough because the whole expression already carries h². For a gradient (a,b) the contraction is Hᵣᵣ a² + 2 Hᵣⱼ ab + Hⱼⱼ b². Its units are Pa/m². A cell with uniform neighbors has no estimated variation.

The [estimator](../../physics_first/water_covariance.py) receives the local water state, its neighbors, the energy datum, spacing and equation of state. It has no access to the physical pressure, temperature wave, phase index or constant-pressure curve. Those enter the separate validation. Define F = p(U) − 101325 Pa for this test. The remaining error after adding E is S = F + E. All three fields retain their signs.

## Computing the curvature at fixed energy per volume

The water equation of state supplies pressure p and specific energy e as functions of R and temperature T. Write J(R,T) = R(e − e₀) and let K be the Jacobian of (R,T) with respect to (R,J). Subscripts on the right below refer to (R,T).

    J_R = e − e₀ + R e_R        J_T = R e_T
    J_RR = 2 e_R + R e_RR       J_RT = e_T + R e_RT       J_TT = R e_TT
    K = [ 1            0    ]
        [ −J_R/J_T   1/J_T  ]
    H = Kᵀ [ D²p − (p_T/J_T) D²J ] K.

The subtraction follows by differentiating the energy constraint twice along a straight line in (R,J). J has zero second derivative along that line. Temperature generally has a nonzero second derivative. The subtraction supplies its contribution to pressure. Changing the energy datum also changes the Hessian and the energy gradients. Their combined pressure contribution is invariant.

A separate prediction follows from the [curved isobar](WATER_AVERAGES.md#why-the-bias-follows-the-temperature-gradient). Along J = G(R), differentiate p(R,G(R)) twice. With the tangent v = (1,G′) and B = p_T/J_T this gives vᵀHv = −B G″. Thus, to leading order,

    E = −h² B G″ |∇R|²/24 + O(h⁴).

B is positive and G″ is negative here. The estimate should be positive where temperature varies and cancel the leading negative pressure bias. At the two temperature extrema, symmetry makes opposite neighbors agree to the precision of the stored means. Their differences vanish even though water near the corners differs slightly from water at the center. That variation is of order h² and leaves a pressure error of order h⁴.

## From pressure to turning

On each positive face use the [R328 force](WATER_FORCE.md) (left pressure minus right pressure)/h and divide by the arithmetic mean of the adjacent densities for acceleration. Use the same face densities for F, E and S. A smooth O(h⁴) residual remains fourth order when differenced at face midpoints. Combine the two staggered components by adding their mean squares.

Walk counterclockwise around four cell centers. The pressure differences telescope. The accelerations have different divisors, so their integral can survive even when the force integral vanishes. On **this wave** both density and pressure depend on a single phase. The continuous curl therefore vanishes. For a pressure error of order hᵐ, the [edge expansion](WATER_FORCE.md#predicting-both-rates-of-convergence) gives an edge quadrature error of order hᵐ⁺³. Opposite edges subtract nearby values and add one power of h. The circulation rate is then of order hᵐ⁺⁴, and dividing by h² gives curl of order hᵐ⁺². This extra cancellation need not occur when the two gradients point in different directions.

## Decision and limits

**The four neighbors explain the leading averaging force on this wave.** The [independent variance prediction](WATER_AVERAGES.md#why-the-bias-follows-the-temperature-gradient) agreed in sign with the estimate at every resolved cell. On 256² the RMS difference was 0.0935% of the pressure estimate. The corresponding differences for acceleration and curl were 0.128% and 0.144%. The [independent checks](r335/REPLAY.md#numerical-checks) include direct pressure inversions for all three Hessian entries, both periodic seams and the work and loop balances.

This was an offline measurement at one instant with full pressure inversion. Energy conservation and stability as water moves remain open. Keep the [volume transport baseline](WATER_ENERGY.md) and the [R323 rejection](ISOBAR_MOMENTS.md). The production solver is unchanged and still fails the [128² precision test](WATER_REPACKING.md) at phases 62 and 66. The [two-sample calculation](WATER_GAUSS.md) remains a separate comparison.

[R336](WATER_COVARIANCE_RATE.md) found that the estimate removed 99.93% of the false pressure rate under exact translation on 256² cells. The leading error from centered transport survived. [Next task](../../SESSION_HANDOFF.md#next-task)
