# Measuring the bias from using the far side as a control

[Report and figure](../RING_SIDES.md) · [Rules fixed beforehand](PLAN.md) · [Input manifest](inputs.sha256) · [Geometry and comparisons](../../../physics_first/ring_sides.py) · [Driver](../../../physics_first/ring_sides_check.py) · [Tests](../../../tests/test_ring_sides.py) · [Archive checks](../../../tests/test_ring_sides_archive.py) · [Figure code](../../../physics_first/plot_ring_sides.py) · [Resources](resources.txt)

## Orientation

Use the [same two releases](../RING_CONTOUR.md) in free space at constant density. Take gap g = 8 or 9 mm, R = 15 mm, core scale a = 2 mm, Γ = 3,600 mm²/s per ring, ν = 1.0034 × 10⁻⁶ m²/s. Write c = cos 30°, s = sin 30°, S = g/2 + Rc. The centers are (±S,0,0). Removing the right ring gives the isolated control at the same placement.

At y = 0 the velocity lies in the plane. The tangent on the left ring is +ŷ at P = (−g/2,0,−Rs) and −ŷ at Q = (−g/2−2Rc,0,Rs). Set n equal to that tangent. With w = ω · n, the loop around each peak must advance from the outward radial vector e toward n × e. Using the facing normal at Q would reverse the signed circulation. The measured area always encloses f Γ of the total signed field in the selected connected component, with f fixed in time.

At Q use a half turn about the direction of the drift (2,0,−1), with matrix

    [ 3   0  −4 ]
    [ 0  −5   0 ] / 5
    [−4   0  −3 ]

It has determinant +1 and maps −ŷ to +ŷ. Rotate both oriented source loops, their axes, the point and the section basis. This allows the unchanged [signed field and integrator](../../../physics_first/ring_sensitivity.py) to handle both crossings. Back in the laboratory frame independently evaluate the Bessel rim field, ∮u · dl, oriented area and normal strain integral. Off-plane tests check velocity, Jacobian, vector vorticity, Laplacian and signed gradient under the rotation. The original drift of (0.25,0,−0.125) m/s is the same in both frames.

## Which component is enclosed?

For P use the [facing bound](../r349/REPLAY.md#why-the-closest-release-still-separates). At Q the two contributions to w are **both positive**. In the plane the positive cylindrical radii for these lobes are

    ρL = −(S+x)c + sz            ρR = (S−x)c − sz.

At Q these equal R and gc + R(3c²−s²). Both vary at most one unit per unit distance. Within 1.44a, the left radius divided by a stays between 6.06 and 8.94 and the right exceeds 17.02. The entire search stays more than 27.10 mm from the midplane. The nearest point on the right circle is its facing point (g/2,0,−Rs) for all points in the search disk, since ρR is positive and y = 0. Its distance from Q in units of a is

    D = √[(g+2Rc)²+(2Rs)²]/a = 18.5721 or 19.0306.

Each magnitude is proportional to exp(−d²) I₁ₑ(2Rρ/a²), where d is distance to the respective nearest point in units of a. From the [Bessel bound](../r338/REPLAY.md#why-each-radius-is-unique-here) the scaled Bessel factor decreases and its log derivative along a unit ray in scaled coordinates has magnitude below k = 1/6.06. At distance ≤ b from Q, the difference of squared distances is at least D²−2Db. The right-to-left vorticity ratio is therefore at most p(b) = exp(−D²+2Db), below 2.70 × 10⁻¹²⁷ at b = 1.44. This bound concerns vorticity. Both rings still contribute to the velocity and its derivatives.

Normalize by w₀, the isolated line value. Either integration origin lies within 0.04a of Q. For scaled ray length t ≤ 0.30 the left term alone is at least exp(−0.34²−0.34k), hence w/w₀ > 0.842. At t = 1.40 the total is at most exp(−1.36²+1.44k)(1+p(1.44)) < 0.200. On l ≤ t ≤ h, b = h+0.04, the left logarithmic derivative is at most −2(l−0.04)+k and the magnitude of the right one is bounded by 2(D+b)+k. Thus

    −∂ₜw/w₀ ≥ exp(−b²−kb) [2(l−0.04)−k−p(b)(2(D+b)+k)].

The right side exceeds 0.101 on [0.30,1] and 0.173 on [1,1.40]. Dropping the partner preserves these bounds. Each level in [0.21,0.81] w₀ has one regular crossing on every ray around the peak. The outer low ring isolates this component. The flux decreases strictly with level. The two numerical endpoint integrals bracket all three targets on both sides, with minimum fine margin above 0.040 Γ. The smallest measured scaled descent exceeds 0.587 and the minimum −λ F′(λ)/Γ exceeds 0.249 for enclosed flux F.

## Independent budgets

Use the [moving-boundary derivation](../r339/REPLAY.md#moving-the-boundary) with w signed along each local normal. In either orientation ∂ₙuₙ = ∂ᵧuᵧ. For contour level λ, area A and outward normal speed V,

    b = w ∂ᵧuᵧ − u · ∇w + ν Δw
    Ȧ = −∫ b dA / λ = −∫ ∂ᵧuᵧ dA − ν ∫ Δw dA / λ
    V = (b − λ̇)/|∇w|              ∮ V dl = Ȧ.

The second expression for Ȧ follows by incompressibility, symmetry and w = λ on the boundary. The Laplacian includes all three Cartesian second derivatives. The independent [moving loop](../r339/REPLAY.md#independent-change-of-the-circulation-loop) differentiates both the evaluation point and the line element. It uses fourth-order rim differences for curl, gradient, Laplacian and strain. The routes share the contour and velocity kernel. Both include the rigid velocity shift check. A straight diffusing Gaussian verifies each fraction against −4πν log(1−f) for area rate in SI.

[Budgets](budgets.csv) contains 48 fine determinations, each with ten one-setting variations. Source counts are 128/256/512, radial orders 8/12/16, angular counts 32/64/128, relative level tolerances 10⁻⁵/10⁻⁹/10⁻¹⁴ and difference offsets a/32, a/64, a/128. Use 49 bisections per ray. Flux and loop are in m²/s. Stretch, advection, diffusion and their loop counterparts are in m²/s² before conversion to area rates. The low and high residuals are flux divided by Γ minus f. The frame x column uses the integration coordinates. [Laboratory checks](controls.json) give unrotated rim positions, geometry, Gaussian tests, independent strain estimates and reference discrepancies.

| Maximum absolute discrepancy on the fine grid | Upper bound |
|---|---:|
| Either flux from target, divided by Γ | 8.89 × 10⁻¹⁶ |
| Relative slope difference | 5.39 × 10⁻⁹ |
| Edge rate divided by level, s⁻¹ | 7.57 × 10⁻⁷ |
| Area rate, mm²/s | 2.52 × 10⁻⁸ |
| Equivalent radius speed, mm/s | 2.90 × 10⁻⁹ |
| Level rate, s⁻² | 8.06 × 10⁻⁷ |
| Drift effect on area rate, mm²/s | 3.56 × 10⁻¹² |
| Drift effect on level rate, s⁻² | 7.92 × 10⁻⁸ |
| Lab strain integral against flow term, mm²/s | 4.31 × 10⁻¹³ |

All 24 facing area rates matched the archived R339 values. In isolation the largest side difference was below 7.32 × 10⁻¹³ mm²/s and changing placement gave below 3.31 × 10⁻¹³ mm²/s.

## Signed comparisons

[Uncertainty](uncertainty.csv) stores the floor, drift, independent discrepancy and last change for each of the five refinements. Use the loop value for the difference offset. For total area rate sum absolute flow and viscous discrepancies plus the loop shape discrepancy. For speed divide that charge by 2π times the equivalent radius. For the level and split terms use their individual discrepancies. Use the larger sum over origins plus the absolute shift between them, with the peak origin for the estimate.

[Comparison](comparison.csv) gives total, flow and viscosity in mm²/s. Write F and B for paired facing and far rates, I and J for matching isolated rates. The effect E = F−I and contrast C = F−B are both negative for total area. The signed bias C−E = I−B equals (I−J)−(B−J). Recomputing I−B from the two moving loops agreed with the nested difference within 3.20 × 10⁻¹² mm²/s for both origins across all terms.

Add both errors for each subtraction, including eC+eE for bias even though F cancels. The direct column uses eI+eB. Resolve a sign only for error strictly below one quarter of its magnitude. Divide by E only when resolved. For the relative bias 100(C−E)/E, bound all four corners of the numerator and denominator intervals. The relative error column is in percentage points. A negative ratio means an underestimate when the effects have the same sign. The report gives the positive share missed. A blank ratio denotes an unresolved denominator. The approximation test applies to each row separately, with the six total rates governing the decision. Every far-side viscous change and isolated flow sign remains unresolved. These sensitivities cover numerical variation at release only.

## Reproduce from the repository root

Use the [recorded environment](resources.txt) or adjust the interpreter and package paths for the local installation. Exact bytes may depend on platform. Use fresh disk scratch. Keep partial results and stop on failure. Prior measurements need only hashes and tests.

```bash
set -euo pipefail
dir=$(mktemp -d "$PWD/.sides.XXXXXXXX.out")
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
ulimit -v 1572864
for r in {339..350}; do
    archive=docs/physics-first/r$r
    sha256sum -c "$archive/inputs.sha256"
    grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt" | sha256sum -c -
done
ev=docs/physics-first/r351
sha256sum -c "$ev/inputs.sha256"
prior=$(sed -n 's/^prior="\(.*\)"$/\1/p' docs/physics-first/r347/REPLAY.md)
prior="$prior tests.test_ring_width tests.test_ring_width_archive tests.test_ring_shape tests.test_ring_shape_archive tests.test_ring_sensitivity tests.test_ring_sensitivity_archive tests.test_ring_onset tests.test_ring_onset_archive"
timeout 420 "$wp" -m unittest -v $prior
timeout 420 "$wp" -m unittest -v tests.test_ring_sides
/usr/bin/time -v -o "$dir/measure.time" timeout 420 "$wp" -u -m physics_first.ring_sides_check "$dir/r351"
for name in comparison.csv budgets.csv uncertainty.csv controls.json; do
    cmp "$ev/$name" "$dir/r351/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_sides "$dir/r351" "$dir/sides.png"
cmp "$ev/sides.png" "$dir/sides.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_sides tests.test_ring_sides_archive
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
```
