# Can four neighboring cells keep the pressure reading steady?

**Scientific R336 · Request R359 · 19 December 2026**

**With exact motion, the four neighbors removed 99.93% of the false pressure rate on 256² cells. With centered transport they removed only 24.99%.** The water itself stayed at constant pressure. The difference tells us which part of the calculation still needs attention.

Treating each cell as uniform gave an apparent rate of **65.31 Pa/s RMS** even when mass and energy crossed every boundary at the correct rates. Estimating the variation inside the cell reduced that to **0.0442 Pa/s**. When we supplied the rates from the centered flux instead, the reading fell from **261.10 to 195.84 Pa/s**. Nearly all the remaining signal comes from how the grid moves mass and energy.

![The remaining rate falls about sixteenfold with exact motion and fourfold with centered transport when cell width halves. The signed rates on 256² cells use Pa/s for centered transport and millipascals per second for exact motion.](r336/pressure.png)

[Fixed plan](r336/PLAN.md) · [Signed profiles](r336/phases.csv) · [Controls](r336/controls.json) · [Tables and replay](r336/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Two sources of apparent pressure change

Each entry is a root mean square (RMS) rate in Pa/s. We took the difference between the two transport rules at each cell before computing RMS. The physical rate is zero in all cases.

| Cells | Pressure reading | Exact motion | Added by transport | Centered total |
|---:|:---|---:|---:|---:|
| 64² | Uniform cell | 1041.002 | 3081.282 | 4122.278 |
| 64² | With neighbors | 11.221 | 3085.410 | 3096.628 |
| 128² | Uniform cell | 261.055 | 780.560 | 1041.613 |
| 128² | With neighbors | 0.70605 | 780.821 | 781.527 |
| 256² | Uniform cell | 65.314 | 195.784 | 261.098 |
| 256² | With neighbors | 0.04420 | 195.801 | 195.845 |

**The added transport error actually grew slightly on each grid.** On the finest grid the change to that error was 0.01639 Pa/s RMS. It reinforced the original transport error at 252 positions and opposed it at two. Two more were below the resolution floor. This small increase is consistent with the reduction in the total because the two calculations also differ in their response to exact motion.

With neighbors, halving the cell width reduced the exact-motion rate by factors of 15.89 and 15.97. The added transport rate fell by factors of 3.95 and 3.99. The [independent leading transport prediction](WATER_TRANSPORT.md#why-the-vertical-contribution-is-larger) agreed with the adjusted transport error to 0.102% in RMS on 256². It also predicted the entire adjusted centered rate to 0.0790%.

## What the neighbors contribute at one position

At x = 2.5 cm, y = 0 on the finest grid, the original reading rose at **2.99153 Pa/s** under exact motion. Two things changed as the wave passed.

* The changing differences between opposite neighbors contributed **−1.66518 Pa/s**.
* The changing curvature of the pressure law in the central cell contributed **−1.32255 Pa/s**.

Together these left **+0.00380 Pa/s**. Holding the curvature fixed would have missed nearly half the effect here. With the same five initial cells, centered transport added **+7.63991 Pa/s** to the adjusted rate, bringing it to **+7.64371 Pa/s**.

The estimate opposed the original rate for both rules at all 254 resolved positions. Exact motion left two small overshoots. At phase 65 the original −1.539677 Pa/s became +0.000740 Pa/s. Phase 191 had the opposite signs. No centered total reversed. Each phase occurs 256 times in the square. At the warmest and coolest centers both rates fell below 10⁻⁵ Pa/s.

## What changes in a fixed square

The test uses a 10 cm periodic square. The water moves 62.5 mm/s to the right and 31.25 mm/s upward. Its temperature ranges from 18 to 22 °C. With no compression, viscosity or heat conduction the whole pattern translates at constant pressure. A probe should read 101325 Pa everywhere and report zero change.

At each instant the grid stores mean density R and shifted internal energy per volume J, with a fixed specific energy datum e₀. Uniform velocity **w** gives kinetic energy density R|**w**|²/2. Subtract this amount from shifted total energy and Ṙ|**w**|²/2 from its rate. Work by the constant physical pressure cancels on opposite faces.

Write U = (R,J) and V for its rate. [Exact motion](WATER_AVERAGES.md) uses the water crossing the four boundaries. [Centered transport](WATER_TRANSPORT.md) assigns each face the arithmetic mean of its two neighboring cell averages times the speed through that face. The cell means are identical in both tests. Only their rates change. The pressure calculation receives neither the prescribed pressure nor the wave profile.

## Differentiating the reading

Full liquid inversion solves for temperature at density R and specific energy e₀ + J/R. Its pressure p(U) treats all the water inside a cell as uniform. The [four-neighbor estimate](WATER_COVARIANCE.md#what-the-four-neighbors-tell-us) adds E to account for the leading effect of variation inside a square of width h.

    E = h²/24 Σᵢ H(gᵢ,gᵢ)               gᵢ = Dᵢ U
    F = p′(U) V
    L = h²/24 Σᵢ T(V,gᵢ,gᵢ)
    M = h²/12 Σᵢ H(gᵢ,Dᵢ V)
    S = F + L + M

Here H and T are the second and third derivatives of p with respect to (R,J). Dₓ differences east and west values over 2h. Dᵧ does the same for north and south. F is the original rate. L measures the change in the pressure Hessian as the central cell changes. M measures the change in both copies of each gradient as the neighbors change. The factor two from those copies turns 1/24 into 1/12. All four rates are in Pa/s. Every cell in a stencil uses rates from the same transport rule.

The water equations give pressure P and specific energy e in density and temperature coordinates. Let Y(R,temperature) = (R,J), with J = R(e−e₀), so P = p ∘ Y. Let K be the inverse Jacobian of Y and B = ∂p/∂J, the derivative with respect to J. Differentiating three times gives the [calculation](../../physics_first/water_covariance_rate.py). For input vectors a,b,c in the stored coordinates set x = Ka, y = Kb, z = Kc and j = (0,1).

    T(a,b,c) = (P‴ − B J‴)(x,y,z)
               − J″(x,y) H(j,c) − J″(y,z) H(j,a) − J″(z,x) H(j,b).

The J derivatives on the right use density and temperature coordinates. The three products account for the nonlinear conversion between temperature and energy per volume. Changing the energy datum changes the individual entries. Transforming the states, rates and derivatives together leaves each pressure contribution unchanged.

## Why the two errors scale differently

For a smooth field, the mean pressure differs from p(U) + E by O(h⁴). Under exact translation the spatial shape moves smoothly without changing scale. Differentiating the remainder with respect to time at a fixed cell therefore leaves S of order h⁴.

There is a second check on the individual contributions. At a point let q(θ) contain density and shifted internal energy per volume. Write θ = κ(x+2y), κ = 2π/(0.10 m), and ω = κ(wₓ+2wᵧ). Time differentiation under exact translation is −ω times differentiation in θ. Write a(θ) = p′(q(θ)). Constant point pressure gives

    H(qθ,qθθ) = aθ · qθθ
    T(qθ,qθ,qθ) = −a · qθθθ − 3 aθ · qθθ.

Multiply the second expression and twice the first expression by −5ω(κh)²/24 to predict L and M respectively. The factor five is 1² + 2² from the two spatial directions. Differentiating the Fourier series of the [point samples](r320/isobar.csv) predicts both terms independently of the five-cell calculation.

Now change the rate supplied to every cell from exact to centered. In each direction the centered flux adds −h² wᵢ ∂ᵢ³q/6 + O(h⁴) to the rate of the means. This changes F at second order. It changes L and M only at fourth order because the extra rate and its smooth gradient are both O(h²) and the estimate already carries h². The leading transport error in S should therefore be the same as in F. It comes from the [centered derivative](WATER_TRANSPORT.md#why-the-vertical-contribution-is-larger).

## Decision and limits

**The adjustment cancels the leading averaging rate on this wave. The leading centered transport error survives.** The last measured orders were 3.998 for adjusted exact motion, 1.996 for the added transport rate and 1.997 for their sum. Changing the transport rule changed the estimate’s own rate at order 3.996. All four met the predictions on both refinements. [Independent symmetric differences](r336/REPLAY.md#numerical-checks) of the entire pressure reading agreed with the analytic rates to within 1.09 × 10⁻¹⁵ Pa/s.

This is a diagnostic at one instant. We changed the rate used to read pressure from a fixed set of means. No inferred pressure drove momentum or energy, and no time step was taken. Stability and conservation during evolution remain open. Keep full liquid inversion as the reference, the [volume rule](WATER_ENERGY.md) as the comparison baseline and the [R323 rejection](ISOBAR_MOMENTS.md) for mass moments and torque. The unchanged production routine still fails at [phases 62 and 66](WATER_REPACKING.md).

[Fourth-order transport and the torque check](WATER_FOURTH.md) · [Next task](../../SESSION_HANDOFF.md#next-task)
