# Mean vorticity following the marked section

[Report and figure](../RING_SPIN.md) · [Plan before measurement](PLAN.md) · [Inputs](inputs.sha256) · [Measurement](../../../physics_first/ring_spin.py) · [Driver](../../../physics_first/ring_spin_check.py) · [Plot](../../../physics_first/plot_ring_spin.py) · [Controls](../../../tests/test_ring_spin.py) · [Archive tests](../../../tests/test_ring_spin_archive.py) · [Resources and hashes](resources.txt)

## What the mean follows

Use the [R339 component proof and orientation](../r339/REPLAY.md#why-one-component-and-one-level-suffice). The normal is +ŷ in the symmetry plane y = 0. At release mark the water within the left core's signed superlevel set w = ωᵧ ≥ λ. Its circulation C initially equals f Γ₀. From this instant let the marked region M move with the fluid, including every point on its boundary. Write A for the current area of M, m = C/A for mean normal vorticity and s = ∂ᵧuᵧ for the normal strain. Use SI units in the formulas below.

The flow remains in the plane there and vorticity is normal. Incompressibility gives planar divergence d = ∂uₓ/∂x + ∂u_z/∂z = −s. A small material area changes at rate d times its area. The local viscous term uses **all three Cartesian second derivatives** of the normal vorticity.

```text
Dₜw = s w + ν Δw                         Δw = ∂ₓₓw + ∂ᵧᵧw + ∂zzw
Ȧ = ∮ (u × dl) · ŷ = ∫ᴍ d dA
Ċ = ∫ᴍ (Dₜw + w d) dA = ν ∫ᴍ Δw dA
ṁ/m = Ċ/C − Ȧ/A = ∫ᴍ [Dₜw + (w − m)d] dA / C
```

Stretching and area weighting cancel in Ċ. In ṁ/m the effect of stretching enters through −Ȧ/A. Adding a separate stretching term again would count it twice. The final integral checks the quotient by integrating the material tendency and the change of the normalized area weights at every quadrature point. It uses the two in-plane velocity derivatives for d, independently of s. An unweighted average of fractional point rates would describe another quantity.

The main result uses the Gaussian line integral for the full spatial Laplacian and the oriented area swept out by the perimeter moving at fluid velocity. The signed starting flux and area are measured by quadrature. The integration origin is the peak, with the geometric line as a check. Re-solve the same initial flux constraint for every [R339 setting](../r339/PLAN.md). That constraint determines only the initial marking.

## Moving the velocity loop

Differentiate ∮ **u** · d**l** along the marked boundary. Use the constant-density momentum equation on the closed curve. The pressure and kinetic energy gradients integrate to zero. With J the velocity Jacobian, the three sources of change are

```text
Eulerian velocity     ∮ (u × ω) · dl − ν ∮ (curl ω) · dl
Evaluation point      ∮ (J u) · dl
Line element          ∮ u · d u
```

The last term is a closed kinetic energy differential. The evaluation point cancels the inviscid part of the first term on integration. Compute them explicitly before adding. The remaining viscous term uses a fourth-order Cartesian curl of [Bessel vorticity](../../../physics_first/ring_radius.py), including the off-plane components. Periodic Fourier differentiation supplies both d**l** and d**u**. The starting loop flux and area use ∮ **u** · d**l** and ½ ∮ (**x** × d**l**) · ŷ. This method shares the rim and velocity kernel with the main method. A uniform drift (+0.25, 0, −0.125) m/s changes the velocity used in all three terms and in the area rate.

## Peak and fixed-circulation comparisons

At the fitted peak the planar gradient of w vanishes. Evaluate (s w + ν Δw)/w at this point, checking both terms by fourth-order differences of velocity and Bessel vorticity. Use the negative-definite Hessian and position tests from [the radius study](../r338/REPLAY.md). Compare against the two isolated and two paired peak rates archived there. At 9 mm the rate is approximately +0.937 from stretching and −1.006 from diffusion, in s⁻¹. The peak is especially sensitive to diffusion because w curves sharply there. At the 50% marking the integrated circulation loss relative to the starting circulation is only about 0.697 s⁻¹.

For the [R339 contour](../r339/comparison.csv) the mean rate is −Ȧꜰ/A since its circulation stays fixed. Write N for entry minus exit from [R344](../r344/rates.csv). The moving strips are at the boundary value λ. They contribute λ N to the fixed contour's circulation rate relative to the marked water. Hence

```text
0 = Ċ + λ N                       Ȧꜰ = Ȧ + N
marked rate − fixed rate = N (1/A − λ/C) = (N/A)(1 − λ/m)
```

At 9 mm, N is positive and the rim is weaker than the mean. The material mean rises while the fixed mean falls. Check the marked rate by rebuilding both contributions from the two directional rates, the level and the R344 water area rate. The input level and release geometry are shared. The [archive tests](../../../tests/test_ring_spin_archive.py) also verify the last identity.

## Controls and sensitivity

For an initially straight Gaussian column with uniform axial strain σ and transverse velocity −σ **r**/2 added to the swirl, let z = −log(1−f) and a = 0.002 m. Integrating the gradient at radius a√z gives

```text
A = πa²z                  Ȧ = −σ A                 C = f Γ₀
Ċ = −4ν Γ₀ z(1−f)/a²      ṁ/m = σ − 4ν z(1−f)/(a² f)
```

The [six controls](controls.json) include pure diffusion and σ = 2 s⁻¹. Circulation loss is identical for each matched pair. A two-parcel test with unequal areas, rotation and strain checks the weight correction where the two contributions do not separately vanish.

The [264 budgets](budgets.csv) include both isolated placements, both pairs, both origins and three fractions. Each fine row has ten one-setting variations. The table gives upper bounds on absolute changes from middle to fine for the primary inputs, or the independent derivative for the offset. The last column compares origins. Units use mm and s.

| Quantity | Sources | Radial | Angles | Level tolerance | Offset | Origin |
|---|---:|---:|---:|---:|---:|---:|
| A | 8e−15 | 4e−14 | 4e−14 | 8.3e−10 | 0 | 2e−14 |
| C | 1e−12 | 2e−12 | 4e−12 | 1.2e−7 | 0 | 2e−12 |
| λ | 6e−14 | 2e−13 | 3e−13 | 9.4e−9 | 0 | 2e−13 |
| Ȧ | 2.4e−13 | 1.3e−13 | 2.9e−13 | 1.3e−10 | 0 | 2.7e−13 |
| Ċ | 3e−12 | 3e−12 | 2e−12 | 3.7e−8 | 6.3e−5 | 7e−13 |
| Peak w | 1.2e−13 | 0 | 0 | 0 | 0 | 0 |
| Peak Dₜw | 1.4e−12 | 0 | 0 | 0 | 1.1e−5 | 0 |

At fine resolution the area rates from the moving rim and planar divergence agree within 2.63 × 10⁻¹³ mm²/s. The two viscous rates agree within 4.19 × 10⁻⁶ mm²/s². The shifted loop changes the circulation rate by at most 4.87 × 10⁻¹¹ mm²/s² and the area rate by less than 5.69 × 10⁻¹⁴ mm²/s. The largest discrepancies in fractional mean rate are below 4.66 × 10⁻⁹ s⁻¹ for the moving loop, 1.81 × 10⁻¹⁴ for the weighted interior and 1.25 × 10⁻¹⁴ for the R344 reconstruction. Peak fractional rates agree with the differenced values within 2.48 × 10⁻⁹ s⁻¹.

Follow the [preset plan](PLAN.md). The [uncertainty table](uncertainty.csv) charges independent split errors, drift, archive discrepancies, floors, last refinements and the origin change. For peak tendency, sum the absolute stretching and viscous differences separately. Include the R338 rate discrepancy scaled by peak vorticity. In Ċ charge the stretching cancellation, loop motion cancellation, line element and viscous discrepancy in absolute value. A product includes the cross term δx δy. Divide by the lower denominator bound when propagating absolute errors for a quotient. Add the two errors when comparing measurements, even where inputs are shared. For the R344 check, propagate both directional uncertainties and the water rate error. The main fixed mean uses the direct R339 area rate and its own error. Each sign requires error strictly below one quarter of the magnitude. These are numerical sensitivities at fixed inputs. They do not cover model or preparation uncertainty.

## File guide

- [Budgets](budgets.csv) use mm² for area, mm²/s for flux and area rate, mm²/s² for flux rates including stretch, weight and the four loop terms. Level and peak are in s⁻¹, peak tendencies in s⁻². Fields named mean are fractional rates in s⁻¹. Fields prefixed saved are signed residuals against R339. Margin, descent, condition and rim error are dimensionless as in R339.
- [Rates](rates.csv) stores initial mean vorticity in initial. The fields circulation and squeeze are Ċ/C and −Ȧ/A. Their sum is marked. Local and fixed are the two comparison rates. The two minus columns subtract those readings from marked. The inferred flux field gives Ċ from the directional rates. Each residual subtracts the corresponding R344 reconstruction. Difference rows subtract matched isolated results after evaluating ratios. Sign fields retain unresolved results, including the tiny differences between independently reconstructed rates.
- [Controls](controls.json) gives the two analytic columns and the displacement of the isolated ring. [Resources](resources.txt) includes verification, timings and evidence hashes.

## Reproduce from the repository root

Use a fresh disk directory. The paths below refer to the recorded daisy environment. Adapt interpreter and dependency locations on another system. Exact bytes may depend on library versions. Keep partial output on failure and stop at the prescribed checks.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.spin.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in 339 340 341 342 343 344 345; do
    ev=docs/physics-first/r$r
    sha256sum -c "$ev/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
done
prior="tests.test_ring_contour tests.test_ring_contour_archive tests.test_ring_radius tests.test_ring_radius_archive tests.test_ring_strain tests.test_ring_sections tests.test_ring_concentration tests.test_ring_snapshots tests.test_ring_snapshots_archive tests.test_ring_balance tests.test_ring_balance_archive tests.test_ring_material tests.test_ring_material_archive tests.test_ring_overlap tests.test_ring_overlap_archive tests.test_ring_exchange tests.test_ring_exchange_archive"
timeout 420 "$wp" -m unittest -v $prior
timeout 420 "$wp" -m unittest -v tests.test_ring_spin
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_spin_check "$dir/r345"
for name in budgets.csv rates.csv uncertainty.csv controls.json; do
    cmp "$ev/$name" "$dir/r345/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_spin "$dir/r345" "$dir/spin.png"
cmp "$ev/spin.png" "$dir/spin.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_spin tests.test_ring_spin_archive
```
