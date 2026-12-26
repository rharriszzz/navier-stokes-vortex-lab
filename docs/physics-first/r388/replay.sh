#!/usr/bin/env bash
# Run separately with maps, traces and comparisons. See REPLAY.md.
set -euo pipefail
stage=r388
study=agreement
earlier=(retrace)
archive_entries=5130
input_count=351
result_count=15
before=911
after=941

run_comparisons() {
    rebuild r387 retrace 9
    rebuild r388 agreement 5
}

source docs/physics-first/r387/phases.sh
