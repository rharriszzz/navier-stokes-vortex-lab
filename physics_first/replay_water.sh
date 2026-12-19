#!/usr/bin/env bash
# Run one published replay after its prerequisites. See r326/REPLAY.md for
# launching in a transient service so the terminal can disconnect safely.
set -euo pipefail
if [[ $# != 2 || ( $1 != r325 && $1 != r326 && $1 != r327 && $1 != r328 ) ]]; then
    echo "Usage: $0 r325|r326|r327|r328 NEW_DIRECTORY" >&2
    exit 2
fi
case $1 in
    r325) module=water_averages ;;
    r326) module=water_transport ;;
    r327) module=water_energy ;;
    r328) module=water_force ;;
esac
ev=docs/physics-first/$1
wp=${WATER_PYTHON:-"$HOME/.local/opt/water-acoustics/tools/bin/python"}
dir=$(realpath -m -- "$2")
mkdir -- "$dir"  # A previous result must never stand in for this run.
exec >"$dir/run.log" 2>&1
stage=setup
record_result() {
    local status=$?
    if [[ $status == 0 && $stage != verified ]]; then status=1; fi
    printf '%s %d\n' "$stage" "$status" > "$dir/result.tmp"
    mv "$dir/result.tmp" "$dir/result"
    exit "$status"
}
trap record_result EXIT
export LC_ALL=C OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TMPDIR="$dir" MPLCONFIGDIR="$dir/mpl"
ulimit -v 1572864

measure() {
    stage=$1
    shift
    /usr/bin/time -v -o "$dir/$stage.txt" timeout 420 "$@"
    grep -Eq 'Elapsed .*: [0-9]' "$dir/$stage.txt"
    grep -Eq 'Maximum resident set size .*: [1-9]' "$dir/$stage.txt"
    grep -Eq 'Exit status: 0$' "$dir/$stage.txt"
}

measure tests "$wp" -m unittest -v "tests.test_$module"
measure driver "$wp" -m "physics_first.${module}_check" "$dir/$1"
stage=data
for name in phases.csv controls.json; do
    cmp "$ev/$name" "$dir/$1/$name"
done
measure plot env -u PYTHONPATH MPLBACKEND=Agg python3 -m "physics_first.plot_$module" \
    "$dir/$1" "$dir/pressure.png"
stage=figure
cmp "$ev/pressure.png" "$dir/pressure.png"
stage=verified
