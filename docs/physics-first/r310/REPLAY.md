# Reproduce the pressure and weak circulation comparison

[Scientific R310](../PRESSURE_CIRCULATION.md) is request R329. Run from the repository root. The [diagnostic](../../../physics_first/pressure_circulation.py) and [driver](../../../physics_first/pressure_circulation_check.py) need NumPy and a long double wider than binary64. Plotting needs Matplotlib. On PC/WSL2 daisy the numerical interpreter was Python 3.12.16 with NumPy 2.5.5 and a 64-bit significand for long double. Plotting used system Python 3.14.4 and Matplotlib 3.10.7. Byte matches depend on the environment.

```bash
set -eu
wp="$HOME/.local/opt/water-acoustics/tools/bin/python"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
scratch=$(mktemp -d "$PWD/.r310.XXXXXXXX.out")
export TMPDIR="$scratch" MPLCONFIGDIR="$scratch/mpl"
ev=docs/physics-first/r310
"$wp" -m unittest -v tests.test_pressure_circulation
/usr/bin/time -v -o "$scratch/timing.txt" "$wp" -m physics_first.pressure_circulation_check "$scratch/check"
for file in compatibility.json mixtures.json signs.npz; do cmp "$ev/$file" "$scratch/check/$file"; done
env -u PYTHONPATH MPLBACKEND=Agg python3 -m physics_first.plot_pressure_circulation \
  "$scratch/check" "$scratch/check/pressure.png"
cmp "$ev/pressure.png" "$scratch/check/pressure.png"
```

To check the older water results, also run the [R309 replay](../r309/REPLAY.md) including its R308 block. It uses the water environment with SciPy and CoolProp. R310 uses prescribed waves, so the new driver needs no archived vortex fields.

## Reading the evidence

- [compatibility.json](compatibility.json) records fractions as exact strings. For the quartics, G denotes endpoint differences and Agrad denotes transverse means of the exact gradient. The wave rows give signed errors at (h/2, h/2), RMS, maxima, orders and independent checks. The direct binary64 area discrepancy retains the cancellation seen during reference development. The corrected binary64 reference must agree with both the analytic area and direct extended-precision endpoints.
- [mixtures.json](mixtures.json) groups 11 cases per spacing. Each case gives R, σ, the measured face RMS ratio when rotation is present, and the two absolute limits. The reference checks are in pressure, first rotational mode, second rotational mode order. The method keys original, reconstructed and separated mean C e, B e and B(e − g) + C g. Errors use the analytic perimeter of the signed rotational field. Pressure change is relative to zero pressure at the same σ. Missing orders denote the coarsest grid or a norm at or below the comparison limit. Indices (i, j) count from zero in x and y with centers ((i+½)/n, (j+½)/n).
- [signs.npz](signs.npz) stores the true and three measured sign classes at the listed map case (n, R, σ). Each array is indexed [j, i] with y increasing upwards. The [plotter](../../../physics_first/plot_pressure_circulation.py) checks the counts and circled example before drawing [pressure.png](pressure.png).
- Use a fresh output directory. The first file is written after all exact and wave controls pass. A second-stage control failure leaves it available and prevents the final comparison archive. A JSON serialization error during development came from a NumPy boolean. Converting the roundoff scale to a Python float fixed the output without changing the experiment.

## Validation on daisy

The 145 earlier tests and [12 new tests](../../../tests/test_pressure_circulation.py) passed. A separate calculation uses stream-function endpoint differences for the rotational face means, second differences of the cell derivatives for the correction, a mixed difference for pressure leakage and area averages for the reference. It reconstructs the counts, norms, examples and archived map. The earlier replay matched R301, R302 and R304–R309 measurements, three field archives and six plots byte for byte. The R310 replay matched both JSON files, the sign archive and the plot. [Timing](resources.txt) is outside the byte comparisons. The combined driver took 1.05 s with peak RSS 76,084 KiB and zero reported swaps.
