# Reproduce the moving vortex reconstruction

[Scientific R311](../ELLIPTIC_RECONSTRUCTION.md) is request R330. Run from the repository root with the [R308 water environment](../r308/REPLAY.md). On daisy this used Python 3.12.16, NumPy 2.5.5, SciPy 1.17.1, CoolProp 7.2.0 and a 64-bit significand for long double. Plotting used system Python 3.14.4 and Matplotlib 3.10.7. Byte comparisons depend on the environment. The SciPy path is specific to this host. Omit that export when SciPy is already available.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export PYTHONPATH="$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r311.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r311
"$wp" -m unittest -v tests.test_elliptic_reconstruction
/usr/bin/time -v -o "$scratch/resources.txt" "$wp" -m physics_first.elliptic_reconstruction_check "$scratch/r311"
for file in controls.json loops.npz; do cmp "$ev/$file" "$scratch/r311/$file"; done
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_elliptic_reconstruction \
  "$scratch/r311" "$scratch/r311/patches.png"
cmp "$ev/patches.png" "$scratch/r311/patches.png"
```

The [driver](../../../physics_first/elliptic_reconstruction_check.py) requires a fresh output directory. It repeats R309 and its prerequisites, then the R310 pressure controls before the [new calculation](../../../physics_first/elliptic_reconstruction.py). A failed prerequisite or independent check prevents the patch archive. To compare the earlier files byte for byte too, run the [R309 replay](../r309/REPLAY.md) including R308, and the [R310 replay](../r310/REPLAY.md) in separate scratch directories.

## Recover a patch

Each case prefix in [controls.json](controls.json) selects the same squares, in the same order, in [core.npz](../r307/core.npz), [translation.npz](../r308/translation.npz), [faces.npz](../r309/faces.npz) and [loops.npz](loops.npz). All 16 new arrays per prefix are signed. R307 supplies the indices, area Γ and physical diffusion D. For σ = 0, +1 or −1 use U = 0.08 σ m/s. Form the outward flux F from R307 `outward` plus σ times R308 `edge`.

- Reconstructed `sampled_loop` is Γᴮ in m²/s. Use Γ as the denominator. The material rate with exact faces is S = (`sampled_advection` + σ `sampled_translation` + `sampled_diffusion` + F)/Γ. The original measurement uses the same keys in R309.
- Use `R301` or `R302` for transport and `stress` for viscosity. Prefix both keys by `plus_` or `minus_` for moving cases. All these terms are integrated fixed-square rates in m²/s². G = (transport + stress + F)/Γ. For the original loop take the stationary terms from R307 and moving terms from R308.
- Measurement error is S − D/Γ. Evolution error is G − S. To reproduce the 20 transport reversals in the report, select the 22 wrong signs for G with R302 at 0.3125 mm and positive travel. Replace just its stress term with `sampled_diffusion` in the sum. Conversely, retaining numerical stress and using the sampled transport gives zero wrong signs on those 22 patches. The [tests](../../../tests/test_elliptic_reconstruction.py) check both sums at either speed.
- `leading_measurement`, `leading_R301` and `leading_R302` give the leading errors in the change due to positive travel, in s⁻¹. Multiply by σ and add the measurement and relevant evolution prediction for the total. The remainder is the signed change minus that prediction.

Within a pooled row, `replacement` compares original to reconstructed at fixed face rates. In `counts`, the sampled pairs compare rest to the given speed, and grid pairs compare exact to numerical faces at that speed. `from_rest` compares grid results at zero and nonzero speed. Unresolved pairs are excluded from sign changes. The norms in `change` use differences formed on each square before pooling. Orders are log₂ of successive ratios when both norms exceed the rate comparison tolerance. The [plotter](../../../physics_first/plot_elliptic_reconstruction.py) reads the two R309 markers and the strongest newly reversed patch at the original spacing and positive travel.

## Validation on daisy

The 157 earlier and 13 new targeted tests passed. An independent reconstruction used area transport in place of the outward flux and verified paired counts, norms, cancellations and opposite-speed flips. R301, R302 and R304–R311 measurements, five array archives and eight figures replayed byte for byte. The first [timed run](resources.txt) took 36.52 s including prerequisites with peak RSS 300,124 KiB and zero reported swaps. Its two data files were moved up from the fresh run directory. Timing is outside the byte comparisons. The checkout supplied scratch space because /tmp was nearly full.
