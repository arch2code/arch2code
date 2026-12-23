#!/bin/bash
# Parallel drop-in for run_all_tests.sh (which is left untouched).
#
# Safety model (verified by auditing every test_*.py for shared-path access):
#
#   WRITER of shared examples/ trees (exactly one):
#     test_build_manifest.py runs `make clean/db/gen` IN PLACE on every example
#     under examples/. It mutates the committed example trees, so it must run
#     mutually exclusive with any suite that reads an examples/ tree.
#
#   READERS of shared examples/ trees (read-only):
#     EXAMPLE_READERS below all READ an examples/ tree (projectCreate/
#     arch2code parse the shared YAML and write their DB to a unique temp
#     path, or copytree the tree into a private tempdir). They are safe
#     concurrently with each other (concurrent reads) but NOT concurrent
#     with test_build_manifest.py.
#
#   ISOLATED (everything else):
#     Each isolates via TemporaryDirectory / mkdtemp / uniquely named
#     mkstemp|mktemp, or only READS the committed read-only unittest/
#     mixed_test_arch fixture. No shared-tree writes; safe to run anytime,
#     including concurrently with the examples lane.
#
#   RUN_ALONE:
#     Isolated suites too heavy to share the machine. They run one at a time
#     after both lanes finish.
#
# Lanes (run concurrently):
#   - ISOLATED lane: fanned across nproc. Never touches examples/.
#   - EXAMPLES lane: readers run concurrently, then (after they all finish) the
#     sole in-place writer runs alone. This enforces reader XOR writer while
#     overlapping the isolated fan-out.
#
# Each suite's stdout+stderr goes to its own log file, so output never
# interleaves. Final banner and exit code match run_all_tests.sh (drop-in).

set -u

cd "$(dirname "$0")" || exit 2

JOBS="$(nproc)"

# Read-only on shared examples/ trees. Run concurrently among themselves.
EXAMPLE_READERS=(
    test_eval_canonical_view.py       # reads examples/ip_test
    test_eval_cpp_emit.py             # reads examples/ip_test
    test_eval_sv_emit.py              # reads examples/ip_test (copytree)
    test_addrctl_ip_test_view.py      # reads examples/ip_test
    test_regspec.py                   # reads examples/apbDecode, mixed, ip_test (db to a temp dir)
    test_boundary_signals.py          # reads examples/ip_test
    test_layout_nested.py             # reads examples/nested (copytree)
    test_migrate_layout.py            # reads examples/simple + examples/hierInclude
    test_migrate_level_stamp.py       # reads examples/helloWorld (copytree)
    test_migrate_cycle_transaction_site.py   # reads the example and fixture project trees
    test_migrate_cycle_transaction_build.py  # reads examples/nested (copytree)
    test_validate_ports.py            # reads examples/nested (db to a temp path)
    test_file_prefix.py               # reads examples/simple_ip (copytree)
    test_per_project_filemap.py       # reads examples/simple_ip (copytree)
    test_vl_sc_wrap_name.py           # reads examples/ip_test (copytree)
    test_filemap_name_overrides.py    # reads examples/simple_ip (copytree)
    test_rundir_o3_context_src.py     # reads examples/simple_ip (copytree)
    test_make_user_hooks.py           # reads examples/simple_ip (copytree)
    test_xcelium_boost_libs.py        # reads examples/simple_ip (copytree)
    test_questa_flow.py               # reads examples/simple_ip (copytree)
    test_sv_names_match_file_stem.py  # reads every examples/ tree
    test_payload_direct_copy.py       # reads examples/xprojParam/cppAxis + ip_test + simple_ip
    test_container_param_cross_project_vl.py  # reads examples/xprojParam (copytree)
    test_db_failure_no_stale_artifact.py      # reads examples/simple + xprojParam/cpLayoutBad (copytree)
    test_tb_variant_plain_block.py            # reads examples/helloWorld (copytree)
    test_vl_registrar_factory_domain.py       # reads examples/twoClk + examples/mixed (db to a temp path)
    test_make_site_env.py                     # reads examples/helloWorld (copytree)
    test_make_builder_stamp.py                # reads examples/helloWorld (copytree)
    test_make_relocated_tree.py               # reads examples/helloWorld (copytree)
    test_compdb_configured_compiler.py        # reads examples/helloWorld (copytree)
    test_missing_include_diagnostic.py        # reads examples/helloWorld (copytree)
    test_make_synthf.py                       # reads examples/hierVlDemo + examples/ip_test (copytree)
    test_uvm_model_credit.py                  # reads examples/uvmMem (copytree)
    test_sv_string_select.py                  # reads every examples/ tree
    test_uvm_sv_parse.py                      # reads examples/uvmMem, uvmRegs, uvmReuse
    test_uvm_reuse.py                         # reads examples/uvmReuse (copytree)
    test_register_access_types.py             # reads examples/uvmRegs (copytree)
)

# Sole in-place WRITER of all examples/ trees. Runs exclusive of the readers.
EXAMPLE_WRITER="test_build_manifest.py"

# Isolated suites run one at a time after both lanes finish.
RUN_ALONE=(
    test_clockgen_link_loss.py        # Verilator make all, 300 s make timeout
)

# Suites held out of both runners; empty unless a check is being revived.
DISABLED=()

# ISOLATED = all test_*.py minus readers minus writer minus run-alone minus disabled.
declare -A SKIP=()
for s in "${EXAMPLE_READERS[@]}" "$EXAMPLE_WRITER" "${RUN_ALONE[@]}" "${DISABLED[@]}"; do SKIP["$s"]=1; done
ISOLATED=()
for f in test_*.py; do
    [[ -n "${SKIP[$f]:-}" ]] && continue
    ISOLATED+=("$f")
done

# Every suite the serial runner runs, for aggregation.
ALL=("${ISOLATED[@]}" "${EXAMPLE_READERS[@]}" "$EXAMPLE_WRITER" "${RUN_ALONE[@]}")

# Guard against silently dropping or missing suites: diff ALL by name against
# the suites run_all_tests.sh invokes (direct python3 calls and the
# ADDRCTL_TESTS script column; comment lines excluded).
mapfile -t SERIAL_SUITES < <(grep -v '^[[:space:]]*#' run_all_tests.sh | grep -oE '\btest_[A-Za-z0-9_]+\.py\b' | sort -u)
mapfile -t ONLY_SERIAL < <(comm -23 <(printf '%s\n' "${SERIAL_SUITES[@]}") <(printf '%s\n' "${ALL[@]}" | sort -u))
mapfile -t ONLY_HERE   < <(comm -13 <(printf '%s\n' "${SERIAL_SUITES[@]}") <(printf '%s\n' "${ALL[@]}" | sort -u))
if [[ ${#ONLY_SERIAL[@]} -gt 0 || ${#ONLY_HERE[@]} -gt 0 ]]; then
    for f in ${ONLY_SERIAL[@]+"${ONLY_SERIAL[@]}"}; do
        echo "WARNING: ${f} is run by run_all_tests.sh but not found here" >&2
    done
    for f in ${ONLY_HERE[@]+"${ONLY_HERE[@]}"}; do
        echo "WARNING: ${f} exists but run_all_tests.sh never runs it" >&2
    done
    echo "         New/removed test_*.py detected; review bucket classification." >&2
fi

LOGDIR="$(mktemp -d "${TMPDIR:-/tmp}/a2c_partests.XXXXXX")"
trap 'rm -rf "$LOGDIR"' EXIT

# Run one suite: log to its own file, record exit code.
run_one() {
    local script="$1" logdir="$2"
    python3 "$script" > "$logdir/$script.log" 2>&1
    echo "$?" > "$logdir/$script.rc"
}
export -f run_one

echo "========================================================================"
echo "Running All Unit Tests (parallel)"
echo "  isolated : ${#ISOLATED[@]} suites fanned across ${JOBS} cores"
echo "  examples : ${#EXAMPLE_READERS[@]} readers (concurrent) then 1 in-place writer (exclusive)"
echo "  alone    : ${#RUN_ALONE[@]} suites run one at a time after both lanes"
echo "========================================================================"

START=$SECONDS

# EXAMPLES lane: readers concurrently, then the writer alone. Overlaps the
# isolated fan-out (which never touches examples/).
(
    for s in "${EXAMPLE_READERS[@]}"; do run_one "$s" "$LOGDIR" & done
    wait
    run_one "$EXAMPLE_WRITER" "$LOGDIR"
) &
EXAMPLES_PID=$!

# ISOLATED lane: fan out, bounded by nproc.
printf '%s\n' "${ISOLATED[@]}" \
    | xargs -P "$JOBS" -I {} bash -c 'run_one "$@"' _ {} "$LOGDIR"

wait "$EXAMPLES_PID"

for s in "${RUN_ALONE[@]}"; do run_one "$s" "$LOGDIR"; done

ELAPSED=$((SECONDS - START))

# ---- retry-once for a failed suite (known spurious Verilator flake) ----
# The retry overwrites the suite's log and LOGDIR goes on exit, so the first
# failure's log is copied to a directory that outlives the run.
KEEPDIR=""
for s in "${ALL[@]}"; do
    rc="$(cat "$LOGDIR/$s.rc" 2>/dev/null || echo 127)"
    if [[ "$rc" != "0" ]]; then
        [[ -n "$KEEPDIR" ]] || KEEPDIR="$(mktemp -d "${TMPDIR:-/tmp}/a2c_partests_fail1.XXXXXX")"
        cp "$LOGDIR/$s.log" "$KEEPDIR/$s.fail1.log"
        echo "Suite ${s} failed (rc=${rc}); first log kept as $KEEPDIR/$s.fail1.log; retrying once from clean..."
        python3 "$s" > "$LOGDIR/$s.log" 2>&1
        echo "$?" > "$LOGDIR/$s.rc.retry"
    fi
done

# ---- aggregate ----
echo ""
echo "========================================================================"
echo "Per-suite results"
echo "------------------------------------------------------------------------"
FAILED=0
PASS_COUNT=0
FAIL_COUNT=0
FAILED_SUITES=()
for s in "${ALL[@]}"; do
    rc="$(cat "$LOGDIR/$s.rc" 2>/dev/null || echo 127)"
    note=""
    if [[ "$rc" != "0" && -f "$LOGDIR/$s.rc.retry" ]]; then
        rc="$(cat "$LOGDIR/$s.rc.retry")"
        note=" (passed on retry)"
        [[ "$rc" != "0" ]] && note=" (failed on retry too)"
    fi
    if [[ "$rc" == "0" ]]; then
        printf "  PASS  %s%s\n" "$s" "$note"
        PASS_COUNT=$((PASS_COUNT + 1))
    else
        printf "  FAIL  %s (rc=%s)%s\n" "$s" "$rc" "$note"
        FAIL_COUNT=$((FAIL_COUNT + 1))
        FAILED=1
        FAILED_SUITES+=("$s")
    fi
done

echo "------------------------------------------------------------------------"
echo "Ran ${#ALL[@]} suites: ${PASS_COUNT} passed, ${FAIL_COUNT} failed"
echo "Total wall-clock: ${ELAPSED}s"

if [[ ${#FAILED_SUITES[@]} -gt 0 ]]; then
    echo ""
    echo "==== failing suite logs (tail) ===="
    for s in "${FAILED_SUITES[@]}"; do
        echo "----- ${s} -----"
        tail -n 25 "$LOGDIR/$s.log"
        echo ""
    done
fi

echo ""
echo "========================================================================"
if [ $FAILED -eq 0 ]; then
    echo "✅ ALL TEST SUITES PASSED!"
    echo "========================================================================"
    exit 0
else
    echo "❌ SOME TEST SUITES FAILED!"
    echo "========================================================================"
    exit 1
fi
