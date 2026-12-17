# Reproduce the static force and work comparison

[Scientific R300](../SPLIT_WORK.md) uses the [split formulas](../../../physics_first/split_work.py), [static driver](../../../physics_first/split_work_check.py), [plotter](../../../physics_first/plot_split_work.py) and [seven new tests](../../../tests/test_split_work.py). The [R298 grid](../../../physics_first/disk_kinetic.py) now exposes its filtered cell velocity. Its [control driver](../../../physics_first/disk_kinetic_check.py) accepts separate functions for the force potential and the mass energy. Defaults and thresholds are preserved. The R298 and R299 archived measurements replayed byte for byte.

Run from the repository root on daisy. The measured water environment used Python 3.12.16, NumPy 2.5.5, CoolProp 7.2.0 and cached SciPy 1.17.1. Omit the cache line when SciPy is installed. Plotting used system Python 3.14.4 and Matplotlib 3.10.7. The following commands write replay results to a new scratch directory.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
scratch=$(mktemp -d /tmp/vortex-r300.XXXXXXXX)
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r300
"$wp" -m unittest -v tests.test_split_work tests.test_tilted_shear tests.test_disk_kinetic \
  tests.test_disk_circulation tests.test_disk_spokes tests.test_disk_staggered \
  tests.test_disk_mass_balance tests.test_rotating_disk tests.test_liquid_imex_2d \
  tests.test_water_shear tests.test_liquid_imex tests.test_water_acoustics
"$wp" -m physics_first.disk_kinetic_check "$scratch/r298"
cmp docs/physics-first/r298/controls.json "$scratch/r298/controls.json"
"$wp" -m physics_first.tilted_shear_check "$scratch/r299.json"
cmp docs/physics-first/r299/controls.json "$scratch/r299.json"
"$wp" -m physics_first.split_work_check "$scratch/r300.json"
cmp "$ev/controls.json" "$scratch/r300.json"
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_split_work \
  "$scratch/r300.json" "$scratch/work.png"
cmp "$ev/work.png" "$scratch/work.png"
```

All 72 targeted tests passed. The [JSON](controls.json) and [plot](work.png) reproduced byte for byte. The [timed driver](resources.txt) took 4.09 s at 194,864 KiB peak RSS with zero reported swaps. Timings are machine dependent. No wall, disk release, vortex matrix, equation-of-state evolution or physical time step enters the comparison.

## Reading the evidence

- The initial controls use the [R298 definitions](../r298/REPLAY.md#reading-the-evidence). For R300 the kinetic sum, sign and extrema refer to K_E. The axial, advection and full fixed-density power checks use K_F. The rejected filter must still reproduce −1/3. A failed prerequisite stops before the disturbance comparison.
- The [R299 sampler](../../../physics_first/tilted_shear_check.py) gives exact transverse face means on the periodic unit square. The shear records use mode (3,4) with second-sine amplitude 0 or 1/3. Square grids have 64, 128, 256 and 512 cells per side. The velocity, kinetic energy and power in this comparison are dimensionless. RMS uses h² per sample with both components included for edges. The energy sum must be nonnegative locally and agree with the mass norm to relative error below 10⁻¹³. Maximum divergence must be below 64 N times binary64 machine epsilon.
- In each shear record the potential means and four cosine coefficients describe the vertex fields. Coefficients are twice the grid mean against the indicated harmonic at phases 1 through 4 times the native vertex, edge or cell phase. Each acceleration has two sine series and one curl cosine series. Modes outside this set vanish analytically for these quadratic stencils. The field checks compare the signed acceleration difference with G(K_F − K_E) and the signed potential gap with the order-two expansion.
- The probe uses the mixture at both signs of the base velocity. An η no larger than 64 times binary64 machine epsilon times the maximum absolute potential divided by h stops the test before normalization. At 512² η was 0.05695 against a noise scale of 4.92 × 10⁻¹² or less. For each of eight base fields use one fixed w, recompute both loads at each sign of four amplitudes and use the same velocity arrays for the two formulas. This gives eight base evaluations plus 64 perturbed ones.
- In each evaluation, density tendency is −ρ D M e. Compare this to −ρ D e independently. The force term uses the solved M⁻¹(R − G K) and the velocity derivative ρ M e. The recorded work is the sum of the force and density contributions. The formula column uses the separate potential difference and D e. Their absolute difference must stay within 10⁻¹³. This tests the matched control with an actual solve even though its formula vanishes identically.
- For the scalar derivative hold both tendencies fixed. Sample T(r ± τ ṙ, e ± τ ė) and divide the signed difference by 2τ for τ = 1/64, 1/128, 1/256, 1/512. All densities stayed above 0.949. Along this line T is cubic. The final estimate (4 fine − coarse)/3 cancels the exact quadratic slope error, and must agree with measured work within 10⁻¹². These τ evaluations are separate from the ε sweep. No state is advanced.
- A nonpositive centered slope, failed work control or insensitive probe stops the driver with exit 1. Exit 0 means the comparison completed. The measured nonzero slope rules out energy compatibility of the tested split. It is the predicted negative scientific result.
