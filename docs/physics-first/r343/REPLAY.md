# Measuring the overlap of two regions in a ring

[Result and figure](../RING_OVERLAP.md) · [Plan before measurement](PLAN.md) · [Input hashes](inputs.sha256) · [Geometry](../../../physics_first/ring_overlap.py) · [Driver](../../../physics_first/ring_overlap_check.py) · [Plotter](../../../physics_first/plot_ring_overlap.py) · [Controls](../../../tests/test_ring_overlap.py) · [Archive tests](../../../tests/test_ring_overlap_archive.py) · [Timings and hashes](resources.txt)

## What counts as the same water?

Let M be the region inside the [carried material loop](../r342/paths.npz) and F the connected peak component at the [fixed-circulation level](../r340/series.csv) on the same section. The marker labels never change. F is selected anew at each time. Use f = ¼, ½ and ¾ of Γ₀ = 0.0036 m²/s with the middle value primary. The saved run used ν = 1.003395 × 10⁻⁶ m²/s. The [archive checks](../r340/REPLAY.md#what-the-archive-stores) cover all five channels. The overlap uses the velocity histories for path sensitivities and the signed azimuthal vorticity w for circulation and the boundary of F.

For any part D of the section, integrate the following quantities over dA = dr dz in SI units.

```text
A(D) = ∫ᴅ dA         V(D) = ∫ᴅ r dA         C(D) = ∫ᴅ w dA
I = M ∩ F            O = M ∖ F               N = F ∖ M
M = I ∪ O            F = I ∪ N               X(F) − X(M) = X(N) − X(O)
```

Here V is volume **per radian**. Rotating the section about the axis gives 2πV. Circulation has no r factor. In the axisymmetric no-swirl reference the meridional motion carries the whole torus and [conserves V(M)](../r342/REPLAY.md#which-area-and-circulation-move-with-the-water). The measured drift is within R342 uncertainty. Use V₀ = V(M at release) from R342, including its own error.

- Common water as a fraction of all originally marked water is V(I)/V₀. The marked water outside is V(O)/V₀. Their sum is V(M)/V₀. Keep the measured small drift.
- Water from elsewhere as a fraction of the **present** contents is V(N)/[V(I)+V(N)]. Its complement is V(I)/V(F). A separate check divides V(I) by V(I)+V(O) to use the present material volume.
- The orange and teal regions in the figure represent O and N. A parcel contributes according to its position at that time. The sums carry no memory of intervening crossings. A symmetry plane of two tilted rings does not have this rule for converting sectional area to volume.

## Intersections and integration

Use the [R340 Bernstein checks](../r340/REPLAY.md#which-contour-belongs-to-the-core) on the quintic tensor spline and its variations. Use the R340 fitted peak as origin. Check oriented, nested and adequately sampled material polygons about this origin on 256 and 128 labels. The R342 tests also verify their paths about the carried marker. Keep all evaluation within the archived patch.

1. Interpolate material radius periodically in unwrapped geometric angle. Use 512 directions, with 40 radial bisections for the fixed level. Construct periodic cubic splines of both radii. Find all real piecewise polynomial roots of their difference on one turn. Check stationary values and crossing separation against the [plan](PLAN.md), including absolute slopes over 10⁻¹⁰ m per radian. At release independently verify level and radius agreement, then use one common curve.
2. Break the angular integral at every root. Subdivide to at most 0.16 radians per panel and use eight Gauss points per panel. On a ray from c at angle θ write (r,z) = c + s(cos θ,sin θ). Use 24 Gauss points with weight s ds dθ on the interval from zero to the nearer rim, then separately between the two rims. Assign the outer strip by the sign of the radial difference. This avoids subtracting two large disk integrals to get a small crescent.
3. For the second geometry fit both Cartesian coordinates of M as periodic cubic splines of the original label. Sample w on this curve at 2,048 label intervals starting at a large absolute level residual. Bracket sign changes and refine the roots with Brent’s method. Reconstruct F on 256 half-step shifted rays. Require a one-to-one match to the first set of crossings. Check endpoint mismatch below 2 nm per coordinate between the implicitly located intersections and the shifted curve at the corresponding angles. On each open arc use a midpoint to identify the inside rim. Use the whole inner rim for containment and the original material rim for the common part at release.
4. On each selected counterclockwise arc use the following Green integrands against dz with cᵣ the radial origin and P an antiderivative in r of the vorticity spline. Subtract a constant from P to reduce sensitivity to tiny endpoint mismatches.

```text
A     r − cᵣ
V     (r² − cᵣ²)/2
C     P(r,z) − P(cᵣ,c𝓏)       ∂ᵣP = w
```

Sum the inner arcs for I, then subtract I from each full Green integral to obtain O and N. For the full-domain checks compare with [R342](../r342/integrals.csv) and [R340](../r340/checks.csv). R340 saved area and signed circulation. Compute V(F) independently on its shifted full contour with Fourier differentiation and periodic trapezoids. The archive tests also check the crossing locations against a quintic path interpolation about a different center.

The tests use disks with w = 100 − 4 × 10⁷ d², where d is distance in metres from the fixed center. A shifted equal disk gives the analytic lens area. Symmetry fixes its first moment and an independent slice integral checks signed circulation, including a negative outer contribution. An axial shift with a radial shift of only 1 nm produces two large opposing terms in the volume balance. The tests also exercise containment in either direction, coincidence, tangency and near contact, seam roots, multiple roots, orientation, coarseness, patch limits and failed independent checks.

| Check over all 123 comparisons | Largest absolute discrepancy below |
|---|---:|
| Crossings from label versus polar geometry | 0.735 nm |
| Crossings after halving label count | 2.54 nm |
| Crossings after halving ray count | 0.123 nm |
| Area, volume or circulation in any part versus Green, divided by release total | 1.57 × 10⁻⁸ |
| Both domain sums and their difference versus references, divided by release total | 2.32 × 10⁻¹⁰ |

The crossing checks establish numerical agreement on the primary reconstruction. The geometry tests use sampling and floating-point arithmetic. They do not certify exact continuum intersections.

## Reading the evidence

- [parts.csv](parts.csv) gives I, O and N as common, material_only and fixed_only. The three measures are in m², m³ per radian and m²/s.
- [crossings.csv](crossings.csv) gives angle in radians, radial and axial locations in metres and the independent coordinates found in label space. Each of the 120 post-release comparisons has two rows. [checks.csv](checks.csv) gives counts, maximum crossing distances, fixed volume per radian, signed domain residuals (computed minus reference), arc discrepancies (radial minus Green) and boundary displacements.
- [uncertainty.csv](uncertainty.csv) gives absolute errors in SI units. Use a common envelope for each piece by taking the largest absolute effect over pieces for each variation. Include a part per million of the release total, arc discrepancies, the sum of absolute domain and net residuals, the full R342 error, and the R340 area error in percentage points times release area divided by 100. For area-based contributions weight by 1, the largest patch radius or the largest absolute spline coefficient. No subtraction of correlated errors.
- Separately halve angular Gauss order, radial order, material labels and rays. For crossing error take twice the maximum displacement over the three comparisons divided by the smallest sampled radius from the peak. Charge that angular span times the largest sampled strip area per radian of polar angle, per crossing.
- For the fixed rim re-solve the levels on cubic interpolation, each of four phases of alternate spatial samples and a shift up and down by one binary32 spacing. Check each changed area against R340. For each family take the largest radial displacement on the 512 rays. Also charge the change in C on the original geometry with the alternative field. Repeat the [R342 path variations](../r342/REPLAY.md#reading-the-archive-and-uncertainties) offline for the maximum displacement of any of the 256 material labels at the given output. Include cubic spatial and linear time interpolation separately, both sampling intervals, step size, precision and seed. The primary measurement always uses the saved paths.
- For each displacement d charge perimeter times d plus πd² with the same integrand weights. This estimates sensitivity to displacements that could cancel in the total areas. It intentionally overlaps some R340 and R342 terms. It is an empirical allowance, without a confidence level or estimates of the flow solver’s errors. At half circulation and 20 ms switching the velocity interpolation to linear in time contributed 0.05086 percentage points to the volume allowance, coarser fixed-field sampling 0.03165 points and all terms together 0.10296 points before denominator uncertainty.
- [series.csv](series.csv) uses percent and percentage points. The two retention changes subtract 100 from the corresponding percentage. Outside and other give the two colored shares. For each measure X, material_only, fixed_only and net use X(O), X(N) and X(N)−X(O), all divided by X(M at release). The outside and material_only_volume columns coincide. Charge both errors for a difference or sum. For x/y with uncertainties a and b use (a + |x/y| b)/(y−b) with y > b. Compare both retention normalizations and verify the volume sum with the drift.
- [controls.json](controls.json) applies the [R291 rule](../r291/PROTOCOL.md) to each departure from release or signed difference. Require one sign and less than a quarter of the absolute signal in uncertainty at 19, 19.5 and 20 ms. The 25% net area is unresolved. A direct total-area comparison has a smaller uncertainty than this partition.

## Reproduce from the repository root

First run the [R342 replay](../r342/REPLAY.md#reproduce-from-the-repository-root) including R340 and R341 in fresh disk scratch. Keep the shell, resource limits, interpreter, one-thread settings, PYTHONPATH, dir and prior from those instructions. The numerical interpreter here used Python 3.12.16 and the plotting interpreter used system Python 3.14.4. Exact bytes can depend on library versions. Stop on any failure and keep partial evidence.

```bash
set -euo pipefail
ev=docs/physics-first/r343
sha256sum -c "$ev/inputs.sha256"
grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" | sha256sum -c -
timeout 420 "$wp" -m unittest -v tests.test_ring_overlap
/usr/bin/time -v -o "$dir/overlap.time" timeout 420 "$wp" -u -m physics_first.ring_overlap_check "$dir/r343"
for name in parts.csv checks.csv crossings.csv uncertainty.csv series.csv controls.json; do
    cmp "$ev/$name" "$dir/r343/$name"
done
timeout 420 env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_ring_overlap "$dir/r343" "$dir/overlap.png"
cmp "$ev/overlap.png" "$dir/overlap.png"
timeout 420 "$wp" -m unittest -v $prior tests.test_ring_material tests.test_ring_material_archive tests.test_ring_overlap tests.test_ring_overlap_archive
```
