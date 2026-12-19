# A smooth patch of cooler water moves too fast on the grid

**Scientific R324 · Request R344 · 18 December 2026**

With 0.5 mm spacing, the center of the excess mass moved **3.74 µm/s too fast to the right** and **7.47 µm/s too fast upward**. The grid gave the water a clockwise torque of **0.109 nN per unit depth**. The [R322 transfer](ISOBAR_PAIR.md) kept pressure and velocity constant to numerical precision at this instant.

Halving the spacing from 1 to 0.5 mm reduced all three errors about fourfold. The independent prediction from the smooth temperature profile agreed within 0.47% on the finest grid. **Keep the [R323 rejection](ISOBAR_MOMENTS.md) for general transport.** The error converges toward zero here. Exact balance would require zero at every spacing.

![The same temperature change occurs over half the distance vertically. At 0.5 mm the horizontal and vertical first moment errors and torque magnitude lie 0.09%, 0.37% and 0.46% below their smooth predictions.](r324/patch.png)

[Fixed plan](r324/PLAN.md) · [Signed results](r324/controls.json) · [Water intervals](r324/reference.json.gz) · [Checks and replay](r324/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## How fast should the patch move?

All the water moves at **62.5 mm/s right and 31.25 mm/s up** at 101325 Pa. The center of the ellipse is at 18 °C. Outside it the water is at 22 °C. At this pressure the cooler water is denser. Subtract a uniform moving sheet at 22 °C to isolate that extra mass. Its center should travel at exactly the water velocity. This is an inviscid initial rate with no conduction or external torque.

Take horizontal and vertical semiaxes a = 24 mm and b = 12 mm. The temperature in °C is

```text
z = (x/a)² + (y/b)²
T = 22 − 4 exp[−z/(1−z)]   for z < 1
T = 22                     elsewhere.
```

Sample point states on both axes from −48 to +48 mm including both endpoints. The first grid has 24 intervals per side and 25 × 25 centers. Each refinement adds midpoints. The distance from the ellipse to the outermost centers stays 24 mm horizontally and 36 mm vertically. All derivatives of T join the exterior smoothly. The [R320 water model](WATER_TRANSLATION.md) gives **0.31099804 g/m** of integrated excess mass by radial quadrature. Each measured speed uses its own grid's excess mass.

| Spacing (mm) | Rightward error (µm/s) | Fraction of u (%) | Upward error (µm/s) | Fraction of v (%) | Torque per depth (nN) |
|---:|---:|---:|---:|---:|---:|
| 4 | +228.693 | 0.365909 | +382.498 | 1.223994 | −5.254005 |
| 2 | +59.098 | 0.094557 | +114.288 | 0.365722 | −1.646869 |
| 1 | +14.937 | 0.023900 | +29.552 | 0.094567 | −0.429244 |
| 0.5 | +3.745 | 0.005991 | +7.469 | 0.023899 | −0.108777 |

These percentages concern the excess mass alone. Every stored velocity has zero initial acceleration within 6.52 × 10⁻¹⁹ m/s². The discrepancy arises because R322 sends a different amount of mass through a face than the momentum stored there.

## Why the short axis matters more

Write r for density and G(r) for shifted internal energy per volume along the isobar. For each direction i, let δᵢ be the R322 mass flux per normal speed minus the arithmetic mean density. With grid spacing h, velocity (u,v), and excess mass m, the [finite identities](ISOBAR_MOMENTS.md#what-the-mass-law-fixes) give

```text
Eₓ = h² u Σ δₓ                 Eᵧ = h² v Σ δᵧ
center velocity error = (Eₓ,Eᵧ)/m
torque per depth = v Eₓ − u Eᵧ                positive counterclockwise.
```

Here E is the rate of the first mass moment minus integrated stored momentum. At a smooth face the [tangent expansion](ISOBAR_PAIR.md#existence-between-samples) gives δᵢ = h² (∂ᵢr)² G‴/(12 G″) + O(h⁴). Squaring the gradient gives the same sign on either side of the patch. For the leading spatial integral set x = a√z cos θ and y = b√z sin θ. Then ∂ₓr = 2√z cos θ (dr/dz)/a and the area element is (ab/2) dz dθ. Integrating either squared angular factor gives π.

```text
C = (π/6) ∫₀¹ z (dr/dz)² G‴(r)/G″(r) dz      = 0.149204214303 kg/m³
m = πab ∫₀¹ [r(z) − r(1)] dz

Eₓ ≈ h² u C b/a          Eᵧ ≈ h² v C a/b
torque per depth ≈ h² uv C (b/a − a/b).
```

The vertical fractional error should be (a/b)² = **four times** the horizontal one. This explains the clockwise sign. At 0.5 mm the two cross transfers after subtracting the moving exterior contribute +607.454429 and −607.563205 nN. Their difference agrees with the torque calculated from the staggered momentum rates. Exchanging both axes and velocity components gives **+0.108777 nN**. With a circular patch of radius 12 mm, both fractional errors are 0.023899% at the original speeds and the torque cancels at all four resolutions.

## How closely does the prediction follow the grid?

One µg/s here means 10⁻⁹ kg/s of first moment rate per unit depth. Each percentage is the amount by which the measured magnitude falls below the leading prediction, divided by that prediction. The three orders use log₂ of successive absolute error ratios, listed as horizontal, vertical and torque.

| Spacing (mm) | Eₓ (µg/s) | Eᵧ (µg/s) | Eₓ gap (%) | Eᵧ gap (%) | Torque gap (%) | Orders |
|---:|---:|---:|---:|---:|---:|:---|
| 4 | 71.69393 | 119.91105 | 3.898 | 19.633 | 24.878 | — |
| 2 | 18.37664 | 35.53822 | 1.469 | 4.726 | 5.812 | 1.964, 1.755, 1.674 |
| 1 | 4.64547 | 9.19065 | 0.368 | 1.444 | 1.802 | 1.984, 1.951, 1.940 |
| 0.5 | 1.16457 | 2.32271 | 0.093 | 0.369 | 0.461 | 1.996, 1.984, 1.980 |

The 5% criterion for all three quantities holds on the two finer grids. At 0.5 mm the prediction gives **−0.109280 nN**, a signed measured-minus-predicted difference of +0.000504 nN. The last speed orders are 1.996 and 1.984. The coarsest mesh has only three intervals from the center to the top of the patch. The leading term alone overestimates the torque there.

## Checks and scope

- The centered mass control with mean internal energy density gave zero first moment errors at working precision and torque below 2.09 × 10⁻²³ N. On the finest ellipse it produced a false peak pressure rate of **17,828.49 Pa/s**. The coupled transfer stayed below **2.14 × 10⁻⁸ Pa/s** across all shapes and spacings.
- Two outer layers of all fields, transfers and rates matched the moving exterior. Interior receipts without periodic wrap reproduced the cell and face rates. The [checks](r324/REPLAY.md#finite-balances) include local kinetic work, pressure and all global inventories.
- Of 3,644 horizontal and 3,692 vertical unequal faces on the finest ellipse, 84 in each direction had unresolved displacement signs in the very thin temperature tail. The [interval sums](r324/REPLAY.md#small-jump-precision) include those faces. With the full numerical check tolerances included, the finest uncertainties are below 3.22 × 10⁻¹³ m/s in either speed and 1.01 × 10⁻¹⁷ N in torque. The order intervals have half-width below 2 × 10⁻⁷. These are numerical checks of the specified model.

Stopped at the initial comparison. The calculation uses point states at cell centers. The [cell-average reference](WATER_AVERAGES.md) isolates the pressure change due to averaging alone. Practical small-jump arithmetic, pressure recovery and time evolution remain open. The production solver is unchanged. [Next task](../../SESSION_HANDOFF.md#next-task)
