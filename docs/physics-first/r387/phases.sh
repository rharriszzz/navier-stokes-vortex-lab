#!/usr/bin/env bash
# Common definitions for the three replay phases. Source from replay.sh at repository root.
set -euo pipefail
dir=$(mktemp -d "$PWD/.$stage.XXXXXXXX.out")
echo "Replay in $dir"
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl" LC_ALL=C
export VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 BLIS_NUM_THREADS=1
export PYTHONPATH="${WATER_SCIPY_PATH:-$HOME/.cache/uv/archive-v0/ZA5M4Rgyhg7TFkFB}"
wp="${WATER_PYTHON:-$HOME/.local/opt/water-acoustics/tools/bin/python}"
plot="${WATER_PLOT_PYTHON:-/usr/bin/python3}"
ulimit -v 1572864
ev=docs/physics-first/$stage
partial=docs/physics-first/r374/partial.sha256

verify() {
    for ((r=339; r<${stage#r}; r++)); do
        archive=docs/physics-first/r$r
        cat "$archive/inputs.sha256"
        grep -E '^[0-9a-f]{64}  ' "$archive/resources.txt"
    done > "$dir/prior.sha256"
    grep -E '^[0-9a-f]{64}  ' "$ev/resources.txt" > "$dir/result.sha256"
    test "$(wc -l < "$dir/prior.sha256")" -eq "$archive_entries"
    test "$(wc -l < "$partial")" -eq 29
    test "$(wc -l < "$ev/inputs.sha256")" -eq "$input_count"
    test "$(wc -l < "$dir/result.sha256")" -eq "$result_count"
    sha256sum --check --quiet "$dir/prior.sha256" "$partial" "$ev/inputs.sha256" "$dir/result.sha256"
    echo "Verified $archive_entries prior entries, 29 interruption hashes, $input_count inputs and $result_count result hashes."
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

# Preserve the exact R386 test selection and order as later studies are added.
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
    direction{,_archive} shear{,_archive} outline{,_archive} opposite{,_archive} pairs{,_archive} loop{,_archive}
)
prior=("${names[@]/#/tests.test_ring_}")
for comparison in "${earlier[@]}"; do
    prior+=("tests.test_ring_$comparison" "tests.test_ring_${comparison}_archive")
done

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

# Each invocation has a separate fresh destination. The same immutable
# inputs and outputs are checked before and after every phase.
verify
case "${1:-}" in
    maps)
        run_tests "$before" "${prior[@]}"
        rebuild r379 velocity 16
        rebuild r380 gain 10
        rebuild r381 direction 16
        rebuild r382 shear 12
        ;;
    traces)
        rebuild r383 outline 18
        rebuild r384 opposite 10
        rebuild r385 pairs 11
        rebuild r386 loop 12
        ;;
    comparisons)
        run_comparisons
        run_tests "$after" "${prior[@]}" "tests.test_ring_$study" "tests.test_ring_${study}_archive"
        ;;
    *)
        echo 'Specify maps, traces or comparisons. Run all three separately.' >&2
        exit 2
        ;;
esac
verify
