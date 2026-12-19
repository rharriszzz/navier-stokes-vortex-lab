# What pressure does a cell of water report?

**Scientific R325 · Request R347 · 18 December 2026**

**The pressure stays constant in the water. A calculation using the exact amount of mass and energy in each cell can still infer a moving pressure pattern.** With 256 cells across 10 cm, the inferred pressure was up to **11.76 Pa too low**. As the wave passed through a fixed square, that reading changed at up to **93.41 Pa/s** in either direction. Both errors fell about fourfold on halving the cell width.

**Use the exact motion of the averages as the reference for a finite-volume transport test.** At the finest spacing its inferred pressure rate was **65.31 Pa/s RMS**. The earlier [centered volume flux on point samples](WATER_TRANSLATION.md) gave **195.90 Pa/s RMS**. The rates have the same sign wherever resolved. They start from different states, so the ratio alone cannot tell us how much error a numerical flux adds to cell averages.

![On the 256 by 256 grid the inferred pressure is lowest near the two steepest temperature changes. The rate follows the sign of the earlier centered flux on point samples and has about a third of its RMS magnitude.](r325/pressure.png)

[Fixed plan](r325/PLAN.md) · [Signed profiles](r325/phases.csv) · [Measurements](r325/controls.json) · [Checks and replay](r325/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Three ways to read the pressure

A temperature wave moves through a 10 cm periodic square at 62.5 mm/s right and 31.25 mm/s up. Take one instant without viscosity or heat conduction. The water is always at 101325 Pa. Its temperature ranges from 18 to 22 °C. For a cell centered at (ih,jh) the phase is θ = 2π(i+2j)/n, the spacing is h = 0.10 m/n and T = 293.15 + 2 cos θ K. Set κ = 2π/(0.10 m). At a point inside the cell add κ(δx+2δy) to θ.

1. A pressure probe at the center reads 101325 Pa. Its rate is zero.
2. Averaging the actual pressure over the square also gives 101325 Pa and zero rate.
3. A calculation storing only the mean density and internal energy per volume treats the entire cell as one uniform state when it asks the water equation of state for pressure. That inferred value changes as warmer and cooler water pass through the fixed square.

Write r for density and I = r(e−e₀) for internal energy per volume relative to water at 20 °C and 101325 Pa. On the constant-pressure curve I = G(r). Angle brackets denote a square average. With constant velocity **w**, the mean kinetic energy per volume is ⟨r⟩ |**w**|²/2. Subtract that identical term from the mean shifted total energy and its derivative from the energy rate. The constant pressure work cancels on opposite sides. This leaves ⟨I⟩ and its rate.

[The staggered solver](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations) assigns half of each bounding face's kinetic energy to a cell. With uniform velocity its contribution along direction j is wⱼ²(r₋ + 2r + r₊)/8 using adjacent cell densities. That assignment preserves the periodic total and can differ locally from the continuum mean. The present calculation uses the continuum mean throughout. There is no staggered momentum or kinetic interpolation error in the reference.

## Why the bias follows the temperature gradient

The [water isobar](ISOBAR_PAIR.md#existence-between-samples) curves downward over this range. A cell containing different densities has less mean internal energy per volume than a uniform cell of the same mean density at the same pressure. At fixed density, decreasing energy decreases the inferred pressure. The deficit is greatest where the temperature varies most within a square.

Write B = (∂p/∂e)ᵣ / r. At leading order all coefficients below are evaluated at the center. Symmetry of the square removes odd powers of h. The linear term in the expansion of G around the mean integrates to zero, leaving

```text
⟨I⟩ − G(⟨r⟩) = G″ Var(r)/2 + O(h⁴)
Var(r)       = h² |∇r|²/12 + O(h⁴) = 5(κh)² r_θ²/12 + O(h⁴)
bias         = p(⟨r⟩, e₀ + ⟨I⟩/⟨r⟩) − 101325 Pa
             = 5(κh)² B G″ r_θ²/24 + O(h⁴).
```

Every profile translates with phase speed ω = κ(u+2v) = 2.5π rad/s. Apply −ω ∂θ to the whole leading term, including the changing pressure sensitivity B. Primes denote derivatives with respect to r along the isobar.

```text
leading rate = −5(κh)² ω [(B′ G″ + B G‴) r_θ³ + 2 B G″ r_θ r_θθ] / 24.
```

The [calculation](../../physics_first/water_averages.py) differentiates the constant-pressure constraint for these coefficients. The measured rate uses different inputs. Integrate r and I over the cell, take the net incoming transport on its four boundaries, recover temperature from the two means and differentiate pressure at that recovered state. For R = ⟨r⟩ and J = ⟨I⟩,

```text
ṗ = (∂p/∂r)ₑ Ṙ + (∂p/∂e)ᵣ [J̇ − (J/R) Ṙ] / R.
```

## How large is the signal?

The errors below are relative to the uniform physical pressure and its zero rate. Rates are Eulerian, measured at a fixed location. Orders use the ratio of successive root mean square (RMS) errors.

| Cells per side | Minimum (Pa) | Maximum (Pa) | RMS (Pa) | Minimum (Pa/s) | Maximum (Pa/s) | RMS (Pa/s) | Orders for pressure, rate |
|---:|---:|---:|---:|---:|---:|---:|:---|
| 64 | −187.60859 | −0.216215 | 114.96663 | −1488.44396 | +1488.44396 | 1041.00161 | — |
| 128 | −47.00501 | −0.013536 | 28.79617 | −373.28404 | +373.28404 | 261.05501 | 1.997, 1.996 |
| 256 | −11.75996 | −0.000846 | 7.20246 | −93.41483 | +93.41483 | 65.31412 | 1.999, 1.999 |

Every inferred pressure lies below the physical pressure. On 256² the mean bias is −5.88120 Pa. On the line y = 0 the lowest readings occur at x = 2.539 and 7.461 cm, just to the cool side of the steepest gradients. Even at a temperature maximum the surrounding square contains slightly cooler water. There the leading gradient term vanishes and the measured bias is only −0.000846 Pa. The variation of density there is of order h², so its variance is of order h⁴.

Subtract the prediction from the measurement **at each phase** before taking the RMS. The percentages use the measured RMS as denominator.

| Cells per side | Bias gap RMS (Pa) | Fraction (%) | Rate gap RMS (Pa/s) | Fraction (%) | Gap orders |
|---:|---:|---:|---:|---:|:---|
| 64 | 0.318254 | 0.2768 | 4.295053 | 0.4126 | — |
| 128 | 0.019914 | 0.0692 | 0.268800 | 0.1030 | 3.998, 3.998 |
| 256 | 0.001245 | 0.0173 | 0.016806 | 0.0257 | 4.000, 4.000 |

Both finest-grid discrepancies are well below the 1% criterion. The signed differences on that grid range from −0.000903 to +0.002150 Pa and from −0.02454 to +0.02454 Pa/s. The leading term explains the signal even though the two calculations obtain it from different data.

## Why the rates look alike

Each row of cells samples the same phases in a different order. The comparison uses k = (i+2j) mod n on both grids of values. Each phase occurs n times in the square.

| Cells per side | Centered point rate RMS (Pa/s) | Cell mean rate RMS (Pa/s) | Ratio, mean to point | Same sign (phases) | Opposite | Unresolved |
|---:|---:|---:|---:|---:|---:|---:|
| 64 | 3110.37985 | 1041.00161 | 0.33469 | 62 | 0 | 2 |
| 128 | 782.39262 | 261.05501 | 0.33366 | 126 | 0 | 2 |
| 256 | 195.89905 | 65.31412 | 0.33341 | 254 | 0 | 2 |

The two unresolved phases are the temperature extrema. Symmetry gives zero rate there. On 256² there are 32,512 positive and 32,512 negative rates with 512 cells at the extrema. At x = 1.25 cm, y = 0, the cell means give **+91.28 Pa/s** and the R320 volume rule gives **+273.33 Pa/s**. Reflecting x about 5 cm reverses both signs.

There is a simple reason for the near threefold difference on this wave. For a small temperature amplitude the first nonzero effects are quadratic in amplitude. Keep B and G″ at ambient in those terms. The rate from averaging is then proportional to r_θ r_θθ. For the point rule, the leading centered derivative error in each direction is h² times the third derivative divided by six. The isobar chain rule gives G(r)_θθθ − G′ r_θθθ = 3 G″ r_θ r_θθ + G‴ r_θ³. Dropping the cubic term leaves the same shape.

```text
common factor = −h² κ³ B G″ r_θ r_θθ
cell mean rate at leading quadratic order = common factor × 5(u+2v)/12
R320 point rate at that order             = common factor × (u+8v)/2
ratio of coefficients                    = 5(u+2v) / [6(u+8v)] = 1/3.
```

The ratio depends on orientation and speed. It is also an approximation in amplitude. At x = 2.5 cm on the finest grid the full rates are +2.99 and +7.65 Pa/s, where the quadratic sinusoidal approximation alone would give zero.

## What to use in a transport test

A pressure probe still has zero rate. If a solver reports pressure from a single state representing each square, part of the reading can change even under exact transport. Compare its numerical mass and energy rates to the exact boundary rates **at those same averaged states**, with the same pressure derivative. The departure then measures transport error for that convention. R320's point-state drift remains a transport error on its own inputs. Subtracting 65.31 from 195.90 would mix different states and discard the signs of the local errors.

The [independent checks](r325/REPLAY.md) reproduced the inferred pressure to 6.34 × 10⁻¹⁴ Pa and its rate to 1.01 × 10⁻¹² Pa/s using harmonic integrals and separate inversions. An independent binary64 implementation of the same water model differed by at most 0.000130 Pa and 0.000060 Pa/s. The decimal reference resolves the observed effects. Neither inversion error nor an assumed pressure gradient drives this comparison.

[R326](WATER_TRANSPORT.md) made this comparison on identical averages. The centered flux added 195.78 Pa/s RMS on 256². The total inferred rate was 261.10 Pa/s RMS.

Stopped at one instant. The production solver is unchanged. The [R323 rejection](ISOBAR_MOMENTS.md) for exact mass moments and torque stands. Stability, mechanical balance and pressure recovery in an evolving calculation remain open. [Next task](../../SESSION_HANDOFF.md#next-task)
