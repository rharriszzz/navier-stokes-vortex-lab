# Why one local formula cannot do both jobs

**Scientific R299 · 17 December 2026 · Request R306.** Keep the [R298](DISK_KINETIC.md) face averages, filtered rotational force and mass matrix. Can a single local quantity supply the force that keeps parallel layers moving straight and also add up to the prescribed kinetic energy? **No, for general tilted layers.** The conflict already appears in the coefficient of h². It persists even if local values may be negative.

Imagine one half of the layers at rest. Deep inside that region, every nearby velocity is zero. A local quadratic formula must give zero there. Force balance fixes the potential everywhere else relative to that value. The resulting sum falls short of the prescribed energy by an amount that depends on the moving half. Adding the same number everywhere fixes the sum without changing a single force, but finding that number requires information from beyond the local neighborhood.

A single sine hides the conflict. A second sine exposes it through a false sideways acceleration at two predictable frequencies. The [independent checks](r299/REPLAY.md) recover both signs and magnitudes. This is a limitation of a particular discrete formulation. It does not imply that a real shear flow is unstable.

![For two superposed sines the local expression oscillates around the constant needed for balance. Under refinement its acceleration error decreases more slowly than the error with a domain-wide constant.](r299/offset.png)

The left panel shows the coefficient of (κh)². The local curve has exactly the right average. Its variation generates the force error. The right panel uses the original R298 rotation and mass solves with two analytic diagnostic potentials, both evaluated before any pressure projection. [Measurements](r299/controls.json) · [Source](../../physics_first/tilted_shear_check.py) · [Proposed next test](#one-next-test)

## What force balance requires

Use a unit periodic square with spacing h = 1/N, constant density, constant pressure and no viscosity. Fix a nonzero integer mode (m,n) as h decreases. Define

```text
ξ = 2π(mx + ny)       κ = 2π√(m²+n²)        (a,b) = (m,n)/√(m²+n²)
z = κh                s = a²b²              H(ξ) = f(ξ)²/2
(u,v) = (−b,a) f(ξ).
```

Primes denote derivatives in ξ. The speed profile f is periodic with sufficiently many continuous derivatives for the expansions below. Motion is perpendicular to ∇ξ, so advection should give zero acceleration. The discrete velocity e stores the exact transverse face means. Keep R298’s scaled curl S = h C, L = SᵀS and M = I + L/12 + L²/18. The acceleration is M⁻¹(R − G K), where G takes endpoint differences divided by h and R is the [filtered rotational load](DISK_KINETIC.md#why-the-sums-agree).

For a component with edge direction cosine c, let d be the other cosine. The face average adds d²z² f″/24 to the scalar profile. The centered difference to a cell in the transverse direction adds another d²z²/24 times the second derivative of the differentiated profile. The curl filter subtracts d²z²/12, leaving q = κ f′ + O(κz⁴). Averaging opposing faces adds d²z² f″/8. Together with the face mean this is canceled by the velocity filter’s −d²z² f″/6. Thus the two cell velocities are (−b,a) f up to order four.

On the return to edges the averaging and filter contribute 1/8 − 1/6 = −1/24. The endpoint gradient instead has the centered difference coefficient +1/24 along the edge. At each component’s own midpoint,

```text
Rᵢ/κ     = c [H′ − d² z² H‴/24] + O(z⁴)
(G H)ᵢ/κ = c [H′ + c² z² H‴/24] + O(z⁴).
```

Since c² + d² = 1, both components require the same primitive

```text
P = H − z² H″/24.                  R − G P = O(κz⁴).
```

For a regular expansion, cancellation through order two therefore requires K = P + z² C[f] + o(z²), with C[f] independent of position. The proof below also covers local rules without a Taylor expansion. The pressure identity SG = 0 gives M⁻¹G = G exactly. Mass inversion cannot hide an incorrect gradient.

## What the energy sum requires

Write ⟨·⟩ for a period average and mean(·) for the discrete grid mean. Use unit density and area, so the requested energy is Eₘ = h² eᵀM e/2. Periodic quadrature for smooth fixed profiles contributes no order-two term. Expanding the face averages and integrating f f″ by parts gives

```text
h² ‖e‖²/2    = ⟨H⟩ − (a⁴+b⁴) z² ⟨f′²⟩/24 + O(z⁴)
h² ‖S e‖²/24 =        (a²+b²)² z² ⟨f′²⟩/24 + O(z⁴)
h² ‖L e‖²/36 = O(z⁴).
```

The unfiltered cell curl starts at κ f′. The last term contains two differences before squaring. Since ⟨H″⟩ = 0,

```text
Eₘ − mean(P) = z² C[f] + O(z⁴),       C[f] = s ⟨f′²⟩/12.
```

This coefficient is positive for a tilted, nonconstant profile. For axial flow s = 0, in agreement with the exact axial cancellation in R298. The measured global control uses K = P + (Eₘ − mean(P)) at each resolution. It has the exact sum to roundoff, and its gradient is simply G P. This diagnostic needs the known profile to evaluate P.

## A counterexample with a motionless region

Assume K is translation invariant, uses a fixed finite neighborhood of the face data and returns zero on zero input, as any homogeneous quadratic stencil does. The argument also works when the neighborhood shrinks in physical width as h tends to zero. Require the energy sum through order h², meaning mean(K) = Eₘ + o(z²), and an acceleration RMS of o(z²) for **every** sufficiently smooth periodic profile at the fixed tilt.

Choose a smooth periodic bump that vanishes on half the period and varies on the other half. On a fraction p of vertices tending to ½, all faces queried are at rest, so Q = K − P is exactly zero. Yet mean(Q) = z² C[f] + o(z²). Cauchy–Schwarz on the remaining fraction gives

```text
RMS(Q − mean(Q)) ≥ √(p/(1−p)) |mean(Q)|.
```

For the periodic endpoint gradient the smallest nonzero singular value is 2N sin(π/N). This follows by taking first differences of the grid Fourier modes. Combine it with the preceding bound, M⁻¹G = G and ‖M⁻¹‖ ≤ 1. With edge RMS defined as √(h² Σedges A²), the reverse triangle inequality gives

```text
RMS(acceleration) ≥ 2N sin(π/N) √(p/(1−p)) |mean(Q)| − O(κz⁴).
lim inf  RMS(acceleration)/z² ≥ 2π C[f] > 0.
```

This contradicts the required cancellation. Even the RMS error has an order-two lower bound. For a concrete C⁷ example take f = max(sin ξ, 0)⁸. Its mean squared derivative is 32 times the difference of the full-period means of sin¹⁴ ξ and sin¹⁶ ξ, or 429/1024. At (3,4), C[f] = 1287/160000 and the lower bound is **0.05054** in the stated normalization. The [exact arithmetic test](../../tests/test_tilted_shear.py) checks these coefficients. This bound concerns that particular profile, separate from the two sines below.

## Why one sine is misleading

For a regular fixed quadratic stencil the two-derivative part of the order-two correction beyond P has form A f′² + B f f″. This follows by multiplying the Taylor series of two nearby samples. For f = sin ξ constancy requires B = −A, and the mean fixes A = s/24. Consider the resulting local diagnostic

```text
K_local = P + z² s W/24,            W = f′² − f f″.
```

Integration by parts gives ⟨W⟩ = 2⟨f′²⟩ for every periodic profile. Thus the sum agrees through order two. For a single sine W = 1 everywhere. For the requested mixture f = sin ξ + ⅓ sin 2ξ, expanding the cross products gives

```text
W = 13/9 + (3/2) cos ξ − (1/6) cos 3ξ.
```

The offset varies despite its correct mean. Its negative gradient produces a leading acceleration, evaluated at each staggered component location,

```text
acceleration/(κz²) = (a,b) s [3 sin ξ − sin 3ξ]/48 + O(z²).
```

At (3,4) the signed coefficients are +9/625 and −3/625. The single sine and the mixture discriminate between the two potentials. The motionless-region argument above rules out the whole local class, including rules beyond this Taylor ansatz.

## Independent checks on the unchanged grid

The [driver](../../physics_first/tilted_shear_check.py) integrates the two input harmonics on the faces via their sinc factors. It uses the [unmodified R298](../../physics_first/disk_kinetic.py) rotational load, mass, gradient and mass inverse. It computes the required offset from eᵀM e directly and projects the measured acceleration onto each longitudinal sine at the native edge locations. The predicted harmonics enter only the error comparison. The tests independently use Gauss face integration, a mass eigenvalue for each input frequency, rational product-to-sum identities and the archived R298 baseline.

| Quantity at mode (3,4) | Exact coefficient | Measured at 512² | Extrapolated from 256² and 512² |
|---|---:|---:|---:|
| Sine, required shift / z² | 0.0096000 | 0.0096460 | 0.0096001 |
| Mixture, required shift / z² | 0.0138667 | 0.0139944 | 0.0138675 |
| Mixture, first harmonic / (κz²) | +0.0144000 | +0.0143793 | +0.0143998 |
| Mixture, third harmonic / (κz²) | −0.0048000 | −0.0059921 | −0.0048068 |

The extrapolation is (4 fine − coarse)/3, removing the leading order-two correction to each scaled value. The third harmonic still differs appreciably at 512² alone. The extrapolation and the exact arithmetic give separate checks.

| Cells per side | Mixture RMS, global offset | Mixture RMS, local expression | RMS after subtracting predicted local error |
|---:|---:|---:|---:|
| 64 | 0.473394 | 0.498076 | 0.472519 |
| 128 | 0.033870 | 0.043137 | 0.033819 |
| 256 | 0.0021933 | 0.0059515 | 0.0021903 |
| 512 | 0.00013825 | 0.00130637 | 0.00013806 |

On the last doubling the global error and the local residual both fell about sixteenfold. For the single sine both potentials gave the same RMS to roundoff, 0.00002159 on the finest grid. The leading local term has the right mean, but higher orders still leave a finite-grid energy mismatch of −4.81 × 10⁻⁷ on the finest mixture grid. The global sum closed to 5.56 × 10⁻¹⁷ or better. This experiment leaves the [R297 sign map](DISK_CIRCULATION.md), the wall and compressible water evolution open.

## One next test

**Separate the scalar used for force from a nonnegative energy reconstruction.** Keep M and the filtered R unchanged. For the energy, share the positive terms ½e², (S e)²/24 and (L e)²/36 among their incident vertices. For the force, try the R298 shared transverse triples with a mixed difference of the cell product U V. Derive its coefficient from the general shear primitive before coding. Check both profiles, both axes and rigid rotation, then measure the work left by using two different scalars on a field with nonzero divergence.

If K_F supplies the force and K_E accounts for the energy, the difference in the two work expressions is ρh² Σ (K_F − K_E) D e. Exact divergence-free shear alone cannot test this term. Stop for review with the signed work difference and any failed control. Defer vortex comparisons, curved boundaries, archived release and time advance. [Current handoff](../../SESSION_HANDOFF.md#next-task)
