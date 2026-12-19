# Can water move more accurately without picking up a false torque?

**Scientific R337 · Request R360 · 19 December 2026**

**Yes, at uniform velocity in this test.** Using four cells to move mass and energy across each face cut the false pressure rate from **195.84 to 0.445 Pa/s RMS** on 256² cells. That is a factor of 440 with the same pressure calculation. In a separate two-cell test the excess mass moved at exactly the water velocity and the torque was zero.

The pressure in the water stays constant. Even with perfect transport, the [four-neighbor estimate](WATER_COVARIANCE_RATE.md) would still report a change of 0.0442 Pa/s RMS on this grid. Fourth-order transport added 0.4011 Pa/s RMS. **Both errors now fall about sixteenfold when the cell width halves. Transport still contributes about nine times as much as cell averaging.**

![Left, false pressure rate drops about fourfold per refinement with the second-order rule and sixteenfold with fourth order or exact motion. Right, the residuals from averaging and transport reinforce at all resolved phases.](r337/pressure.png)

[Fixed plan](r337/PLAN.md) · [Point predictions](r337/points.csv) · [Signed profiles](r337/phases.csv) · [Controls](r337/controls.json) · [Tables and replay](r337/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## A mechanical check before the pressure comparison

Two adjacent squares of cooler, denser water sit in warmer water. All three temperatures move together. In the [earlier test](ISOBAR_MOMENTS.md), a rule designed to hold pressure constant made the excess mass travel too fast and produced a clockwise torque of 9.28 nN per unit depth. We reproduced that failure before testing the smooth wave.

With the fourth-order rule the excess mass moved at exactly **62.5 mm/s to the right and 31.25 mm/s upward**. Its horizontal and vertical first moment rates were 7.86753 and 3.93376 mg/s (momentum per unit depth), equal to the integrated stored momenta. The two turning contributions were +245.8603 and −245.8603 nN per unit depth. They canceled exactly using fractions of the printed water states. The same balances held for displacement, reversal, exchanged axes and the [other isolated controls](r337/REPLAY.md#exact-mechanics).

## Which change helped?

All entries below are root mean square (RMS) pressure rates in Pa/s. Each comparison uses the same water in the same cells. The last column gives the signed difference of the fourth-order and exact rates at each position, followed by RMS.

| Cells | Pressure reading | Exact motion | Second order | Fourth order | Added by fourth-order transport |
|---:|:---|---:|---:|---:|---:|
| 64² | Uniform cell | 1041.002 | 4122.278 | 1141.113 | 100.141 |
| 64² | With neighbors | 11.221 | 3096.628 | 111.387 | 100.168 |
| 128² | Uniform cell | 261.055 | 1041.613 | 267.439 | 6.38599 |
| 128² | With neighbors | 0.70605 | 781.527 | 7.09239 | 6.38641 |
| 256² | Uniform cell | 65.3141 | 261.098 | 65.7151 | 0.40114 |
| 256² | With neighbors | 0.04420 | 195.845 | 0.44534 | 0.40114 |

* **Transport alone** reduced the uniform-cell reading from 261.10 to 65.72 Pa/s on the finest grid. Cell averaging then dominated. The last refinement cut this total about fourfold.
* **With both changes**, halving cell width cut the remaining false pressure rate by factors of 15.71 and 15.93. The averaging and transport errors reinforced at all 254 resolved positions on the finest grid. The two temperature extrema were below the 10⁻⁵ Pa/s floor.
* **Mass and energy each moved more accurately.** On 256² cells the density rate error fell from 0.000587 to 0.000000304 kg/m³/s RMS. The shifted internal energy rate error fell from 11,641 to 4.768 W/m³ RMS. The last orders were 3.996 and 3.998. [Signed extrema and orders](r337/REPLAY.md#signed-rates-and-refinement)

At x = 1.25 cm on the bottom row, the fourth-order transport errors in density and internal energy contributed +1.099 and −0.550 Pa/s to the uniform-cell reading. These two effects partially canceled. Their sum depends on the transported water state, while the split depends on the chosen energy datum. After including the neighbors the transport error here was +0.548 Pa/s. Exact motion contributed another +0.0613 Pa/s, giving +0.609 Pa/s. Two much smaller readings changed sign when the neighbors were included, at phases 65 and 191.

## What crosses a cell boundary?

The water moves 62.5 mm/s to the right and 31.25 mm/s upward through a 10 cm periodic square. The temperature varies smoothly from 18 to 22 °C. The pressure stays at 101325 Pa. Each cell stores mean density R and mean internal energy per volume J relative to a fixed energy datum. The exact reference comes from [what crosses each side of the square](WATER_AVERAGES.md).

For either scalar U, the old rule multiplies the mean of the two adjacent cells by the speed w through the face. The new rule also reads the next cell on either side. For the face between i and i+1, the transfer per unit area is

    Fᵢ₊½ = w (−Uᵢ₋₁ + 7Uᵢ + 7Uᵢ₊₁ − Uᵢ₊₂) / 12.

Each cell gains the flux from its left and loses the flux on its right. Subtracting these two expressions gives the specified fourth-order rate in that direction,

    (Fᵢ₋½ − Fᵢ₊½)/h = −w (Uᵢ₋₂ − 8Uᵢ₋₁ + 8Uᵢ₊₁ − Uᵢ₊₂) / (12h).

The two negative outer weights remove the leading error on a smooth wave. They also allow the face value to fall outside the neighboring range. Passing the moment test on a jump says nothing about whether a sharp front would stay bounded.

At this uniform velocity, mean kinetic energy is exactly K R, with K = (u²+v²)/2. The shifted total energy transfer is the J transfer plus K times the mass transfer plus w times the physical pressure. This last term cancels between opposite faces. Removing K times the density rate recovers the J rate used in the pressure calculation.

### Why a translating patch acquires no torque

Subtract the uniform moving exterior from each field and flux. Place the patch far enough from the boundary that every excess transfer at the outer cuts is zero. Each transfer moves mass one cell width h between two adjacent centers. Thus the rate of the first mass moment in each direction is h² times the sum of the excess mass fluxes in that direction, per unit depth.

Each cell appears in four successive cuts with weights summing to **one**. If the excess mass is m, its two first moments change at rates mu and mv. The [R294 stored momenta](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations) use speed times the average density of the two adjacent cells. Those weights also sum to one, so the integrated momenta are exactly mu and mv. The effective flux differs locally from the stored momentum. The integrated identity still holds.

For component i, let Bᵢ average two adjacent cells to their common face. Average each mass transfer by Bᵢ to supply the shifted control volume for that component. Multiplying by velocity wᵢ gives a momentum transfer whose divergence gives wᵢ Bᵢ Ṙ. This keeps the velocity constant. Bᵢ leaves the perpendicular lever arm unchanged. The torque per unit depth is therefore

    T = v × (horizontal first moment rate) − u × (vertical first moment rate)
      = v(mu) − u(mv) = 0.

The [exact checks](../../physics_first/water_fourth_moments.py) also use the staggered kinetic energy from the face momenta. Each face contributes wᵢ² BᵢR/2 and shares it equally between its adjacent cells. Applying the same averages and shares to the mass transfers times wᵢ²/2 reproduces that kinetic rate. This split and the exact mean split differ locally even at uniform velocity. Each requires its own matching transfer to leave the same internal energy rate.

## What the pressure reading measures

Both readings start from a full liquid inversion at density R and specific energy e₀ + J/R. The first treats the cell as uniform. The second also uses the [variation inferred from the four adjacent means](WATER_COVARIANCE.md). With U = (R,J), supplied rate V, and centered differences Dᵢ over two cell widths, their rates are

    F = p′(U) V
    S = F + h²/24 Σᵢ [p‴(U)(V,DᵢU,DᵢU) + 2 p″(U)(DᵢU,DᵢV)].

The [first term in brackets](WATER_COVARIANCE_RATE.md#differentiating-the-reading) accounts for the changing pressure Hessian. The second accounts for the two changing gradients. The four neighbors use the same transport rule as the central cell. Only V changes between the experiments. The estimate keeps its original centered gradients. The prescribed pressure and the shape of the wave never enter either reading.

### Independent prediction from the point wave

Write the point density and energy as q(θ), with θ = κ(x+2y), κ = 2π/(0.10 m) and ω = κ(u+2v). Let c be the gradient of pressure with respect to the two stored variables at q. Use primes below for θ derivatives. For the horizontal and vertical directions let m be 1 and 2 respectively.

The centered derivative reproduces the derivatives of polynomials through degree four. Its fifth moment is −4h⁴, giving an error −h⁴/30 times the fifth derivative. Multiplication by minus the speed gives the added transport rate

    ΔVᵢ = wᵢ (mκ)⁵ h⁴ q⁽⁵⁾ / 30 + O(h⁶).

Replacing the square mean by its center here affects only order six. Projecting this vector on c predicts the leading pressure error. The upward speed is half the horizontal speed, but the wave varies twice as fast in that direction. Consequently the leading vertical error is **16 times** the horizontal error. The extra terms in S act on a smooth fourth-order rate change and already carry h², so their transport contribution starts at sixth order.

The [point series](r337/points.csv) also predicts the fourth-order error left with exact motion. Put t = κh, a = 5/24 and b = 91/5760. Integrating q over the square gives U = q + a t² q″ + b t⁴ q⁽⁴⁾ + O(t⁶). Differencing the means gives hDᵢU = mt q′ + m(a + m²/6)t³ q‴ + O(t⁵). The second-order pressure terms cancel because the point pressure is constant. With H the pressure Hessian at q, use Hq′ = c′ and differentiate that identity once. The coefficient of t⁴ in the adjusted pressure is

    C = b c·q⁽⁴⁾ + (31/96)c′·q‴ + a² [c″·q″ − H(q″,q″)/2].

The coefficient 31/96 comes from summing m²(a + m²/6)/12 over the two directions. The exact-motion rate is −ω t⁴ C′ to leading order. This prediction and the transport prediction use point samples independently of the measured mean-state rates.

## Decision and limits

The last orders were 3.998 for the adjusted exact-motion rate, 3.993 for the added transport error and 3.993 for their sum. The independent point predictions agreed with those signed fields to 0.0563%, 0.166% and 0.155% in RMS. The vertical and horizontal transport contributions to the uniform-cell rate were 0.37752 and 0.02362 Pa/s RMS, a ratio of 15.99.

One prediction remains **unresolved**. Changing the transport from exact to fourth order changed the neighbor estimate’s own rate by 0.02733, 0.000434 and 0.00000680 Pa/s RMS. Its first refinement gave order 5.978. The last value fell below the fixed 0.00001 Pa/s floor. We cannot establish sixth order on both refinements.

Keep the fourth-order rule as an offline comparison at uniform velocity. The [centered volume rule](WATER_ENERGY.md) remains the baseline. Full liquid inversion remains the reference. The production routine still fails at [phases 62 and 66](WATER_REPACKING.md). We took no time step and applied no inferred pressure force. This result leaves transport at variable velocity, stability, and the change in pressure-driven acceleration and circulation following the water open.

[Next task](../../SESSION_HANDOFF.md#next-task)
