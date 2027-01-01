# Can the same readings hide different flow across a loop?

[Review](README.md) · [Water and control](WATER.md#what-does-one-control-buy) · [Sources](SOURCES.md) · [Search offline](index.html#catalogue)

**Yes, even if we know the outline exactly.** Consider a single picture of a three-dimensional flow. Each arrow is either a point reading or the uniform average of velocity in a small square in the picture. A finite collection of such readings can agree exactly for two smooth incompressible flows while the net flow across a chosen outline differs. Even knowing the true circulation around it need not resolve the difference.

[Cao, Chi and Nie](https://arxiv.org/abs/2609.10262v4) motivated the question with a [different construction for volume averages](WATER.md#a-flow-that-exact-cell-averages-can-miss). Here the data come from **one plane at one instant**. This is a deduction for the project, with two levels of evidence. The [snapshot construction](LOOPS.md#a-change-that-the-grid-misses) uses differentiation and integration alone. The [conclusion about preparing snapshots from rest](LOOPS.md#can-a-wall-prepare-such-readings) additionally assumes the December normal-control theorem. We did not simulate a launch, establish a hardware cost or independently verify that preprint.

## The two measurements

Take a smooth simple closed curve C in an interior plane. Let k be the unit normal to the plane, n the outward unit normal to C **within** the plane, and τ = k × n its tangent. Write ds for arclength. Both of the following integrals have units of area per time.

| Measurement | Add up along the outline | What it probes |
|---|---|---|
| Circulation Γ | u · τ ds | Signed normal vorticity integrated inside C |
| Outward flow F | u · n ds | Expansion in the plane, which can be balanced by compression through the plane |

A three-dimensional divergence-free field can have nonzero F. The planar divergence is −∂<sub>z</sub>u<sub>z</sub>. For the [single-map estimate](../../physics-first/RING_MAP.md) we take the difference of F on the facing and far outlines and multiply by a fixed calibration. [Measuring Γ](../../physics-first/RING_LOOP.md) is a different test. Neither integral alone measures how fast a moving contour changes area.

**Thought experiment.** Change the normal velocity on a short piece of the facing outline. Put compensating velocities immediately to either side. A square covering the whole disturbance gives the very same arrow. The line through its middle sees only the central value. Keep the far outline untouched. The calibrated estimate computed from the readings is identical in the two pictures, even though the integral it aims to recover has changed.

![A normal velocity change with a positive center and two negative shoulders. The integral over the whole interval is zero while the outline samples the center.](loop-profile.svg)

The drawing shows the normal component on one cross-section, divided by its value at the center. In the [interactive version](index.html#loops--the-two-measurements), vary the width of the part being averaged. The full-width average vanishes. A narrower view can recover the entire central change. For this one-dimensional illustration, a is signed distance, h is the outer radius of the disturbance and the profile is the derivative of a χ(|a|/h) with respect to a. Its symmetric average over −b to b equals χ(b/h) by the fundamental theorem of calculus. The [plot formula](SOURCES.md#checking-the-loop-profile) specifies χ. The proof below includes curvature, the ends of the affected arc, all three velocity components and the return flow outside the picture.

## A change that the grid misses

**Scope.** Work in a smooth bounded three-dimensional vessel. Fix any finite list of points and uniform square averages in one interior plane, allowing the squares to overlap or have different widths. Select a short open arc of C away from all point samples, all square edges and the other outline. We require such an arc. A smooth curved piece cannot be covered by finitely many straight edges and points. Make the arc and its surrounding tube small enough to lie strictly inside the vessel. Each square then contains the whole planar support or misses it.

Use Cartesian coordinates with the plane at z = 0. Near the arc write s for arclength of the nearest point on C and a for signed distance in the plane, positive outwards. Set r = √(a² + z²). Choose a smooth function q(s) supported strictly inside the arc, with integral Q. Choose a smooth cutoff χ equal to one for r/h ≤ ½ and zero for r/h ≥ 1. Take h small enough that the coordinates are unique throughout the tube.

Define a scalar potential, extended by zero outside the tube,

**Φ = z a q(s) χ(r/h).**

All derivatives below are Cartesian. Write ∇<sub>p</sub> and Δ<sub>p</sub> for the gradient and Laplacian in x,y. Construct the velocity change

**w = (∂<sub>xz</sub>Φ, ∂<sub>yz</sub>Φ, −Δ<sub>p</sub>Φ).**

1. **Incompressibility and walls.** Mixed derivatives commute, so div w = ∂<sub>z</sub>Δ<sub>p</sub>Φ − ∂<sub>z</sub>Δ<sub>p</sub>Φ = 0. It vanishes near the wall. Its in-plane part is a gradient at every height, so its normal vorticity is zero.
2. **Identical samples.** At z = 0 the third component vanishes and the first two form the gradient of φ = a q(s) χ(|a|/h). Each square integral of that gradient is a boundary integral of φ, which vanishes on every square edge. Point readings miss the support. This cancellation is exact even on a curved arc. The field also has reflection symmetry across the plane, with the third component odd.
3. **Different line readings.** On C the in-plane gradient is q(s)n, since a = 0 and ∇<sub>p</sub>a = n. Thus F changes by Q while Γ is unchanged. Adding w to a given snapshot preserves its entire map of signed normal vorticity. Any uniquely specified contour selected from this map using the same circulation target stays put.
4. **Independent check.** Rotate the planar gradient by 90 degrees and set the third component to zero. This gives w′ = (−∂<sub>yz</sub>Φ, ∂<sub>xz</sub>Φ, 0). Its divergence and all sample changes vanish as before. It changes Γ by Q and leaves F fixed. This second construction holds the curve fixed by stipulation. It can change the vorticity map.

The freedom to choose the sign and size of Q concerns unconstrained snapshots. It gives no physically achievable amplitude. A real image need not implement uniform square averages. The argument does not cover every possible sensor, a continuum of translated windows or a full time history.

### Even small error in the first derivatives can miss the line

The [normal-control papers](WATER.md#which-wall-inputs-do-the-proofs-use) include approximation in H¹ for suitable targets. This measures the mean-square size of the field and its first derivatives, integrated over **volume**. A curve in three dimensions has two thin directions in which a disturbance can concentrate.

Take hⱼ = h 4<sup>−j</sup> for j = 1,…,N and average the N fields above with the same q. All N terms give the same value on C and zero change in the samples. The average still changes F by exactly Q. Its H¹ norm tends to zero.

Here are the estimates. For fixed arc and q the tube volume at scale hⱼ is at most a constant times hⱼ². The factor za in Φ supplies two powers of hⱼ. Two derivatives give a bounded velocity. Three give a bounded part plus a term bounded by c/hⱼ on the transition annulus hⱼ/2 < r < hⱼ. Indeed derivatives of the scaled cutoff cost one inverse length each there. In the central tube the cutoff is constant and derivatives of za q(s) through order three are uniformly bounded. The same bounds hold for the rotated field.

The bounded parts have L² norms at most c hⱼ. Their sum stays bounded. Each annular part has L² norm at most c, and the annuli are disjoint. Their sum has norm at most c√N. Dividing by N gives the claimed convergence. Constants may depend on the arc and Q. The largest gradients need not stay bounded.

This explains why a small H¹ error by itself gives no uniform guarantee for either line integral. It leaves intact the results for the project's specific [ten modeled maps](../../physics-first/RING_VELOCITY.md), which fix a release family and reconstruct a velocity from the readings.

## Can a wall prepare such readings?

**Conditional answer.** Assume [Liao, Lü, Wang and Zhang](https://arxiv.org/abs/2612.24492v1), [Theorem 1.1](https://arxiv.org/pdf/2612.24492v1#page=2) in their unit-viscosity formulation on a smooth, bounded, connected vessel. In that ideal model, at any prescribed observation time T > 0, two different preparations from rest can give exactly the same finite readings and circulation on fixed outlines, with a prescribed nonzero difference Q in F at the facing outline. Both controls can be smooth, purely normal, balanced on the same open patch and switched off before observation. The two final velocities can be arbitrarily close in H¹.

The full equality of the vorticity maps above is a **snapshot** result. Here we impose only finitely many linear measurements, with the outlines fixed. The free interval may become arbitrarily short. We allow different control functions, with no common bound on cost or spatial detail. This does not assert multiple solutions for identical inputs, a pair of reproducible vortex rings or failure of a particular instrument.

### Why exact agreement is possible

Merely approximating a velocity in H¹ would not prove this statement. Instead we use the exact matching part of the theorem and a finite-dimensional correction to the **reference initial state**. The authors already use a short free segment for approximation in [§16.3, p. 53](https://arxiv.org/pdf/2612.24492v1#page=53). The correction below preserves the specified measurements exactly.

Let A be the positive self-adjoint Dirichlet Stokes operator on solenoidal L² fields with zero normal trace, P the orthogonal projection onto that space and D(A) the divergence-free H² velocities with zero wall trace. Let X be H<sup>7/4</sup> on the vessel. This embeds into continuous functions in three dimensions. Every measurement in the finite vector M of point values, planar averages and fixed line integrals is continuous and linear on X. Take E = M(D(A)), a closed finite-dimensional subspace, and choose a linear right inverse R on E by choosing one preimage of each basis vector. This handles redundant readings too.

**Short free motions.** Write S(t) = exp(−tA), and U(t,v) for the local free motion starting from v. We use the Stokes estimates stated in [Huang, Liu and Zhuo](https://arxiv.org/abs/2612.21185v1), [Appendix A.1, pp. 27–28](https://arxiv.org/pdf/2612.21185v1#page=27) and [Huang, Liu, Zhang and Zhuo](https://arxiv.org/abs/2612.48905v1), [§2.1, p. 5](https://arxiv.org/pdf/2612.48905v1#page=5). For clarity the needed continuity follows directly.

- For 0 < t ≤ 1, the spectral bound on A S(t) is at most 1/(et). The H² estimate for the Stokes operator and interpolation with L² give ‖S(t)P‖<sub>L²→X</sub> ≤ c t<sup>−7/8</sup>.
- The product u · ∇v is bounded in L² by c‖u‖<sub>X</sub>‖v‖<sub>X</sub>. In the integral equation U(t,v) = S(t)v − ∫₀ᵗ S(t−s)P(U · ∇U)(s) ds, the bilinear term therefore costs at most c t<sup>1/8</sup> times the two supremum norms in X. For initial states in a fixed bounded ball of D(A), the free linear term stays uniformly bounded in X because S(t) is bounded in the graph norm of D(A). On a sufficiently short common interval, contraction on a larger ball of continuous X-valued paths gives solutions uniformly Lipschitz from the initial D(A) norm to the path norm. Subtract the two integral equations and absorb the term proportional to t<sup>1/8</sup> times the path difference. Applying the bilinear estimate once more, the nonlinear remainder U(t,v) − S(t)v has Lipschitz constant O(t<sup>1/8</sup>) in these norms.
- Here we treat convection as a source in the linear equation. That source is square integrable in space and time. The zero-wall estimate obtained by testing with AU gives U in L² in time with values in D(A), with time derivative in L². Thus these are strong free solutions, with the energy equality. M(U(t,v)) belongs to E almost everywhere and hence everywhere by continuity in X. Also S(t)v tends to v in D(A) for v in D(A), uniformly on compact sets.

**Correct the reference.** Fix a desired snapshot y in D(A). For b in a small closed ball around zero in E, put v = y + Rb. To obtain M(U(t,v)) = M(y), solve

**b = M(v − U(t,v)).**

The right side maps into E. It tends uniformly to zero on the ball, by compactness of the starting family and the integral estimate. Its Lipschitz constant tends to zero too. The linear part contains (I − S(t))R, which tends to zero in operator norm on the finite-dimensional space E. The nonlinear part has the small Lipschitz bound above. For all sufficiently small t the map takes the ball into itself and is a contraction. The fixed point tends to zero. The terminal velocity tends to y in X and has exactly M(y), since M(v) = M(y) + b. The small time may depend on the chosen y and measurements.

**Join from rest.** Include both line integrals on both outlines in M, alongside the point and square readings. Do this for y and for y plus the averaged disturbance, using the same small t < T. Wait at rest until T−t. On the remaining interval of length t, invoke Theorem 1.1 from rest, asking to match each corrected free motion by its local time t/2. The boundary control is supported strictly before that time. At T the observation vector equals the selected snapshot's vector in each run. First choose N for the H¹ difference, then choose t for the two approximation errors. This proves the conditional claim. No uniform lower bound on t follows.

## What extra evidence could settle a measurement?

**Spatial variation.** Let e be the difference between two possible in-plane velocity fields. Suppose the magnitude of its mean on a square of side w centered at c is at most η. Assume independently that e is Lipschitz with constant L between the point x of interest and the square. Then

**|e(x)| ≤ η + L √(|x − c|² + w²/6).**

Subtract the square mean, average the Lipschitz inequality and bound the mean distance by its root mean square. Each coordinate of a uniform square has variance w²/12. For a point reading use w = 0. With several readings use the smallest applicable bound at each x. Integrate it along C to bound the difference in F or Γ. Add the facing and far bounds and multiply by the absolute calibration for the mapped slowing. If each candidate field has its own error or slope allowance, sum the two allowances for the difference. The result is sufficient and can be conservative.

For example, for a square of side 0.500 mm and η = 0, the distance factor ranges from about 0.204 mm at the center to 0.408 mm at a corner. L in inverse seconds turns this into a speed allowance in mm/s. Here L bounds the **difference** between unresolved motions. The measured slope of the reconstructed map need not bound that difference.

**Room for an independent test.** A wide interval from this inequality alone does not prove ambiguity at a given slope limit. A physical bound on unresolved variation, or a known minimum undriven time with a justified smoothing estimate, could rule out the small-scale examples. Neither quantity follows from a clean fit to the same samples. The original [velocity-error allowances](../../physics-first/RING_VELOCITY.md) address errors in measured arrows. The present question concerns real motion between them.

**What I would check next.** At the existing 9 mm gap, fix the two original outlines and the [Lower placement with full squares](../../physics-first/RING_VELOCITY.md#which-reading-leaves-the-least-room). Determine how much variation between equal readings would change the calibrated difference of line integrals by the remaining error allowance. Use the original slowing only as a fixed scale. A different velocity field could also change the true slowing. Keep separate the repeatability of the detached launch at a common age and what a calibrated view through water can resolve. A completed comparison could show where the missing information matters, even if the available evidence cannot yet supply a physical bound.
