# Constant pressure comes with a false torque

**Scientific R323 · Request R343 · 18 December 2026**

**Reject the [R322 pair](ISOBAR_PAIR.md) with [R294 momentum storage](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations) as a general transport rule.** In a two-cell water example the center of the excess mass moves **5.71% too fast horizontally** and **9.48% too fast vertically**. The grid produces a clockwise torque of **9.28 nN·m for a metre of depth** with no applied torque. Total mass, both momentum components and energy balance exactly. Every local pressure and velocity rate is zero.

The error is already in the movement of mass. Keeping the velocity constant fixes the rate of each stored momentum, so changing the momentum transfers alone cannot remove this torque. Retain the pair as a diagnostic for pressure preservation. The production solver is unchanged.

![Two cooler cells have three horizontal and four vertical transfers above the centered value. The extra turning effects are +14.03 and −23.31 nN of torque per unit depth.](r323/moments.png)

[Fixed plan](r323/PLAN.md) · [Measurements and exact controls](r323/controls.json) · [Checks and replay](r323/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## Two cooler cells in moving water

Put 18 °C water immediately left of 20 °C water. Each cell is 1 cm square. Surround them with 22 °C water. All the water moves at (62.5, 31.25) mm/s at 101325 Pa. There is no heat conduction, viscosity or external force. Treat the [three temperatures](r320/isobar.csv) as point states. At this instant the density variation should simply translate.

Subtract the same uniform, moving 22 °C water everywhere, including from all fluxes. The two cooler cells then contain **0.125880 g/m** of excess mass. Its center should travel with the water. Divide the first moment rates by that mass to get the speed. The percentages below describe the compact variation alone.

| Direction | Stored momentum (mg/s) | First moment rate (mg/s) | Excess (mg/s) | Predicted center speed (mm/s) | Speed error |
|---|---:|---:|---:|---:|---:|
| Right | 7.86753 | 8.31646 | +0.44893 | 66.0663 | +5.71% |
| Up | 3.93376 | 4.30671 | +0.37294 | 34.2127 | +9.48% |

Quantities are per unit depth. Momentum per depth has units kg/s. The [centered control](WATER_TRANSLATION.md#what-the-three-fluxes-predict) gives exactly the stored momentum in both directions and zero torque. With speed times mean internal energy density it gives a peak absolute pressure rate of **583.01 kPa/s** here. R322 removes that pressure error. The example tests exact identities on sharp jumps. The percentages do not estimate the error on a smooth, resolved temperature field.

## What the mass law fixes

Use cell centers (x,y) = (ih,jh) with spacing h. Write ρ₀ for the exterior density, w = (u,v) for velocity, and Bᵢ for the average from a cell to its positive face in direction i. Let Mᵢ be the R322 mass flux divided by speed, defined by the two isobar tangents even when the speed is zero. Then

```text
stored momentum density   Pᵢ = wᵢ Bᵢρ
mass flux                 Fᵢ = wᵢ Mᵢ
displacement              δᵢ = Mᵢ − Bᵢρ
```

Let m = h² Σ(ρ−ρ₀) and X = h² Σ(x,y)(ρ−ρ₀). The integrated excess momentum is Π = h² Σ(P−ρ₀w) = mw because averaging counts each cell twice at half weight. The physical requirement is Ẋ = Π.

For each interior mass transfer, one cell loses h times the excess flux and its neighbor gains the same amount. Their positions differ by h in the transfer direction. The exterior excess flux vanishes on each boundary cut. Summing the changes gives

```text
Ẋᵢ = h² Σ(Fᵢ − ρ₀wᵢ)
Eᵢ = Ẋᵢ − Πᵢ = h² wᵢ Sᵢ                  Sᵢ = Σ δᵢ.
```

This conclusion needs no momentum equation. A single A cell in an exterior C has Sₓ = Sᵧ = 2δ(A,C) because the face rule is symmetric. Thus exact first moments for every isolated variation force the arithmetic mean for **every** pair of states in this symmetric two-state class. Even the single cold cell fails both first moments. Its angular momentum still balances because the errors are parallel to the velocity.

This also connects two earlier results. [R321](ISOBAR_BUDGET.md#what-conservation-requires) rules out exact pressure preservation with centered mass and conservative energy on arbitrary periodic water data. [R322](ISOBAR_PAIR.md#why-one-intersection-suffices) determines the distinct, noncentered transfer required by adjacent tangents. Under the stated storage and symmetry assumptions the two demands cannot both hold for arbitrary inputs.

## Why angular momentum changes

The x momentum sits at (x+h/2,y) and y momentum at (x,y+h/2). Their perpendicular lever arms are y and x. Take counterclockwise torque as positive. With constant pressure the background pressure forces cancel and contribute no cross transfer. Differentiating Pᵢ at zero acceleration gives Ṗᵢ = wᵢ Bᵢρ̇. Each average preserves the perpendicular lever arm. Therefore

```text
T = h² Σ(x Ṗᵧ − y Ṗₓ)
  = v Ẋₓ − u Ẋᵧ = v Eₓ − u Eᵧ
  = h² uv (Sₓ − Sᵧ).
```

This identity applies to **any** momentum update preserving uniform velocity with this mass law and storage. A different distribution of momentum fluxes producing the same rates must give the same torque.

For a separate check use the actual R322 transfers. The cut carrying component i in direction j takes the average BᵢFⱼ of the transported mass flux. Its momentum flux is wᵢ BᵢFⱼ. As in the [isolated torque test](ISOLATED_TORQUE.md#two-ways-to-measure-the-turning-effect), each horizontal transfer of vertical momentum contributes positively and each vertical transfer of horizontal momentum negatively. The sum is h² Σ(v BᵧFₓ − u BₓFᵧ), subtracting ρ₀uv from **each** term before summing. Both averages preserve the integrated excess. The two contributions are +259.8893 and −269.1692 nN per depth. The centered values are +245.8603 and −245.8603 nN. Their changes explain the figure.

### Count the seven faces

Call the cells A, B and the exterior C in order of increasing temperature. The horizontal row crosses C → A → B → C. Vertically each cooler cell has C on both sides.

| Pair | δ in water (kg/m³) | x faces | y faces | δ for the cubic control |
|---|---:|---:|---:|---:|
| C and A | 0.04788658 | 1 | 2 | 3/10 |
| A and B | 0.01215784 | 1 | 0 | 1/18 |
| B and C | 0.01178428 | 1 | 2 | 1/9 |

In water Sₓ = 0.07182871 and Sᵧ = 0.11934173 kg/m³. The difference is δ(A,B) − δ(C,A) − δ(B,C). Multiplying by h²uv gives **−9.279887 × 10⁻⁹ N**. Water thermodynamics enter this calculation only through the three pair displacements.

For an exact algebraic example use densities 1, 2, 4, h = 1 and speeds (1, 1/2). The shifted internal energy density G = 5 + 3ρ + ρ³ gives δ(a,b) = (a−b)²/[6(a+b)]. The counts give Sₓ = 7/15, Sᵧ = 37/45. The first moment errors are (7/15, 37/90) and **T = −8/45**. Removing the cubic term or replacing it by ρ² gives zero for both errors and torque with the R322 choices.

## Checks that distinguish the error from boundary or precision effects

- The [finite calculation](../../physics_first/isobar_moments.py) verifies two unchanged outer layers on the 14 × 14 grid, including all fluxes and rates. It deposits background-subtracted transfers without wrapping. Changing the origin or translating the pattern leaves the result unchanged. Rolling the input across both periodic seams gives the same arrays after undoing the roll. No physical lever arm crosses a periodic seam.
- Exchanging axes or reversing only u gives **+9.279887 nN** per depth. Reversing both velocities reverses both first moment rates and keeps the torque negative. Axis-aligned translation and a single cold cell give zero torque despite erroneous mass motion. Uniform water passes all checks.
- The [driver](../../physics_first/isobar_moments_check.py) compares 64 cases with exact fractions, including the printed decimal water states. Changing to the separate isobar slope column moves each δ by less than 2 × 10⁻¹⁶ kg/m³. The [numerical input bounds](r323/REPLAY.md#water-sensitivity) allow changes below 3.85 × 10⁻¹² and 2.49 × 10⁻¹² kg/s in the first moment errors and 1.21 × 10⁻¹³ N in torque. All three signs are resolved.

Stopped at the static compatibility decision. The [smooth water comparison](SMOOTH_MOMENTS.md) measures second-order convergence of the moment and torque errors on one ellipse. Practical small-jump precision, pressure recovery, stability and finite-time behavior remain open. [Next task](../../SESSION_HANDOFF.md#next-task)
