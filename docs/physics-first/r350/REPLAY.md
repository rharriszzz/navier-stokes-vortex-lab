# Comparing the circulation thresholds at release

[Report and figure](../RING_ONSET.md) · [Preset rules](PLAN.md) · [Inputs](inputs.sha256) · [Calculation](../../../physics_first/ring_onset.py) · [Driver](../../../physics_first/ring_onset_check.py) · [Plot](../../../physics_first/plot_ring_onset.py) · [Controls](../../../tests/test_ring_onset.py) · [Archive tests](../../../tests/test_ring_onset_archive.py) · [Resources and hashes](resources.txt)

## Two rates at the same geometry

Use the [R349 cases](../ring-experiment/sensitivity.csv) and the same paired signed peak component in the left facing plane. The model uses free space, constant density, Gaussian cores, R = 15 mm and ν = 1.0034 × 10⁻⁶ m²/s. All strengths below are **per ring**, in mm²/s. The field routines use SI. Set Γ₀ = 3600 and k = Γ/Γ₀ > 0. Both rings scale together. Only the seven rows at Γ₀ supply threshold estimates. The two additional rows check the scaling at the nominal geometry. No interpolation in width, gap or tilt is assumed.

Let w = ωᵧ and let S be the area of the connected region w ≥ λ around the facing peak enclosing signed flux f Γ. Positive scaling multiplies w, its gradient and its Hessian by k, so the stationary point and negative definiteness of the in-plane Hessian persist. All initial levels and fluxes scale by k. With the [unique level on this component](../r349/REPLAY.md#why-the-closest-release-still-separates), the same region solves the scaled problem at each fraction. At release, the in-plane gradient vanishes there and the velocity lies in the plane. Thus the advective derivative term vanishes and the material rate also gives the instantaneous change in the value at the section maximum. Scaling compares **different strengths at release**. The location of a later maximum need not follow the water.

Use subscript 0 for fields at Γ₀. From the [moving boundary balance](../r339/REPLAY.md#moving-the-boundary), with a dot denoting the initial time derivative and each target held fixed in time,

    Ṡ = k Fₐ + Vₐ
    Fₐ = −∫ (w₀ ∂ᵧu₀ᵧ − u₀ · ∇w₀) dS / λ₀ = −∫ ∂ᵧu₀ᵧ dS
    Vₐ = −ν ∫ Δw₀ dS / λ₀

The flow numerator scales as k² and the viscous one as k. The denominator scales as k. For the peak, vorticity is normal to the plane and positive along +ŷ. Its material fractional rate right there is

    (Dw/Dt) / w = k Fₚ + Vₚ
    Fₚ = ∂ᵧu₀ᵧ
    Vₚ = ν Δw₀ / w₀

The Laplacian in each expression includes all three Cartesian directions. The area uses an integral and the value on the boundary. The peak uses a point value and the curvature of the field there. They need not balance at the same k. In this notation w₀ refers to a field at Γ₀, distinct from R349's normalization by the isolated line value.

## Checks on the two sets of coefficients

Read the fine paired peak-origin [budgets](../r349/budgets.csv). For each area coefficient sum the eight [R349 charges](../r349/uncertainty.csv) separately at each origin, take the larger sum and add the shift between origins. Require agreement with [R349 rates](../r349/rates.csv). Carry both errors even when comparing a total with a small residual. The earlier independent moving-loop and drift checks are covered by the verified archive and prerequisite tests.

For the peak, solve for the zero in-plane gradient for each of 128, 256 and 512 line sources per ring. Verify signed maximum, separation, divergence, curl, symmetry, [Bessel vorticity](../../../physics_first/axis_ring.py), coordinates and [saved rates](../r349/controls.json). Compare the analytic Jacobian and Laplacian with central differences of velocity and Bessel vorticity. At spacing h, differentiate uᵧ with offsets ±h along y and form second differences of w using ±h along each Cartesian axis. For each second order estimate C(h), use (4 C(h) − C(2h))/3 for the fourth order estimate. This second route shares the velocity kernel. Its vorticity evaluation avoids line quadrature. A manufactured polynomial checks nonzero y curvature and both stencils.

| Maximum absolute discrepancy in either peak coefficient, s⁻¹ | a/32 | a/64 | a/128 |
|---|---:|---:|---:|
| Second order, upper bounds | 6.01 × 10⁻⁴ | 1.51 × 10⁻⁴ | 3.76 × 10⁻⁵ |
| Fourth order, upper bounds | 7.83 × 10⁻⁷ | 4.90 × 10⁻⁸ | 3.06 × 10⁻⁹ |

[Peak checks](checks.json) gives each source count, position in the local section basis in units of a, w in s⁻¹, and pairs of values in the order (strain, fractional diffusion), both in s⁻¹. For each term add its 10⁻⁶ s⁻¹ floor, the absolute last source change, the effect of using the original preparation peak coordinates, the absolute discrepancies from both archived totals, and the fine discrepancy and absolute last offset change at **each** derivative order. The last source change was below 5.33 × 10⁻¹⁵ s⁻¹. Switching to the original peak position changed either term by less than 2.25 × 10⁻⁷ s⁻¹. The two charges together cover the earlier peak sensitivity.

[Samples](samples.csv) compares the predicted signed rates at the nine archived strengths with R349. The peak repeats for each fraction. The largest discrepancy was below 5.34 × 10⁻¹⁵ s⁻¹ for the peak and 3.65 × 10⁻¹⁴ mm²/s for area. The two additional nominal strengths also reproduce the peak position and scaled magnitude. Columns ending in delta are scaled prediction minus the coefficient calculated at that row's own strength. The zero and its error here use that row's own measurements. Each agrees with its reference estimate within summed sensitivities.

## Uncertainty and decisions

[Zeros](zeros.csv) lists the two signed coefficients and their absolute charges, in s⁻¹ for the peak and mm²/s for area. F and V must have resolved opposite signs, making the positive zero unique. With N = |V|, D = |F| and respective uncertainties eN and eD,

    Z = Γ₀ N/D
    L = Γ₀ (N−eN)/(D+eD)      U = Γ₀ (N+eN)/(D−eD)
    eZ = max(Z−L, U−Z)

Check all four corners independently. Peak strain is positive and the area flow term negative for every case. Thus for peak threshold P and area threshold A, a positive P−A implies shrinking area and weakening peak between A and P. A negative separation would imply growth of both there. Strictly require error < |value|/4. Sum errors for P−A. Across all fractions this sum is below 2.90% of the separation. The 25% and 75% comparisons test sensitivity to the definition of the section.

[Comparison](comparison.csv) gives the signed separation, the distances of each zero from each fixed band edge, their decisions, and the signed overlap length

    min(max(A,P),3960) − max(min(A,P),3240).

A negative length is a gap. Leave the intersection undecided if ordering, a band-edge comparison or length is unresolved. Charge the selected endpoints' errors, zero for a fixed band edge. The closest threshold to either edge here is over 68 mm²/s away. All intersections here are either empty or the entire open interval. Only the nonempty cases have midpoint checks.

For midpoint m charge em equal to half the summed endpoint errors. Add em to the applicable zero error when checking m−P and m−A. For either rate at m use

    error = (m/Γ₀) eF + eV + (em/Γ₀) (|F|+eF).

The archive tests check all eight combinations of uncertain strength and coefficients. Both rate signs and both distances must agree with the order and pass the strict quarter rule for a midpoint decision. The midpoint is an analytic check. No new field was generated there. All uncertainties describe numerical sensitivities under the [preset rules](PLAN.md). They exclude preparation, model and time evolution errors. Retain the [R291 requirements](../r291/PROTOCOL.md).

## Reproduce from the repository root

Use the [recorded environment](resources.txt), adapting the package and executable paths to the local installation. Keep partial outputs on failure and stop. Prior hashes and tests suffice. There is no need to rerun any previous measurement.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.onset.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..349}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r350
sha256sum -c "$ev/inputs.sha256"
prior=$(sed -n 's/^prior="\(.*\)"$/\1/p' docs/physics-first/r347/REPLAY.md)
prior="$prior tests.test_ring_width tests.test_ring_width_archive tests.test_ring_shape tests.test_ring_shape_archive tests.test_ring_sensitivity tests.test_ring_sensitivity_archive"
timeout 420 "$wp" -m unittest -v $prior
timeout 420 "$wp" -m unittest -v tests.test_ring_onset
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -m physics_first.ring_onset_check "$dir/r350"
for name in zeros.csv comparison.csv samples.csv checks.json; do
    cmp "$ev/$name" "$dir/r350/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_onset "$dir/r350" "$dir/onset.png"
cmp "$ev/onset.png" "$dir/onset.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_onset tests.test_ring_onset_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
