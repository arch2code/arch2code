#!/usr/bin/env python3
# copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

"""Writes the bench's UVM regression files from the BLOCKS table:
regr_bfmBench_uvm_xcelium.json and regr_bfmBench_uvm_vcs.json, the rows, and
ctl_bfmBench_uvm_xcelium.json, the negative controls. Edit the table here and
rerun `make regr-json-uvm`; do not edit the JSON by hand.

Each block is one UVM testbench top, run on the model, rtl and both DUTs.
A block's sc plusargs reach the SystemC side as well as the SV side. VCS
hands every plusarg to both. Xcelium hands SystemC only its non-`+`
arguments, so its files add `+systemc_args++<arg>` for each one. Each type's
plan, interfaces/<type>/<type>_testplan.md ("UVM rows"), says what each row
and control checks.
"""

import json
import sys

DUTS = {
    "model": ("model_dut", "--uvmDut model +a2c_rt_on_model=1", "mdl"),
    "rtl": ("rtl_dut", "--uvmDut rtl", "hdl"),
    "both": ("both_dut", "--uvmDut both", "both"),
    # The model DUT without +a2c_rt_on_model=1, for the rt test's guard.
    "model_unjudged": ("model_dut_unjudged", "--uvmDut model", "mdl"),
}

SIMS = {
    "xcelium": ("build_xrun/run", "USE_XCELIUM=1", "xcelium.json", 4),
    "vcs": ("build/run", "USE_VCS=1", "vcs.json", 3),
}

M, R, B = "model", "rtl", "both"
MRB = (M, R, B)

# A model DUT run whose relay stalls a backpressure: false input once
# (+sc_pause) names the break only in UVM reports: the SystemC src BFM logs
# it and its end-of-simulation count at LOG_IMPORTANT, which the rows'
# --verbosity=low leaves out, and queues it for UVM, which reports it as an
# A2C_BFM_CONTRACT UVM_ERROR. default.json fails a run on any line with that
# text, so a control pins each one.
SC_STALL = "SystemC stalled a backpressure: false producer"
UVM_BREAK = (rf"^UVM_ERROR @ \d+: reporter \[A2C_BFM_CONTRACT\] \S+:{SC_STALL} at ", 1)
SAW_STALL = (r"\[A2C_EXPECTED_ERROR\] saw the [1-9]\d* expected A2C_STALL UVM_ERROR\(s\)", 1)


def control(name, test, duts, args="", sc=(), seed_repro=False, lines=(), passes=False):
    """A negative control. duts maps each DUT the control runs on to the
    (UVM_ERROR ID, count) pairs it raises, in file order; a seed_repro
    control's duts is a tuple of DUTs. args are SV plusargs and sc SystemC
    plusargs. lines are further (regex, count) pairs the log must hold. A
    control that passes raises no UVM_ERROR and exits 0."""
    return {"name": name, "test": test, "duts": duts, "args": args, "sc": list(sc), "seed_repro": seed_repro,
            "lines": list(lines), "passes": passes}


# Each block: its +bench, the SystemC plusargs every run passes, the
# simulators it runs on when not both ("sims"), its rows as
# test -> DUTs (in file order), the DUTs of its seed_repro group with the
# random test it repeats, and its controls in file order.
BLOCKS = [
    {
        "block": "rdyVldRelay",
        "sc": ["bench=rdy_vld", "no_rate"],
        "rows": {
            "smoke": MRB,
            "random": (M, R),
            "rt": MRB,
            "fail": MRB,
            "sb_fault": MRB,
            "rt_fire": MRB,
            "model_mismatch": (B,),
        },
        "random": "random",
        "seed_repro": (M, R),
        "controls": [
            control("smoke_corrupt_RVR_SB", "smoke", {
                M: [("RVR_SB", 1)], R: [("RVR_SB", 1)], B: [("RVR_SB", 2)]},
                args="+rvr_corrupt_at=5"),
            control("sb_fault_nofault_A2C_EXPECTED_ERROR", "sb_fault",
                    {d: [("A2C_EXPECTED_ERROR", 1)] for d in MRB}, args="+rvr_corrupt_at=0"),
            control("smoke_lag1_A2C_RT_DEADLINE", "smoke",
                    {d: [("A2C_RT_DEADLINE", 70), ("A2C_RT", 7)] for d in MRB}, args="+a2c_rt_lag_cycles=1"),
            control("rt_fire_ruleoff_A2C_RT_FIRE", "rt_fire",
                    {d: [("A2C_RT_FIRE", 1)] for d in MRB}, args="+a2c_rt_lag_cycles=0"),
            control("fail_nomissing_A2C_FAIL_TEST", "fail",
                    {d: [("A2C_FAIL_TEST", 1)] for d in MRB}, args="+a2c_fail_missing_count=0"),
            control("random_alwaysready_RVR_RANDOM", "random",
                    {d: [("RVR_RANDOM", 5)] for d in (M, R)},
                    args="+uvm_set_type_override=a2c_ready_policy,a2c_always_ready_policy"),
            control("mismatch_beyond_A2C_MISMATCH_TEST", "model_mismatch",
                    {B: [("A2C_MISMATCH_TEST", 1)]}, args="+a2c_model_mismatch_at=100000"),
            control("rt_delay10_A2C_RT_GAP_REFUSAL", "rt", {
                M: [("A2C_RT_DEADLINE", 18), ("A2C_RT_GAP", 18), ("A2C_RT_REFUSAL", 24), ("A2C_RT", 6)]},
                args="--delay 10"),
            control("rt_relay_stall_A2C_RT_GAP_REFUSAL", "rt",
                    {d: [("A2C_RT_GAP", 30), ("A2C_RT_REFUSAL", 30), ("A2C_RT", 6)] for d in (R, B)},
                    sc=["relay_stall=alt"]),
            control("rt_unjudged_RVR_RT", "rt", {"model_unjudged": [("RVR_RT", 7)]}),
            # One fault, two IDs (spec section 10.2): the uncaught BFM break
            # alone fails the run while the monitor's A2C_STALLs are expected;
            # with both expected the run passes; with no stall the expected
            # break is missing.
            control("nbp_stall_uncaught_A2C_BFM_CONTRACT", "nbp_stall", {M: [("A2C_BFM_CONTRACT", 1)]},
                    args="+rvr_uncaught_bfm=1", sc=["sc_pause"], lines=[UVM_BREAK, SAW_STALL]),
            control("nbp_stall_caught_pass", "nbp_stall", {M: []}, sc=["sc_pause"], passes=True,
                    lines=[
                        (rf"\[A2C_BFM_CONTRACT\] expected, demoted to info: \S+:{SC_STALL} at ", 1),
                        (r"\[A2C_EXPECTED_ERROR\] saw the 1 expected A2C_BFM_CONTRACT UVM_ERROR\(s\)", 1),
                        SAW_STALL]),
            control("nbp_stall_nofault_A2C_EXPECTED_ERROR", "nbp_stall", {M: [("A2C_EXPECTED_ERROR", 1)]},
                    lines=[(r"\[A2C_EXPECTED_ERROR\] expected 1 A2C_BFM_CONTRACT UVM_ERROR\(s\) containing "
                            rf'"{SC_STALL}", saw 0', 1),
                           (r"\[A2C_EXPECTED_ERROR\] saw the 0 expected A2C_STALL UVM_ERROR\(s\)", 1),
                           (rf"{SC_STALL} at ", 0)]),
            control("random_newseed_A2C_SEED_REPRO", "random", (R,), seed_repro=True),
        ],
    },
    {
        "block": "pushAckRelay",
        "sc": ["bench=push_ack", "no_rate"],
        "rows": {
            "smoke": (M, R),
            "random": (M, R),
            "rt": (M, R),
            "fail": (M, R),
            "sb_fault": (M, R),
            "rt_fire": (R,),
        },
        "random": "random",
        "seed_repro": (M, R),
        "controls": [
            control("smoke_corrupt_PAR_SB", "smoke", {d: [("PAR_SB", 1)] for d in (M, R)},
                    args="+par_corrupt_at=5"),
            control("sb_fault_nofault_A2C_EXPECTED_ERROR", "sb_fault",
                    {d: [("A2C_EXPECTED_ERROR", 1)] for d in (M, R)}, args="+par_corrupt_at=0"),
            control("rt_fire_ruleoff_A2C_RT_FIRE", "rt_fire",
                    {R: [("A2C_RT_FIRE", 1)]}, args="+a2c_rt_lag_cycles=0"),
            control("fail_nomissing_A2C_FAIL_TEST", "fail",
                    {d: [("A2C_FAIL_TEST", 1)] for d in (M, R)}, args="+a2c_fail_missing_count=0"),
            control("random_alwaysready_PAR_RANDOM", "random",
                    {d: [("PAR_RANDOM", 2)] for d in (M, R)},
                    args="+uvm_set_type_override=a2c_ready_policy,a2c_always_ready_policy"),
            control("rt_delay10_A2C_RT_GAP_REFUSAL", "rt", {
                M: [("A2C_RT_GAP", 12), ("A2C_RT_REFUSAL", 9), ("A2C_RT_UNIT", 9), ("A2C_RT", 3),
                          ("PAR_RT", 3)]},
                args="--delay 10"),
            control("rt_relay_stall_A2C_RT_GAP_REFUSAL", "rt",
                    {R: [("A2C_RT_GAP", 3), ("A2C_RT_REFUSAL", 3)]}, sc=["relay_stall=long"]),
            control("rt_unjudged_PAR_RT", "rt", {"model_unjudged": [("PAR_RT", 3)]}),
            control("random_newseed_A2C_SEED_REPRO", "random", (R,), seed_repro=True),
        ],
    },
    {
        "block": "axi4StreamRelay",
        "sc": ["bench=axi4_stream", "no_rate"],
        "rows": {
            "smoke": MRB,
            "random": (M, R),
            "rt": MRB,
            "fail": MRB,
            "sb_fault": MRB,
            "rt_fire": MRB,
            "model_mismatch": (B,),
        },
        "random": "random",
        "seed_repro": (M, R),
        "controls": [
            control("smoke_corrupt_ASR_SB", "smoke", {
                M: [("ASR_SB", 1)], R: [("ASR_SB", 1)], B: [("ASR_SB", 2)]},
                args="+asr_corrupt_at=5"),
            control("sb_fault_nofault_A2C_EXPECTED_ERROR", "sb_fault",
                    {d: [("A2C_EXPECTED_ERROR", 1)] for d in MRB}, args="+asr_corrupt_at=0"),
            control("smoke_lag1_A2C_RT_DEADLINE", "smoke",
                    {d: [("A2C_RT_DEADLINE", 27)] for d in MRB}, args="+a2c_rt_lag_cycles=1"),
            control("rt_fire_ruleoff_A2C_RT_FIRE", "rt_fire",
                    {d: [("A2C_RT_FIRE", 1)] for d in MRB}, args="+a2c_rt_lag_cycles=0"),
            control("fail_nomissing_A2C_FAIL_TEST", "fail",
                    {d: [("A2C_FAIL_TEST", 1)] for d in MRB}, args="+a2c_fail_missing_count=0"),
            control("random_alwaysready_ASR_RANDOM", "random",
                    {d: [("ASR_RANDOM", 1)] for d in (M, R)},
                    args="+uvm_set_type_override=a2c_ready_policy,a2c_always_ready_policy"),
            control("mismatch_beyond_A2C_MISMATCH_TEST", "model_mismatch",
                    {B: [("A2C_MISMATCH_TEST", 1)]}, args="+a2c_model_mismatch_at=100000"),
            control("rt_delay10_A2C_RT_GAP_REFUSAL", "rt", {
                M: [("A2C_RT_DEADLINE", 6), ("A2C_RT_GAP", 6), ("A2C_RT_REFUSAL", 8), ("A2C_RT", 2)]},
                args="--delay 10"),
            control("rt_relay_stall_A2C_RT_GAP_REFUSAL", "rt",
                    {d: [("A2C_RT_GAP", 10), ("A2C_RT_REFUSAL", 10), ("A2C_RT", 2)] for d in (R, B)},
                    sc=["relay_stall=alt"]),
            control("rt_unjudged_ASR_RT", "rt", {"model_unjudged": [("ASR_RT", 3)]}),
            control("random_newseed_A2C_SEED_REPRO", "random", (R,), seed_repro=True),
        ],
    },
    {
        "block": "notifyAckRelay",
        "sc": ["bench=notify_ack", "no_rate"],
        "rows": {
            "smoke": (M, R),
            "random": (M, R),
            "fail": (M, R),
            "sb_fault": (M, R),
        },
        "random": "random",
        "seed_repro": (M, R),
        "controls": [
            control("smoke_corrupt_NAR_SB", "smoke", {d: [("NAR_SB", 1)] for d in (M, R)},
                    args="+nar_corrupt_at=1"),
            control("sb_fault_nofault_A2C_EXPECTED_ERROR", "sb_fault",
                    {d: [("A2C_EXPECTED_ERROR", 1)] for d in (M, R)}, args="+nar_corrupt_at=0"),
            control("fail_nomissing_A2C_FAIL_TEST", "fail",
                    {d: [("A2C_FAIL_TEST", 1)] for d in (M, R)}, args="+a2c_fail_missing_count=0"),
            control("random_alwaysready_NAR_RANDOM", "random",
                    {d: [("NAR_RANDOM", 2)] for d in (M, R)},
                    args="+uvm_set_type_override=a2c_ready_policy,a2c_always_ready_policy"),
            control("random_newseed_A2C_SEED_REPRO", "random", (R,), seed_repro=True),
        ],
    },
    {
        "block": "reqAckRelay",
        "sc": ["bench=req_ack", "no_rate"],
        "rows": {
            "smoke": (M, R),
            "random": (M, R),
            "fail": (M, R),
            "sb_fault": (M, R),
        },
        "random": "random",
        "seed_repro": (M, R),
        "controls": [
            control("smoke_corrupt_RAR_SB", "smoke", {d: [("RAR_SB", 1)] for d in (M, R)},
                    args="+rar_corrupt_at=5"),
            control("smoke_badanswer_RAR_SB", "smoke", {M: [("RAR_SB", 3)]}, args="+rar_bad_answer=5"),
            control("sb_fault_nofault_A2C_EXPECTED_ERROR", "sb_fault",
                    {d: [("A2C_EXPECTED_ERROR", 1)] for d in (M, R)}, args="+rar_corrupt_at=0"),
            control("fail_nomissing_A2C_FAIL_TEST", "fail",
                    {d: [("A2C_FAIL_TEST", 1)] for d in (M, R)}, args="+a2c_fail_missing_count=0"),
            control("random_answerfast_RAR_RANDOM", "random",
                    {d: [("RAR_RANDOM", 3)] for d in (M, R)}, args="+rar_answer_fast"),
            control("random_newseed_A2C_SEED_REPRO", "random", (R,), seed_repro=True),
        ],
    },
    {
        "block": "popAckRelay",
        "sc": ["bench=pop_ack", "no_rate"],
        "rows": {
            "smoke": MRB,
            "random": (M, R),
            "fail": MRB,
            "sb_fault": MRB,
            "model_mismatch": (B,),
        },
        "random": "random",
        "seed_repro": (M, R),
        "controls": [
            control("smoke_corrupt_POR_SB", "smoke", {
                M: [("POR_SB", 1)], R: [("POR_SB", 1)], B: [("POR_SB", 2)]},
                args="+por_corrupt_at=5"),
            control("sb_fault_nofault_A2C_EXPECTED_ERROR", "sb_fault",
                    {d: [("A2C_EXPECTED_ERROR", 1)] for d in MRB}, args="+por_corrupt_at=0"),
            control("fail_nomissing_A2C_FAIL_TEST", "fail",
                    {d: [("A2C_FAIL_TEST", 1)] for d in MRB}, args="+a2c_fail_missing_count=0"),
            control("mismatch_beyond_A2C_MISMATCH_TEST", "model_mismatch",
                    {B: [("A2C_MISMATCH_TEST", 1)]}, args="+a2c_model_mismatch_at=100000"),
            control("random_answerfast_POR_RANDOM", "random",
                    {d: [("POR_RANDOM", 3)] for d in (M, R)}, args="+por_answer_fast"),
            control("random_newseed_A2C_SEED_REPRO", "random", (R,), seed_repro=True),
        ],
    },
    {
        "block": "axiReadRelay",
        "sc": ["bench=axi_read", "no_rate"],
        # VCS spent 39,143 CPU seconds elaborating axiReadRelay's model
        # snapshot and failed (b218r_vcsfull2); axiWriteRelay's test package
        # is built the same way and was not reached.
        "sims": ("xcelium",),
        "rows": {
            "smoke": MRB,
            "random": (M, R),
            "fail": MRB,
            "sb_fault": MRB,
            "model_mismatch": (B,),
        },
        "random": "random",
        "seed_repro": (M, R),
        "controls": [
            control("smoke_corrupt_AXR_SB", "smoke", {
                M: [("AXR_SB", 1)], R: [("AXR_SB", 1)], B: [("AXR_SB", 2)]},
                args="+axr_corrupt_at=5"),
            control("smoke_corruptdata_AXR_SB", "smoke", {
                M: [("AXR_SB", 1)], R: [("AXR_SB", 1)], B: [("AXR_SB", 2)]},
                args="+axr_corrupt_at=5 +axr_corrupt_data"),
            control("sb_fault_nofault_A2C_EXPECTED_ERROR", "sb_fault",
                    {d: [("A2C_EXPECTED_ERROR", 1)] for d in MRB}, args="+axr_corrupt_at=0"),
            control("fail_nomissing_A2C_FAIL_TEST", "fail",
                    {d: [("A2C_FAIL_TEST", 1)] for d in MRB}, args="+a2c_fail_missing_count=0"),
            control("random_alwaysready_AXR_RANDOM", "random",
                    {d: [("AXR_RANDOM", 2)] for d in (M, R)}, args="+axr_always_ready"),
            control("mismatch_beyond_A2C_MISMATCH_TEST", "model_mismatch",
                    {B: [("A2C_MISMATCH_TEST", 1)]}, args="+a2c_model_mismatch_at=100000"),
            control("random_newseed_A2C_SEED_REPRO", "random", (R,), seed_repro=True),
        ],
    },
    {
        "block": "axiWriteRelay",
        "sc": ["bench=axi_write", "no_rate"],
        # Not on VCS, as axiReadRelay above.
        "sims": ("xcelium",),
        "rows": {
            "smoke": MRB,
            "random": (M, R),
            "fail": MRB,
            "sb_fault": MRB,
            "model_mismatch": (B,),
        },
        "random": "random",
        "seed_repro": (M, R),
        "controls": [
            control("smoke_corrupt_AXW_SB", "smoke", {
                M: [("AXW_SB", 1)], R: [("AXW_SB", 1)], B: [("AXW_SB", 2)]},
                args="+axw_corrupt_at=5"),
            control("sb_fault_nofault_A2C_EXPECTED_ERROR", "sb_fault",
                    {d: [("A2C_EXPECTED_ERROR", 1)] for d in MRB}, args="+axw_corrupt_at=0"),
            control("fail_nomissing_A2C_FAIL_TEST", "fail",
                    {d: [("A2C_FAIL_TEST", 1)] for d in MRB}, args="+a2c_fail_missing_count=0"),
            control("random_alwaysready_AXW_RANDOM", "random",
                    {d: [("AXW_RANDOM", 2)] for d in (M, R)}, args="+axw_always_ready"),
            control("mismatch_beyond_A2C_MISMATCH_TEST", "model_mismatch",
                    {B: [("A2C_MISMATCH_TEST", 1)]}, args="+a2c_model_mismatch_at=100000"),
            control("random_newseed_A2C_SEED_REPRO", "random", (R,), seed_repro=True),
        ],
    },
]


def plusargs(sim, args):
    """args as plain plusargs, then on Xcelium a +systemc_args+ copy of each."""
    plain = [f"+{a}" for a in args]
    if sim == "xcelium":
        plain += [f"+systemc_args++{a}" for a in args]
    return " ".join(plain)


def block_args(sim, blk):
    return f"--uvmTop {blk['block']} {plusargs(sim, blk['sc'])}"


def test_name(blk, test):
    return f"{blk['block']}_{test}_test"


def line(regex, count):
    return {"regex": regex, "count": count}


def expect_lines(errs, extra=(), passes=False):
    total = sum(n for _, n in errs)
    lines = [line(f"^UVM_ERROR (?!:).*\\[{eid}\\]", n) for eid, n in errs]
    return lines + [line(regex, n) for regex, n in extra] + [
        line("^UVM_ERROR (?!:)", total),
        line("^UVM_FATAL (?!:)", 0),
        line(f"^UVM_ERROR :\\s+{total}\\s*$", 1),
        line("^exit code : ", 0) if passes else line("^exit code : 1 ", 1),
    ]


def blocks(sim):
    """The blocks that run on sim: every block unless its "sims" names others."""
    return [b for b in BLOCKS if sim in b.get("sims", SIMS)]


def session(name, sim):
    binary, use, rules, jobs = SIMS[sim]
    return {
        "session": {"name": name, "jobs": jobs, "lrp": 0},
        "build": {
            "command": f"make -j8 USE_UVM=1 {use} UVM_TOP={blocks(sim)[0]['block']} uvm_snapshots",
            "command+": [f"UVM_TOPOLOGIES+={b['block']}:model,rtl,both" for b in blocks(sim)],
            # 300 s for each of a block's three snapshots, at least an hour:
            # VCS links the snapshots one at a time, about 3 minutes each.
            "timeout": max(3600, 300 * 3 * len(blocks(sim))),
        },
        "run": {
            "command": f"/usr/bin/time -f CPU_TIME_USER=%U ../../../dutRun.py {binary}",
            "args": "--seed ${RL_SEED} --verbosity=low",
            "timeout": 900,
            "rules": ["../../../config/regrRules/uvm.json", "default.json", rules],
            "count": 1,
            "seed": 1,
            "labels": ["uvm"],
        },
    }


def block_entry(sim, blk, tests):
    """A block's node in a group: its testbench, plusargs, label and tests."""
    return {
        "command+": f"{blk['block']}_uvm",
        "args+": block_args(sim, blk),
        "labels+": [blk["block"]],
        "test_group": tests,
    }


def dut_group(sim, dut, tests_of):
    """One DUT's group: each block with tests on it, its tests from tests_of."""
    key, args, label = DUTS[dut]
    group = {"args+": args, "labels+": [label]}
    for blk in blocks(sim):
        tests = tests_of(blk, dut)
        if tests:
            group[blk["block"]] = block_entry(sim, blk, tests)
    return key, group


def seed_repro_group(sim, tests_of):
    binary = SIMS[sim][0]
    group = {
        "command": f"../../../seedRepro.py ../../../dutRun.py {binary}",
        "timeout": 1800,
        "labels+": ["seed"],
    }
    for blk in blocks(sim):
        tests = tests_of(blk)
        if tests:
            group[blk["block"]] = block_entry(sim, blk, tests)
    return group


def row_tests(blk, dut):
    tests = {}
    for test, duts in blk["rows"].items():
        if dut in duts:
            name = test_name(blk, test)
            tests[name] = {"args+": f"+UVM_TESTNAME={name}"}
            if test == blk["random"]:
                tests[name].update({"count": 3, "seed": "random"})
    return tests


def row_seed_tests(blk):
    name = test_name(blk, blk["random"])
    return {f"{name}_{dut}": {"args+": f"--uvmDut {dut} +UVM_TESTNAME={name}", "seed": "random"}
            for dut in blk["seed_repro"]}


def regr(sim):
    doc = session(f"regr_bfmBench_uvm_{sim}", sim)
    for dut in MRB:
        key, group = dut_group(sim, dut, row_tests)
        doc["run"][key] = group
    doc["run"]["seed_repro"] = seed_repro_group(sim, row_seed_tests)
    return doc


def control_args(sim, blk, c):
    parts = [f"+UVM_TESTNAME={test_name(blk, c['test'])}"]
    if c["args"]:
        parts.append(c["args"])
    if c["sc"]:
        parts.append(plusargs(sim, c["sc"]))
    return " ".join(parts)


def ctl_tests(sim):
    def tests_of(blk, dut):
        tests = {}
        for c in blk["controls"]:
            if dut in c["duts"] and not c["seed_repro"]:
                test = {"args+": control_args(sim, blk, c)}
                if not c["passes"]:
                    test["expect_exit"] = "nonzero"
                test["expect_lines"] = expect_lines(c["duts"][dut], c["lines"], c["passes"])
                tests[c["name"]] = test
        return tests
    return tests_of


def ctl_seed_tests(sim):
    def tests_of(blk):
        tests = {}
        for c in blk["controls"]:
            if c["seed_repro"]:
                for dut in c["duts"]:
                    tests[f"{c['name']}_{dut}"] = {
                        "args+": f"--uvmDut {dut} " + control_args(sim, blk, c),
                        "expect_exit": "nonzero",
                        "expect_lines": [line("^A2C_SEED_REPRO FAIL: .*different digests", 1),
                                         line("^UVM_(ERROR|FATAL) (?!:)", 0)],
                    }
        return tests
    return tests_of


def ctl(sim):
    doc = session(f"ctl_bfmBench_uvm_{sim}", sim)
    for dut in DUTS:
        if any(dut in c["duts"] and not c["seed_repro"] for blk in blocks(sim) for c in blk["controls"]):
            key, group = dut_group(sim, dut, ctl_tests(sim))
            doc["run"][key] = group
    group = seed_repro_group(sim, ctl_seed_tests(sim))
    # The seed is drawn per run, so the two runs differ.
    group["args"] = "--seed random --verbosity=low"
    doc["run"]["seed_repro"] = group
    return doc


def write(path, doc):
    with open(path, "w") as f:
        f.write(json.dumps(doc, indent=4) + "\n")


def main(outdir="."):
    write(f"{outdir}/regr_bfmBench_uvm_xcelium.json", regr("xcelium"))
    write(f"{outdir}/regr_bfmBench_uvm_vcs.json", regr("vcs"))
    write(f"{outdir}/ctl_bfmBench_uvm_xcelium.json", ctl("xcelium"))


if __name__ == "__main__":
    main(*sys.argv[1:])
