# Would the inferred pressure push the water?

**Scientific R328 · Request R350 · 18 December 2026**

**Yes. On 256² cells the inferred pressure would give the water a false initial acceleration of 1.17 m/s² RMS.** Physical pressure stays constant. Even the exact amounts of mass and energy in each cell give a misleading pressure when the cell is treated as uniform. The resulting forces balance across the whole square but accelerate neighboring regions in opposite directions.

Consider the cell centered 1.25 cm along the bottom row. Its pressure reading is 5.74834 Pa low. The next cell to the right reads 6.03367 Pa low. Across just 0.391 mm, the 0.28533 Pa drop gives **730.46 N/m³** to the right. Dividing by the face density of 997.91 kg/m³ gives **0.732 m/s²** of false acceleration there.

**There is also a small false turning effect.** Pressure differences around each square cancel exactly. After division by the varying density, the circulation rate per unit area is **8.67 × 10⁻⁶ s⁻² RMS**. Halving the spacing reduced this error about sixteenfold and the acceleration about fourfold.

![The inferred pressure has two troughs. The horizontal and vertical accelerations reverse near each trough. The circulation rate per area is small and changes sign across the wave.](r328/pressure.png)

[Fixed plan](r328/PLAN.md) · [Signed profiles](r328/phases.csv) · [Measurements](r328/controls.json) · [Checks and replay](r328/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Why there is a force before any transport error

The water moves to the right at 62.5 mm/s and up at 31.25 mm/s. The physical pressure is 101325 Pa throughout the periodic 10 cm square. Temperature varies smoothly from 18 to 22 °C. With viscosity and heat conduction omitted, the water simply translates. There is no physical pressure difference to accelerate it.

A cell holds mean density R and mean shifted internal energy per volume J. Use the [exact mean kinetic energy](WATER_AVERAGES.md#three-ways-to-read-the-pressure) R|**w**|²/2 when extracting J. Treating each square as one uniform state gives the [R325 pressure bias](WATER_AVERAGES.md). The inferred pressure is lowest where the temperature changes steeply across a cell. Using that reading in the momentum equation would push water toward those regions from both sides.

For spacing h and direction x or y let L and R denote the two adjoining cells in increasing coordinate order. P is the saved pressure bias in Pa. The constant physical pressure cancels. The [R294 pressure force](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations) on the positive face gives

```text
force per volume     F = (P_L − P_R)/h                 N/m³
face density         M = (R_L + R_R)/2                 kg/m³
acceleration         a = F/M                           m/s².
```

The pressure contribution changes momentum at fixed face mass. It therefore contributes F/M to the velocity rate. Its contribution to kinetic power is the existing normal velocity times F. Each cell pressure enters the sum of forces once with each sign in each direction. Each net force vanishes and the uniform velocity makes the total kinetic power vanish too. Individual faces can still accelerate.

No pressure rate enters these differences. [R326](WATER_TRANSPORT.md) and [R327](WATER_ENERGY.md) measured how transport changes the pressure reading. This calculation uses the pressure already present at the initial instant. It also excludes the [midpoint pressure approximation](WATER_TRANSLATION.md).

## Acceleration on the two face grids

The n × n square contains n copies of each of the n wave phases. Signs count positive, negative and unresolved phases. They are identical for force and acceleration because all densities are positive. At the two unresolved y phases, the face joins cells symmetric about a temperature extremum. The x faces fall half a phase away. Orders are the base-two logarithms of successive root mean square (RMS) ratios as the spacing halves. The force and acceleration orders agree to the precision shown.

| n | Axis | Force extrema (N/m³) | Force RMS (N/m³) | Acceleration extrema (m/s²) | Acceleration RMS (m/s²) | Order | Signs (+ / − / ?) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | x | ±11863.51 | 8314.63 | ±11.881326 | 8.329600 | — | 32 / 32 / 0 |
| 64 | y | ±23658.52 | 16549.14 | ±23.694381 | 16.578929 | — | 31 / 31 / 2 |
| 128 | x | ±2985.69 | 2087.60 | ±2.990189 | 2.091359 | 1.994 | 64 / 64 / 0 |
| 128 | y | ±5962.71 | 4170.17 | ±5.971741 | 4.177676 | 1.989 | 63 / 63 / 2 |
| 256 | x | ±747.39 | 522.46 | ±0.748520 | 0.523401 | 1.998 | 128 / 128 / 0 |
| 256 | y | ±1494.02 | 1044.61 | ±1.496273 | 1.046486 | 1.997 | 127 / 127 / 2 |

The temperature wave varies twice as rapidly per metre in y as in x. The vertical acceleration is nearly twice the horizontal one, even though the water travels twice as fast horizontally. The force depends on the current pressure pattern. Changing the sign of the uniform travel speed leaves that pattern unchanged.

## Why the two loops differ

Walk counterclockwise around four cell centers. On the bottom and right edges add h times the corresponding component. On the top and left subtract it. With F, each pressure appears once with each sign. The sum is **exactly zero** for arbitrary cell pressures. With a, each edge has its own divisor M. The circulation rate of this discrete loop is

```text
Γ̇ = Σ_edges (P_start − P_end)/M.
```

It has units m²/s². Divide by h² to obtain the grid curl of acceleration in s⁻², the initial rate of change of vorticity. An initially uniform velocity contributes no extra turning from motion of the loop. An elementary example shows what division can do. Give the four centers in traversal order densities (1, 2, 4, 3) and pressures (0, 3, 0, 0) in consistent units. The force contributions are −3, +3, 0, 0. Dividing by the edge densities gives −2, +1, 0, 0. The net is −1, clockwise.

The water wave has an additional constraint. Both R and P vary only with θ = κ(x+2y), where κ = 2π/(0.10 m). Even a smooth extension of the biased pressure would give **zero continuous curl** because the density and pressure gradients are parallel. Integration of −dP/R over a closed circuit in this single phase cancels exactly. The grid uses different phase increments on the two axes and approximates that integral differently on each edge. The resulting curl is numerical.

The three curl columns below use **10⁻⁶ s⁻²**. Signs count counterclockwise, clockwise and unresolved phases. The circulation rate and the curl of acceleration have the same sign.

| n | Γ̇ RMS (10⁻¹² m²/s²) | Order | Curl min | Curl max | Curl RMS | Order | Signs (+ / − / ?) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 5360.42080 | — | −3300.4724 | 3442.9959 | 2195.6284 | — | 32 / 32 / 0 |
| 128 | 84.52260 | 5.987 | −209.1174 | 217.0135 | 138.4818 | 3.987 | 62 / 66 / 0 |
| 256 | 1.32367 | 5.997 | −13.1120 | 13.6066 | 8.6748 | 3.997 | 126 / 130 / 0 |

On 256², the signed circulation rate ranges from −2.001 × 10⁻¹² to +2.076 × 10⁻¹² m²/s². The grid has 126 counterclockwise and 130 clockwise phases. Neighboring loops share each edge in opposite directions, so their sum over the grid still vanishes.

## Predicting both rates of convergence

Write t = κh for the phase increment across a horizontal cell. Let r be point density and G(r) the shifted internal energy per volume at constant pressure. With B the pressure sensitivity to internal energy per volume at fixed density, the [smooth bias calculation](WATER_AVERAGES.md#why-the-bias-follows-the-temperature-gradient) gives

```text
R = r + O(t²)          P = t² b + O(t⁴)
b = (5/24) B (d²G/dr²) (r′)².
```

Primes denote phase derivatives. The pressure difference is centered at the **face**, displaced by half an interval from the starting cell. At that point, take m = 1 horizontally and 2 vertically. Symmetry about the face gives

```text
F = −m κ t² b′ + O(t⁴)          a = −m κ t² b′/r + O(t⁴).
```

For the circulation, consider an oriented edge with signed phase increment d. Expand about its midpoint. The pressure difference contributes −dP′ − d³P‴/24 and the mean density contributes R + d²R″/8 through the needed orders. Subtract the exact integral of −P′/R along that edge. The P‴ terms cancel, leaving

```text
edge error = t² d³ C/12 + O(t⁶)
C = (b′ r″ − b″ r′)/r² + b′ (r′)²/r³.
```

Relative to the **loop center**, the bottom, right, top and left edge midpoints have phase offsets (−t, t/2, t, −t/2). The signed increments are (t, 2t, −t, −2t). Opposite edges cancel the constant term in C. The horizontal pair contributes −2t⁴ C′ inside the common factor t²/12 and the vertical pair contributes +8t⁴ C′. Higher odd powers of d also enter as midpoint differences, starting at order t⁸ in the loop. Hence

```text
Γ̇ = t⁶ C′/2 + O(t⁸)          curl = κ² t⁴ C′/2 + O(κ² t⁶)
C′ = (b′ r‴ − b‴ r′)/r² + 3 b″ (r′)²/r³ − 3 b′ (r′)³/r⁴.
```

The small loop loses two powers of h when divided by its area. This leaves a fourth-order false vorticity rate alongside a second-order false acceleration. These powers use the smooth single-phase wave and its order h² bias. They need not hold for unrelated pressure and density patterns.

## How closely the predictions agree

Subtract the prediction on each face or loop before taking RMS. For overall acceleration combine the component RMS values in quadrature, keeping each on its own face grid. The gap percentages divide by the measured RMS of that component or curl.

| n | Acceleration RMS (m/s²) | Order | Gap RMS (m/s²) | Gap order | x gap (%) | y gap (%) | Curl gap (%) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 18.553790 | — | 0.1823578 | — | 0.5742 | 1.0614 | 1.2233 |
| 128 | 4.671912 | 1.990 | 0.0114339 | 3.995 | 0.1432 | 0.2641 | 0.3043 |
| 256 | 1.170078 | 1.997 | 0.0007152 | 3.999 | 0.0358 | 0.0660 | 0.0760 |

On 256² the combined acceleration gap was **0.0611%**. The relative gaps in force were 0.0358% horizontally and 0.0660% vertically. The circulation rate and curl have the same relative gap of 0.0760%. All six predictions met the [1% criterion](r328/PLAN.md) and agreed in sign at every resolved phase on every grid. Independent integration and pressure recovery changed the acceleration by at most 8.05 × 10⁻¹⁵ m/s² and the curl by at most 9.58 × 10⁻¹⁸ s⁻². [Checks and timing](r328/REPLAY.md)

## Decision

**Keep this as the mechanical reference for full pressure inversion on cell averages.** A closed pressure loop and a correct total force can both miss a local acceleration error. Check the acceleration itself and its circulation. The [volume baseline](WATER_ENERGY.md) and [R323 rejection](ISOBAR_MOMENTS.md) stand.

These are initial velocity and circulation rates. The calculation stopped before any time step and cannot say how long the force would persist. The production solver is unchanged. The [midpoint pressure comparison](WATER_MIDPOINT.md) reached the coarse grid and stopped at the 128² precision check. Fine-grid pressure recovery, feedback and stability remain open. [Next task](../../SESSION_HANDOFF.md#next-task)
