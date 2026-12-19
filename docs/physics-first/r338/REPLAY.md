# Initial radius rates · Calculation and replay

[Report](../RING_RADIUS.md) · [Predeclared checks](PLAN.md) · [Geometry and budgets](../../../physics_first/ring_radius.py) · [Driver](../../../physics_first/ring_radius_check.py) · [Tests](../../../tests/test_ring_radius.py) · [Archive checks](../../../tests/test_ring_radius_archive.py)

## Signed disk balance

Use the archived free-space Gaussian line convolution with a = 0.002 m and ν = 1.0034 × 10⁻⁶ m²/s. Increasing azimuth on the left ring has tangent **n** = +ŷ at the facing point. Reflection symmetry in y = 0 keeps the velocity in that plane and the vorticity normal to it. Use the [section basis](../../../physics_first/ring_sections.py) with second axis **n** × first axis. The center travels at **C**, the instantaneous velocity evaluated at the chosen marker. A marker starting on the peak follows the water even if the peak subsequently moves away.

Let w = **ω** · **n**. On a circle of radius r, **e** points outwards in the plane and the positive line element points along **n** × **e**. Use SI throughout. F is signed flux of w through the disk. At each fixed fraction of Γ₀ we differentiate the implicit constraint.

```text
F = f Γ₀                       Fᵣ = ∮ w ds
Fₜ = ∫disk [(ω · ∇)u_y − u · ∇w + C · ∇w + ν Δw] dA
ṙ = −Fₜ / Fᵣ                   fractional rate = ṙ / r
```

Here Fₜ is taken at fixed radius in the translating frame. The second and third terms measure advection and motion of the center separately. Stretching is w ∂ᵧu_y. By incompressibility that equals −w times the planar divergence. Combining all three gives the flux −∮ w (**u** − **C**) · **e** ds. Adding stretching to that boundary flux again would count it twice. The Laplacian in Fₜ includes the y derivative twice, i.e. ∂²w/∂y² as well as the x and z second derivatives. Reflection makes the first normal derivative vanish on the plane.

The [release kernel](../../../physics_first/ring_strain.py) sums **u**, its Jacobian J, **ω** and Δ**ω** at the disk nodes. Differentiating each Gaussian weight with respect to the target adds the factor −2(target−source)/a² to obtain ∇w. Its local signed maximum is found by zeroing both in-plane derivatives near the geometric center and checking the Hessian is negative definite. The preflight compares the line, peak and four shoulder rates against the [archived profiles](../ring-experiment/sensitivity.csv). The largest difference is 2.25 × 10⁻⁷ s⁻¹ or less. Independent central differences of velocity and analytic vorticity at a/32, a/64 and a/128 check the local projected rates including viscosity. The finest maximum is 3.04 × 10⁻⁵ s⁻¹, below 0.02 s⁻¹.

## Independent moving loop

Stokes gives F = ∮ **u** · d**l**. Parameterize the circumference at fixed angle and differentiate with respect to r, including the length of the line element. For Fₜ use the constant-density momentum equation on the translating loop. Gradients of pressure, kinetic energy and **C** · **u** integrate to zero. Since div **u** = 0, Δ**u** = −curl **ω**.

```text
Fᵣ = F/r + ∮ (J e) · dl
Fₜ = ∮ [(u − C) × ω − ν curl ω] · dl
```

This path uses velocity on the rim and [the analytic Bessel integral](../../../physics_first/axis_ring.py) of each oriented ring for the vorticity, including off-plane points. For curl **ω** use centered fourth-order differences in all three Cartesian directions. It shares the physical release geometry, velocity kernel, center and radius with the area method. It avoids disk integration of stretching and avoids the line-source Laplacian. Adding (0.25, 0, −0.125) m/s to the two velocities on both paths changed the reported speeds by less than 4 × 10⁻¹⁵ mm/s.

## Why each radius is unique here

In the plane take x < 0, on the left side of the gap. Write b for the x distance from either facing point to the midplane, S for the distance of either ring center from that plane, and c, s for the cosine and sine of 30°. The local cylindrical distances are ρ₁ = (S+x)c − sz and ρ₂ = (S−x)c − sz. Both exceed 10 mm throughout the search disks, including the peak offset of less than 0.067 mm. The left ring contributes positively to w and its reflected partner negatively. Their magnitudes are proportional to

```text
exp(−dᵢ²/a²) I₁ₑ(2Rρᵢ/a²)
```

where dᵢ is the distance to the corresponding facing point and I₁ₑ(q) = exp(−q) I₁(q). Here d₂² − d₁² = −4bx > 0 and ρ₂ > ρ₁. I₁ₑ decreases for these arguments. To see this, set y = I₁/I₀. The Bessel identities give y′ = 1 − y² − y/q. At q = 2 the series gives y ≈ 0.698 > 2/3. At any contact with q/(q+1), the difference of slopes is (q−1)/(q+1)² > 0. Thus y stays above that curve for q ≥ 2, giving I₁ₑ′ < 0. Consequently w stays positive until x = 0 where the contributions cancel. Isolation retains the positive term alone.

The analytic disk integral is therefore strictly increasing to the search edge. Search to the actual marker distance from x = 0 in a pair, and half the nominal gap in isolation. The monotone inversion uses the Bessel field, then both the line-source area integral and the velocity loop verify its result. All 24 fine rows had r Fᵣ/Γ₀ above 0.431. For 8 mm the three line-centered roots match both [earlier quadratures](../r291/assignment.csv) within 1.43 × 10⁻¹¹ mm. The positivity argument depends on this symmetric release.

## Numerical checks

Use [budgets.csv](budgets.csv) for all 216 rows. Each of 24 combinations of placement, partner presence, center and fraction has one fine row and eight single-parameter variations. The isolated positions are redundant by design. Their rates agree within 5 × 10⁻¹⁵ mm/s. The table gives maximum absolute changes relative to fine across the 24 combinations, in mm/s.

| Quantity varied | Coarse | Middle | Fine | Coarse change | Middle change |
|---|---:|---:|---:|---:|---:|
| Source nodes per ring | 128 | 256 | 512 | 4.88 × 10⁻¹⁵ | 1.47 × 10⁻¹⁴ |
| Gauss nodes in radius | 8 | 12 | 16 | 7.74 × 10⁻¹² | 1.22 × 10⁻¹⁴ |
| Periodic angular nodes | 24 | 48 | 96 | 3.54 × 10⁻¹³ | 1.09 × 10⁻¹⁴ |
| Curl offset on rim | a/32 | a/64 | a/128 | 7.37 × 10⁻⁷ | 4.34 × 10⁻⁸ |

Fine Stokes differences were below 9 × 10⁻¹⁶ Γ₀ and slope differences below 9 × 10⁻¹⁶ Γ₀/a. The largest speed discrepancy between the disk and loop was 2.90 × 10⁻⁹ mm/s or less. The first three rows are already very small. No convergence order is inferred at roundoff.

In the table of budgets, positions and radii are metres. Flux and loop are m²/s, slope and line_slope are m/s, and all terms from stretch through loop_diffusion are m²/s². The split transport column sums stretch, advection and motion. The speed, rim and drift columns are mm/s, fractional_s is s⁻¹. For [comparison.csv](comparison.csv), difference always means pair minus isolated at the same gap, center definition and fraction. The two rates are compared directly in their own units. Apply [the plan](PLAN.md) to those units, including the shift of the difference itself when changing center. The uncertainty is a sensitivity envelope for this model.

For the geometric marker, the isolated [archive](../r291/sections/n16_L80_s4.csv) has ν = 1.003395 × 10⁻⁶ m²/s. Scale the viscous contribution alone by that ratio. At h = 0.5 ms, use the four existing samples at 0, h, 2h and 3h with weights (−11, 18, −9, 2)/(6h). [Controls](controls.json) also gives linear and quadratic fits and the same checks at h = 1 and 2 ms. For half the circulation the cubic estimates at decreasing h are 0.838011, 0.839445 and 0.839616 mm/s against 0.839635 mm/s at the adjusted viscosity. This checks sampling sensitivity without advancing the fluid. No such time history exists for the pair.

## Reproduce from the repository root

On daisy, the water Python is 3.12.16 with NumPy 2.5.5 and SciPy 1.17.1. The figure uses system Python 3.14.4 and Matplotlib 3.10.7+dfsg1. Set the interpreter and package paths to equivalent local installations elsewhere. Exact bytes can depend on the platform. The output directory must be new. Stop on failure and preserve partial results.

```bash
set -eu
dir=$(mktemp -d "$PWD/.ring.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
ev=docs/physics-first/r338
sha256sum -c "$ev/inputs.sha256"
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
timeout 420 "$wp" -c 'import sys,numpy,scipy; print(sys.executable,sys.version,numpy.__version__,scipy.__version__)'
timeout 420 "$wp" -m unittest -v tests.test_ring_radius tests.test_ring_radius_archive tests.test_ring_strain tests.test_ring_sections tests.test_ring_concentration
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_radius_check "$dir/r338"
for name in controls.json comparison.csv budgets.csv; do cmp "$ev/$name" "$dir/r338/$name"; done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_radius "$dir/r338" "$dir/rates.png"
cmp "$ev/rates.png" "$dir/rates.png"
```

[Recorded resources and digests](resources.txt). The measurement ran once. All 21 targeted tests passed, including the archived budget reconstruction. The second plot from the saved tables matched byte for byte. No time advance, pressure replay, solver qualification, hardware, FEM or full historical suite.
