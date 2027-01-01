#!/usr/bin/env bash
# Invoke each of the twenty-eight phases separately in the order in REPLAY.md.
set -euo pipefail
stage=r438
study=lag_reference
earlier=(retrace agreement secant flight parity tangent remainder signal order ambiguity
         consistent coexist allowance separation contact reuse movements registration frontier rounding components clearance display arrows vertical anchors hidden alignment origin baseline unequal mismatch lag coupling signs gaps intervals lag_sign)
archive_entries=51322
input_count=1621
result_count=47
before=2056
exact_tests=46
arc_tests=54
plan_tests=55
joint_tests=52
band_tests=60
report_tests=64
edge_tests=71
step_tests=65
mismatch_tests=67
zero_tests=76
sequence_tests=91
readings_tests=105
bias_count=131
added=146

# Keep each command separately timed under the original limit.
part=${1:-}
case "$part" in
    prerequisites|bias_prerequisites|maps|comparisons|response|rounding|recording|starts|intervals|lag_sign|exact_lag|lag_arc|lag_plan|lag_joint|lag_band|lag_report|lag_edges|lag_steps|lag_mismatch|lag_zero|lag_sequence|lag_readings|lag_bias|lag_reference|tests|bias_tests|reference_tests)
        set -- comparisons
        ;;
    traces) ;;
    *)
        echo 'Specify one of the twenty-eight phases in REPLAY.md.' >&2
        exit 2
        ;;
esac

# Release the earlier suites' caches between processes, preserving the R437 order.
prerequisites() {
    run_tests "$before" "${prior[@]}"
    run_tests "$exact_tests" tests.test_ring_exact_lag tests.test_ring_exact_lag_archive
    run_tests "$arc_tests" tests.test_ring_lag_arc tests.test_ring_lag_arc_archive
    run_tests "$plan_tests" tests.test_ring_lag_plan tests.test_ring_lag_plan_archive
    run_tests "$joint_tests" tests.test_ring_lag_joint tests.test_ring_lag_joint_archive
    run_tests "$band_tests" tests.test_ring_lag_band tests.test_ring_lag_band_archive
    run_tests "$report_tests" tests.test_ring_lag_report tests.test_ring_lag_report_archive
    run_tests "$edge_tests" tests.test_ring_lag_edges tests.test_ring_lag_edges_archive
    run_tests "$step_tests" tests.test_ring_lag_steps tests.test_ring_lag_steps_archive
    run_tests "$mismatch_tests" tests.test_ring_lag_mismatch tests.test_ring_lag_mismatch_archive
    run_tests "$zero_tests" tests.test_ring_lag_zero tests.test_ring_lag_zero_archive
    run_tests "$sequence_tests" tests.test_ring_lag_sequence tests.test_ring_lag_sequence_archive
    run_tests "$readings_tests" tests.test_ring_lag_readings tests.test_ring_lag_readings_archive
}

# Check the field-by-field reconstruction and the reloaded inputs in a
# separate process. Use the original plotting code on the rebuilt tables.
rebuild_bias() {
    local saved=docs/physics-first/r437 out="$dir/r437" path
    measure r437 "$wp" -u -m physics_first.ring_lag_reference_inputs "$out"
    grep -Fxq 'Reconstructed 26 R437 tables with 284273 rows and checked the R432 certificates.' "$dir/r437.log"
    measure r437_plot env -u PYTHONPATH MPLBACKEND=Agg "$plot" \
        -m physics_first.plot_ring_lag_bias "$out" "$out/lag_bias.png"
    local files=("$saved"/*.csv "$saved/lag_bias.png")
    test "${#files[@]}" -eq 27
    test "$(find "$out" -type f | wc -l)" -eq 27
    for path in "${files[@]}"; do
        cmp "$path" "$out/${path##*/}"
    done
    echo 'r437 matched all 27 generated files.'
}

run_comparisons() {
    case "$part" in
        prerequisites|tests)
            prerequisites
            ;;
        bias_prerequisites|bias_tests)
            run_tests "$bias_count" tests.test_ring_lag_bias tests.test_ring_lag_bias_archive
            ;;
        maps)
            rebuild r379 velocity 16
            rebuild r380 gain 10
            rebuild r381 direction 16
            rebuild r382 shear 12
            ;;
        comparisons)
            rebuild r387 retrace 9
            rebuild r388 agreement 5
            rebuild r389 secant 11
            rebuild r390 flight 7
            rebuild r391 parity 9
            rebuild r392 tangent 16
            rebuild r393 remainder 17
            ;;
        response)
            rebuild r394 signal 15
            rebuild r395 order 7
            rebuild r396 ambiguity 6
            rebuild r397 consistent 6
            rebuild r398 coexist 10
            rebuild r399 allowance 7
            rebuild r400 separation 7
            rebuild r401 contact 6
            rebuild r402 reuse 9
            rebuild r403 movements 10
            rebuild r404 registration 10
            rebuild r405 frontier 8
            measure audit "$wp" -m physics_first.ring_frontier_lp "$dir/r405"
            ;;
        rounding)
            rebuild r406 rounding 8
            rebuild r407 components 7
            rebuild r408 clearance 7
            rebuild r409 display 8
            rebuild r410 arrows 7
            ;;
        recording)
            rebuild r411 vertical 8
            rebuild r412 anchors 10
            rebuild r413 hidden 8
            rebuild r414 alignment 8
            rebuild r415 origin 7
            ;;
        starts)
            rebuild r416 baseline 7
            rebuild r417 unequal 8
            rebuild r418 mismatch 7
            rebuild r419 lag 9
            rebuild r420 coupling 8
            ;;
        intervals)
            rebuild r421 signs 8
            rebuild r422 gaps 10
            rebuild r423 intervals 10
            ;;
        lag_sign)
            rebuild r424 lag_sign 11
            ;;
        exact_lag)
            rebuild r425 exact_lag 12
            ;;
        lag_arc)
            rebuild r426 lag_arc 14
            ;;
        lag_plan)
            rebuild r427 lag_plan 14
            ;;
        lag_joint)
            rebuild r428 lag_joint 14
            ;;
        lag_band)
            rebuild r429 lag_band 14
            ;;
        lag_report)
            rebuild r430 lag_report 13
            ;;
        lag_edges)
            rebuild r431 lag_edges 16
            ;;
        lag_steps)
            rebuild r432 lag_steps 17
            ;;
        lag_mismatch)
            rebuild r433 lag_mismatch 17
            ;;
        lag_zero)
            rebuild r434 lag_zero 19
            ;;
        lag_sequence)
            rebuild r435 lag_sequence 21
            ;;
        lag_readings)
            rebuild r436 lag_readings 25
            ;;
        lag_bias)
            rebuild_bias
            ;;
        lag_reference)
            rebuild r438 "$study" 28
            ;;
        reference_tests)
            run_tests "$added" "tests.test_ring_$study" "tests.test_ring_${study}_archive"
            ;;
    esac
    verify
    exit 0
}

source docs/physics-first/r387/phases.sh
