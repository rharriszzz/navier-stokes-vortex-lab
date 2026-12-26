#!/usr/bin/env bash
# Run at the repository root on the stack recorded in resources.txt.
set -euo pipefail
dir=$(mktemp -d "$PWD/.r386.XXXXXXXX.out")
echo "Replay in $dir"
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
export PYTHONPATH="${WATER_SCIPY_PATH:-$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB}"
wp="${WATER_PYTHON:-$HOME/.local/opt/water-acoustics/tools/bin/python}"
plot="${WATER_PLOT_PYTHON:-/usr/bin/python3}"
ulimit -v 1572864
ev=docs/physics-first/r386
partial=docs/physics-first/r374/partial.sha256

verify() {
    for r in {339..385}; do
        archive=docs/physics-first/r$r
        cat "$archive/inputs.sha256"
        grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt"
    done > "$dir/prior.sha256"
    grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" > "$dir/result.sha256"
    test "$(wc -l < "$dir/prior.sha256")" -eq 4454
    test "$(wc -l < "$partial")" -eq 29
    test "$(wc -l < "$ev/inputs.sha256")" -eq 302
    test "$(wc -l < "$dir/result.sha256")" -eq 24
    sha256sum --check --quiet "$dir/prior.sha256" "$partial" "$ev/inputs.sha256" "$dir/result.sha256"
    echo "Verified 4,454 prior entries, 29 interruption hashes, 302 inputs and 24 result hashes."
}

measure() {
    local label=$1
    shift
    /usr/bin/time -f '%e %M %x' -o "$dir/$label.time" timeout 420 "$@" 2>&1 | tee "$dir/$label.log"
    printf '%s ' "$label"
    cat "$dir/$label.time"
}

run_tests() {
    local count=$1
    shift
    measure "$count" "$wp" -m unittest "$@"
    grep -q "^Ran $count tests in " "$dir/$count.log"
    grep -qx 'OK' "$dir/$count.log"
}

# Preserve the exact R385 test selection and order as later studies are added.
names=(
    contour{,_archive} radius{,_archive} strain sections concentration snapshots{,_archive}
    balance{,_archive} material{,_archive} overlap{,_archive} exchange{,_archive} spin{,_archive}
    partition{,_archive} width{,_archive} shape{,_archive} sensitivity{,_archive} onset{,_archive}
    sides{,_archive} far calibration{,_archive} map{,_archive} grid{,_archive} cubic{,_archive}
    phase{,_archive} mixed{,_archive} offsets{,_archive} transfer{,_archive} average{,_archive}
    windows{,_archive} reconstruct{,_archive} mean_bound{,_archive} mean_range{,_archive}
    mean_direct{,_archive} mean_transfer{,_archive} assumed_width{,_archive} width_sites{,_archive}
    width_bound{,_archive} width_range{,_archive} phase_chord{,_archive} joint_shifts{,_archive}
    true_width{,_archive} slope_axes{,_archive} gap_width{,_archive} gap_point{,_archive}
    fixed_transfer{,_archive} signed_transfer{,_archive} velocity{,_archive} gain{,_archive}
    direction{,_archive} shear{,_archive} outline{,_archive} opposite{,_archive} pairs{,_archive}
)
prior=("${names[@]/#/tests.test_ring_}")

rebuild() {
    local stage=$1 name=$2 count=$3
    local saved="docs/physics-first/$stage" out="$dir/$stage"
    measure "$stage" "$wp" -u -m "physics_first.ring_${name}_check" "$out"
    measure "${stage}_plot" env -u PYTHONPATH MPLBACKEND=Agg "$plot" \
        -m "physics_first.plot_ring_$name" "$out" "$out/$name.png"
    local files=("$saved"/*.csv "$saved/$name.png")
    if [[ $stage == r379 ]]; then files+=("$saved/controls.json"); fi
    test "${#files[@]}" -eq "$count"
    test "$(find "$out" -type f | wc -l)" -eq "$count"
    local path
    for path in "${files[@]}"; do
        cmp "$path" "$out/${path##*/}"
    done
    echo "$stage matched all $count generated files."
}

verify
run_tests 843 "${prior[@]}"
# The R379 driver also compares all seven R375 and six R376 direct tables.
rebuild r379 velocity 16
rebuild r380 gain 10
rebuild r381 direction 16
rebuild r382 shear 12
rebuild r383 outline 18
rebuild r384 opposite 10
rebuild r385 pairs 11
rebuild r386 loop 12
run_tests 878 "${prior[@]}" tests.test_ring_loop tests.test_ring_loop_archive
verify
