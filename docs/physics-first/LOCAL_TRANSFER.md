# What crosses a patch boundary when the grid corrects momentum?

**Scientific R317 · Request R337 · 18 December 2026.**

**The fixed correction admits local transfers of momentum and kinetic energy.** Each patch gains exactly what enters minus what leaves. The two momentum transfers that can turn the fluid cancel each other's torque at every grid corner. Energy can pass between horizontal and vertical motion, so the kinetic balance needs both components.

**Decision.** Use these transfers as a reference implementation for checking cell energy. The momentum flux reads velocities at most 1½ grid spacings from each cut in either coordinate. The kinetic flux reaches two spacings and uses 236 products per direction. This verifies locality at one instant with uniform initial density and pressure. It leaves the cost, compressible energy balance and stability of a production solver open.

[Plan](r317/PLAN.md) · [Exact cut coefficients](r317/cuts.json) · [Signed checks](r317/controls.json) · [Replay](r317/REPLAY.md) · [Next task](../../SESSION_HANDOFF.md#next-task)

## A transfer you can follow by hand

![Two velocities on adjoining faces exchange 3/16 of kinetic power. Two paths each carry 3/64 from the lower right cell to the upper left.](r317/energy.png)

Use dimensionless density ρ = 3 and spacing h = 1/2. Only two stored velocities are nonzero, u = 1 on the right face of one cell and v = 2 on its top face. In the [R315 correction](GRADIENT_MOMENTUM.md#a-correction-that-satisfies-every-equation) the only surviving products **at those two faces** give

```text
Qₓ = (uv − v²)/16 = −1/8          Qᵧ = (uv − u²)/16 = +1/16
ρh u Qₓ = −3/16                   ρh v Qᵧ = +3/16.
```

Other faces receive momentum too, but their instantaneous velocity is zero. A separate conservative kinetic flux for each component would force each of these two powers to vanish when summed over the entire patch of moving fluid and its surrounding support. That is impossible here. Even the divergence-free [two loops](ISOLATED_TORQUE.md#a-counterexample-by-hand) exchange +3/16 and −3/16 between the components.

Use the [R294 cell convention](VISCOUS_WATER_2D.md#from-a-pressure-step-on-a-line-to-two-momentum-equations). Each cell owns half of each bordering face's kinetic energy. In the figure the lower left cell receives both signs and breaks even. The lower right loses 3/32 and the upper left gains 3/32. Equal sharing between the two shortest routes gives four transfers of magnitude 3/64. Each intermediate cell receives and sends the same amount. The routes are one symmetric choice. Adding a closed circulation of flux would leave the rates unchanged.

## Signed balance on three volumes

Select the lower left, lower right and upper right cells in the figure. For horizontal momentum use the three dual volumes centered on their right faces. For vertical momentum use the volumes centered on their top faces. The three regions thus have the same indices and different physical locations. Each column sums all exposed sides of the indicated orientation, including the inside corner of the L. **Positive means a gain.** Rates include the cut length h or the volume area h² per unit depth.

| Rule and quantity | West | East | South | North | Rate inside |
|:---|---:|---:|---:|---:|---:|
| Q horizontal momentum | −3/4 | 0 | +3/16 | 0 | −9/16 |
| Q vertical momentum | +1/16 | +1/8 | −1/4 | +5/32 | +3/32 |
| Q kinetic energy | −3/64 | 0 | 0 | −3/64 | −3/32 |
| R301 + Q horizontal momentum | −3/8 | 0 | +3/16 | −3/4 | −15/16 |
| R301 + Q vertical momentum | +1/16 | +1/8 | +5/4 | −43/32 | +3/32 |
| R301 + Q kinetic energy | −3/64 | 0 | 0 | −3/64 | −3/32 |

The two arrows inside the L drop out. The other two go into the excluded upper left cell. Here the [R301 kinetic transfer](FLUX_WORK.md#predictions-before-measurement) vanishes because one endpoint velocity is zero on every link. On a divergent periodic 3 × 2 field a [patch crossing the seam](r317/REPLAY.md#reading-the-files) gains **23/500** from Q alone and **31/40** with R301 included.

## How to build the momentum flux

Write Pᵢⱼ for the added flux of momentum component i across a cut normal to j, divided by ρ. The corresponding momentum density rate at a face is ρQᵢ/h. A positive transfer takes from the face on the low side and gives to the high side. Thus Qᵢ must equal the sum of **incoming minus outgoing** Pᵢⱼ over j.

Freeze one unordered pair of input velocities, allowing repeats. Collect the coefficient of their product at every receiving face in the [two Q stencils](r315/witness.json), including all translations. This gives finite horizontal and vertical loads bₓ, bᵧ. In units of h the face positions are (i+1/2,j) and (i,j+1/2). The [global identities](GRADIENT_MOMENTUM.md#independent-checks) hold for arbitrary face values, so the coefficient of this particular product has

```text
Σ bₓ = Σ bᵧ = 0                     Σ j bₓ = Σ i bᵧ.
```

Let Rⱼ sum horizontal loads on row j, and Cᵢ sum vertical loads in column i. A single cross flux Sᵢⱼ = Pₓᵧ = Pᵧₓ at corner (i+1/2,j+1/2) must have row sums Hⱼ and column sums Vᵢ given by

```text
Hⱼ = −Σₖ≤ⱼ Rₖ                      Vᵢ = −Σₖ≤ᵢ Cₖ.
```

Both sequences end at zero. Summing the differences Rⱼ = Hⱼ₋₁ − Hⱼ with weight j gives Σ H = Σ j Rⱼ. Likewise Σ V = Σ i Cᵢ. The torque identity says these two totals agree. Call the common value T. Choose weights aᵢ and dⱼ on the nearest corner coordinates to the pair midpoint in x and y. Each set sums to one, with ties split equally. Set

```text
Sᵢⱼ = aᵢ Hⱼ + dⱼ Vᵢ − aᵢ dⱼ T.
```

Summing over i or j gives the required margin. Subtract the loads supplied by these cross transfers. Each residual horizontal row and vertical column now sums to zero. The same negative cumulative sum along each line supplies Pₓₓ and Pᵧᵧ with zero exterior flux. This completes the construction for one product. Translate and add the 24 distinct pair patterns.

The two turning contributions cancel at each corner because they share the same flux value. With density restored their sum is ρh²(Pᵧₓ − Pₓᵧ) at that corner. The R301 cross fluxes also agree at uniform density. On the two loops the integrated cross totals for Q are both −1/8. Reflection changes both to +1/8. The [R302 imbalance](ISOLATED_TORQUE.md#two-ways-to-measure-the-turning-effect) cannot arise from this construction.

## How to build the kinetic flux

The kinetic energy density on a momentum volume is mᵢ²/(2rᵢ), with face density rᵢ and velocity wᵢ = mᵢ/rᵢ. Differentiate before setting the initial density uniform.

```text
face power density = wᵢ ṁᵢ − (wᵢ²/2) ṙᵢ
added power density = (ρ/h) wᵢ Qᵢ
cell power density = half the sum of the four bordering face powers per volume.
```

Q adds no mass flux. For the full rule retain the original face density derivative, the mean of the two cell derivatives. Across each R301 dual cut with mass flux F and endpoint velocities l,r, the momentum flux is F(l+r)/2 and the kinetic flux is Flr/2. Average the two bracketing dual kinetic fluxes per component to each cell cut, then sum components. Averaging commutes with differencing. In the divergent R304 control integrated momentum work is −3/4 and density work is +3/4 for the combined rule. Dropping density work creates an apparent loss.

For Q, multiply each face load by the velocity on that face. Group identical triples of input velocities up to translation, splitting each deposit between its two cells. For one triple write bₛ for the cell coefficients with ρ/h removed. The global work identity gives Σ bₛ = 0. With N nonzero deposits, send the following signed amount from s to t for each unordered pair of distinct active cells, taking either ordering once.

```text
transfer from s to t = (bₜ − bₛ)/N
```

The net receipt at t is bₜ since the b values sum to zero. Route half along x then y, half along y then x. Count each crossed cut once on each path, with sign reversed for travel toward smaller coordinates. Interior path segments make no deposit. This defines a cubic kinetic flux on the original cell cuts for all 80 triple patterns. Every interior cut of any union cancels once between neighbors, even when a path enters and exits the same region more than once.

## Independent checks and limits

The [construction](../../physics_first/local_transfer.py) and [checker](../../physics_first/local_transfer_check.py) use exact fractions. The checker expands the incoming and outgoing polynomials at one face of each type and one cell, independently of the routing. Translation covers all sites. For both Q alone and R301 + Q, every coefficient agrees, with 90 nonzero pairs per component and 284 nonzero triples in the cell rate. The correction flux itself vanishes on arbitrary constant velocities. Reflection and axis exchange hold for every cut.

| Added flux | Products per cut | Maximum x offset | Maximum y offset |
|:---|---:|---:|---:|
| Pₓₓ | 48 | h | 1½h |
| Pₓᵧ = Pᵧₓ | 32 | 1½h | 1½h |
| Pᵧᵧ | 48 | 1½h | h |
| Kinetic across x | 236 | 1½h | 2h |
| Kinetic across y | 236 | 2h | 1½h |

Offsets run from the cut center to input face centers. The rate still uses the unchanged R315 correction. The checker also compares the original face rates with the exterior cuts on six compact fields including reflections and two periodic fields. For each rule and quantity it checked all 1,239 single volumes and 32 unions exactly. Full force, work and both finite-support torque calculations vanish. No periodic lever arm was used.

These fluxes reproduce the [benefits and force errors measured in R316](ELLIPTIC_GRADIENT.md#the-cost-in-local-force). They do not select a unique physical route across an individual cut. The [existing compressible code](../../physics_first/liquid_imex_2d.py) transports a separately interpolated specific kinetic energy in its total-energy flux. Whether that agrees locally with the differentiated stored energy is the [next question](../../SESSION_HANDOFF.md#next-task). Stopped at the verified local construction before any solver change or time step.
