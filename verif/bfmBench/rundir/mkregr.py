#!/usr/bin/env python3
# copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

"""Writes regr_bfmBench.json, the bench's regression. Edit the rows here and
rerun `make regr-json`; do not edit the JSON by hand.

Function rows run on seeds 1, 2 and 3. Misuse and oracle rows pin the exact
lines they expect, payloads included, so they run on seed 1 only. A random
sweep of the function rows:

    ../../../regrLauncher.py -j8 regr_bfmBench.json --attr run.seed=random --count 20

Each row gets one --scTimeLimit sized from its transfer count, so a lost beat
or a missing done report ends the run with "Premature end of test detected"
instead of the launcher's timeout. Plan: interfaces/rdy_vld/rdy_vld_testplan.md.
"""

import json
import re
import sys

SEEDS = [1, 2, 3]
N_DEFAULT = 256
N_LONG = 10000

RV = "bfmBench.uRdyVld"
CLK2 = "bfmBench.uRdyVldClk2"
HDL = {
    "T1": f"tb.{RV}.uSnd.dut_hdl.rdyVldSnd_hdl_sv_wrapper.dut",
    "T3": f"tb.{RV}.uRelay.dut_hdl.rdyVldRelay_hdl_sv_wrapper.dut",
    "T4": f"tb.{RV}.dut_hdl.rdyVldBench_hdl_sv_wrapper.dut",
}
VOTER = "tb.external.uVoter"
LOWERED = "HDL lowered ready after the sample point where the model's call completed"


def q(s):
    return re.escape(s)


def line(regex, count):
    return {"regex": regex, "count": count}


EXIT1 = line("^exit code : 1", 1)
PREMATURE = line(q("Premature end of test detected"), 3)


def time_limit(n):
    """Microseconds for n transfers per lane: eight 10 ns clocks a transfer,
    which covers the slowest pattern mix, and 5 us for reset and the drain."""
    return n * 8 * 10 // 1000 + 5


def row(args="", n=N_DEFAULT, limit=None, **kw):
    """A test row. kind is function (default), misuse or oracle; any row that
    pins lines runs on seed 1 only."""
    full = f"{args} --scTimeLimit {limit or time_limit(n)}".strip()
    if n != N_DEFAULT:
        full = f"+n={n} {full}"
    d = {"args+": full}
    kind = kw.pop("kind", "function")
    d["labels+"] = [kind] + kw.pop("labels", [])
    if "expect_lines" in kw or "expect_exit" in kw:
        d["seed"] = 1
        d["count"] = 1
    d.update(kw)
    return d


def oracle(args, lines, exit_nonzero=True, kind="oracle"):
    kw = {"kind": kind, "expect_lines": lines}
    if exit_nonzero:
        kw["expect_exit"] = "nonzero"
    return row(args, **kw)


def delays():
    return {
        "delay10": row("--delay 10 +delayed", labels=["delay"]),
        "delay7": row("--delay 7 +delayed", labels=["delay"]),
        "delay_rand": row("--delay 10 --delayMode randFull +delayed +gap=rand +stall=rand", n=N_LONG, labels=["delay"]),
    }


def patterns(arg, prefix, modes=("alt", "long", "rand")):
    return {f"{prefix}_{m}": row(f"+{arg}={m}") for m in modes}


G5 = row("+gap=rand +stall=rand +no_rate", n=N_LONG)


# B1 and G17: lane B of the sender drops payload n/2 and sends n-1, or sends
# n+1. At seed 1 payload 128 of lane B is 0889338698, payload 129 is
# 1d677263dc and payload 256 is 1b68526812.
def model_extra(first_rcv, last_rcv):
    return [line(q(f"BENCH_ERROR tb.{RV}.{first_rcv}.inB transfer 256 beyond the 256 expected: d:0x1b68526812"), 1),
            line(q(f"BENCH_ERROR tb.{RV}.{last_rcv}.inB transfer 256 beyond the 256 expected: d:0x1b68526812"), 3),
            EXIT1]


def model_drop():
    return [line(q(f"BENCH_ERROR tb.{RV}.{r}.inB transfer 128 is d:0x1d677263dc, expected d:0x0889338698"), 1)
            for r in ("uRcv", "uEnds.uEndRcv")] + [PREMATURE, EXIT1]


def t4(path):
    return q(f"{HDL['T4']}.{path}")


def t4_mismatch(got):
    """Both T4 receivers report lane B's transfer 128 as got; the voter fails
    both receivers' reports."""
    return [line(t4(f"uRcv.uLaneB transfer 128 is {got}, expected 0889338698"), 1),
            line(t4(f"uEnds.uEndRcv.uLaneB transfer 128 is {got}, expected 0889338698"), 1),
            line(q(f"BENCH_ERROR {VOTER}.rdyVld") + "(Ends)?" + q("RcvDone reported a failed check"), 4),
            EXIT1]


def done_line(port, passed, ran, count):
    return line(q(f"DONE {VOTER}.{port} pass {passed} ran {ran}"), count)


T0 = {
    "g1": row(),
    "g5_long": row(n=N_LONG),
    "g17_extra": oracle("+bad_extra", model_extra("uRcv", "uEnds.uEndRcv")),
    "g17_drop": oracle("+bad_drop", model_drop()),
}

T1 = {
    "g1": row(),
    **patterns("gap", "g4_gap"),
    "g5_long": G5,
    "g11_poll": row("+sc_poll"),
    **delays(),
    "rv9_pause": oracle("+sc_pause", [
        line(q(f"{RV}.uSnd.outN_bfm_inst:SystemC stalled a backpressure: false producer at "), 1),
        line(q(f"{RV}.uSnd.outN_bfm_inst:SystemC stalled a backpressure: false producer, 3 clock edges in total"), 1),
        line(q(f"BENCH_ERROR tb.{RV}.uRcv.inN transfer 8 is d:0x0000000200, expected d:0x0000000040"), 1),
        PREMATURE, EXIT1], kind="misuse"),
    "g17_corrupt_model": oracle("+bad_corrupt", [
        line(q(f"BENCH_ERROR tb.{RV}.uRcv.inB transfer 128 is d:0x0889338699, expected d:0x0889338698"), 1),
        line(q(f"BENCH_ERROR {VOTER}.rdyVldRcvDone reported a failed check"), 3),
        EXIT1]),
    "g17_extra": oracle("+bad_extra", model_extra("uEnds.uEndRcv", "uRcv")),
    "g17_drop": oracle("+bad_drop", model_drop()),
}

T2 = {
    "g1": row(),
    **patterns("stall", "g3_stall"),
    "g5_long": G5,
    "rv1_comb": row("+rdy_mode=comb"),
    **delays(),
    # RV7 also covers R1: ready changes between the falling edge and the edge.
    "rv7_lower": oracle("+bad_lower", [
        line(q(f"{RV}.uRcv.inB_bfm_inst:{LOWERED} at "), 3),
        line(q(f"{RV}.uRcv.inB_bfm_inst:{LOWERED}, 1 clock edges in total"), 1),
        EXIT1], kind="misuse"),
    "rv8_stall": oracle("+bad_stall", [
        line(q(f"{RV}.uRcv.inN_bfm_inst:HDL stalled a backpressure: false interface at "), 1),
        line(q(f"{RV}.uRcv.inN_bfm_inst:HDL stalled a backpressure: false interface, 3 clock edges in total"), 1)],
        exit_nonzero=False, kind="misuse"),
}


def r13(port):
    return oracle("+bad_comb +sc_pair +no_rate", [
        line(q(f"{RV}.{port}.inB_bfm_inst:{LOWERED} at ") + ".*"
             + q("BFM ports that drove a pin from then to the edge: ") + ".*" + q(f"tb.{RV}.{port}.inC_bfm_inst"), 3),
        line(q(f"{RV}.{port}.inB_bfm_inst:{LOWERED}, 256 clock edges in total"), 1),
        EXIT1], kind="misuse")


def g14(bfm):
    return oracle("+sc_paced +no_rate", [
        line(q(f"{RV}.{bfm}_bfm_inst:") + ".*" + q("the model came back exactly one clock after each of 32 transfers"), 1)],
        exit_nonzero=False, kind="misuse")


T3 = {
    "g1": row(),
    **patterns("relay_stall", "g13_relay_stall"),
    "g5_long": G5,
    "g11_poll": row("+sc_poll"),
    "g18_pair": row("+sc_pair +rdy_mode=data"),
    **delays(),
    "r13_comb": r13("uRelay"),
    "g14_paced": g14("uRelay.outA"),
    "g17_extra": oracle("+bad_extra", [
        line(q(f"BENCH_ERROR {HDL['T3']}.uLaneB in: transfer 256 beyond the 256 expected, at clock 257: 1b68526812"), 1),
        *model_extra("uEnds.uEndRcv", "uRcv")]),
    "g17_drop": oracle("+bad_drop", [
        line(q(f"BENCH_ERROR {HDL['T3']}.uLaneB in: ready at clock 256 with no beat offered, transfer 255 due at clock 256"), 1),
        *model_drop()]),
}

T4 = {
    "g1": row(),
    **patterns("stall", "g3_stall"),
    **patterns("gap", "g4_gap"),
    **patterns("relay_stall", "g13_relay_stall"),
    "g5_long": G5,
    "rv1_comb": row("+rdy_mode=comb"),
    "g17_drop": oracle("+bad_drop", [
        line(t4("uRcv.uLaneB transfer 128 is 1d677263dc, expected 0889338698"), 1),
        line(t4("uEnds.uEndRcv.uLaneB transfer 128 is 1d677263dc, expected 0889338698"), 1),
        line(t4("uRelay") + "2?" + q(".uLaneB in: ready at clock 256 with no beat offered, transfer 255 due at clock 256"), 2),
        PREMATURE, EXIT1]),
    "g17_extra": oracle("+bad_extra", [
        line(t4("uRelay") + "2?" + q(".uLaneB in: transfer 256 beyond the 256 expected, at clock 257: 1b68526812"), 2),
        line(t4("uRcv.uLaneB transfer 256 beyond the 256 expected, at clock 258: 1b68526812"), 1),
        line(t4("uEnds.uEndRcv.uLaneB transfer 256 beyond the 256 expected, at clock 258: 1b68526812"), 1),
        line(q(f"BENCH_ERROR {VOTER}.rdyVld") + "(Ends)?" + q("RcvDone reported a failed check"), 4),
        EXIT1]),
    "g17_dup": oracle("+bad_dup", t4_mismatch("0c613270e3")),
    "g17_corrupt": oracle("+bad_corrupt", t4_mismatch("0889338699")),
    "g17_reorder": oracle("+bad_reorder", t4_mismatch("1d677263dc")),
    "g17_idle": oracle("+bad_idle", [
        line(t4("uRelay") + "2?" + q(".uLaneB in: ready at clock 129 with no beat offered, transfer 128 due at clock 129"), 2),
        line(t4("u") + "(Ends\\.uEnd)?" + q("Snd.uLaneB transfer 128 at clock 130, expected clock 129"), 2),
        line(t4("u") + "(Ends\\.uEnd)?" + q("Rcv.uLaneB ready at clock 130 with no beat offered, transfer 128 due at clock 130"), 2),
        line(q(f"BENCH_ERROR {VOTER}.rdyVld") + "(Ends)?" + q("SndDone reported a failed check"), 2),
        line(q(f"BENCH_ERROR {VOTER}.rdyVld") + "(Ends)?" + q("RcvDone reported a failed check"), 4),
        EXIT1]),
    "g17_nodone": oracle("+bad_nodone", [
        done_line("rdyVldSndDone", 1, 1, 1),
        done_line("rdyVldEndsSndDone", 1, 1, 1),
        line(q(f"DONE {VOTER}.rdyVldRcvDone "), 0),
        line(q(f"DONE {VOTER}.rdyVldEndsRcvDone "), 0),
        done_line("rdyVldClk2SndDone", 1, 0, 1),
        done_line("rdyVldClk2RcvDone", 1, 0, 1),
        PREMATURE, EXIT1]),
    # S4: the RTL sender breaks a rule on the pins; the next hop's check fires.
    "r1_negedge": oracle("+bad_r1", [
        line(t4("uRelay") + "2?" + q(".uLaneB R1: a pin changed between the falling edge and clock 129"), 2),
        *t4_mismatch("0889338699")]),
    "r2_wait_rdy": oracle("+bad_r2 +relay_stall=alt", [
        line(t4("uRelay") + "2?" + q(".uLaneB R2: vld never seen high with ready low under a relay pattern"), 2)],
        exit_nonzero=False),
    "r3_withdraw": oracle("+bad_r3 +relay_stall=alt", [
        line(q("Assertion failed in ") + t4("uRelay") + "2?" + q(".uLaneB: BENCH_ERROR ") + ".*"
             + q("R3: vld or data changed before the transfer"), 1),
        line("%Error: .*rdyVldLanes.sv:[0-9]+: Verilog \\$stop", 1)]),
    "r8_reset_vld": oracle("+bad_reset_vld", [
        line(q("Assertion failed in ") + t4("uRelay") + "2?" + q(".uLaneA: BENCH_ERROR ") + ".*"
             + q("R8: vld high in reset"), 1),
        line("%Error: .*rdyVldLanes.sv:[0-9]+: Verilog \\$stop", 1)]),
}

T5 = {
    "g1": row(),
    **patterns("stall", "g3_stall"),
    **patterns("gap", "g4_gap"),
    "g5_long": G5,
    "g18_pair": row("+sc_pair +rdy_mode=data"),
    **delays(),
    "r13_comb": r13("uEnds"),
    "g14_paced": g14("uEnds.inA"),
}

CLK2_T1 = {"g1": row(), "g4_gap_alt": row("+gap=alt")}
CLK2_T2 = {"g1": row(), "g3_stall_alt": row("+stall=alt"), "delay7": row("--delay 7 +delayed", labels=["delay"])}
CLK2_T3 = {"g1": row(), "g13_relay_stall_alt": row("+relay_stall=alt"), "delay7": row("--delay 7 +delayed", labels=["delay"])}
CLK2_T4 = {"g1": row(), "g3_stall_rand": row("+stall=rand"), "g4_gap_rand": row("+gap=rand"),
           "g13_relay_stall_rand": row("+relay_stall=rand")}

SELECTOR = {
    "no_bench": oracle("", [
        line(q("BENCH_ERROR no endpoint ran: +bench= names no bench"), 3), EXIT1]),
    "delayed_alone": oracle("+bench=rdy_vld +delayed", [
        line(q("BENCH_ERROR +delayed and --delay must be given together"), 3), EXIT1]),
}


def topo(label, args, tests):
    return {"labels+": [label], "args+": args, "test_group": tests}


def bench(name, tests):
    return {"labels+": [name], **{t: topo(t, f"+bench={name}" + (f" {a}" if a else ""), rows)
                                  for t, (a, rows) in tests.items()}}


regr = {
    "session": {"name": "regr_bfmBench", "jobs": 1, "lrp": 1},
    "build": {"command": "make -j8 all VL_DUT=1", "timeout": 600},
    "run": {
        "command": "build/run bfmBench",
        "args": "+seed=${RL_SEED}",
        "timeout": 120,
        "rules": ["default.json"],
        "count": len(SEEDS),
        "seed": SEEDS,
        "labels": [],
        "selector": {"labels+": ["selector"], "test_group": SELECTOR},
        "model_tests": {
            "labels+": ["mdl"],
            "rdy_vld": bench("rdy_vld", {"T0": ("", T0)}),
            "rdy_vld_clk2": bench("rdy_vld_clk2", {"T0": ("", {"g1": row()})}),
        },
        "hdl_tests": {
            "labels+": ["hdl"],
            "rdy_vld": bench("rdy_vld", {
                "T1": (f"--vlInst {RV}.uSnd", T1),
                "T2": (f"--vlInst {RV}.uRcv", T2),
                "T3": (f"--vlInst {RV}.uRelay", T3),
                "T4": (f"--vlInst {RV} +rcv_first=2", T4),
                "T5": (f"--vlInst {RV}.uEnds +rcv_first=2 +rcv_store_bursts", T5),
            }),
            "rdy_vld_clk2": bench("rdy_vld_clk2", {
                "T1": (f"--vlInst {CLK2}.uSnd", CLK2_T1),
                "T2": (f"--vlInst {CLK2}.uRcv", CLK2_T2),
                "T3": (f"--vlInst {CLK2}.uRelay", CLK2_T3),
                "T4": (f"--vlInst {CLK2} +rcv_first=2", CLK2_T4),
            }),
        },
    },
}

with open(sys.argv[1] if len(sys.argv) > 1 else "regr_bfmBench.json", "w") as f:
    json.dump(regr, f, indent=2)
    f.write("\n")
