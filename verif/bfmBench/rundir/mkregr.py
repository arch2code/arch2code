#!/usr/bin/env python3
# copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

"""Writes regr_bfmBench.json, the bench's regression. Edit the rows here and
rerun `make regr-json`; do not edit the JSON by hand.

Function rows run on seeds 1, 2 and 3. Misuse and oracle rows pin the exact
lines they expect, payloads included, so they run on seed 1 only. A random
sweep of the function rows:

    ../../../regrLauncher.py -j8 regr_bfmBench.json --attr run.seed=random --count 20

Each run passes its seed twice: +seed= seeds the bench's traffic and
--seed seeds the --delay random streams (randFactory), so a seed gives the
same delay draws every run and another seed gives other draws. The rows that
pin lines run on seed 1, so their delay seed is 1 too.

Each row gets one --scTimeLimit sized from its transfer count, so a lost beat
or a missing done report ends the run with "Premature end of test detected"
instead of the launcher's timeout. Plans: interfaces/<type>/<type>_testplan.md
for every type the bench runs.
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


# main.cpp ends a failing run with "exit code : <n> ", one space after the
# code; the anchors match code 1 only, not 10 to 19.
EXIT1 = line("^exit code : 1 $", 1)
PREMATURE = line(q("Premature end of test detected"), 3)

# Order-agnostic pins. A failing run logs each error once where it happens,
# and its last two lines repeat the last error it raised (errorCode keeps the
# last fail(); main.cpp adds "; elapsed time: ..."). The body counts do not
# depend on process order; which error is last does when two of them come in
# one timestep, such as the done reports of an endpoint and its Ends twin, or
# two receivers that see the same extra transfer. So a pin counts body lines
# only, and the two trailer lines are pinned to the set of errors that may be
# last: each error keeps its exact count, and only their order is left open.
TRAILER = "; elapsed time: "


def body(regex):
    """regex on the lines a run logs as they happen, not its two trailer lines."""
    return "^(?!.*" + q(TRAILER) + ")" + (regex[1:] if regex.startswith("^") else ".*" + regex)


def trailer(regexes):
    """The two trailer lines repeat one of regexes, each matched from the
    start of its message."""
    return line("^(?:" + "|".join(regexes) + ")" + q(TRAILER), 2)


def last_of(*regexes):
    """Errors raised once each, in one timestep, any of which may be last."""
    return [line(body(r), 1) for r in regexes] + [trailer(regexes)]


# A voter pin is one done port's report, or an endpoint and its Ends twin
# with (Ends)?. Each port reports a failed check or done twice at most once,
# so such a pin matches at most one body line per port, and a count beyond
# that includes the two trailer lines. order_agnostic() moves those two lines
# from the pin that held them to a trailer pin over every voter error of the
# row that is logged, so the order of same-timestep reports cannot change the
# verdict and every body count stays exact.
VOTER_PIN = q(f"BENCH_ERROR {VOTER}.")


def order_agnostic(lines):
    pins, moved = [], 0
    for e in lines:
        if not e["regex"].startswith(VOTER_PIN):
            pins.append(e)
            continue
        ports = 2 if "(Ends)?" in e["regex"] else 1
        logged = e["count"] - 2 if e["count"] > ports else e["count"]
        if not 0 <= logged <= ports or (logged == 0 and e["count"] > 0):
            raise ValueError(f"voter pin {e['regex']} count {e['count']} fits no report")
        moved += e["count"] - logged
        pins.append(dict(e, logged=logged))
    if moved not in (0, 2):
        raise ValueError(f"voter pins hold {moved} trailer lines: {lines}")
    if moved == 0:
        return [{k: v for k, v in e.items() if k != "logged"} for e in pins]
    out = [line(body(e["regex"]), e["logged"]) if "logged" in e else e for e in pins]
    return out + [trailer([e["regex"] for e in pins if e.get("logged")])]


def order_agnostic_rows(node):
    for k, v in node.items():
        if k == "expect_lines":
            node[k] = order_agnostic(v)
        elif isinstance(v, dict):
            order_agnostic_rows(v)


def sva_failed(path, text):
    """The expected lines when an SVA check in the bench RTL fails. path is a
    regex for the lane that fails. benchAssertFail logs the first failure and
    stops the run before the vote. Run on Verilator and Xcelium; the VCS rows
    are generated and not run."""
    return [line(q("benchAssert:BENCH_ERROR ") + path + q(f" {text}"), 1), PREMATURE, EXIT1]


def both_chains(h4, block):
    """A T4 topology runs the fault on both chains, and either chain's check
    can run first: uRelay or uRelay2, u<block> or uEnds.uEnd<block>."""
    if block == "Relay":
        return q(f"{h4}.uRelay") + "2?"
    return q(f"{h4}.u") + "(Ends\\.uEnd)?" + q(block)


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


def oracle(args, lines, exit_nonzero=True, kind="oracle", limit=None):
    kw = {"kind": kind, "expect_lines": lines}
    if exit_nonzero:
        kw["expect_exit"] = "nonzero"
    return row(args, limit=limit, **kw)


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
    return last_of(*(q(f"BENCH_ERROR tb.{RV}.{r}.inB transfer 256 beyond the 256 expected: d:0x1b68526812")
                     for r in (first_rcv, last_rcv))) + [EXIT1]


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


def withdrawn(path, valid, beat, ready):
    """RV10, AS7 and the axi_read and axi_write R3 misuse rows: an RTL source
    lowers valid, or changes the beat, in the clock after an edge where ready
    was low. --delay makes the model refuse beats, and the src BFM's hold
    check fails the run."""
    what = f"HDL lowered {valid} or changed {beat} between an edge with {ready} low and the next edge"
    return [line(q(f"{path}:{what} at "), 3), line(q(f"{path}:{what}, 1 clock edges in total"), 1), EXIT1]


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
        # Lane N has no backpressure, so its RTL changes the beat with rdy
        # low, which is no withdraw break; rv9_drop drops vld instead.
        line(q("HDL lowered vld"), 0),
        PREMATURE, EXIT1], kind="misuse"),
    "g17_corrupt_model": oracle("+bad_corrupt", [
        line(q(f"BENCH_ERROR tb.{RV}.uRcv.inB transfer 128 is d:0x0889338699, expected d:0x0889338698"), 1),
        line(q(f"BENCH_ERROR {VOTER}.rdyVldRcvDone reported a failed check"), 3),
        EXIT1]),
    "g17_extra": oracle("+bad_extra", model_extra("uEnds.uEndRcv", "uRcv")),
    "g17_drop": oracle("+bad_drop", model_drop()),
    "r3_withdraw": oracle("+bad_r3 --delay 10 +delayed", withdrawn(f"{RV}.uSnd.outB_bfm_inst", "vld", "the beat", "rdy"),
                          kind="misuse"),
    # RV10: vld held and the beat changed while rdy is low. A 25 ns delay
    # makes the model refuse two edges in a row, so the changed beat is
    # refused too and never transfers.
    "r3_change": oracle("+bad_change --delay 25 +delayed", [
        line(q(f"{RV}.uSnd.outB_bfm_inst:HDL lowered vld or changed the beat between an edge with rdy low and the "
               f"next edge at ") + r"\d+ ns" + q(", with another beat"), 3),
        line(q(f"{RV}.uSnd.outB_bfm_inst:HDL lowered vld or changed the beat between an edge with rdy low and the "
               f"next edge, 2 clock edges in total"), 1),
        line(q("BENCH_ERROR"), 0), EXIT1], kind="misuse"),
    # RV10's valid drop: under +gap=alt lane N lowers vld on every other
    # clock, also while the paused model holds rdy low, which a
    # backpressure: false lane may do, so no withdraw break is logged.
    "rv9_drop": oracle("+sc_pause +gap=alt", [
        line(q(f"{RV}.uSnd.outN_bfm_inst:SystemC stalled a backpressure: false producer at 210 ns"), 1),
        line(q(f"{RV}.uSnd.outN_bfm_inst:SystemC stalled a backpressure: false producer, 1 clock edges in total"), 1),
        line(q(f"BENCH_ERROR tb.{RV}.uRcv.inN transfer 8 is d:0x0000000080, expected d:0x0000000040"), 1),
        line(q("HDL lowered vld"), 0),
        PREMATURE, EXIT1], kind="misuse"),
    # RV11: lane N's RTL holds each payload until rdy, so the model's pause
    # loses nothing, and the stall check alone fails the run.
    "rv11_honour": oracle("+sc_pause +honour_rdy +no_rate", [
        line(q(f"{RV}.uSnd.outN_bfm_inst:SystemC stalled a backpressure: false producer at "), 3),
        line(q(f"{RV}.uSnd.outN_bfm_inst:SystemC stalled a backpressure: false producer, 3 clock edges in total"), 1),
        line(q("BENCH_ERROR"), 0),
        EXIT1], kind="misuse"),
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


def g14(bfm, args=""):
    return oracle(f"+sc_paced +no_rate{args}", [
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
    # A model that waits on the clock between writes, whose delayed write
    # returns before the clock edge of the timestep.
    "g14_paced_delay": g14("uRelay.outA", " --delay 10 +delayed"),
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
        # The beat arrives while the done report is out: the report keeps pass
        # 1, and a second report follows with pass 0.
        line(q(f"BENCH_ERROR {VOTER}.rdyVld") + "(Ends)?" + q("RcvDone reported done twice, the second time with pass 0"), 4),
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
        *sva_failed(both_chains(HDL["T4"], "Relay") + q(".uLaneB"), "R3: vld or data changed before the transfer"),
        # The relays' own checks of the same clock run before the stop.
        line(t4("uRelay") + "2?" + q(".uLaneB in: ready at clock 257 with no beat offered, transfer 128 due at clock 256"), 2)]),
    "r8_reset_vld": oracle("+bad_reset_vld",
                           sva_failed(both_chains(HDL["T4"], "Relay") + q(".uLaneA"), "R8: vld high in reset")),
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

# The T4 arguments of an ack type per ack mode. With a registered ack the
# first request reaches the RTL receiver a clock later. A pop_ack relay
# prefetches, so on pop_ack the RTL sender's first transfer is the one that
# moves later.
CLK = {"same": "+ack_mode=same +rcv_first=2", "registered": "+rcv_first=3"}
POP_CLK = {"same": "+ack_mode=same +snd_first=2", "registered": "+snd_first=2"}


def bfm_line(path, text, count):
    return line(q(f"{path}:{text}"), count)


def model_rcv(bench, rcv, text, count):
    return line(q(f"BENCH_ERROR tb.{bench}.{rcv}.inB {text}"), count)


def voter_failed(prefix, kind, count):
    return line(q(f"BENCH_ERROR {VOTER}.{prefix}") + "(Ends)?" + q(f"{kind}Done reported a failed check"), count)


def voter_twice(prefix, kind, count):
    """A late failure: the endpoint reported a pass, then a check failed."""
    return line(q(f"BENCH_ERROR {VOTER}.{prefix}") + "(Ends)?"
                + q(f"{kind}Done reported done twice, the second time with pass 0"), count)


def lowered_once(path, total):
    """The +bad_lower or R13 contract check on a dst BFM of an ack type: the
    run then ends on a failed check or a hang, so the first line prints once."""
    return [bfm_line(path, f"{LOWERED} at ", 1), bfm_line(path, f"{LOWERED}, {total} clock edges in total", 1)]


def dropped(path, fault):
    """PA6 and its notify_ack twin: the RTL sender drops (+bad_drop) or
    changes (+bad_change) lane B's request n/2 in the clock after the src BFM
    took it. The check fails the run, and nothing else does."""
    return oracle(f"+{fault} +sc_ack_wait +no_rate", [
        # The break is the run's only failure, so its message is also the exit
        # message, and the line is printed three times.
        bfm_line(path, "HDL dropped or changed a request between the edge the BFM took it and the edge it completed at ", 3),
        bfm_line(path, "HDL dropped or changed a request between the edge the BFM took it and the edge it completed, "
                 "1 clock edges in total", 1),
        EXIT1], kind="misuse")


# axi4_stream. Beat k of lane B at seed 1 printed by the model; the RTL lanes
# print the packed word {tuser, tdest, tid, tlast, tkeep, tstrb, tdata}.
AS = "bfmBench.uAxi4Stream"
AS_HDL = {
    "T3": f"tb.{AS}.uRelay.dut_hdl.axi4StreamRelay_hdl_sv_wrapper.dut",
    "T4": f"tb.{AS}.dut_hdl.axi4StreamBench_hdl_sv_wrapper.dut",
}
AS_B128 = ("tdata:d:0x0e2a4b4889338698 tstrb:00010011 tkeep:01111100 tid:id:0xe tlast:false tdest:dest:0x5 "
           "tuser:user:0xc1")
AS_B129 = ("tdata:d:0xac16981d677263dc tstrb:10001001 tkeep:10011010 tid:id:0x0 tlast:false tdest:dest:0x2 "
           "tuser:user:0x67")
AS_B256 = ("tdata:d:0x9c5e0d7b68526812 tstrb:01011010 tkeep:10010011 tid:id:0xf tlast:true tdest:dest:0x5 "
           "tuser:user:0x8c")
AS_W128 = "182bc7c130e2a4b4889338698"


def as_extra(first_rcv, last_rcv):
    text = f"transfer 256 beyond the 256 expected: {AS_B256}"
    return last_of(*(model_rcv(AS, r, text, 1)["regex"] for r in (first_rcv, last_rcv))) + [EXIT1]


def as_drop():
    return [model_rcv(AS, r, f"transfer 128 is {AS_B129}, expected {AS_B128}", 1)
            for r in ("uRcv", "uEnds.uEndRcv")] + [PREMATURE, EXIT1]


def as_t4(path):
    return q(f"{AS_HDL['T4']}.{path}")


def as_t4_mismatch(got):
    return [line(as_t4(f"uRcv.uLaneB.uLane transfer 128 is {got}, expected {AS_W128}"), 1),
            line(as_t4(f"uEnds.uEndRcv.uLaneB.uLane transfer 128 is {got}, expected {AS_W128}"), 1),
            voter_failed("axi4Stream", "Rcv", 4), EXIT1]


def as_r13(port, ports):
    """R13 on the axi4_stream relay: lane B's TREADY follows lane A's TVALID."""
    return oracle("+bad_comb +sc_pair +no_rate", [
        line(q(f"tb.{AS}.{port}.inB_bfm_inst:{LOWERED} at ") + ".*"
             + q(f"BFM ports that drove a pin from then to the edge: {ports}"), 3),
        bfm_line(f"tb.{AS}.{port}.inB_bfm_inst", f"{LOWERED}, 256 clock edges in total", 1),
        EXIT1], kind="misuse")


def as_g14(bfm):
    return oracle("+sc_paced +no_rate", [
        line(q(f"{AS}.{bfm}_bfm_inst:") + ".*" + q("the model came back exactly one clock after each of 32 transfers"), 1)],
        exit_nonzero=False, kind="misuse")


AS_T0 = {
    "g1": row(),
    "g5_long": row(n=N_LONG),
    "g17_extra": oracle("+bad_extra", as_extra("uRcv", "uEnds.uEndRcv")),
    "g17_drop": oracle("+bad_drop", as_drop()),
}

AS_T1 = {
    "g1": row(),
    **patterns("gap", "g4_gap"),
    "g5_long": G5,
    "g11_poll": row("+sc_poll"),
    **delays(),
    "rv9_pause": oracle("+sc_pause", [
        bfm_line(f"tb.{AS}.uSnd.outN_bfm_inst", "SystemC stalled a backpressure: false producer at ", 1),
        bfm_line(f"tb.{AS}.uSnd.outN_bfm_inst", "SystemC stalled a backpressure: false producer, 3 clock edges in total", 1),
        line(q(
            f"BENCH_ERROR tb.{AS}.uRcv.inN transfer 8 is tdata:d:0x0000000000000200 tstrb:00000000 tkeep:00000000 "
            "tid:id:0x0 tlast:false tdest:dest:0x0, expected tdata:d:0x0000000000000040 tstrb:00000000 "
            "tkeep:00000000 tid:id:0x0 tlast:false tdest:dest:0x0"), 1),
        line(q("HDL lowered TVALID"), 0),
        PREMATURE, EXIT1], kind="misuse"),
    # RV11 for axi4_stream: lane N's RTL holds each beat until TREADY, so the
    # stall check alone fails the run.
    "rv11_honour": oracle("+sc_pause +honour_rdy +no_rate", [
        bfm_line(f"tb.{AS}.uSnd.outN_bfm_inst", "SystemC stalled a backpressure: false producer at ", 3),
        bfm_line(f"tb.{AS}.uSnd.outN_bfm_inst", "SystemC stalled a backpressure: false producer, 3 clock edges in total", 1),
        line(q("BENCH_ERROR"), 0),
        EXIT1], kind="misuse"),
    "g17_corrupt_model": oracle("+bad_corrupt", [
        model_rcv(AS, "uRcv", f"transfer 128 is {AS_B128.replace('8698', '8699')}, expected {AS_B128}", 1),
        line(q(f"BENCH_ERROR {VOTER}.axi4StreamRcvDone reported a failed check"), 3),
        EXIT1]),
    "g17_extra": oracle("+bad_extra", as_extra("uEnds.uEndRcv", "uRcv")),
    "g17_drop": oracle("+bad_drop", as_drop()),
    "r3_withdraw": oracle("+bad_r3 --delay 10 +delayed",
                          withdrawn(f"tb.{AS}.uSnd.outB_bfm_inst", "TVALID", "the beat", "TREADY"), kind="misuse"),
}

AS_T2 = {
    "g1": row(),
    **patterns("stall", "g3_stall"),
    "g5_long": G5,
    "rv1_comb": row("+rdy_mode=comb"),
    **delays(),
    "rv7_lower": oracle("+bad_lower", [
        bfm_line(f"tb.{AS}.uRcv.inB_bfm_inst", f"{LOWERED} at ", 3),
        bfm_line(f"tb.{AS}.uRcv.inB_bfm_inst", f"{LOWERED}, 1 clock edges in total", 1),
        EXIT1], kind="misuse"),
    "rv8_stall": oracle("+bad_stall", [
        bfm_line(f"tb.{AS}.uRcv.inN_bfm_inst", "HDL stalled a backpressure: false interface at ", 1),
        bfm_line(f"tb.{AS}.uRcv.inN_bfm_inst", "HDL stalled a backpressure: false interface, 3 clock edges in total", 1)],
        exit_nonzero=False, kind="misuse"),
}

AS_T3 = {
    "g1": row(),
    **patterns("relay_stall", "g13_relay_stall"),
    "g5_long": G5,
    "g11_poll": row("+sc_poll"),
    "g18_pair": row("+sc_pair +rdy_mode=data"),
    **delays(),
    "r13_comb": as_r13("uRelay", f"tb.{AS}.uRelay.inA_bfm_inst on tb.{AS}.axi4StreamRelay_sndRelayA"),
    "g14_paced": as_g14("uRelay.outA"),
    "g17_extra": oracle("+bad_extra", [
        line(q(f"BENCH_ERROR {AS_HDL['T3']}.uLaneB.uLane in: transfer 256 beyond the 256 expected, at clock 257: "
               "118bf935a9c5e0d7b68526812"), 1),
        *as_extra("uEnds.uEndRcv", "uRcv")]),
    "g17_drop": oracle("+bad_drop", [
        line(q(f"BENCH_ERROR {AS_HDL['T3']}.uLaneB.uLane in: ready at clock 256 with no beat offered, "
               "transfer 255 due at clock 256"), 1),
        *as_drop()]),
}

AS_T4 = {
    "g1": row(),
    **patterns("stall", "g3_stall"),
    **patterns("gap", "g4_gap"),
    **patterns("relay_stall", "g13_relay_stall"),
    "g5_long": G5,
    "rv1_comb": row("+rdy_mode=comb"),
    "g17_drop": oracle("+bad_drop", [
        line(as_t4(f"uRcv.uLaneB.uLane transfer 128 is 0ce409a89ac16981d677263dc, expected {AS_W128}"), 1),
        line(as_t4(f"uEnds.uEndRcv.uLaneB.uLane transfer 128 is 0ce409a89ac16981d677263dc, expected {AS_W128}"), 1),
        line(as_t4("uRelay") + "2?" + q(".uLaneB.uLane in: ready at clock 256 with no beat offered, "
                                        "transfer 255 due at clock 256"), 2),
        PREMATURE, EXIT1]),
    "g17_extra": oracle("+bad_extra", [
        line(as_t4("uRelay") + "2?" + q(".uLaneB.uLane in: transfer 256 beyond the 256 expected, at clock 257: "
                                        "118bf935a9c5e0d7b68526812"), 2),
        line(as_t4("u") + "(Ends\\.uEnd)?" + q("Rcv.uLaneB.uLane transfer 256 beyond the 256 expected, at clock 258: "
                                               "118bf935a9c5e0d7b68526812"), 2),
        voter_twice("axi4Stream", "Rcv", 4),
        EXIT1]),
    "g17_dup": oracle("+bad_dup", as_t4_mismatch("0932d09a6319f1d4c613270e3")),
    "g17_corrupt": oracle("+bad_corrupt", as_t4_mismatch("182bc7c130e2a4b4889338699")),
    "g17_reorder": oracle("+bad_reorder", as_t4_mismatch("0ce409a89ac16981d677263dc")),
    "g17_idle": oracle("+bad_idle", [
        line(as_t4("uRelay") + "2?" + q(".uLaneB.uLane in: ready at clock 129 with no beat offered, "
                                        "transfer 128 due at clock 129"), 2),
        line(as_t4("u") + "(Ends\\.uEnd)?" + q("Snd.uLaneB.uLane transfer 128 at clock 130, expected clock 129"), 2),
        line(as_t4("u") + "(Ends\\.uEnd)?" + q("Rcv.uLaneB.uLane ready at clock 130 with no beat offered, "
                                               "transfer 128 due at clock 130"), 2),
        voter_failed("axi4Stream", "Snd", 2),
        voter_failed("axi4Stream", "Rcv", 4),
        EXIT1]),
    "g17_nodone": oracle("+bad_nodone", [
        done_line("axi4StreamSndDone", 1, 1, 1),
        done_line("axi4StreamEndsSndDone", 1, 1, 1),
        line(q(f"DONE {VOTER}.axi4StreamRcvDone "), 0),
        line(q(f"DONE {VOTER}.axi4StreamEndsRcvDone "), 0),
        PREMATURE, EXIT1]),
    "r8_reset_vld": oracle("+bad_reset_vld",
                           sva_failed(both_chains(AS_HDL["T4"], "Relay") + q(".uLaneA.uLane"), "R8: vld high in reset")),
}

AS_T5 = {
    "g1": row(),
    **patterns("stall", "g3_stall"),
    **patterns("gap", "g4_gap"),
    "g5_long": G5,
    "g18_pair": row("+sc_pair +rdy_mode=data"),
    **delays(),
    "r13_comb": as_r13("uEnds", f"tb.{AS}.uEnds.outB_bfm_inst on tb.{AS}.axi4StreamRelay_endsRelayB, "
                                f"tb.{AS}.uEnds.outN_bfm_inst on tb.{AS}.axi4StreamRelay_endsRelayN, "
                                f"tb.{AS}.uEnds.inA_bfm_inst on tb.{AS}.axi4StreamEnds_relayEndsA"),
    "g14_paced": as_g14("uEnds.inA"),
}


# push_ack and notify_ack share the bench shape, lanes A, B and C, and the
# lane modules of ackLanes.sv. A notify_ack lane carries no data: its model
# prints "event" and its RTL lanes print 0. A pop_ack request carries no
# data either; its payload travels in the answer, so the payload faults sit
# in the receiver and the sender reports them. Rows marked same run the RTL
# relay and receiver with a same-clock ack (G2, PA3, PA8, NA5); the rest use
# the registered ack, the reference (PA9).
def ack_tables(prefix, bench, hdl, kind, clk):
    """The T0 to T5 rows of kind push, notify, req or pop; clk holds the T4
    arguments per ack mode."""
    data = kind in ("push", "req")
    pop = kind == "pop"
    t4hdl = f"tb.{bench}.dut_hdl.{hdl}Bench_hdl_sv_wrapper.dut"
    t3hdl = f"tb.{bench}.uRelay.dut_hdl.{hdl}Relay_hdl_sv_wrapper.dut"
    b128 = "d:0x0889338698" if data else "event"
    b129 = "d:0x1d677263dc" if data else "event"
    b256 = "d:0x1b68526812" if data else "event"
    w256 = "1b68526812" if data else "0"

    def t4(path):
        return q(f"{t4hdl}.{path}")

    def hdlpath(block):
        return f"tb.{bench}.u{block}.dut_hdl.{hdl}{block}_hdl_sv_wrapper.dut"

    def t4_any(block, text, count):
        """Lane B of both T4 chains: uSnd and uEnds.uEndSnd, uRelay and
        uRelay2, uRcv and uEnds.uEndRcv."""
        return line(both_chains(t4hdl, block) + q(f".uLaneB {text}"), count)

    def stopped(block, text):
        """An R3 assertion on lane B of block, in either T4 chain, stops the run."""
        return sva_failed(both_chains(t4hdl, block) + q(".uLaneB"), text)

    def extra(first_rcv, last_rcv):
        text = "transfer 256 beyond the 256 expected" + ("" if pop else f": {b256}")
        return last_of(*(model_rcv(bench, r, text, 1)["regex"] for r in (first_rcv, last_rcv))) + [EXIT1]

    def skip():
        # A notify_ack receiver cannot tell events apart: it waits for event
        # 256 until the time limit. Both senders report and no receiver does,
        # which places the hang.
        rcv = [model_rcv(bench, r, f"transfer 128 is {b129}, expected {b128}", 1)
               for r in ("uRcv", "uEnds.uEndRcv")] if data else []
        return rcv + [done_line(f"{prefix}SndDone", 1, 1, 1), done_line(f"{prefix}EndsSndDone", 1, 1, 1),
                      line(q(f"DONE {VOTER}.{prefix}") + "(Ends)?" + q("RcvDone "), 0), PREMATURE, EXIT1]

    def mismatch(got):
        return [line(t4(f"uRcv.uLaneB transfer 128 is {got}, expected 0889338698"), 1),
                line(t4(f"uEnds.uEndRcv.uLaneB transfer 128 is {got}, expected 0889338698"), 1),
                voter_failed(prefix, "Rcv", 4), EXIT1]

    def r13(port, ports):
        return oracle("+bad_comb +sc_pair +no_rate", [
            line(q(f"tb.{bench}.{port}.inB_bfm_inst:{LOWERED} at ") + ".*"
                 + q(f"BFM ports that drove a pin from then to the edge: {ports}"), 3),
            bfm_line(f"tb.{bench}.{port}.inB_bfm_inst", f"{LOWERED}, 256 clock edges in total", 1),
            EXIT1], kind="misuse")

    def lower(args, clock):
        return oracle(args, [
            *lowered_once(f"tb.{bench}.uRcv.inB_bfm_inst", 1),
            line(q(f"BENCH_ERROR tb.{bench}.uRcv.dut_hdl.{hdl}Rcv_hdl_sv_wrapper.dut.uLaneB no transfer at clock "
                   f"{clock}, transfer 128 due at clock {clock}"), 1),
            line(q(f"BENCH_ERROR {VOTER}.{prefix}RcvDone reported a failed check"), 3),
            EXIT1], kind="misuse")

    def both(name, args=""):
        return {name: row(args), f"{name}_same": row(f"+ack_mode=same {args}".strip())}

    t0 = {
        "g1": row(),
        "g5_long": row(n=N_LONG),
        "g17_extra": oracle("+bad_extra", extra("uRcv", "uEnds.uEndRcv")),
    }
    t1 = {
        "g1": row(),
        **patterns("gap", "g4_gap"),
        "g5_long": G5,
        "g11_poll": row("+sc_poll"),
        **delays(),
        "r3_drop": dropped(f"tb.{bench}.uSnd.outB_bfm_inst", "bad_drop"),
        "g17_extra": oracle("+bad_extra", extra("uEnds.uEndRcv", "uRcv")),
    }
    t2 = {
        **both("g1"),
        **patterns("stall", "g3_stall"),
        **{f"g3_stall_same_{m}": row(f"+ack_mode=same +stall={m}") for m in ("alt", "rand")},
        "g5_long": G5,
        **delays(),
        "r4_lower": lower("+bad_lower", 258),
        "r4_lower_same": lower("+ack_mode=same +bad_lower", 129),
        # G7 control: lane B of the RTL receiver acks in the request's first
        # clock although +ack_mode is registered, so the model relay's send
        # returns a clock early.
        "g7_early_return": oracle("+bad_same", [
            line(q(f"BENCH_ERROR {hdlpath('Rcv')}.uLaneB transfer 0 at clock 1, before its due clock 2"), 1),
            line(q(f"BENCH_ERROR tb.{bench}.uRelay.outB send returned at 52500 ps in clock 2, "
                   "which the RTL peer does not accept"), 1),
            voter_failed(prefix, "Rcv", 3),
            EXIT1]),
        # Control of the stall check: one request per lane meets no clock the
        # 16-clock stall refuses.
        "g3_stall_unseen": oracle("+n=1 +stall=long", [
            line(q(f"BENCH_ERROR {hdlpath('Rcv')}.uLane") + "[ABC]" + q(" no request met a clock the stall pattern refuses"), 3),
            voter_failed(prefix, "Rcv", 3),
            EXIT1]),
    }
    t3 = {
        **both("g1"),
        **patterns("relay_stall", "g13_relay_stall"),
        "g5_long": G5,
        "g11_poll": row("+sc_poll"),
        **delays(),
        "r13_comb": r13("uRelay", f"tb.{bench}.uRelay.inC_bfm_inst on tb.{bench}.{hdl}Relay_sndRelayC"),
    }
    if pop:
        # The RTL relay asks for n requests only, so uRcv never sees the
        # extra one and its lane waits until the time limit.
        t3["g17_extra"] = oracle("+bad_extra", [
            line(q(f"BENCH_ERROR {t3hdl}.uLaneB in: request 256 beyond the 256 expected, at clock 513"), 1),
            model_rcv(bench, "uEnds.uEndRcv", "transfer 256 beyond the 256 expected", 1),
            PREMATURE, EXIT1])
    else:
        t0["g17_skip"] = oracle("+bad_skip", skip())
        t1["g17_skip"] = oracle("+bad_skip", skip())
        t3["g17_extra"] = oracle("+bad_extra", [
            line(q(f"BENCH_ERROR {t3hdl}.uLaneB in: transfer 256 beyond the 256 expected, at clock 514: {w256}"), 1),
            *extra("uEnds.uEndRcv", "uRcv")])
        t3["g17_skip"] = oracle("+bad_skip", [
            line(q(f"BENCH_ERROR {t3hdl}.uLaneB in: no transfer at clock 512, transfer 255 due at clock 512"), 1),
            *skip()])
    reg = clk["registered"]
    t4_ = {
        "g1": row(reg),
        "g1_same": row(clk["same"]),
        **{f"{pre}_{m}": row(f"{reg} +{arg}={m}")
           for arg, pre in (("stall", "g3_stall"), ("gap", "g4_gap"), ("relay_stall", "g13_relay_stall"))
           for m in ("alt", "long", "rand")},
        "g3_stall_same_rand": row(f"{clk['same']} +stall=rand"),
        "g4_gap_same_rand": row(f"{clk['same']} +gap=rand"),
        "g5_long": row(f"{reg} +gap=rand +stall=rand +no_rate", n=N_LONG),
        # The extra request reaches each receiver two clocks after its done
        # report, so each receiver sends a second report with pass 0.
        "g17_extra": oracle(f"{reg} +bad_extra", [
            t4_any("Relay", f"in: transfer 256 beyond the 256 expected, at clock 514: {w256}", 2),
            t4_any("Rcv", f"transfer 256 beyond the 256 expected, at clock 516: {w256}", 2),
            voter_twice(prefix, "Rcv", 4),
            line(q(f"BENCH_ERROR {VOTER}.{prefix}") + ".*" + q("reported a failed check"), 0),
            EXIT1]),
        "g17_early": oracle(f"{reg} +gap=alt +bad_early", [
            t4_any("Snd", "transfer 128 at clock 385, expected clock 386", 2),
            t4_any("Relay", "in: transfer 128 at clock 385, before its due clock 386", 2),
            t4_any("Rcv", "transfer 128 at clock 387, before its due clock 388", 2),
            voter_failed(prefix, "Snd", 2),
            voter_failed(prefix, "Rcv", 4),
            EXIT1]),
        # Controls of the lane checks on the pins: each fault breaks a rule
        # on one hop, and the next hop's check fires.
        "r1_req": oracle(f"{reg} +bad_r1", [
            t4_any("Relay", "R1: a pin changed between the falling edge and clock 257 (req 1->0 ack 0->0)", 2),
            t4_any("Snd", "transfer 128 at clock 259, expected clock 258", 2),
            t4_any("Rcv", "no transfer at clock 260, transfer 128 due at clock 260", 2),
            voter_failed(prefix, "Snd", 2),
            voter_failed(prefix, "Rcv", 4),
            EXIT1]),
        "r1_relay_ack": oracle(f"{reg} +bad_relay_lower", [
            t4_any("Snd", "R1: ack changed between the falling edge and clock 258", 2),
            t4_any("Relay", "in: no transfer at clock 258, transfer 128 due at clock 258", 2),
            t4_any("Rcv", "no transfer at clock 260, transfer 128 due at clock 260", 2),
            voter_failed(prefix, "Snd", 2),
            voter_failed(prefix, "Rcv", 4),
            EXIT1]),
        "r1_relay_req": oracle(f"{reg} +bad_relay_r1", [
            t4_any("Rcv", "R1: request or data changed between the falling edge and clock 259", 2),
            voter_failed(prefix, "Rcv", 4),
            EXIT1]),
        "r4_lower": oracle(f"{reg} +bad_lower", [
            t4_any("Relay", "R1: a pin changed between the falling edge and clock 260 (req 1->1 ack 1->0)", 2),
            t4_any("Relay", "out: refused at clock 260 by a receiver that should not refuse", 2),
            t4_any("Rcv", "no transfer at clock 260, transfer 128 due at clock 260", 2),
            t4_any("Snd", "transfer 130 at clock 263, expected clock 262", 2),
            voter_failed(prefix, "Snd", 2),
            voter_failed(prefix, "Rcv", 4),
            EXIT1]),
        "r5_ack": oracle(f"{reg} +bad_r5", [
            t4_any("Relay", "out: R5: ack high with no request at clock 1", 2),
            t4_any("Snd", "R5: ack high with no request at clock 513", 2),
            voter_twice(prefix, "Snd", 4),
            EXIT1]),
        # The other checks of the clock the request drops in run before the
        # stop. A pop_ack relay prefetches, so its drop lands a clock later.
        "r3_drop": oracle(f"{reg} +bad_drop", [
            *stopped("Relay", "R3: request or data changed before the ack"),
            t4_any("Snd", f"R5: ack high with no request at clock {259 if pop else 258}", 2),
            t4_any("Relay", "in: no request at clock 259, request 128 due at clock 258" if pop
                   else "in: no transfer at clock 258, transfer 128 due at clock 258", 2)]),
        "r3_relay_drop": oracle(f"{reg} +bad_relay_drop", [
            *stopped("Rcv", "R3: request or data changed before the ack"),
            t4_any("Relay", f"out: R5: ack high with no request at clock {258 if pop else 260}", 2),
            *([] if pop else [t4_any("Rcv", "no transfer at clock 260, transfer 128 due at clock 260", 2)])]),
        # Control of the relay's stall check, as g3_stall_unseen in T2.
        # relay_seen() below adds the receivers' failed reports.
        "g13_relay_stall_unseen": oracle(f"{reg} +n=1 +relay_stall=long", [
            line(t4("uRelay") + "2?" + q(".uLane") + "[ABC]" + q(" no request met a clock the relay pattern refuses"), 6)],
            exit_nonzero=False),
        "g17_idle": oracle(f"{reg} +bad_idle", [
            line(t4("uRelay") + "2?" + q(".uLaneB in: no transfer at clock 258, transfer 128 due at clock 258"), 2),
            line(t4("u") + "(Ends\\.uEnd)?" + q("Snd.uLaneB transfer 128 at clock 259, expected clock 258"), 2),
            line(t4("u") + "(Ends\\.uEnd)?" + q("Rcv.uLaneB no transfer at clock 260, transfer 128 due at clock 260"), 2),
            voter_failed(prefix, "Snd", 2),
            voter_failed(prefix, "Rcv", 4),
            EXIT1]),
        "g17_nodone": oracle(f"{reg} +bad_nodone", [
            done_line(f"{prefix}SndDone", 1, 1, 1),
            done_line(f"{prefix}EndsSndDone", 1, 1, 1),
            line(q(f"DONE {VOTER}.{prefix}RcvDone "), 0),
            line(q(f"DONE {VOTER}.{prefix}EndsRcvDone "), 0),
            PREMATURE, EXIT1]),
        "r8_reset_vld": oracle(f"{reg} +bad_reset_vld",
                               sva_failed(both_chains(t4hdl, "Relay") + q(".uLaneA"), "R8: request high in reset")),
    }
    if data:
        t4_["g17_skip"] = oracle(f"{reg} +bad_skip", [
            line(t4("u") + "(Ends\\.uEnd)?" + q("Rcv.uLaneB transfer 128 is 1d677263dc, expected 0889338698"), 2),
            line(t4("uRelay") + "2?" + q(".uLaneB in: no transfer at clock 512, transfer 255 due at clock 512"), 2),
            PREMATURE, EXIT1])
        t4_["g17_dup"] = oracle(f"{reg} +bad_dup", mismatch("0c613270e3"))
        t4_["g17_corrupt"] = oracle(f"{reg} +bad_corrupt", mismatch("0889338699"))
        t4_["g17_reorder"] = oracle(f"{reg} +bad_reorder", mismatch("1d677263dc"))
        t4_["r3_change"] = oracle(f"{reg} +bad_change", stopped("Relay", "R3: request or data changed before the ack"))
    elif pop:
        # A pop_ack relay prefetches its answers, so a fault on the sender's
        # request shows on the relay's input, and a fault on an answer shows
        # on the relay's output and at the sender.
        def snd_late(clock):
            return t4_any("Snd", f"transfer 128 at clock {clock}, expected clock 259", 2)

        t4_.update({
            "g17_extra": oracle(f"{reg} +bad_extra", [
                t4_any("Relay", "in: request 256 beyond the 256 expected, at clock 514", 2),
                PREMATURE, EXIT1]),
            "g17_early": oracle(f"{reg} +gap=alt +bad_early", [
                t4_any("Snd", "transfer 128 at clock 386, expected clock 387", 2),
                t4_any("Relay", "in: request 128 raised at clock 385, before its due clock 386", 2),
                voter_failed(prefix, "Snd", 4),
                EXIT1]),
            "r1_req": oracle(f"{reg} +bad_r1", [
                t4_any("Relay", "R1: a pin changed between the falling edge and clock 258 (req 1->0 ack 1->1)", 2),
                t4_any("Relay", "in: no request at clock 258, request 128 due at clock 258", 2),
                snd_late(260),
                voter_failed(prefix, "Snd", 4),
                EXIT1]),
            "r1_relay_ack": oracle(f"{reg} +bad_relay_lower", [
                t4_any("Snd", "R1: ack changed between the falling edge and clock 259", 2),
                voter_failed(prefix, "Snd", 4),
                EXIT1]),
            "r1_relay_req": oracle(f"{reg} +bad_relay_r1", [
                t4_any("Rcv", "R1: request or data changed between the falling edge and clock 257", 2),
                snd_late(260),
                voter_failed(prefix, "Snd", 4),
                voter_failed(prefix, "Rcv", 2),
                EXIT1]),
            "r4_lower": oracle(f"{reg} +bad_lower", [
                t4_any("Relay", "R1: a pin changed between the falling edge and clock 258 (req 1->1 ack 1->0)", 2),
                t4_any("Relay", "out: refused at clock 258 by a receiver that should not refuse", 2),
                t4_any("Rcv", "no transfer at clock 258, transfer 128 due at clock 258", 2),
                snd_late(261),
                voter_failed(prefix, "Snd", 4),
                voter_failed(prefix, "Rcv", 2),
                EXIT1]),
            "r5_ack": oracle(f"{reg} +bad_r5", [
                t4_any("Relay", "out: R5: ack high with no request at clock 513", 2),
                t4_any("Snd", "R5: ack high with no request at clock 514", 2),
                voter_twice(prefix, "Snd", 4),
                EXIT1]),
            "g17_idle": oracle(f"{reg} +bad_idle", [
                t4_any("Relay", "in: no request at clock 258, request 128 due at clock 258", 2),
                snd_late(260),
                voter_failed(prefix, "Snd", 4),
                EXIT1]),
            "r6_rdata": oracle(f"{reg} +bad_rdata", [
                t4_any("Snd", "R6: rdata changed between the falling edge and clock 259", 2),
                t4_any("Relay", "out: R6: rdata changed between the falling edge and clock 258", 2),
                t4_any("Relay", "out: transfer 128 answer is 0889338699, expected 0889338698", 2),
                voter_failed(prefix, "Snd", 4),
                EXIT1]),
        })
        for name, got in (("skip", "1d677263dc"), ("dup", "0c613270e3"), ("corrupt", "0889338699"),
                          ("reorder", "1d677263dc")):
            t4_[f"g17_{name}"] = oracle(f"{reg} +bad_{name}", [
                t4_any("Snd", f"transfer 128 answer is {got}, expected 0889338698", 2),
                t4_any("Relay", f"out: transfer 128 answer is {got}, expected 0889338698", 2),
                voter_failed(prefix, "Snd", 4),
                EXIT1])
    else:
        t4_["g17_skip"] = oracle(f"{reg} +bad_skip", [
            line(t4("u") + "(Ends\\.uEnd)?" + q("Rcv.uLaneB no transfer at clock 514, transfer 255 due at clock 514"), 2),
            line(t4("uRelay") + "2?" + q(".uLaneB in: no transfer at clock 512, transfer 255 due at clock 512"), 2),
            PREMATURE, EXIT1])
    t5 = {
        **both("g1"),
        **patterns("stall", "g3_stall"),
        **patterns("gap", "g4_gap"),
        "g5_long": G5,
        **delays(),
        "r13_comb": r13("uEnds", f"tb.{bench}.uEnds.outA_bfm_inst on tb.{bench}.{hdl}Relay_endsRelayA, "
                                 f"tb.{bench}.uEnds.outB_bfm_inst on tb.{bench}.{hdl}Relay_endsRelayB, "
                                 f"tb.{bench}.uEnds.inC_bfm_inst on tb.{bench}.{hdl}Ends_relayEndsC"),
    }
    if data:
        t1["r3_change"] = dropped(f"tb.{bench}.uSnd.outB_bfm_inst", "bad_change")
        t1["g17_corrupt_model"] = oracle("+bad_corrupt", [
            model_rcv(bench, "uRcv", "transfer 128 is d:0x0889338699, expected d:0x0889338698", 1),
            line(q(f"BENCH_ERROR {VOTER}.{prefix}RcvDone reported a failed check"), 3),
            EXIT1])
    if kind == "req":
        # RA2 and RA6. The receiver answers transfer 128 of lane B with its
        # request, not its inverse (+bad_answer), or flips the answer from
        # the falling edge before its ack (+bad_rdata).
        t1["ra2_answer"] = oracle("+bad_answer", [
            line(q(f"BENCH_ERROR tb.{bench}.uEnds.uEndSnd.outB transfer 128 answer is d:0x0889338698, "
                   "expected d:0x1776cc7967"), 1),
            line(q(f"BENCH_ERROR {hdlpath('Snd')}.uLaneB transfer 128 answer is 0889338698, expected 1776cc7967"), 1),
            voter_failed(prefix, "Snd", 4),
            EXIT1])
        t2["ra2_answer"] = oracle("+bad_answer", [
            line(q(f"BENCH_ERROR tb.{bench}.uEnds.uEndSnd.outB transfer 128 answer is d:0x0889338698, "
                   "expected d:0x1776cc7967"), 1),
            line(q(f"BENCH_ERROR tb.{bench}.uSnd.outB transfer 128 answer is d:0x1776cc7966, "
                   "expected d:0x1776cc7967"), 1),
            voter_failed(prefix, "Snd", 4),
            EXIT1])
        t4_["r6_rdata"] = oracle(f"{reg} +bad_rdata", [
            t4_any("Snd", "R6: rdata changed between the falling edge and clock 258", 2),
            t4_any("Snd", "transfer 128 answer is 1776cc7966, expected 1776cc7967", 2),
            t4_any("Relay", "out: R6: rdata changed between the falling edge and clock 260", 2),
            t4_any("Relay", "out: transfer 128 answer is 1776cc7966, expected 1776cc7967", 2),
            voter_failed(prefix, "Snd", 4),
            EXIT1])
        # Only the RTL relay sees the bad answer, since the relay sends the
        # sender its own inverse. relay_seen() below adds the receivers'
        # failed reports.
        t4_["ra2_answer"] = oracle(f"{reg} +bad_answer", [
            t4_any("Relay", "out: transfer 128 answer is 1776cc7966, expected 1776cc7967", 2)], exit_nonzero=False)
    if pop:
        # PO1. The model receiver answers transfer 128 of lane B with
        # payload 129 (+bad_answer); the RTL receiver adds one to it
        # (+bad_corrupt). The RTL rows of the other payload faults are in T4.
        for t, snd, got, exp in ((t0, f"tb.{bench}.uSnd.outB", "d:0x1d677263dc", "d:0x0889338698"),
                                 (t1, f"{hdlpath('Snd')}.uLaneB", "1d677263dc", "0889338698")):
            t["po1_answer"] = oracle("+bad_answer", [
                line(q(f"BENCH_ERROR tb.{bench}.uEnds.uEndSnd.outB transfer 128 answer is d:0x1d677263dc, "
                       "expected d:0x0889338698"), 1),
                line(q(f"BENCH_ERROR {snd} transfer 128 answer is {got}, expected {exp}"), 1),
                voter_failed(prefix, "Snd", 4),
                EXIT1])
        t2["g17_corrupt"] = oracle("+bad_corrupt", [
            line(q(f"BENCH_ERROR tb.{bench}.uSnd.outB transfer 128 answer is d:0x0889338699, "
                   "expected d:0x0889338698"), 1),
            voter_failed(prefix, "Snd", 3),
            EXIT1])
        # PO2: the model receiver waits 0, 1 and 5 clocks in turn before it
        # answers, as a completer with an empty queue. The waits move the
        # clocks the RTL checks, so the rows check payloads only.
        t1["po2_empty"] = row("+sc_empty +no_rate")
        t3["po2_empty"] = row("+sc_empty +no_rate")
    if kind in ("req", "pop"):
        # RA6 and PO5: the RTL receiver changes the answer between the
        # sample point and the edge, and the dst BFM's contract check fires.
        path = f"tb.{bench}.uRcv.inB_bfm_inst"
        changed = "HDL changed read data after the sample point where the model received it"
        t2["r6_rdata"] = oracle("+bad_rdata", [
            bfm_line(path, f"{changed} at 2620 ns", 3),
            bfm_line(path, f"{changed}, 1 clock edges in total", 1),
            EXIT1], kind="misuse")
    # G18. A notify_ack ack cannot follow data, so its rows run the pair into
    # a plain same-clock ack. On pop_ack the pair's model sender holds its
    # request until the answer, which the RTL relay's presence check calls
    # late, so the pop_ack rows check payloads only.
    pair = "+sc_pair +ack_mode=same" + (" +rdy_mode=data" if data else "") + (" +no_rate" if pop else "")
    t3["g18_pair"] = row(pair)
    t5["g18_pair"] = row(pair)
    if kind in ("req", "pop"):
        # Control of the pair's answer check: the model receiver answers
        # transfer 128 of lane B wrongly (+bad_answer). The RTL relay checks
        # it on its output; on req_ack it answers uSnd itself, so only
        # uEnds.uEndSnd, which faces the model receiver, sees it there.
        relay = f"tb.{bench}.uRelay.dut_hdl.{hdl}Relay_hdl_sv_wrapper.dut.uLaneB out: transfer 128 answer is "
        if kind == "req":
            got, exp, snds = "0889338698", "1776cc7967", ("uEnds.uEndSnd",)
        else:
            got, exp, snds = "1d677263dc", "0889338698", ("uEnds.uEndSnd", "uSnd")
        t3["g18_pair_answer"] = oracle(f"{pair} +bad_answer", [
            line(q(f"BENCH_ERROR {relay}{got}, expected {exp}"), 1),
            *[line(q(f"BENCH_ERROR tb.{bench}.{snd}.outB transfer 128 answer is d:0x{got}, expected d:0x{exp}"), 1)
              for snd in snds],
            voter_failed(prefix, "Snd", 2 + len(snds)),
            EXIT1])
    return t0, t1, t2, t3, t4_, t5


PA = "bfmBench.uPushAck"
NA = "bfmBench.uNotifyAck"
RA = "bfmBench.uReqAck"
PO = "bfmBench.uPopAck"
PA_T0, PA_T1, PA_T2, PA_T3, PA_T4, PA_T5 = ack_tables("pushAck", PA, "pushAck", "push", CLK)
NA_T0, NA_T1, NA_T2, NA_T3, NA_T4, NA_T5 = ack_tables("notifyAck", NA, "notifyAck", "notify", CLK)
RA_T0, RA_T1, RA_T2, RA_T3, RA_T4, RA_T5 = ack_tables("reqAck", RA, "reqAck", "req", CLK)
PO_T0, PO_T1, PO_T2, PO_T3, PO_T4, PO_T5 = ack_tables("popAck", PO, "popAck", "pop", POP_CLK)


def relay_seen(t4, name, prefix, add, drop=()):
    """The RTL receivers fold a failed check of an RTL relay lane into their
    done report (benchRelay_package in rtl/bfmBenchShared.sv), so in T4 a
    fault the relay sees also fails the receivers' reports, and the run's
    exit status. add is [(kind, how, count)]; drop names the voter pins the
    earlier end of the run replaces."""
    pins = {"failed": voter_failed, "twice": voter_twice}
    row = t4[name]
    gone = {pins[how](prefix, kind, 0)["regex"] for kind, how in drop}
    row["expect_lines"] = [x for x in row["expect_lines"] if x["regex"] not in gone and x != EXIT1]
    row["expect_lines"] += [pins[how](prefix, kind, n) for kind, how, n in add] + [EXIT1]
    row["expect_exit"] = "nonzero"


for t4, prefix in ((PA_T4, "pushAck"), (NA_T4, "notifyAck"), (RA_T4, "reqAck")):
    relay_seen(t4, "g13_relay_stall_unseen", prefix, [("Rcv", "failed", 4)])
    relay_seen(t4, "r5_ack", prefix, [("Snd", "twice", 2), ("Rcv", "failed", 4)], drop=[("Snd", "twice")])
relay_seen(RA_T4, "ra2_answer", "reqAck", [("Rcv", "failed", 4)])
relay_seen(RA_T4, "r6_rdata", "reqAck", [("Snd", "failed", 2), ("Rcv", "failed", 4)], drop=[("Snd", "failed")])
# pop_ack's relay checks the presence of each pop, so every lane B fault in
# T4 also trips it.
for name in ("g17_corrupt", "g17_dup", "g17_early", "g17_idle", "g17_reorder", "g17_skip", "r1_req", "r6_rdata"):
    relay_seen(PO_T4, name, "popAck", [("Rcv", "failed", 2)])
relay_seen(PO_T4, "g17_extra", "popAck", [("Rcv", "twice", 2)])
relay_seen(PO_T4, "r5_ack", "popAck", [("Rcv", "twice", 2)])
relay_seen(PO_T4, "g13_relay_stall_unseen", "popAck", [("Rcv", "twice", 4)])


# memory and external_reg: one lane each, lane A, which carries the faults.
# Both types have fixed timing, so they have no relay and no delay rows. At
# seed 1 access 128 of the memory lane reads word 7, which holds 0fd40e38c3;
# write 128 of the external_reg lane is 1a847e7419.
ME = "bfmBench.uMemory"
ER = "bfmBench.uExternalReg"


def fixed_tables():
    """The function rows of memory and external_reg in T0, T1, T2 and T4."""
    long = {"g5_long": row("+gap=rand", n=N_LONG)}
    return ({"g1": row(), "g5_long": row(n=N_LONG)},
            {"g1": row(), **patterns("gap", "g4_gap"), **long},
            {"g1": row(), "g5_long": row(n=N_LONG)},
            {"g1": row(), **patterns("gap", "g4_gap"), **long})


def fixed_lane(bench, hdl, block):
    return f"tb.{bench}.u{block}.dut_hdl.{hdl}{block}_hdl_sv_wrapper.dut.uLaneA"


def fixed_t4(bench, hdl, block):
    return f"tb.{bench}.dut_hdl.{hdl}Bench_hdl_sv_wrapper.dut.u{block}.uLaneA"


def fixed_err(path, text, count=1):
    return line(q(f"BENCH_ERROR {path} {text}"), count)


def fixed_stopped(bench, hdl, text):
    return sva_failed(q(fixed_t4(bench, hdl, "Rcv")), text)


def nodone(prefix):
    return [done_line(f"{prefix}SndDone", 1, 1, 1), line(q(f"DONE {VOTER}.{prefix}RcvDone "), 0), PREMATURE, EXIT1]


ME_T0, ME_T1, ME_T2, ME_T4 = fixed_tables()
ME_EXTRA = [fixed_err(f"tb.{ME}.uRcv.inA", "access 256 beyond the 256 expected: read 2", 3), EXIT1]
ME_T0["g17_extra"] = oracle("+bad_extra", ME_EXTRA)
ME_T1["g17_extra"] = oracle("+bad_extra", ME_EXTRA)
# The RTL sender names word 6 for access 128, a read of word 7.
ME_T1["g17_corrupt"] = oracle("+bad_corrupt", [
    fixed_err(f"tb.{ME}.uRcv.inA", "access 128 is read 6, expected read 7"),
    fixed_err(fixed_lane(ME, "memory", "Snd"), "read 128 of word 7 at clock 130 is 08a5003be5, expected 0fd40e38c3"),
    voter_failed("memory", "Snd", 3), voter_failed("memory", "Rcv", 1), EXIT1])
ME_LATE = ("SystemC completed a read after the time step of the edge that sampled it; request() must not consume "
           "simulated time")
# ME6: the model receiver takes a clock over read 128, and the src BFM
# reports the late read and the access the RTL made meanwhile.
ME_T1["me6_wait"] = oracle("+sc_mem_wait", [
    bfm_line(f"tb.{ME}.uSnd.outA_bfm_inst", f"{ME_LATE} at 1330 ns, 10 ns late", 1),
    bfm_line(f"tb.{ME}.uSnd.outA_bfm_inst", f"{ME_LATE}, 1 reads in total", 1),
    bfm_line(f"tb.{ME}.uSnd.outA_bfm_inst", "HDL made a memory access while SystemC was still serving the previous "
             "one, so the BFM did not take it at 1340 ns", 1),
    bfm_line(f"tb.{ME}.uSnd.outA_bfm_inst", "HDL made a memory access while SystemC was still serving the previous "
             "one, so the BFM did not take it, 1 accesses in total", 1),
    fixed_err(f"tb.{ME}.uRcv.inA", "access 129 is read 5, expected read 7"),
    fixed_err(fixed_lane(ME, "memory", "Snd"), "read 128 of word 7 at clock 130 is 0010000000, expected 0fd40e38c3"),
    voter_failed("memory", "Snd", 1), PREMATURE, EXIT1], kind="misuse")
# ME11: the model receiver waits four falling edges before the first of
# three writes in a row from access 128 on, so the src BFM does not take the
# third write. No read is late.
ME_T1["me11_wskip"] = oracle("+sc_mem_wwait", [
    bfm_line(f"tb.{ME}.uSnd.outA_bfm_inst", "HDL made a memory access while SystemC was still serving the previous "
             "one, so the BFM did not take it at 1540 ns", 1),
    bfm_line(f"tb.{ME}.uSnd.outA_bfm_inst", "HDL made a memory access while SystemC was still serving the previous "
             "one, so the BFM did not take it, 1 accesses in total", 1),
    # The access the BFM did not take is missing from the receiver's
    # sequence, so its sequence check fires too.
    line(q(f"BENCH_ERROR tb.{ME}.uRcv.inA access 149 is read 14, expected write 12 d:0x094b28829c"), 1),
    line(q(ME_LATE), 0),
    PREMATURE, EXIT1], kind="misuse")
# ME10: the model receiver completes read 128 one time-resolution step late.
# The read data still reaches the RTL sender before the falling edge, so its
# R6 check passes and only the src BFM's late-read check fails the run.
ME_T1["me10_late"] = oracle("+sc_mem_late", [
    bfm_line(f"tb.{ME}.uSnd.outA_bfm_inst", f"{ME_LATE} at 1330 ns, 1 ps late", 3),
    bfm_line(f"tb.{ME}.uSnd.outA_bfm_inst", f"{ME_LATE}, 1 reads in total", 1),
    EXIT1], kind="misuse")
ME_T2.update({
    "g17_extra": oracle("+bad_extra", [
        fixed_err(fixed_lane(ME, "memory", "Rcv"), "access 256 beyond the 256 expected, at clock 257"),
        voter_twice("memory", "Rcv", 3), EXIT1]),
    # ME7: the RTL memory returns read data a clock late.
    "me7_latency": oracle("+bad_latency", [
        fixed_err(f"tb.{ME}.uSnd.outA", "read 17 of word 5 is d:0x0000000000, expected d:0x0000004000"),
        voter_failed("memory", "Snd", 3), EXIT1]),
    # ME9: the RTL memory flips read data after the falling edge, and the
    # dst BFM's contract check fires.
    "me9_rdata": oracle("+bad_rdata", [
        bfm_line(f"tb.{ME}.uRcv.inA_bfm_inst", "HDL changed read data after the offer point where the model "
                 "received it at 1340 ns", 1),
        bfm_line(f"tb.{ME}.uRcv.inA_bfm_inst", "HDL changed read data after the offer point where the model "
                 "received it, 2 clock edges in total", 1),
        fixed_err(f"tb.{ME}.uSnd.outA", "read 129 of word 7 is d:0x0fd40e38c2, expected d:0x0fd40e38c3"),
        voter_failed("memory", "Snd", 3), EXIT1], kind="misuse"),
})
ME_SND4 = fixed_t4(ME, "memory", "Snd")
ME_RCV4 = fixed_t4(ME, "memory", "Rcv")
ME_T4.update({
    "me7_latency": oracle("+bad_latency", [
        fixed_err(ME_SND4, "read 17 of word 5 at clock 19 is 0000000000, expected 0000004000"),
        voter_failed("memory", "Snd", 3), EXIT1]),
    "me4_hold": oracle("+bad_hold", [
        fixed_err(ME_SND4, "read data changed to 132a9171b0 at clock 136 with no read, expected 0100000000 held"),
        voter_failed("memory", "Snd", 3), EXIT1]),
    "me9_rdata": oracle("+bad_rdata", [
        fixed_err(ME_SND4, "R6: read data changed between the falling edge and clock 130"),
        fixed_err(ME_SND4, "read 128 of word 7 at clock 130 is 0fd40e38c2, expected 0fd40e38c3"),
        voter_failed("memory", "Snd", 3), EXIT1]),
    "g17_extra": oracle("+bad_extra", [
        fixed_err(ME_RCV4, "access 256 beyond the 256 expected, at clock 257"),
        voter_twice("memory", "Rcv", 3), EXIT1]),
    "g17_corrupt": oracle("+bad_corrupt", [
        fixed_err(ME_RCV4, "access 128 is R 6 0000000000, expected R 7 0000000000"),
        fixed_err(ME_SND4, "read 128 of word 7 at clock 130 is 08a5003be5, expected 0fd40e38c3"),
        voter_failed("memory", "Snd", 3), voter_failed("memory", "Rcv", 1), EXIT1]),
    "g17_idle": oracle("+bad_idle", [
        fixed_err(ME_RCV4, "no access at clock 129, access 128 due at clock 129"),
        voter_failed("memory", "Rcv", 3), EXIT1]),
    "g17_early": oracle("+gap=alt +bad_early", [
        fixed_err(ME_RCV4, "access 128 at clock 256, before its due clock 257"),
        voter_failed("memory", "Rcv", 3), EXIT1]),
    "r1_access": oracle("+bad_r1", [
        fixed_err(ME_RCV4, "R1: an access pin changed between the falling edge and clock 129"),
        fixed_err(ME_RCV4, "no access at clock 129, access 128 due at clock 129"),
        voter_failed("memory", "Rcv", 3), EXIT1]),
    "r8_reset_vld": oracle("+bad_reset_vld", fixed_stopped(ME, "memory", "R8: enable high in reset")),
    "g17_nodone": oracle("+bad_nodone", nodone("memory")),
})

ER_T0, ER_T1, ER_T2, ER_T4 = fixed_tables()
ER_T0["g17_extra"] = oracle("+bad_extra", [
    fixed_err(f"tb.{ER}.uRcv.inA", "write 256 beyond the 256 expected: d:0x1eba5761f5", 3), EXIT1])
ER_SND1 = fixed_lane(ER, "externalReg", "Snd")
ER_T1.update({
    # The extra write replaces the marker, so the RTL sender reads it.
    "g17_extra": oracle("+bad_extra", [
        fixed_err(f"tb.{ER}.uRcv.inA", "write 256 beyond the 256 expected: d:0x1eba5761f5"),
        fixed_err(ER_SND1, "rdata at clock 259 is 0145a89e0a, expected 1bba3d20d6"),
        voter_failed("externalReg", "Snd", 3), EXIT1]),
    "g17_corrupt": oracle("+bad_corrupt", [
        fixed_err(f"tb.{ER}.uRcv.inA", "write 128 is d:0x1a847e7418, expected d:0x1a847e7419"),
        voter_failed("externalReg", "Rcv", 3), EXIT1]),
    # ER8: the model owner takes a clock over write 128; the src BFM stops
    # the run, and the RTL sender reads the stale value.
    "er8_wait": oracle("+sc_reg_wait", [
        line(q(f"[Q_ASSERT][tb.{ER}.uSnd.outA_bfm_inst] external_reg has fixed timing: the owner must complete a "
               "write in the time step of its strobe, but it took 10 ns"), 3),
        fixed_err(ER_SND1, "rdata at clock 130 is 06e6b85151, expected 057b818be6"),
        EXIT1], kind="misuse"),
})
ER_T2.update({
    "g17_extra": oracle("+bad_extra", [
        # The dst BFM drives a write made in reset one step after the first
        # rising edge out of it, as a handshake dst BFM does, so the writes
        # reach the RTL on the clocks the RTL sender of T4 gives them.
        fixed_err(fixed_lane(ER, "externalReg", "Rcv"), "write 256 beyond the 256 expected, at clock 257: 1eba5761f5"),
        PREMATURE, EXIT1]),
    # ER6 control: the RTL owner shows no marker, so the model sender waits
    # for it until the time limit and then says what it waited for.
    "er6_marker": oracle("+bad_marker", [
        done_line("externalRegRcvDone", 1, 1, 1), line(q(f"DONE {VOTER}.externalRegSndDone "), 0),
        line(q(f"tb.{ER}.uSnd.outA still waits for the marker d:0x1bba3d20d6; rdata shows d:0x0dae554460"), 1),
        PREMATURE, EXIT1]),
    # ER4 control through the dst BFM: the RTL owner shows each value a clock
    # late, so the model sender reads back the value before.
    "er4_rdlate": oracle("+bad_rdlate", [
        fixed_err(f"tb.{ER}.uSnd.outA", "write 0 reads back d:0x0000000000, expected d:0x1fffffffff"),
        voter_failed("externalReg", "Snd", 3), EXIT1]),
})
ER_SND4 = fixed_t4(ER, "externalReg", "Snd")
ER_RCV4 = fixed_t4(ER, "externalReg", "Rcv")
ER_T4.update({
    "er6_marker": oracle("+bad_marker", [
        fixed_err(ER_SND4, "rdata at clock 258 is 0dae554460, expected 1bba3d20d6"),
        voter_failed("externalReg", "Snd", 3), EXIT1]),
    # ER4: the RTL owner shows rdata combinationally from wdata, so it reads
    # back early, from clock 1 on.
    "er4_level": oracle("+bad_level", [
        fixed_err(ER_SND4, "rdata at clock 1 is 1fffffffff, expected 0000000000"),
        voter_failed("externalReg", "Snd", 3), EXIT1]),
    "g17_corrupt": oracle("+bad_corrupt", [
        fixed_err(ER_RCV4, "write 128 is 1a847e7418, expected 1a847e7419"),
        voter_failed("externalReg", "Rcv", 3), EXIT1]),
    "g17_idle": oracle("+bad_idle", [
        fixed_err(ER_RCV4, "no write at clock 129, write 128 due at clock 129"),
        voter_failed("externalReg", "Rcv", 3), EXIT1]),
    "g17_early": oracle("+gap=alt +bad_early", [
        fixed_err(ER_RCV4, "write 128 at clock 256, before its due clock 257"),
        voter_failed("externalReg", "Rcv", 3), EXIT1]),
    "g17_extra": oracle("+bad_extra", [
        fixed_err(ER_RCV4, "write 256 beyond the 256 expected, at clock 257: 1eba5761f5"),
        fixed_err(ER_SND4, "rdata at clock 259 is 0145a89e0a, expected 1bba3d20d6"),
        voter_failed("externalReg", "Snd", 1), PREMATURE, EXIT1]),
    "r1_write": oracle("+bad_r1", [
        fixed_err(ER_RCV4, "R1: the strobe or its wdata changed between the falling edge and clock 129"),
        fixed_err(ER_RCV4, "no write at clock 129, write 128 due at clock 129"),
        voter_failed("externalReg", "Rcv", 3), EXIT1]),
    "r8_reset_vld": oracle("+bad_reset_vld",
                           fixed_stopped(ER, "externalReg", "R8: write strobe in reset")),
    "g17_nodone": oracle("+bad_nodone", nodone("externalReg")),
})

# status and raw: three lanes; lane A carries the faults and options. Neither
# type has a handshake or a relay, so they have no T3 or T5 and no delay rows.
# Both benches drive the same value sequences: at seed 1 value 128 of lane A
# is 1c5344e8bb, value 127 is 1a847e7419, value 129 is 15d2ba2cb5 and the
# extra value 256 is 09da178cc3.
ST = "bfmBench.uStatus"
RW = "bfmBench.uRaw"
LOST = "SystemC had not taken the previous raw word at a clock edge, so the word on that edge was lost"


def level_tables(bench, hdl):
    """The status and raw rows in T0, T1, T2 and T4 that both types share."""
    model_rcv = f"tb.{bench}.uRcv.inA"
    rcv2 = fixed_lane(bench, hdl, "Rcv")
    rcv4 = fixed_t4(bench, hdl, "Rcv")
    after = "value changed to d:0x09da178cc3 after the last of 256 values"
    long = {"g5_long": row("+gap=rand", n=N_LONG)}
    t0 = {"g1": row(), "g5_long": row(n=N_LONG),
          "g17_extra": oracle("+bad_extra", [fixed_err(model_rcv, after, 3), EXIT1])}
    t1 = {"g1": row(), **patterns("gap", "g4_gap"), **long,
          "g17_extra": oracle("+bad_extra", [fixed_err(model_rcv, after, 3), EXIT1]),
          "g17_skip": oracle("+bad_skip", [
              fixed_err(model_rcv, "value 128 is d:0x15d2ba2cb5, expected d:0x1c5344e8bb"),
              voter_failed(hdl, "Rcv", 3), EXIT1]),
          "g17_corrupt": oracle("+bad_corrupt", [
              fixed_err(model_rcv, "value 128 is d:0x1c5344e8ba, expected d:0x1c5344e8bb"),
              voter_failed(hdl, "Rcv", 3), EXIT1])}
    # RW3 and ST2 from the model side: gaps of 0, 1, 0 to 3, 5 and 16 clocks.
    t2 = {"g1": row(), "g4_gap_alt": row("+gap=alt"), "g4_gap_rand": row("+gap=rand"), "g4_gap_long": row("+gap=long"),
          "g4_hold5": row("+long_hold=5"), "g5_long": row(n=N_LONG),
          "g17_extra": oracle("+bad_extra", [
              fixed_err(rcv2, "value changed to 09da178cc3 at clock 258, after the last of 256 values"),
              voter_twice(hdl, "Rcv", 3), EXIT1])}
    t4 = {"g1": row(), **patterns("gap", "g4_gap"), **long,
          "g17_skip": oracle("+bad_skip", [
              fixed_err(rcv4, "value 128 at clock 130 is 15d2ba2cb5, expected 1c5344e8bb"),
              voter_failed(hdl, "Rcv", 3), EXIT1]),
          "g17_corrupt": oracle("+bad_corrupt", [
              fixed_err(rcv4, "value 128 at clock 130 is 1c5344e8ba, expected 1c5344e8bb"),
              voter_failed(hdl, "Rcv", 3), EXIT1]),
          "g17_idle": oracle("+bad_idle", [
              fixed_err(rcv4, "value 128 at clock 130 is 1a847e7419, expected 1c5344e8bb"),
              voter_failed(hdl, "Rcv", 3), EXIT1]),
          "g17_early": oracle("+gap=alt +bad_early", [
              fixed_err(rcv4, "value 127 at clock 257 is 1c5344e8bb, expected 1a847e7419"),
              voter_failed(hdl, "Rcv", 3), EXIT1]),
          "g17_extra": oracle("+bad_extra", [
              fixed_err(rcv4, "value changed to 09da178cc3 at clock 258, after the last of 256 values"),
              voter_twice(hdl, "Rcv", 3), EXIT1]),
          # ST1: a sender a clock late; every lane's first value misses clock 2.
          # raw names the row first_late.
          "st1_late": oracle("+snd_first=2", [
              line(q(f"BENCH_ERROR {rcv4[:-1]}") + "[ABC]" + q(" first value at clock 3, expected at clock 2"), 3),
              voter_failed(hdl, "Rcv", 3), EXIT1]),
          "r8_reset_vld": oracle("+bad_reset_vld",
                                 fixed_stopped(bench, hdl, "R8: data not 0 in reset")),
          "g17_nodone": oracle("+bad_nodone", nodone(hdl))}
    return t0, t1, t2, t4


ST_T0, ST_T1, ST_T2, ST_T4 = level_tables(ST, "status")
# ST6: a 1000-clock hold before value 128 wakes no model reader.
ST_T1["st6_hold"] = row("+long_hold=1000", limit=time_limit(N_DEFAULT) + 10)
# ST3 and ST5: two writes in one delta, and a write in the low phase, reach
# the RTL receiver on the clock it expects. ST5's low-phase write goes on the
# pin one step after the next rising edge, where a handshake dst BFM drives a
# low-phase answer, so lane A's receiver expects the first value at clock
# +rcv_first plus 1.
ST_T2["st3_double"] = row("+sc_double")
ST_T2["st5_mid"] = row("+sc_mid")

RW_T0, RW_T1, RW_T2, RW_T4 = level_tables(RW, "raw")
RW_T4["first_late"] = RW_T4.pop("st1_late")
# RW5: as ST5, a raw write in the low phase goes on the pin one step after
# the next rising edge, so lane A's receiver expects the first value at clock
# +rcv_first plus 1. A raw write returns once the BFM takes the word, at that
# edge, so the sender holds each value two clocks (+gap=alt) to make its next
# write in time.
RW_T2["rw5_mid"] = row("+gap=alt +sc_mid")
RW_SRC = f"tb.{RW}.uSnd.outA_bfm_inst"
# RW1: a reader that keeps up loses no edge.
RW_T1["rw1_keeps_up"] = oracle("", [bfm_line(RW_SRC, LOST, 0)], exit_nonzero=False, kind="function")
# RW2: the reader starts 20 clocks late, before the first value at clock 30;
# the edges before its first read are not counted.
RW_T1["rw2_late"] = oracle("+snd_first=30 +sc_late", [bfm_line(RW_SRC, LOST, 0)], exit_nonzero=False,
                           kind="function")
# RW4: the reader sleeps across an edge after every tenth of its first 200
# reads (RAW_SLEEP_READS in model/levelLanes.h), and each sleep loses one edge.
# Each value is held two clocks, so no value is lost and the run passes.
RW_T1["rw4_sleep"] = oracle("+gap=alt +sc_raw_sleep", [
    bfm_line(RW_SRC, f"{LOST} at 120 ns", 1),
    bfm_line(RW_SRC, f"{LOST}, 20 clock edges in total", 1)], exit_nonzero=False, kind="misuse")

# apb, axi_read and axi_write: lanes A and B; lane B carries the faults, and
# on AXI it binds ID and USER. The apb bridge relays add a wait state to each
# transfer, so T4 and T5 tell the RTL endpoints so. An AXI burst averages 28
# beats, so the AXI rows size their limits from beats. At seed 1 apb pair 64
# of lane B, transfers 128 and 129, carries c498a37c1, and the first beat of
# AXI burst 128 on lane B is e9404d38af7a0a4b351bf36307e2f4d9.
AP = "bfmBench.uApb"
AR = "bfmBench.uAxiRead"
AW = "bfmBench.uAxiWrite"
AP_H1 = f"tb.{AP}.uSnd.dut_hdl.apbSnd_hdl_sv_wrapper.dut"
AP_H2 = f"tb.{AP}.uRcv.dut_hdl.apbRcv_hdl_sv_wrapper.dut"
AP_H4 = f"tb.{AP}.dut_hdl.apbBench_hdl_sv_wrapper.dut"
AR_H2 = f"tb.{AR}.uRcv.dut_hdl.axiReadRcv_hdl_sv_wrapper.dut"
AR_H4 = f"tb.{AR}.dut_hdl.axiReadBench_hdl_sv_wrapper.dut"
AW_H2 = f"tb.{AW}.uRcv.dut_hdl.axiWriteRcv_hdl_sv_wrapper.dut"
AW_H4 = f"tb.{AW}.dut_hdl.axiWriteBench_hdl_sv_wrapper.dut"
CHANGED = "HDL changed read data or PSLVERR after the sample point where the model received it"


def axi_time_limit(n):
    """Microseconds for n bursts per lane: 28 beats a burst and three clocks a
    beat, which covers the slowest pattern, and 5 us for reset and the drain."""
    return n * 28 * 3 * 10 // 1000 + 5


def axi_row(args="", n=N_DEFAULT, **kw):
    return row(args, n=n, limit=axi_time_limit(n), **kw)


def axi_patterns(arg, prefix, modes=("alt", "long", "rand")):
    return {f"{prefix}_{m}": axi_row(f"+{arg}={m}") for m in modes}


def axi_delays():
    return {
        "delay10": axi_row("--delay 10 +delayed", labels=["delay"]),
        "delay7": axi_row("--delay 7 +delayed", labels=["delay"]),
        "delay_rand": axi_row("--delay 10 --delayMode randFull +delayed +gap=rand +stall=rand", n=1000,
                              labels=["delay"]),
    }


AP_T0 = {
    "g1": row(),
    "g5_long": row(n=N_LONG),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR tb.{AP}.uRcv.inB transfer 256 beyond the 256 expected"), 1),
            line(q(f"BENCH_ERROR tb.{AP}.uEnds.uEndRcv.inB transfer 256 beyond the 256 expected"), 3),
            EXIT1]),
    "g17_answer": oracle("+bad_answer", [
            line(q(f"BENCH_ERROR tb.{AP}.uSnd.outB transfer 129 read c498a37c0, expected c498a37c1"), 1),
            line(q(f"BENCH_ERROR tb.{AP}.uEnds.uEndSnd.outB transfer 129 read c498a37c0, expected c498a37c1"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsSndDone reported a failed check"), 3),
            EXIT1]),
}
AP_T1 = {
    "g1": row(),
    **patterns("gap", "g4_gap"),
    "g5_long": G5,
    **delays(),
    # AP6: the model completer behind the src BFM waits 0, 1 and 3 clocks.
    "ap6_slow": row("+sc_slow +no_rate"),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR tb.{AP}.uEnds.uEndRcv.inB transfer 256 beyond the 256 expected"), 1),
            line(q(f"BENCH_ERROR tb.{AP}.uRcv.inB transfer 256 beyond the 256 expected"), 3),
            EXIT1]),
    "g17_corrupt": oracle("+bad_corrupt", [
            line(q(f"BENCH_ERROR tb.{AP}.uRcv.inB transfer 128 is w 4 c498a37c0, expected w 4 c498a37c1"), 1),
            line(q(f"BENCH_ERROR {AP_H1}.uLaneB transfer 129 read 0c498a37c0, expected 0c498a37c1"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbSndDone reported a failed check"), 3),
            EXIT1]),
    "g17_answer": oracle("+bad_answer", [
            line(q(f"BENCH_ERROR tb.{AP}.uEnds.uEndSnd.outB transfer 129 read c498a37c0, expected c498a37c1"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {AP_H1}.uLaneB transfer 129 read 0c498a37c0, expected 0c498a37c1"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbSndDone reported a failed check"), 3),
            EXIT1]),
    "ap10_drop": dropped(f"tb.{AP}.uSnd.outB_bfm_inst", "bad_drop"),
    # AP10: the same with PENABLE alone lowered and PSEL held high.
    "ap10_penable": dropped(f"tb.{AP}.uSnd.outB_bfm_inst", "bad_penable"),
    "g11_poll": row("+sc_poll"),
}
AP_T2 = {
    "g1": row(),
    **patterns("stall", "g3_stall"),
    "g5_long": G5,
    **delays(),
    # AP7: the model sender posts its writes.
    "ap7_posted": row("+sc_posted"),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR tb.{AP}.uEnds.uEndRcv.inB transfer 256 beyond the 256 expected"), 1),
            line(q(f"BENCH_ERROR {AP_H2}.uLaneB transfer 256 beyond the 256 expected, at clock 514"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbRcvDone reported done twice, the second time with pass 0"), 3),
            EXIT1]),
    "ap9_rdata": oracle("+bad_rdata", [
            bfm_line(f"tb.{AP}.uRcv.inB_bfm_inst", f"{CHANGED} at ", 3),
            bfm_line(f"tb.{AP}.uRcv.inB_bfm_inst", f"{CHANGED}, 1 clock edges in total", 1),
            EXIT1], kind="misuse"),
    "r4_lower": oracle("+bad_lower", [
            bfm_line(f"tb.{AP}.uRcv.inB_bfm_inst", f"{LOWERED} at ", 3),
            bfm_line(f"tb.{AP}.uRcv.inB_bfm_inst", f"{LOWERED}, 1 clock edges in total", 1),
            EXIT1], kind="misuse"),
    "g17_nodone": oracle("+bad_nodone", [
            PREMATURE,
            EXIT1]),
    "g3_stall_unseen": oracle("+n=1 +stall=long", [
            line(q(f"BENCH_ERROR {AP_H2}.uLaneB no transfer met a clock the stall pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AP_H2}.uLaneA no transfer met a clock the stall pattern refuses"), 1),
            voter_failed("apb", "Rcv", 3),
            EXIT1]),
    "g17_slverr": oracle("+bad_slverr", [
            line(q(f"BENCH_ERROR tb.{AP}.uSnd.outB transfer 128 PSLVERR is true, expected false"), 1),
            voter_failed("apb", "Snd", 3),
            EXIT1]),
    # Control of the first-transfer clock check (G16): the RTL completer is
    # told its first setup phase comes a clock later than it does.
    "g16_first": oracle("+rcv_first=2", [
            line(q(f"BENCH_ERROR {AP_H2}.uLaneB setup phase of transfer 0 at clock 1, before its due clock 2"), 1),
            line(q(f"BENCH_ERROR {AP_H2}.uLaneA setup phase of transfer 0 at clock 1, before its due clock 2"), 1),
            voter_failed("apb", "Rcv", 3),
            EXIT1]),
}
AP_T3 = {
    "g1": row(),
    **patterns("relay_stall", "g13_relay_stall"),
    "g5_long": G5,
    **delays(),
    "g11_poll": row("+sc_poll"),
    "g18_pair": row("+sc_pair"),
    "r13_comb": oracle("+bad_comb +sc_pair +no_rate", [
            line(q(f"tb.{AP}.uRelay.inB_bfm_inst:{LOWERED} at ") + ".*"
                 + q(f"BFM ports that drove a pin from then to the edge: tb.{AP}.uRelay.inA_bfm_inst on tb.{AP}.apbRelay_sndRelayA"), 3),
            bfm_line(f"tb.{AP}.uRelay.inB_bfm_inst", f"{LOWERED}, 256 clock edges in total", 1),
            EXIT1], kind="misuse"),
}
AP_T4 = {
    "g1": row(),
    **patterns("gap", "g4_gap"),
    **patterns("stall", "g3_stall"),
    **patterns("relay_stall", "g13_relay_stall"),
    "g5_long": G5,
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR {AP_H4}.uRelay2.uLaneB out: transfer 256 beyond the 256 expected, at clock 770"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRelay.uLaneB out: transfer 256 beyond the 256 expected, at clock 770"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndRcv.uLaneB transfer 256 beyond the 256 expected, at clock 770"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRcv.uLaneB transfer 256 beyond the 256 expected, at clock 770"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbRcvDone reported done twice, the second time with pass 0"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsRcvDone reported done twice, the second time with pass 0"), 3),
            EXIT1]),
    "g17_corrupt": oracle("+bad_corrupt", [
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndRcv.uLaneB transfer 128 is w 004 0c498a37c0, expected w 004 0c498a37c1"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRcv.uLaneB transfer 128 is w 004 0c498a37c0, expected w 004 0c498a37c1"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndSnd.uLaneB transfer 129 read 0c498a37c0, expected 0c498a37c1"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uSnd.uLaneB transfer 129 read 0c498a37c0, expected 0c498a37c1"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbSndDone reported a failed check"), 3),
            EXIT1]),
    "g17_idle": oracle("+bad_idle", [
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndRcv.uLaneB no setup phase at clock 385, transfer 128 due at clock 385"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRcv.uLaneB no setup phase at clock 385, transfer 128 due at clock 385"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndSnd.uLaneB transfer 128 at clock 388, expected clock 387"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uSnd.uLaneB transfer 128 at clock 388, expected clock 387"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbSndDone reported a failed check"), 3),
            EXIT1]),
    "g17_early": oracle("+gap=alt +bad_early", [
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndRcv.uLaneB setup phase of transfer 128 at clock 512, before its due clock 513"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRcv.uLaneB setup phase of transfer 128 at clock 512, before its due clock 513"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndSnd.uLaneB transfer 128 at clock 514, expected clock 515"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uSnd.uLaneB transfer 128 at clock 514, expected clock 515"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbSndDone reported a failed check"), 3),
            EXIT1]),
    "g17_nodone": oracle("+bad_nodone", [
            PREMATURE,
            EXIT1]),
    # The relay holds its output's PSEL low in reset, so only the relays' R8
    # sees the sender's PSEL, and only the completers' R8 sees the relay's.
    "r8_reset_vld": oracle("+bad_reset_vld",
                           sva_failed(both_chains(AP_H4, "Relay") + q(".uLaneA"), "R8: PSEL high in reset")),
    "r8_relay_reset_vld": oracle("+bad_relay_reset_vld",
                                 sva_failed(both_chains(AP_H4, "Rcv") + q(".uLaneB"), "R8: PSEL high in reset")),
    "r3_drop": oracle("+bad_drop", sva_failed(both_chains(AP_H4, "Relay") + q(".uLaneB"), "R3: access phase ended or changed before PREADY")),
    "r4_lower": oracle("+bad_lower", [
            line(q(f"BENCH_ERROR {AP_H4}.uRelay2.uLaneB out: R1: PREADY changed between the falling edge and clock 386"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRelay2.uLaneB out: wait state at clock 386 from a completer that should not wait"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRelay.uLaneB out: R1: PREADY changed between the falling edge and clock 386"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRelay.uLaneB out: wait state at clock 386 from a completer that should not wait"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndSnd.uLaneB transfer 128 at clock 388, expected clock 387"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uSnd.uLaneB transfer 128 at clock 388, expected clock 387"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbSndDone reported a failed check"), 3),
            EXIT1]),
    "r6_rdata": oracle("+bad_rdata", [
            line(q(f"BENCH_ERROR {AP_H4}.uRelay2.uLaneB out: R6: PRDATA or PSLVERR changed between the falling edge and clock 389"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRelay.uLaneB out: R6: PRDATA or PSLVERR changed between the falling edge and clock 389"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndSnd.uLaneB transfer 129 read 0c498a37c0, expected 0c498a37c1"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uSnd.uLaneB transfer 129 read 0c498a37c0, expected 0c498a37c1"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbSndDone reported a failed check"), 3),
            EXIT1]),
    "g13_relay_stall_unseen": oracle("+n=1 +relay_stall=long", [
            line(q(f"BENCH_ERROR {AP_H4}.uRelay2.uLaneB no transfer met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRelay2.uLaneA no transfer met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRelay.uLaneB no transfer met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRelay.uLaneA no transfer met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbRcvDone reported done twice, the second time with pass 0"), 1),
            line(q(f"BENCH_ERROR {VOTER}.apbEndsRcvDone reported done twice, the second time with pass 0"), 3),
            EXIT1]),
    "r1_relay_lower": oracle("+bad_relay_lower", [
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndSnd.uLaneB R1: PREADY changed between the falling edge and clock 387"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uSnd.uLaneB R1: PREADY changed between the falling edge and clock 387"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndRcv.uLaneB no setup phase at clock 388, transfer 129 due at clock 388"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRcv.uLaneB no setup phase at clock 388, transfer 129 due at clock 388"), 1),
            voter_failed("apb", "Rcv", 2),
            voter_failed("apb", "Snd", 4),
            EXIT1]),
    "r1_relay_lower_delay": oracle("+bad_relay_lower --delay 10 +delayed", [
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndSnd.uLaneB R1: PREADY changed between the falling edge and clock 387"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uSnd.uLaneB R1: PREADY changed between the falling edge and clock 387"), 1),
            voter_failed("apb", "Snd", 4),
            EXIT1]),
    "r6_relay_rdata": oracle("+bad_relay_rdata", [
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndSnd.uLaneB R6: PRDATA or PSLVERR changed between the falling edge and clock 390"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndSnd.uLaneB transfer 129 read 0c498a37c0, expected 0c498a37c1"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uSnd.uLaneB R6: PRDATA or PSLVERR changed between the falling edge and clock 390"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uSnd.uLaneB transfer 129 read 0c498a37c0, expected 0c498a37c1"), 1),
            voter_failed("apb", "Snd", 4),
            EXIT1]),
    "g17_slverr": oracle("+bad_slverr", [
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndSnd.uLaneB transfer 128 PSLVERR is 1, expected 0"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uSnd.uLaneB transfer 128 PSLVERR is 1, expected 0"), 1),
            voter_failed("apb", "Snd", 4),
            EXIT1]),
    "r1_relay_valid": oracle("+bad_relay_r1", [
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndRcv.uLaneB R1: a requester pin changed between the falling edge and clock 388"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRcv.uLaneB R1: a requester pin changed between the falling edge and clock 388"), 1),
            voter_failed("apb", "Rcv", 4),
            EXIT1]),
    "r3_relay_setup": oracle("+bad_relay_setup", sva_failed(both_chains(AP_H4, "Rcv") + q(".uLaneB"), "R3: no access phase with the setup phase's address, direction and data")),
    "r1_relay_in": oracle("+bad_r1", [
            line(q(f"BENCH_ERROR {AP_H4}.uRelay2.uLaneB in: R1: a requester pin changed between the falling edge and clock 388"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRelay.uLaneB in: R1: a requester pin changed between the falling edge and clock 388"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uEnds.uEndRcv.uLaneB R1: a requester pin changed between the falling edge and clock 388"), 1),
            line(q(f"BENCH_ERROR {AP_H4}.uRcv.uLaneB R1: a requester pin changed between the falling edge and clock 388"), 1),
            voter_failed("apb", "Rcv", 4),
            EXIT1]),
}
AP_T5 = {
    "g1": row(),
    "g4_gap_rand": row("+gap=rand"),
    "g3_stall_rand": row("+stall=rand"),
    "g5_long": G5,
    **delays(),
    "g18_pair": row("+sc_pair +no_rate"),
}

AR_T0 = {
    "g1": axi_row(),
    "g5_long": axi_row(n=N_LONG),
    "ar2_reorder": axi_row("+reorder"),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR tb.{AR}.uEnds.uEndRcv.inB AR 256 beyond the 256 expected"), 1),
            line(q(f"BENCH_ERROR tb.{AR}.uRcv.inB AR 256 beyond the 256 expected"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
}
AR_T1 = {
    "g1": axi_row(),
    "g2_single": axi_row("+axi_single"),
    **axi_patterns("gap", "g4_gap"),
    **axi_patterns("r_stall", "ar5_r_stall"),
    "g5_long": axi_row("+gap=rand +r_stall=rand +no_rate", n=N_LONG),
    "ar2_reorder": axi_row("+reorder"),
    **axi_delays(),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR tb.{AR}.uEnds.uEndRcv.inB AR 256 beyond the 256 expected"), 1),
            line(q(f"BENCH_ERROR tb.{AR}.uRcv.inB AR 256 beyond the 256 expected"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "ar9_r_lower": oracle("+bad_lower", [
            bfm_line(f"tb.{AR}.uSnd.outB_bfm_inst", f"{LOWERED} at ", 3),
            bfm_line(f"tb.{AR}.uSnd.outB_bfm_inst", f"{LOWERED}, 1 clock edges in total", 1),
            EXIT1], kind="misuse", limit=axi_time_limit(N_DEFAULT)),
    "g11_poll": axi_row("+sc_poll"),
    "g17_addr": oracle("+bad_addr", [
            line(q(f"BENCH_ERROR tb.{AR}.uRcv.inB AR 128 is id 0 addr 81010 len 7 size 4 burst 2, expected id 0 addr 80010 len 7 size 4 burst 2"), 1),
            voter_failed("axiRead", "Rcv", 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
}
AR_T2 = {
    "g1": axi_row(),
    "g2_single": axi_row("+axi_single"),
    **axi_patterns("stall", "g3_stall"),
    "g5_long": axi_row("+stall=rand +no_rate", n=N_LONG),
    "ar2_reorder": axi_row("+reorder"),
    **axi_delays(),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR tb.{AR}.uEnds.uEndRcv.inB AR 256 beyond the 256 expected"), 1),
            line(q(f"BENCH_ERROR {AR_H2}.uLaneB AR 256 beyond the 256 expected, at clock 6933"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadRcvDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "ar9_ar_lower": oracle("+bad_lower", [
            bfm_line(f"tb.{AR}.uRcv.inB_bfm_inst", f"{LOWERED} at ", 3),
            bfm_line(f"tb.{AR}.uRcv.inB_bfm_inst", f"{LOWERED}, 1 clock edges in total", 1),
            EXIT1], kind="misuse", limit=axi_time_limit(N_DEFAULT)),
    "g17_corrupt": oracle("+bad_corrupt", [
            line(q(f"BENCH_ERROR tb.{AR}.uSnd.outB burst 128 beat 0 RDATA hi:0xe9404d38af7a0a4b lo:0x351bf36307e2f4d8, expected hi:0xe9404d38af7a0a4b lo:0x351bf36307e2f4d9"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadSndDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_last": oracle("+bad_last", [
            line(q(f"[Q_ASSERT][tb.{AR}.axiReadRcv_relayRcvB] last set incorrectly"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_order": oracle("+bad_order", [
            line(q(f"BENCH_ERROR tb.{AR}.uSnd.outB burst 2 beat 0 RDATA hi:0x0d6af1b547b4d2c4 lo:0x47cf2467c76eb864, expected hi:0xf71d71e44d894b60 lo:0x64ba7f70222b1f61"), 1),
            line(q(f"[Q_ASSERT][tb.{AR}.axiReadRcv_relayRcvB] last set incorrectly"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_nodone": oracle("+bad_nodone", [
            PREMATURE,
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g3_stall_unseen": oracle("+n=1 +stall=long", [
            line(q(f"BENCH_ERROR {AR_H2}.uLaneA no AR met a clock the stall pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AR_H2}.uLaneB no AR met a clock the stall pattern refuses"), 1),
            voter_failed("axiRead", "Rcv", 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    # Control of the first-AR clock check (G16): the RTL completer is told
    # its first AR comes a clock later than it does.
    "g16_first": oracle("+axi_single +rcv_first=2", [
            line(q(f"BENCH_ERROR {AR_H2}.uLaneA first AR at clock 1, expected clock 2"), 1),
            line(q(f"BENCH_ERROR {AR_H2}.uLaneB first AR at clock 1, expected clock 2"), 1),
            voter_failed("axiRead", "Rcv", 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
}
AR_T3 = {
    "g1": axi_row(),
    "g2_single": axi_row("+axi_single"),
    **axi_patterns("relay_stall", "g13_relay_stall"),
    "g5_long": axi_row("+relay_stall=rand +no_rate", n=N_LONG),
    **axi_delays(),
    "g11_poll": axi_row("+sc_poll"),
    "g18_pair": axi_row("+sc_pair"),
    "r13_comb": oracle("+bad_comb +sc_pair +no_rate", [
            line(q(f"tb.{AR}.uRelay.inB_bfm_inst:{LOWERED} at ") + ".*"
                 + q(f"BFM ports that drove a pin from then to the edge: tb.{AR}.uRelay.inA_bfm_inst on tb.{AR}.axiReadRelay_sndRelayA"), 3),
            bfm_line(f"tb.{AR}.uRelay.inB_bfm_inst", f"{LOWERED}, 256 clock edges in total", 1),
            EXIT1], kind="misuse", limit=axi_time_limit(N_DEFAULT)),
}
AR_T4 = {
    "g1": axi_row(),
    "g2_single": axi_row("+axi_single"),
    **axi_patterns("gap", "g4_gap"),
    **axi_patterns("stall", "g3_stall"),
    **axi_patterns("r_stall", "ar5_r_stall"),
    **axi_patterns("relay_stall", "g13_relay_stall"),
    "g5_long": axi_row("+gap=rand +stall=rand +r_stall=rand +relay_stall=rand +no_rate", n=N_LONG),
    "ar2_reorder": axi_row("+reorder"),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndRcv.uLaneB AR 256 beyond the 256 expected, at clock 6934"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uRcv.uLaneB AR 256 beyond the 256 expected, at clock 6934"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadEndsRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadRcvDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_corrupt": oracle("+bad_corrupt", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB burst 128 beat 0 is e9404d38af7a0a4b351bf36307e2f4d8, expected e9404d38af7a0a4b351bf36307e2f4d9"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB burst 128 beat 0 is e9404d38af7a0a4b351bf36307e2f4d8, expected e9404d38af7a0a4b351bf36307e2f4d9"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadSndDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_last": oracle("+bad_last", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB burst 128 beat 0 RLAST 1, expected 0"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB burst 128 beat 0 RLAST 1, expected 0"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadSndDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_order": oracle("+bad_order", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB burst 2 beat 0 is 0d6af1b547b4d2c447cf2467c76eb864, expected f71d71e44d894b6064ba7f70222b1f61"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB burst 2 beat 0 RUSER 4, expected 2"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB burst 2 beat 0 is 0d6af1b547b4d2c447cf2467c76eb864, expected f71d71e44d894b6064ba7f70222b1f61"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB burst 2 beat 0 RUSER 4, expected 2"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadSndDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_nodone": oracle("+bad_nodone", [
            PREMATURE,
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r8_reset_vld": oracle("+bad_reset_vld", sva_failed(both_chains(AR_H4, "Relay") + q(".uLaneA"), "R8: ARVALID or RVALID high in reset"), limit=axi_time_limit(N_DEFAULT)),
    "g13_relay_stall_unseen": oracle("+n=1 +relay_stall=long", [
            line(q(f"BENCH_ERROR {AR_H4}.uRelay2.uLaneB no AR met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uRelay2.uLaneA no AR met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uRelay.uLaneB no AR met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uRelay.uLaneA no AR met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiReadEndsRcvDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_lower_ar": oracle("+bad_relay_lower=ar", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB R1: ARREADY or an R pin changed between the falling edge and clock 335"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB R1: ARREADY or an R pin changed between the falling edge and clock 335"), 1),
            voter_failed("axiRead", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_lower_ar_delay": oracle("+bad_relay_lower=ar --delay 10 +delayed", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB R1: ARREADY or an R pin changed between the falling edge and clock 335"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB R1: ARREADY or an R pin changed between the falling edge and clock 335"), 1),
            voter_failed("axiRead", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_lower_r": oracle("+bad_relay_lower=r", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndRcv.uLaneB R1: an AR pin or RREADY changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uRcv.uLaneB R1: an AR pin or RREADY changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB no R beat at clock 129, beat 124 due"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB no R beat at clock 129, beat 124 due"), 1),
            voter_failed("axiRead", "Rcv", 2),
            voter_failed("axiRead", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_valid_ar": oracle("+bad_relay_r1=ar", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndRcv.uLaneB R1: an AR pin or RREADY changed between the falling edge and clock 335"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uRcv.uLaneB R1: an AR pin or RREADY changed between the falling edge and clock 335"), 1),
            voter_failed("axiRead", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_valid_r": oracle("+bad_relay_r1=r", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB R1: ARREADY or an R pin changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB no R beat at clock 128, beat 123 due"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB R1: ARREADY or an R pin changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB no R beat at clock 128, beat 123 due"), 1),
            voter_failed("axiRead", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_in": oracle("+bad_r1", [
            line(q(f"BENCH_ERROR {AR_H4}.uRelay2.uLaneB in: R1: ARVALID, an AR pin or RREADY changed between the falling edge and clock 3307"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uRelay.uLaneB in: R1: ARVALID, an AR pin or RREADY changed between the falling edge and clock 3307"), 1),
            voter_failed("axiRead", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_out": oracle("+bad_lower", [
            line(q(f"BENCH_ERROR {AR_H4}.uRelay2.uLaneB out: R1: ARREADY, RVALID or an R pin changed between the falling edge and clock 3324"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uRelay.uLaneB out: R1: ARREADY, RVALID or an R pin changed between the falling edge and clock 3324"), 1),
            voter_failed("axiRead", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r3_drop_ar": oracle("+relay_stall=alt +bad_drop=ar", sva_failed(both_chains(AR_H4, "Relay") + q(".uLaneB"), "R3: AR dropped or changed before ARREADY"), limit=axi_time_limit(N_DEFAULT)),
    "r3_drop_r": oracle("+relay_stall=alt +bad_drop=r", sva_failed(both_chains(AR_H4, "Relay") + q(".uLaneB"), "R3: R beat dropped or changed before RREADY"), limit=axi_time_limit(N_DEFAULT)),
    "r3_relay_drop_ar": oracle("+stall=alt +bad_relay_drop=ar", sva_failed(both_chains(AR_H4, "Rcv") + q(".uLaneB"), "R3: AR dropped or changed before ARREADY"), limit=axi_time_limit(N_DEFAULT)),
    "r3_relay_drop_r": oracle("+r_stall=alt +bad_relay_drop=r", sva_failed(both_chains(AR_H4, "Snd") + q(".uLaneB"), "R3: R beat dropped or changed before RREADY"), limit=axi_time_limit(N_DEFAULT)),
    "r8_relay_ar": oracle("+bad_relay_reset_vld=ar", sva_failed(both_chains(AR_H4, "Rcv") + q(".uLaneB"), "R8: ARVALID high in reset"), limit=axi_time_limit(N_DEFAULT)),
    "r8_relay_r": oracle("+bad_relay_reset_vld=r", sva_failed(both_chains(AR_H4, "Snd") + q(".uLaneB"), "R8: RVALID high in reset"), limit=axi_time_limit(N_DEFAULT)),
    "g17_xid": oracle("+bad_xid=1", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB R beat with RID 3, which no AR used"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB R beat with RID 3, which no AR used"), 1),
            voter_failed("axiRead", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_unissued": oracle("+axi_single +gap=long +bad_xid=0", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB R beat of burst 128 at clock 132, before its AR"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB burst 128 beat 0 is 2d1d39bd0d3f0338f36f1145b4c1c036, expected e9404d38af7a0a4b351bf36307e2f4d9"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB burst 128 beat 0 RUSER 7, expected 0"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB R beat of burst 128 at clock 132, before its AR"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB burst 128 beat 0 is 2d1d39bd0d3f0338f36f1145b4c1c036, expected e9404d38af7a0a4b351bf36307e2f4d9"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB burst 128 beat 0 RUSER 7, expected 0"), 1),
            voter_failed("axiRead", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_resp": oracle("+bad_resp", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB burst 128 beat 0 RRESP 1, expected 0"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB burst 128 beat 0 RRESP 1, expected 0"), 1),
            voter_failed("axiRead", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_idle_r": oracle("+bad_idle=r", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB no R beat at clock 3352, beat 3347 due"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB no R beat at clock 3352, beat 3347 due"), 1),
            voter_failed("axiRead", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_idle_ar": oracle("+axi_single +bad_idle=ar", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndRcv.uLaneB no AR at clock 130, AR 128 due"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uRcv.uLaneB no AR at clock 130, AR 128 due"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndSnd.uLaneB no R beat at clock 133, beat 128 due"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uSnd.uLaneB no R beat at clock 133, beat 128 due"), 1),
            voter_failed("axiRead", "Rcv", 2),
            voter_failed("axiRead", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_addr": oracle("+bad_addr", [
            line(q(f"BENCH_ERROR {AR_H4}.uEnds.uEndRcv.uLaneB AR 128 is id 0 addr 0000081010 len 7 size 4 burst 2, expected id 0 addr 0000080010 len 7 size 4 burst 2"), 1),
            line(q(f"BENCH_ERROR {AR_H4}.uRcv.uLaneB AR 128 is id 0 addr 0000081010 len 7 size 4 burst 2, expected id 0 addr 0000080010 len 7 size 4 burst 2"), 1),
            voter_failed("axiRead", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
}
AR_T5 = {
    "g1": axi_row(),
    "g2_single": axi_row("+axi_single"),
    "g4_gap_rand": axi_row("+gap=rand"),
    "g3_stall_rand": axi_row("+stall=rand"),
    "ar5_r_stall_rand": axi_row("+r_stall=rand"),
    "g5_long": axi_row("+gap=rand +stall=rand +r_stall=rand +no_rate", n=N_LONG),
    **axi_delays(),
    "g18_pair": axi_row("+sc_pair +no_rate"),
}

AW_T0 = {
    "g1": axi_row(),
    "g5_long": axi_row(n=N_LONG),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR tb.{AW}.uEnds.uEndRcv.inB AW 256 beyond the 256 expected"), 1),
            line(q(f"BENCH_ERROR tb.{AW}.uRcv.inB AW 256 beyond the 256 expected"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
}
# AW2: +w_order=before and after in T1 to T4; the default, with, runs AW and W
# apart.
AW_ORDER = {f"aw2_w_{o}": axi_row(f"+w_order={o}") for o in ("before", "after")}
AW_T1 = {
    "g1": axi_row(),
    "g2_single": axi_row("+axi_single"),
    **axi_patterns("gap", "g4_gap"),
    **axi_patterns("b_stall", "aw5_b_stall"),
    **AW_ORDER,
    "g5_long": axi_row("+gap=rand +b_stall=rand +no_rate", n=N_LONG),
    **axi_delays(),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR tb.{AW}.uEnds.uEndRcv.inB AW 256 beyond the 256 expected"), 1),
            line(q(f"BENCH_ERROR tb.{AW}.uRcv.inB AW 256 beyond the 256 expected"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_corrupt": oracle("+bad_corrupt", [
            line(q(f"BENCH_ERROR tb.{AW}.uRcv.inB burst 128 beat 0 WDATA hi:0xe9404d38af7a0a4b lo:0x351bf36307e2f4d8, expected hi:0xe9404d38af7a0a4b lo:0x351bf36307e2f4d9"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiWriteRcvDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "aw9_b_lower": oracle("+bad_lower", [
            bfm_line(f"tb.{AW}.uSnd.outB_bfm_inst", f"{LOWERED} at ", 3),
            bfm_line(f"tb.{AW}.uSnd.outB_bfm_inst", f"{LOWERED}, 1 clock edges in total", 1),
            EXIT1], kind="misuse", limit=axi_time_limit(N_DEFAULT)),
    "g11_poll": axi_row("+sc_poll"),
    "g17_addr": oracle("+bad_addr", [
            line(q(f"BENCH_ERROR tb.{AW}.uRcv.inB AW 128 is id 0 addr 81010 len 7 size 4 burst 2, expected id 0 addr 80010 len 7 size 4 burst 2"), 1),
            voter_failed("axiWrite", "Rcv", 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
}
AW_T2 = {
    "g1": axi_row(),
    "g2_single": axi_row("+axi_single"),
    **axi_patterns("stall", "g3_stall"),
    **axi_patterns("w_stall", "aw5_w_stall"),
    **AW_ORDER,
    "g5_long": axi_row("+stall=rand +w_stall=rand +no_rate", n=N_LONG),
    **axi_delays(),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR tb.{AW}.uEnds.uEndRcv.inB AW 256 beyond the 256 expected"), 1),
            line(q(f"BENCH_ERROR {AW_H2}.uLaneB burst 256 beyond the 256 expected, at clock 6603"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiWriteRcvDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "aw9_aw_lower": oracle("+bad_lower", [
            bfm_line(f"tb.{AW}.uRcv.inB_bfm_inst", f"{LOWERED} at ", 3),
            bfm_line(f"tb.{AW}.uRcv.inB_bfm_inst", f"{LOWERED}, 1 clock edges in total", 1),
            EXIT1], kind="misuse", limit=axi_time_limit(N_DEFAULT)),
    "aw9_w_lower": oracle("+bad_wlower", [
            bfm_line(f"tb.{AW}.uRcv.inB_bfm_inst", f"{LOWERED} at ", 3),
            bfm_line(f"tb.{AW}.uRcv.inB_bfm_inst", f"{LOWERED}, 1 clock edges in total", 1),
            EXIT1], kind="misuse", limit=axi_time_limit(N_DEFAULT)),
    "g17_early_b": oracle("+bad_early_b", [
            line(q(f"BENCH_ERROR tb.{AW}.uSnd.outB B of burst 128 before its AW or its last W"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiWriteSndDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_nodone": oracle("+bad_nodone", [
            PREMATURE,
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g3_stall_unseen": oracle("+n=1 +stall=long", [
            line(q(f"BENCH_ERROR {AW_H2}.uLaneA no AW met a clock the stall pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AW_H2}.uLaneB no AW met a clock the stall pattern refuses"), 1),
            voter_failed("axiWrite", "Rcv", 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    # Control of the first-AW clock check (G16), as in axi_read.
    "g16_first": oracle("+axi_single +rcv_first=2", [
            line(q(f"BENCH_ERROR {AW_H2}.uLaneA first AW at clock 1, expected clock 2"), 1),
            line(q(f"BENCH_ERROR {AW_H2}.uLaneB first AW at clock 1, expected clock 2"), 1),
            voter_failed("axiWrite", "Rcv", 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
}
AW_T3 = {
    "g1": axi_row(),
    "g2_single": axi_row("+axi_single"),
    **axi_patterns("relay_stall", "g13_relay_stall"),
    **AW_ORDER,
    "g5_long": axi_row("+relay_stall=rand +no_rate", n=N_LONG),
    **axi_delays(),
    "g11_poll": axi_row("+sc_poll"),
    "g18_pair": axi_row("+sc_pair"),
    "r13_comb": oracle("+bad_comb +sc_pair +no_rate", [
            line(q(f"tb.{AW}.uRelay.inB_bfm_inst:{LOWERED} at ") + ".*"
                 + q(f"BFM ports that drove a pin from then to the edge: tb.{AW}.uRelay.inA_bfm_inst on tb.{AW}.axiWriteRelay_sndRelayA, tb.{AW}.uRelay.inB_bfm_inst on tb.{AW}.axiWriteRelay_sndRelayB"), 3),
            bfm_line(f"tb.{AW}.uRelay.inB_bfm_inst", f"{LOWERED}, 256 clock edges in total", 1),
            EXIT1], kind="misuse", limit=axi_time_limit(N_DEFAULT)),
}
AW_T4 = {
    "g1": axi_row(),
    "g2_single": axi_row("+axi_single"),
    **axi_patterns("gap", "g4_gap"),
    **axi_patterns("stall", "g3_stall"),
    **axi_patterns("w_stall", "aw5_w_stall"),
    **axi_patterns("b_stall", "aw5_b_stall"),
    **axi_patterns("relay_stall", "g13_relay_stall"),
    **AW_ORDER,
    "g5_long": axi_row("+gap=rand +stall=rand +w_stall=rand +b_stall=rand +relay_stall=rand +no_rate", n=N_LONG),
    "g17_extra": oracle("+bad_extra", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndRcv.uLaneB burst 256 beyond the 256 expected, at clock 6606"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRcv.uLaneB burst 256 beyond the 256 expected, at clock 6606"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiWriteRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiWriteEndsRcvDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_corrupt": oracle("+bad_corrupt", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndRcv.uLaneB burst 128 beat 0 is wid 0 e9404d38af7a0a4b351bf36307e2f4d8 strb daac last 0, expected wid 0 e9404d38af7a0a4b351bf36307e2f4d9 strb daac last 0"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRcv.uLaneB burst 128 beat 0 is wid 0 e9404d38af7a0a4b351bf36307e2f4d8 strb daac last 0, expected wid 0 e9404d38af7a0a4b351bf36307e2f4d9 strb daac last 0"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiWriteRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiWriteEndsRcvDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_early_b": oracle("+bad_early_b", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB B of burst 128 at clock 3350, before its AW or its last W"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB B of burst 128 at clock 3350, before its AW or its last W"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndRcv.uLaneB no W beat at clock 3352, beat 3350 due"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRcv.uLaneB no W beat at clock 3352, beat 3350 due"), 1),
            PREMATURE,
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_nodone": oracle("+bad_nodone", [
            PREMATURE,
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r8_reset_vld": oracle("+bad_reset_vld", sva_failed(both_chains(AW_H4, "Relay") + q(".uLaneA"), "R8: AWVALID, WVALID or BVALID high in reset"), limit=axi_time_limit(N_DEFAULT)),
    "g13_relay_stall_unseen": oracle("+n=1 +relay_stall=long", [
            line(q(f"BENCH_ERROR {AW_H4}.uRelay2.uLaneB no AW met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRelay2.uLaneA no AW met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRelay.uLaneB no AW met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRelay.uLaneA no AW met a clock the relay pattern refuses"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiWriteRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.axiWriteEndsRcvDone reported a failed check"), 3),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_lower_aw": oracle("+bad_relay_lower=aw", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB R1: AWREADY, WREADY or BVALID changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB R1: AWREADY, WREADY or BVALID changed between the falling edge and clock 128"), 1),
            voter_failed("axiWrite", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_lower_w": oracle("+bad_relay_lower=w", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB R1: AWREADY, WREADY or BVALID changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB R1: AWREADY, WREADY or BVALID changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndRcv.uLaneB no W beat at clock 129, beat 127 due"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRcv.uLaneB no W beat at clock 129, beat 127 due"), 1),
            voter_failed("axiWrite", "Rcv", 2),
            voter_failed("axiWrite", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_lower_b": oracle("+bad_relay_lower=b", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndRcv.uLaneB R1: an AW or W pin or BREADY changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRcv.uLaneB R1: an AW or W pin or BREADY changed between the falling edge and clock 128"), 1),
            voter_failed("axiWrite", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_lower_aw_delay": oracle("+bad_relay_lower=aw --delay 10 +delayed", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB R1: AWREADY, WREADY or BVALID changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB R1: AWREADY, WREADY or BVALID changed between the falling edge and clock 128"), 1),
            voter_failed("axiWrite", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_lower_w_delay": oracle("+bad_relay_lower=w --delay 10 +delayed", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB R1: AWREADY, WREADY or BVALID changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB R1: AWREADY, WREADY or BVALID changed between the falling edge and clock 128"), 1),
            voter_failed("axiWrite", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_valid_aw": oracle("+bad_relay_r1=aw", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndRcv.uLaneB R1: an AW or W pin or BREADY changed between the falling edge and clock 335"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRcv.uLaneB R1: an AW or W pin or BREADY changed between the falling edge and clock 335"), 1),
            voter_failed("axiWrite", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_valid_w": oracle("+bad_relay_r1=w", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndRcv.uLaneB R1: an AW or W pin or BREADY changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndRcv.uLaneB no W beat at clock 128, beat 126 due"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRcv.uLaneB R1: an AW or W pin or BREADY changed between the falling edge and clock 128"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRcv.uLaneB no W beat at clock 128, beat 126 due"), 1),
            voter_failed("axiWrite", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_valid_b": oracle("+bad_relay_r1=b", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB R1: AWREADY, WREADY or BVALID changed between the falling edge and clock 333"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB R1: AWREADY, WREADY or BVALID changed between the falling edge and clock 333"), 1),
            voter_failed("axiWrite", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_in": oracle("+bad_r1", [
            line(q(f"BENCH_ERROR {AW_H4}.uRelay2.uLaneB in: R1: an AW or W pin or BREADY changed between the falling edge and clock 2998"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRelay.uLaneB in: R1: an AW or W pin or BREADY changed between the falling edge and clock 2998"), 1),
            voter_failed("axiWrite", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_out_aw": oracle("+bad_lower", [
            line(q(f"BENCH_ERROR {AW_H4}.uRelay2.uLaneB out: R1: AWREADY, WREADY or a B pin changed between the falling edge and clock 2999"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRelay.uLaneB out: R1: AWREADY, WREADY or a B pin changed between the falling edge and clock 2999"), 1),
            voter_failed("axiWrite", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r1_relay_out_w": oracle("+bad_wlower", [
            line(q(f"BENCH_ERROR {AW_H4}.uRelay2.uLaneB out: R1: AWREADY, WREADY or a B pin changed between the falling edge and clock 3348"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRelay.uLaneB out: R1: AWREADY, WREADY or a B pin changed between the falling edge and clock 3348"), 1),
            voter_failed("axiWrite", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "r3_drop_aw": oracle("+relay_stall=rand +bad_drop=aw", sva_failed(both_chains(AW_H4, "Relay") + q(".uLaneB"), "R3: AW dropped or changed before AWREADY"), limit=axi_time_limit(N_DEFAULT)),
    "r3_drop_w": oracle("+relay_stall=alt +bad_drop=w", sva_failed(both_chains(AW_H4, "Relay") + q(".uLaneB"), "R3: W beat dropped or changed before WREADY"), limit=axi_time_limit(N_DEFAULT)),
    "r3_drop_b": oracle("+relay_stall=rand +bad_drop=b", sva_failed(both_chains(AW_H4, "Relay") + q(".uLaneB"), "R3: B dropped or changed before BREADY"), limit=axi_time_limit(N_DEFAULT)),
    "r3_relay_drop_aw": oracle("+stall=alt +bad_relay_drop=aw", sva_failed(both_chains(AW_H4, "Rcv") + q(".uLaneB"), "R3: AW dropped or changed before AWREADY"), limit=axi_time_limit(N_DEFAULT)),
    "r3_relay_drop_w": oracle("+w_stall=alt +bad_relay_drop=w", sva_failed(both_chains(AW_H4, "Rcv") + q(".uLaneB"), "R3: W beat dropped or changed before WREADY"), limit=axi_time_limit(N_DEFAULT)),
    "r3_relay_drop_b": oracle("+b_stall=alt +bad_relay_drop=b", sva_failed(both_chains(AW_H4, "Snd") + q(".uLaneB"), "R3: B dropped or changed before BREADY"), limit=axi_time_limit(N_DEFAULT)),
    "r8_relay_aw": oracle("+bad_relay_reset_vld=aw", sva_failed(both_chains(AW_H4, "Rcv") + q(".uLaneB"), "R8: AWVALID or WVALID high in reset"), limit=axi_time_limit(N_DEFAULT)),
    "r8_relay_w": oracle("+bad_relay_reset_vld=w", sva_failed(both_chains(AW_H4, "Rcv") + q(".uLaneB"), "R8: AWVALID or WVALID high in reset"), limit=axi_time_limit(N_DEFAULT)),
    "r8_relay_b": oracle("+bad_relay_reset_vld=b", sva_failed(both_chains(AW_H4, "Snd") + q(".uLaneB"), "R8: BVALID high in reset"), limit=axi_time_limit(N_DEFAULT)),
    "g17_xid": oracle("+bad_xid=1", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB B with BID 2, which no AW used"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB B with BID 2, which no AW used"), 1),
            PREMATURE,
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_resp": oracle("+bad_resp", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB burst 128 BRESP 1, expected 0"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB burst 128 BUSER 1, expected 0"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB burst 128 BRESP 1, expected 0"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB burst 128 BUSER 1, expected 0"), 1),
            voter_failed("axiWrite", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_idle_b": oracle("+axi_single +bad_idle=b", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB no B at clock 132, B 128 due"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB no B at clock 132, B 128 due"), 1),
            voter_failed("axiWrite", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_idle_aw": oracle("+axi_single +bad_idle=aw", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndRcv.uLaneB no AW at clock 130, AW 128 due"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRcv.uLaneB no AW at clock 130, AW 128 due"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndSnd.uLaneB no B at clock 132, B 128 due"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uSnd.uLaneB no B at clock 132, B 128 due"), 1),
            voter_failed("axiWrite", "Rcv", 2),
            voter_failed("axiWrite", "Snd", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
    "g17_addr": oracle("+bad_addr", [
            line(q(f"BENCH_ERROR {AW_H4}.uEnds.uEndRcv.uLaneB AW 128 is id 0 addr 0000081010 len 7 size 4 burst 2, expected id 0 addr 0000080010 len 7 size 4 burst 2"), 1),
            line(q(f"BENCH_ERROR {AW_H4}.uRcv.uLaneB AW 128 is id 0 addr 0000081010 len 7 size 4 burst 2, expected id 0 addr 0000080010 len 7 size 4 burst 2"), 1),
            voter_failed("axiWrite", "Rcv", 4),
            EXIT1], limit=axi_time_limit(N_DEFAULT)),
}
AW_T5 = {
    "g1": axi_row(),
    "g2_single": axi_row("+axi_single"),
    "g4_gap_rand": axi_row("+gap=rand"),
    "g3_stall_rand": axi_row("+stall=rand"),
    "aw5_w_stall_rand": axi_row("+w_stall=rand"),
    "aw5_b_stall_rand": axi_row("+b_stall=rand"),
    "g5_long": axi_row("+gap=rand +stall=rand +w_stall=rand +b_stall=rand +no_rate", n=N_LONG),
    **axi_delays(),
    "g18_pair": axi_row("+sc_pair +no_rate"),
}

# ahb: lanes A and B, n bursts a lane in ten shapes (SINGLE, INCR, INCR4 to
# INCR16, WRAP4 to WRAP16, a split INCR and an ERROR SINGLE), 1680 transfers
# a lane at n = 256. Lane B carries the faults, at burst n/2. The bridge
# relays add a wait state to each transfer, so T4's RTL managers expect one.
# At seed 1 the first beat of lane B's burst 128 writes 64ba7f70222b1f61,
# and burst 129 reads it back. Plan: interfaces/ahb/ahb_testplan.md.
# The axi_read and axi_write R3 misuse rows, on each AXI channel the RTL drives
# into a src driver: AR and W from the RTL manager (T1), R and B from the RTL
# subordinate (T2). The model write relay reads AW in a thread of its own,
# so --delay never makes AW wait; +sc_aw_stall stalls that thread instead.
for table, fault, path, valid, beat, ready in (
        (AR_T1, "ar", f"tb.{AR}.uSnd.outB_bfm_inst", "ARVALID", "the AR", "ARREADY"),
        (AR_T2, "r", f"tb.{AR}.uRcv.inB_bfm_inst", "RVALID", "the R beat", "RREADY"),
        (AW_T1, "w", f"tb.{AW}.uSnd.outB_bfm_inst", "WVALID", "the W beat", "WREADY"),
        (AW_T2, "b", f"tb.{AW}.uRcv.inB_bfm_inst", "BVALID", "the B", "BREADY")):
    table[f"r3_drop_{fault}"] = oracle(f"+bad_drop={fault} --delay 10 +delayed", withdrawn(path, valid, beat, ready),
                                       kind="misuse", limit=axi_time_limit(N_DEFAULT))
AW_T1["r3_drop_aw"] = oracle("+bad_drop=aw +sc_aw_stall",
                             withdrawn(f"tb.{AW}.uSnd.outB_bfm_inst", "AWVALID", "the AW", "AWREADY")
                             + [line(q("BENCH_ERROR"), 0)],
                             kind="misuse", limit=axi_time_limit(N_DEFAULT))

AH = "bfmBench.uAhb"
AH_H1 = f"tb.{AH}.uSnd.dut_hdl.ahbSnd_hdl_sv_wrapper.dut"
AH_H2 = f"tb.{AH}.uRcv.dut_hdl.ahbRcv_hdl_sv_wrapper.dut"
AH_H4 = f"tb.{AH}.dut_hdl.ahbBench_hdl_sv_wrapper.dut"
AH_BFM = f"tb.{AH}.uRcv.inB_bfm_inst"
AH_H3 = f"tb.{AH}.uRelay.dut_hdl.ahbRelay_hdl_sv_wrapper.dut"
AH_LONG = 1536
# Beats a burst pair, by shape, as ahbLenOf() in rtl/ahbLanes.sv.
AH_BEATS = (1, 3, 4, 8, 16, 4, 8, 16, 4, 1)
AH_TOTAL = sum(AH_BEATS[(b // 2) % 10] for b in range(N_DEFAULT))
AH_RDATA = "burst 129 beat 0 read 64ba7f70222b1f60, expected 64ba7f70222b1f61"


def ahb_time_limit(n):
    """Microseconds for n bursts a lane: seven beats a burst and ten clocks a
    beat, which covers the slowest pattern mix at 6.7 clocks a beat, and 5 us
    for reset and the drain."""
    return n * 7 * 10 * 10 // 1000 + 5


def ahb_row(args="", n=N_DEFAULT, **kw):
    return row(args, n=n, limit=ahb_time_limit(n), **kw)


def ahb_oracle(args, lines, kind="oracle"):
    return oracle(args, lines, kind=kind, limit=ahb_time_limit(N_DEFAULT))


def ahb_patterns(arg, prefix):
    return {f"{prefix}_{m}": ahb_row(f"+{arg}={m}") for m in ("alt", "long", "rand")}


def ahb_delays():
    return {
        "delay10": ahb_row("--delay 10 +delayed", labels=["delay"]),
        "delay7": ahb_row("--delay 7 +delayed", labels=["delay"]),
        "delay_rand": ahb_row("--delay 10 --delayMode randFull +delayed +gap=rand +stall=rand", n=AH_LONG,
                              labels=["delay"]),
    }


AH_G5 = ahb_row("+gap=rand +stall=rand +no_rate", n=AH_LONG)


def ahb_beyond(path, clocks=None, last=1):
    """Lane B's four transfers past the AH_TOTAL expected, one line each. A
    model receiver whose done report failed last repeats the fourth in the
    run's two closing lines, so last is 3 there."""
    return [line(q(f"BENCH_ERROR {path} transfer {AH_TOTAL + i} beyond the {AH_TOTAL} expected"
                   + (f", at clock {clocks[i]}" if clocks else "")), last if i == 3 else 1)
            for i in range(4)]


def ahb_voters(**counts):
    """The voter lines: each done report that failed, once, and the one that
    failed last, three times."""
    return [line(q(f"BENCH_ERROR {VOTER}.ahb{k} reported a failed check"), n) for k, n in counts.items()]


AH_T0 = {
    "g1": ahb_row(),
    "g5_long": ahb_row(n=AH_LONG),
    "g17_extra": ahb_oracle("+bad_extra", [
            *ahb_beyond(f"tb.{AH}.uRcv.inB"),
            *ahb_beyond(f"tb.{AH}.uEnds.uEndRcv.inB", last=3),
            EXIT1]),
    "g17_answer": ahb_oracle("+bad_answer", [
            line(q(f"BENCH_ERROR tb.{AH}.uSnd.outB {AH_RDATA}"), 1),
            line(q(f"BENCH_ERROR tb.{AH}.uEnds.uEndSnd.outB {AH_RDATA}"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbSndDone reported a failed check"), 3),
            EXIT1]),
}
AH_HREADY = "HDL drove hready unlike hreadyout at a rising edge, so the manager and the BFM disagree on whether the edge ends a cycle"
AH_T1 = {
    "g1": ahb_row(),
    **ahb_patterns("gap", "g4_gap"),
    "g5_long": AH_G5,
    **ahb_delays(),
    # H6: the model subordinate behind the src BFM waits 0, 1 and 3 clocks.
    "h6_slow": ahb_row("+sc_slow +no_rate"),
    # H3: the RTL manager cancels the rest of a burst after an ERROR.
    "h3_cancel": ahb_row("+err_cancel"),
    # G11: the model relay waits for isActive() on lane A.
    "g11_poll": ahb_row("+sc_poll"),
    # H6: the RTL manager lowers HREADY for a clock while HREADYOUT is high,
    # and holds its address phase there, so only the src BFM's check fires.
    "h6_hready": ahb_oracle("+bad_hready +gap=alt +no_rate", [
            bfm_line(f"tb.{AH}.uSnd.outB_bfm_inst", f"{AH_HREADY} at ", 3),
            bfm_line(f"tb.{AH}.uSnd.outB_bfm_inst", f"{AH_HREADY}, 1 clock edges in total", 1),
            EXIT1], kind="misuse"),
    "g17_extra": ahb_oracle("+bad_extra", [
            *ahb_beyond(f"tb.{AH}.uRcv.inB", last=3),
            *ahb_beyond(f"tb.{AH}.uEnds.uEndRcv.inB"),
            EXIT1]),
    "g17_corrupt": ahb_oracle("+bad_corrupt", [
            line(q(f"BENCH_ERROR tb.{AH}.uRcv.inB burst 128 beat 0 is w 80 NONSEQ INCR16 size 3 lock false 64ba7f70222b1f60, "
                   "expected w 80 NONSEQ INCR16 size 3 lock false 64ba7f70222b1f61"), 1),
            line(q(f"BENCH_ERROR {AH_H1}.uLaneB {AH_RDATA}"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbRcvDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbSndDone reported a failed check"), 3),
            EXIT1]),
    "g17_answer": ahb_oracle("+bad_answer", [
            line(q(f"BENCH_ERROR tb.{AH}.uEnds.uEndSnd.outB {AH_RDATA}"), 1),
            line(q(f"BENCH_ERROR {AH_H1}.uLaneB {AH_RDATA}"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbEndsSndDone reported a failed check"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbSndDone reported a failed check"), 3),
            EXIT1]),
}
AH_T2 = {
    "g1": ahb_row(),
    **ahb_patterns("stall", "g3_stall"),
    "g5_long": AH_G5,
    **ahb_delays(),
    "g17_extra": ahb_oracle("+bad_extra", [
            *ahb_beyond(f"{AH_H2}.uLaneB", clocks=(1744, 1745, 1746, 1747)),
            *ahb_beyond(f"tb.{AH}.uEnds.uEndRcv.inB"),
            PREMATURE,
            EXIT1]),
    # H7: the dst BFM's contract checks, each fed the misuse it reports.
    "h7_lower": ahb_oracle("+bad_lower", [
            bfm_line(AH_BFM, f"{LOWERED} at ", 1),
            bfm_line(AH_BFM, f"{LOWERED}, 1 clock edges in total", 1),
            line(q(f"BENCH_ERROR {AH_H2}.uLaneB burst 21 beat 0 taken at clock 138, expected clock 137"), 1),
            voter_failed("ahb", "Rcv", 3),
            EXIT1], kind="misuse"),
    "h7_rdata": ahb_oracle("+bad_rdata", [
            bfm_line(AH_BFM, "HDL changed read data after the sample point where the model received it at ", 3),
            bfm_line(AH_BFM, "HDL changed read data after the sample point where the model received it, 1 clock edges in total", 1),
            EXIT1], kind="misuse"),
    "h7_late": ahb_oracle("+bad_late", [
            bfm_line(AH_BFM, "SystemC was not waiting for a response when the HDL ended the data phase at ", 1),
            bfm_line(AH_BFM, "SystemC was not waiting for a response when the HDL ended the data phase, 1 data phases in total", 1),
            line(q(f"BENCH_ERROR {AH_H2}.uLaneB burst 19 beat 0 taken at clock 138, expected clock 134"), 1),
            voter_failed("ahb", "Rcv", 3),
            EXIT1], kind="misuse"),
    # H4 and H5: the dst BFM asserts on a SEQ that starts a burst and on a
    # lock change between beats.
    "h4_seq": ahb_oracle("+bad_seq", [
            line(q(f"[Q_ASSERT][{AH_BFM}] ahb SEQ with no burst in progress"), 3),
            line(q(f"BENCH_ERROR tb.{AH}.uEnds.uEndRcv.inB burst 128 beat 0 is w 80 SEQ INCR16 size 3 lock false 64ba7f70222b1f61, "
                   "expected w 80 NONSEQ INCR16 size 3 lock false 64ba7f70222b1f61"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbEndsRcvDone reported a failed check"), 1),
            EXIT1], kind="misuse"),
    "h5_lock": ahb_oracle("+bad_lock", [
            line(q(f"[Q_ASSERT][{AH_BFM}] ahb hmastLock() or hmastUnlock() between the beats of a burst"), 3),
            line(q(f"BENCH_ERROR tb.{AH}.uEnds.uEndRcv.inB burst 128 beat 1 is w 88 SEQ INCR16 size 3 lock true 36ca6969e5c3b953, "
                   "expected w 88 SEQ INCR16 size 3 lock false 36ca6969e5c3b953"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbEndsRcvDone reported a failed check"), 1),
            EXIT1], kind="misuse"),
    "g17_nodone": ahb_oracle("+bad_nodone", nodone("ahb")),
    "g3_stall_unseen": ahb_oracle("+n=1 +stall=long", [
            line(q(f"BENCH_ERROR {AH_H2}.uLaneB no transfer met a clock the stall pattern refuses"), 1),
            line(q(f"BENCH_ERROR {AH_H2}.uLaneA no transfer met a clock the stall pattern refuses"), 1),
            voter_failed("ahb", "Rcv", 3),
            EXIT1]),
    # Control of the first-transfer clock check (G16): the RTL subordinate is
    # told its first transfer comes a clock later than it does.
    "g16_first": ahb_oracle("+rcv_first=2", [
            *[line(q(f"BENCH_ERROR {AH_H2}.uLane{x} burst 0 beat 0 taken at clock 1, expected clock 2"), 1) for x in "BA"],
            voter_failed("ahb", "Rcv", 3),
            EXIT1]),
}
AH_T3 = {
    "g1": ahb_row(),
    **ahb_patterns("relay_stall", "g13_relay_stall"),
    "g5_long": AH_G5,
    **ahb_delays(),
    "h6_slow": ahb_row("+sc_slow +no_rate"),
    # G11: the model subordinate waits for isActive() on lane A.
    "g11_poll": ahb_row("+sc_poll"),
    # H4: the model manager's HSIZE and alignment faults reach only the RTL
    # relay's input check, since the subordinates are models.
    "h4_hsize": ahb_oracle("+bad_hsize", [
            line(q(f"BENCH_ERROR tb.{AH}.uEnds.uEndRcv.inB burst 128 beat 0 is w 80 NONSEQ INCR16 size 4 lock false "
                   "64ba7f70222b1f61, expected w 80 NONSEQ INCR16 size 3 lock false 64ba7f70222b1f61"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbEndsRcvDone reported a failed check"), 1),
            *sva_failed(q(f"{AH_H3}.uLaneB.uIn"), "HSIZE 4 is wider than the 64-bit bus")]),
    "h4_align": ahb_oracle("+bad_align", [
            line(q(f"BENCH_ERROR tb.{AH}.uEnds.uEndRcv.inB burst 128 beat 0 is w 81 NONSEQ INCR16 size 3 lock false "
                   "64ba7f70222b1f61, expected w 80 NONSEQ INCR16 size 3 lock false 64ba7f70222b1f61"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbEndsRcvDone reported a failed check"), 1),
            *sva_failed(q(f"{AH_H3}.uLaneB.uIn"), "HADDR 0081 is not aligned to HSIZE 3")]),
}
# The SVA checks stop the run at the first failure, and the simulator picks
# which of the clock's failing checks prints, so each row's fault fails one
# kind of check, on either chain. The relays check their input (uIn) and the
# subordinates theirs (uCheck). A relay passes its input's address phase
# straight through, so the rows that fault a manager add +no_sub_check, which
# turns the subordinates' checks off, and the relay output faults reach only
# the subordinates.


def ahb_relay_in(lane):
    return q(f"{AH_H4}.uRelay") + "2?" + q(f".uLane{lane}.uIn")


def ahb_sub(lane):
    return q(f"{AH_H4}.u") + "(Ends\\.uEnd)?Rcv" + q(f".uLane{lane}.uCheck")


def ahb_script(beat, got, want):
    """Both RTL subordinates report lane B's beat against the script."""
    return [line(q(f"BENCH_ERROR {AH_H4}.{r}.uLaneB {beat} is {got}, expected {want}"), 1)
            for r in ("uRcv", "uEnds.uEndRcv")]


AH_T4 = {
    "g1": ahb_row(),
    **ahb_patterns("gap", "g4_gap"),
    **ahb_patterns("stall", "g3_stall"),
    **ahb_patterns("relay_stall", "g13_relay_stall"),
    "g5_long": AH_G5,
    "h3_cancel": ahb_row("+err_cancel"),
    "g17_extra": ahb_oracle("+bad_extra", [
            *ahb_beyond(f"{AH_H4}.uRcv.uLaneB", clocks=(3448, 3450, 3452, 3454)),
            *ahb_beyond(f"{AH_H4}.uEnds.uEndRcv.uLaneB", clocks=(3448, 3450, 3452, 3454)),
            line(q(f"BENCH_ERROR {VOTER}.ahbEndsRcvDone reported done twice, the second time with pass 0"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbRcvDone reported done twice, the second time with pass 0"), 3),
            EXIT1]),
    "g17_corrupt": ahb_oracle("+bad_corrupt", [
            *[line(q(f"BENCH_ERROR {AH_H4}.{r}.uLaneB burst 128 beat 0 wrote 64ba7f70222b1f60, expected 64ba7f70222b1f61"), 1)
              for r in ("uRcv", "uEnds.uEndRcv")],
            *[line(q(f"BENCH_ERROR {AH_H4}.{s}.uLaneB {AH_RDATA}"), 1) for s in ("uSnd", "uEnds.uEndSnd")],
            *ahb_voters(EndsRcvDone=1, RcvDone=1, EndsSndDone=1, SndDone=3),
            EXIT1]),
    "g17_nodone": ahb_oracle("+bad_nodone", nodone("ahb")),
    "g13_relay_stall_unseen": ahb_oracle("+n=1 +relay_stall=long", [
            *[line(q(f"BENCH_ERROR {AH_H4}.{r}.uLane{x} no transfer met a clock the relay pattern refuses"), 1)
              for r in ("uRelay2", "uRelay") for x in "BA"],
            line(q(f"BENCH_ERROR {VOTER}.ahbRcvDone reported done twice, the second time with pass 0"), 1),
            line(q(f"BENCH_ERROR {VOTER}.ahbEndsRcvDone reported done twice, the second time with pass 0"), 3),
            EXIT1]),
    # H3: a subordinate that ends an ERROR in one cycle.
    "h3_err1": ahb_oracle("+bad_err1", [
            *[line(q(f"BENCH_ERROR {AH_H4}.{r}.uLaneB out: single-cycle ERROR at clock 261"), 1)
              for r in ("uRelay", "uRelay2")],
            *ahb_voters(EndsRcvDone=1, RcvDone=3),
            EXIT1]),
    # H4: the RTL managers' HSIZE, alignment, 1 KB and BUSY faults, at the
    # relays' input checks.
    "h4_hsize": ahb_oracle("+bad_hsize +no_sub_check", [
            *ahb_script("burst 128 beat 0", "w 0080 trans 2 burst 7 size 4 prot 0 lock 0", "w 0080 trans 2 burst 7 lock 0"),
            *sva_failed(ahb_relay_in("B"), "HSIZE 4 is wider than the 64-bit bus")]),
    "h4_align": ahb_oracle("+bad_align +no_sub_check", [
            *ahb_script("burst 128 beat 0", "w 0081 trans 2 burst 7 size 3 prot 0 lock 0", "w 0080 trans 2 burst 7 lock 0"),
            *sva_failed(ahb_relay_in("B"), "HADDR 0081 is not aligned to HSIZE 3")]),
    "h4_1k": ahb_oracle("+bad_1k +no_sub_check", [
            *ahb_script("burst 136 beat 2", "w 0400 trans 3 burst 1 size 3 prot 4 lock 0", "w 0400 trans 2 burst 1 lock 0"),
            *sva_failed(ahb_relay_in("B"), "SEQ to 0400 crosses the 1 KB boundary after 03f8")]),
    "h4_busy": ahb_oracle("+bad_busy +no_sub_check", sva_failed(ahb_relay_in("B"), "BUSY in a SINGLE burst")),
    # H4: the relays' output faults, at the subordinates' checks.
    "h4_relay_hsize": ahb_oracle("+bad_relay_hsize", [
            *ahb_script("burst 18 beat 0", "w 8400 trans 2 burst 0 size 4 prot 9 lock 0", "w 8400 trans 2 burst 0 lock 0"),
            *sva_failed(ahb_sub("B"), "HSIZE 4 is wider than the 64-bit bus")]),
    "h4_relay_align": ahb_oracle("+bad_relay_align", [
            *ahb_script("burst 18 beat 0", "w 8401 trans 2 burst 0 size 3 prot 9 lock 0", "w 8400 trans 2 burst 0 lock 0"),
            *sva_failed(ahb_sub("B"), "HADDR 8401 is not aligned to HSIZE 3")]),
    "h4_relay_1k": ahb_oracle("+bad_relay_1k", [
            *ahb_script("burst 36 beat 2", "w 0400 trans 3 burst 1 size 3 prot 2 lock 0", "w 0400 trans 2 burst 1 lock 0"),
            *sva_failed(ahb_sub("B"), "SEQ to 0400 crosses the 1 KB boundary after 03f8")]),
    "h4_relay_busy": ahb_oracle("+bad_relay_busy", sva_failed(ahb_sub("B"), "BUSY in a SINGLE burst")),
    # R8: the relays drive IDLE in reset, so a manager's transfer in reset
    # reaches only their input checks.
    "r8_reset_vld": ahb_oracle("+bad_reset_vld", sva_failed(ahb_relay_in("A"), "reset: a transfer in reset")),
    "r8_relay_reset_vld": ahb_oracle("+bad_relay_reset_vld", sva_failed(ahb_sub("B"), "reset: a transfer in reset")),
    # H2: the relays' checks of the subordinates' HREADYOUT and HRDATA.
    "h2_lower": ahb_oracle("+bad_lower", [
            *[line(q(f"BENCH_ERROR {AH_H4}.{r}.uLaneB out: R1: HREADYOUT changed between the falling edge and clock 269"), 1)
              for r in ("uRelay", "uRelay2")],
            *[line(q(f"BENCH_ERROR {AH_H4}.{s}.uLaneB burst 20 beat 0 had 2 wait states at clock 271, expected 1"), 1)
              for s in ("uSnd", "uEnds.uEndSnd")],
            *ahb_voters(EndsRcvDone=1, RcvDone=1, EndsSndDone=1, SndDone=3),
            EXIT1]),
    "h2_rdata": ahb_oracle("+bad_rdata", [
            *[line(q(f"BENCH_ERROR {AH_H4}.{r}.uLaneB out: R6: HRDATA or HRESP changed between the falling edge and clock 271"), 1)
              for r in ("uRelay", "uRelay2")],
            *[line(q(f"BENCH_ERROR {AH_H4}.{s}.uLaneB burst 21 beat 0 read 670372c611c37cc2, expected 670372c611c37cc3"), 1)
              for s in ("uSnd", "uEnds.uEndSnd")],
            *ahb_voters(EndsRcvDone=1, RcvDone=1, EndsSndDone=1, SndDone=3),
            EXIT1]),
}
AH_T5 = {
    "g1": ahb_row(),
    "g4_gap_rand": ahb_row("+gap=rand"),
    "g3_stall_rand": ahb_row("+stall=rand"),
    "g5_long": AH_G5,
    **ahb_delays(),
    "h6_slow": ahb_row("+sc_slow +no_rate"),
}


# Multicycle bench: lanes RL and RK (rdy_vld api_list_size and
# api_list_tracker), SF, SL and SK (axi4_stream fixed_size, api_list_size
# and api_list_tracker), AF and AL (axi_read R fixed_size and api_list_size)
# and WF and WL (axi_write W fixed_size and api_list_size). At seed 1
# transfer 128 opens burst 51, of 2 beats. The AXI lanes set the run time, so
# every row takes the AXI limit. In T5 a model relay stores each burst, and
# bursts of changing length make it hold off the RTL sender, so T5 rows have
# no exact-clock checks (+no_rate). Each fault row proves one checker: a
# model fault is scoped to one instance (+<fault>=<instance>), and +no_rate
# or +no_sc_check turns off a second checker the fault would reach.
MC = "bfmBench.uMulticycle"
MC_H2 = f"tb.{MC}.uRcv.dut_hdl.mcRcv_hdl_sv_wrapper.dut"
MC_H4 = f"tb.{MC}.dut_hdl.mcBench_hdl_sv_wrapper.dut"
MC_TLAST = "HDL drove TLAST off the end of a burst"
MC_SL128 = "tdata:d:0xf5f0fcb61b34737b tstrb:11110010 tkeep:00101111 tid:id:0x4 tlast:false tdest:dest:0xb"
MC_SL129 = "tdata:d:0xcbed9948b28baed5 tstrb:01111111 tkeep:01001101 tid:id:0x5 tlast:false tdest:dest:0xb"


def mc_rcv(rcv, lane, text):
    return line(q(f"BENCH_ERROR tb.{MC}.{rcv}.in{lane} burst 51 {text}"), 1)


def mc_model_chain(text, lanes, rcvs=("uEnds.uEndRcv",)):
    """The model receivers' reports of a model sender's fault."""
    return [mc_rcv(r, lane, text) for r in rcvs for lane in lanes]


def mc_tag(rcvs):
    return (mc_model_chain("beat 0 (transfer 128) is d:0x0000000000000000, expected d:0x0e2a4b4889338698", ["RK"], rcvs)
            + mc_model_chain("beat 0 (transfer 128) is tdata:d:0x0000000000000000", ["SK"], rcvs))


def mc_short(path, port):
    """A model receiver's report of +bad_rsize or +bad_wsize: AXI burst 128 is one beat short."""
    return line(q(f"BENCH_ERROR tb.{MC}.{path}.{port} burst 128 has 7 beats, expected 8"), 1)


def mc_voter(port, count):
    """One voter port's report of a failed check, named exactly."""
    return line(q(f"BENCH_ERROR {VOTER}.{port} reported a failed check"), count)


def mc_ends_clean():
    """A fault scoped to uSnd leaves the uEnds chain without a report."""
    return [line(q(f"BENCH_ERROR tb.{MC}.uEnds"), 0), mc_voter("mcEndsRcvDone", 0)]


def mc_oracle(args, lines):
    return oracle(args, lines, limit=axi_time_limit(N_DEFAULT))


MC_T0 = {
    "g1": axi_row(),
    "g5_long": axi_row(n=N_LONG),
    "mc1_drop": mc_oracle("+bad_drop", [*mc_model_chain("has 1 beats, expected 2", ["RL", "SL"], ("uRcv", "uEnds.uEndRcv")),
                                     voter_failed("mc", "Rcv", 4), EXIT1]),
    "mc2_size": mc_oracle("+bad_size", [*mc_model_chain("has 3 beats, expected 2", ["RL", "SL"], ("uRcv", "uEnds.uEndRcv")),
                                     voter_failed("mc", "Rcv", 4), EXIT1]),
    "mc3_tag": mc_oracle("+bad_tag", [*mc_tag(("uRcv", "uEnds.uEndRcv")), voter_failed("mc", "Rcv", 4), EXIT1]),
    # uRcv's AL completer, or uSnd's WL sender, gives AXI burst 128 seven
    # beats of its eight.
    "mc4_rsize": mc_oracle("+bad_rsize=uRcv", [mc_short("uSnd", "outAL"), mc_voter("mcSndDone", 3), EXIT1]),
    "mc5_wsize": mc_oracle("+bad_wsize=uSnd", [mc_short("uRcv", "inWL"), mc_voter("mcRcvDone", 3), EXIT1]),
}
MC_T1 = {
    "g1": axi_row(),
    **axi_patterns("gap", "g4_gap"),
    "g5_long": axi_row("+gap=rand +stall=rand +no_rate", n=N_LONG),
    # The RTL sender uSnd drops transfer 128 on RL and SL. The fault names
    # uSnd, so the model sender of the uEnds chain sends its bursts whole.
    "mc1_drop": mc_oracle("+bad_drop=uSnd", [
        mc_rcv("uRcv", "RL", "beat 0 (transfer 128) is d:0xc6fc0f1c5344e8bb, expected d:0x78eeb3fa847e7419"),
        mc_rcv("uRcv", "SL", f"beat 0 (transfer 128) is {MC_SL129}, expected {MC_SL128}"),
        *mc_ends_clean(), PREMATURE, EXIT1]),
    # The RTL SL sender clears TLAST on transfers 128 to 135, so the packet
    # runs past MC_AS_BEATS beats into the src BFM's channel.
    "as7_tlast_run": mc_oracle("+bad_tlast_run", [
        line(q(f"[Q_ASSERT][tb.{MC}.mcRelay_sndRelaySL] a packet has more than maxTransferSize 4 beats with no TLAST"), 3),
        EXIT1]),
    # The model relay forwards uRcv's short R burst, and the channel reports
    # RLAST out of place at the RTL manager's BFM. +no_rate keeps the RTL
    # manager's missing-beat check off.
    "mc4_rsize": mc_oracle("+bad_rsize=uRcv +no_rate", [
        line(q(f"[Q_ASSERT][tb.{MC}.mcRelay_sndRelayAL] last set incorrectly"), 3), EXIT1]),
}
MC_T2 = {
    "g1": axi_row(),
    **axi_patterns("stall", "g3_stall"),
    "g5_long": axi_row("+stall=rand +no_rate", n=N_LONG),
    # The model faults below name uSnd, so the uEnds chain runs clean and
    # only the RTL receiver reports.
    "mc1_drop": mc_oracle("+bad_drop=uSnd", [
        line(q(f"BENCH_ERROR {MC_H2}.uLaneRL transfer 128 is c6fc0f1c5344e8bb, expected 78eeb3fa847e7419"), 1),
        line(q(f"BENCH_ERROR {MC_H2}.uLaneSL TLAST 1 on transfer 128, expected 0"), 1),
        line(q(f"BENCH_ERROR {MC_H2}.uLaneSL.uLane transfer 128 is 16b4d7fcbed9948b28baed5, expected 1692ff2f5f0fcb61b34737b"), 1),
        *mc_ends_clean(), PREMATURE, EXIT1]),
    # rdy_vld carries no burst boundary on its pins, so the RTL receiver sees
    # lane RL's late boundary as a correct stream.
    "as5_size": mc_oracle("+bad_size=uSnd", [
        line(q(f"BENCH_ERROR {MC_H2}.uLaneSL TLAST 0 on transfer 129, expected 1"), 1),
        line(q(f"BENCH_ERROR {MC_H2}.uLaneRL "), 0),
        *mc_ends_clean(), mc_voter("mcRcvDone", 3), EXIT1]),
    "mc3_tag": mc_oracle("+bad_tag=uSnd", [
        line(q(f"BENCH_ERROR {MC_H2}.uLaneRK transfer 128 is 0000000000000000, expected 0e2a4b4889338698"), 1),
        line(q(f"BENCH_ERROR {MC_H2}.uLaneSK.uLane transfer 128 is 00100000000000000000000, expected 061906b49c893938be9c027"), 1),
        *mc_ends_clean(), mc_voter("mcRcvDone", 3), EXIT1]),
    # uSnd's model WL sender ends burst 128 a beat early; the RTL completer
    # takes burst 129's first W beat as burst 128's last.
    "mc5_wsize": mc_oracle("+bad_wsize=uSnd", [
        line(q(f"BENCH_ERROR {MC_H2}.uLaneWL burst 128 beat 7 is wid 1 f544cd55 strb d last 0, "
               "expected wid 0 0c62b656 strb a last 1"), 1),
        PREMATURE, EXIT1]),
    # uSnd's model SF sender sets TLAST on transfer 128, a middle beat; the
    # dst BFM's channel stops the run before the beat reaches the pins.
    # +no_rate keeps the RTL receiver's clock check off for the beat that
    # never comes.
    "as6_sc_tlast": mc_oracle("+bad_sc_tlast=uSnd +no_rate", [
        line(q(f"[Q_ASSERT][tb.{MC}.mcRcv_relayRcvSF] the writer set TLAST 1 on a middle beat of a burst; "
               "TLAST must be 1 on the last beat and 0 on the others"), 3), EXIT1]),
    # uSnd's model SF sender clears TLAST on the last beat of the burst that
    # holds transfer 128; the dst BFM's channel stops the run.
    "as6_sc_tlast_end": mc_oracle("+bad_sc_tlast_end=uSnd +no_rate", [
        line(q(f"[Q_ASSERT][tb.{MC}.mcRcv_relayRcvSF] the writer set TLAST 0 on the last beat of a burst; "
               "TLAST must be 1 on the last beat and 0 on the others"), 3), EXIT1]),
}
MC_T3 = {
    "g1": axi_row(),
    **axi_patterns("relay_stall", "g13_relay_stall"),
    "g5_long": axi_row("+relay_stall=rand +no_rate", n=N_LONG),
    # On SL, TLAST ends burst 51 a beat late at the src BFM; RL takes the
    # sizes uRcv queues, so the late boundary does not reach uRcv there.
    "as5_size": mc_oracle("+bad_size", [
        mc_rcv("uRcv", "SL", "has 3 beats, expected 2"),
        line(q(f"BENCH_ERROR tb.{MC}.uRcv.inRL "), 0),
        *mc_model_chain("has 3 beats, expected 2", ["RL", "SL"]),
        voter_failed("mc", "Rcv", 4), EXIT1]),
    # uRcv's short R burst crosses the RTL relay with RLAST clear, so the
    # next burst, of another ID, starts while it is open; the R channel to
    # uSnd stops the run. +no_sc_check keeps the model manager's checks off;
    # mc4_rsize in T0 proves them.
    "mc4_rsize": mc_oracle("+bad_rsize=uRcv +no_sc_check", [
        line(q(f"[Q_ASSERT][tb.{MC}.mcRelay_sndRelayAL] R burst of id 1 starts while the burst of id 0 is open; "
               "a multicycle R channel to a transactional receiver cannot interleave bursts"), 3), EXIT1]),
    # uSnd's short W burst reaches uRcv with burst 129's first beat as its
    # last; the W channel reports the ID. mc5_wsize in T0 proves the model
    # completer's checks.
    "mc5_wsize": mc_oracle("+bad_wsize=uSnd +no_sc_check", [
        line(q(f"[Q_ASSERT][tb.{MC}.mcRcv_relayRcvWL] W burst id does not match the id of its AW"), 3), EXIT1]),
}
MC_T4 = {
    "g1": axi_row(),
    **axi_patterns("gap", "g4_gap"),
    **axi_patterns("stall", "g3_stall"),
    **axi_patterns("relay_stall", "g13_relay_stall"),
    "g5_long": axi_row("+gap=rand +stall=rand +relay_stall=rand +no_rate", n=N_LONG),
    # Both RTL SF senders set TLAST on transfer 128; each RTL receiver reports it.
    "as5_tlast": mc_oracle("+bad_tlast", [
        line(q(f"BENCH_ERROR {MC_H4}.uRcv.uLaneSF TLAST 1 on transfer 128, expected 0"), 1),
        line(q(f"BENCH_ERROR {MC_H4}.uEnds.uEndRcv.uLaneSF TLAST 1 on transfer 128, expected 0"), 1),
        voter_failed("mc", "Rcv", 4), EXIT1]),
}
MC_T5 = {
    "g1": axi_row(),
    "g4_gap_rand": axi_row("+gap=rand"),
    "g3_stall_rand": axi_row("+stall=rand"),
    "g5_long": axi_row("+gap=rand +stall=rand", n=N_LONG),
    # The RTL SF sender sets TLAST on transfer 128, a middle beat, or clears
    # it on transfer 131, the burst's last. The src BFM reports it and passes
    # the beat on with TLAST where the burst ends.
    "as5_tlast": mc_oracle("+bad_tlast", [
        bfm_line(f"tb.{MC}.uEnds.outSF_bfm_inst", f"{MC_TLAST} at 1330 ns, TLAST 1 on a middle beat", 3),
        bfm_line(f"tb.{MC}.uEnds.outSF_bfm_inst", f"{MC_TLAST}, 1 beats in total", 1),
        line(q("BENCH_ERROR"), 0), EXIT1]),
    "as5_tlast_end": mc_oracle("+bad_tlast_end", [
        bfm_line(f"tb.{MC}.uEnds.outSF_bfm_inst", f"{MC_TLAST} at 1360 ns, TLAST 0 on the last beat", 3),
        bfm_line(f"tb.{MC}.uEnds.outSF_bfm_inst", f"{MC_TLAST}, 1 beats in total", 1),
        line(q("BENCH_ERROR"), 0), EXIT1]),
}

# Delay rows: --delay 25 on a 10 ns clock. A delay the pins can show holds
# valid or ready low, or adds idle cycles or wait states, before the
# handshake; the RATE line counts the clocks it costs. A call whose pins have
# no such form ignores the delay and logs the reason once, and its lane's
# RATE line equals the run without the delay. Both rows pin every lane's RATE
# line, the randFull row at seed 1 as every oracle row runs: a delay spent
# after the handshake instead moves those clocks. The order between ports
# under --delay is checked in unittest/test_bfm_delay_legal.py.
NO_BACKPRESSURE = "no backpressure"
FIXED_TIMING = "fixed timing"
HDL_COMPLETES = "the RTL completes before this call"


def ignored(channel, reason):
    return line(q(f"{channel}:setTimed(25ns) ignored: {reason}"), 1)


def rate(lane, text):
    """The RATE line of the RTL lane whose path ends in lane."""
    return line(q("RATE tb.bfmBench.") + r"\S*" + q(f".{lane} {text}") + r"\b", 1)


# The randFull texts are the values of seed 1, the delay seed (--seed) of
# every row that pins lines. They follow each channel's
# delay-object random stream (timedDelay, seeded from the seed and the channel name), so a
# change to which delay object a call draws from changes them while the
# placement stays. On a mismatch, check the row's fixed twin first: if it
# still passes, the placement holds and only the stream moved, so re-pin the
# randFull values; if it fails, the placement changed.
def delay_rows(fixed, rand, limit=None):
    clean = [line(q("BENCH_ERROR"), 0)]
    return {
        "delay_legal": row("--delay 25 +delayed", limit=limit, kind="oracle", labels=["delay"],
                           expect_lines=fixed + clean),
        "delay_legal_rand": row("--delay 25 --delayMode randFull +delayed", limit=limit, kind="oracle",
                                labels=["delay"], expect_lines=rand + clean),
    }


def xfer(lane, clock, k):
    """The XFER line of transfer k on the RTL lane whose path ends in lane."""
    return line(q("XFER tb.bfmBench.") + r"\S*" + q(f".{lane} {clock} {k}") + r"\b", 1)


def lanes(names, text):
    return [rate(n, text) for n in names]


def each(names, texts):
    """One RATE line per lane, each with its own text."""
    return [rate(n, t) for n, t in zip(names, texts, strict=True)]


# rdy_vld and axi4_stream: the model reader holds ready low for the delay
# (T1, 3 stall clocks a beat), the model writer holds valid low (T2, 2 idle
# clocks a beat), and lane N, with backpressure off, takes no delay.
RV_ABC = ("uLaneA", "uLaneB", "uLaneC")
AS_AB = ("uLaneA.uLane", "uLaneB.uLane")
# The last clocks of rdy_vld T1 lanes A, B and C under --delay 25 at delay
# seeds 1 and 2: randFull draws per call, randInit once per channel.
RV_T1_RAND = {1: (588, 582, 566), 2: (576, 571, 586)}
RV_T1_INIT = {1: (511, 511, 256), 2: (511, 511, 511)}
for table, chan, abc, n, fixed, rand in (
        (T1, "rdyVldSnd.rdyVldRelay_sndRelayN", RV_ABC, "uLaneN", 1021, RV_T1_RAND[1]),
        (AS_T1, "axi4StreamSnd.axi4StreamRelay_sndRelayNtx", AS_AB, "uLaneN.uLane", 1021, (593, 600)),
        (T2, "rdyVldRelay.rdyVldRcv_relayRcvN", RV_ABC, "uLaneN", 766, (406, 412, 395)),
        (AS_T2, "axi4StreamRelay.axi4StreamRcv_relayRcvNtx", AS_AB, "uLaneN.uLane", 766, (430, 408))):
    nobp = [ignored(chan, NO_BACKPRESSURE), rate(n, "transfers 256 first 1 last 256")]
    table.update(delay_rows(nobp + lanes(abc, f"transfers 256 first 1 last {fixed}"),
                            nobp + each(abc, [f"transfers 256 first 1 last {r}" for r in rand])))

# The delay seed is the run's seed (--seed). delay_seed1 runs seed 1 twice
# and both runs must give delay_legal_rand's clocks; delay_seed2 gives other
# clocks on seed 2. Under randInit a channel keeps one draw, so every beat of
# a lane costs the same clocks and its last transfer lands at clock 1 + 255
# times the clocks a beat takes; under randFull it draws per call, and the
# lanes are off that grid. The rows have no gap or stall pattern, so the
# traffic seed (+seed=) moves no clock. unittest/test_timed_delay_seed.py
# checks the same on timedDelay itself.
def seed_row(mode, seed, lasts, count=1):
    nobp = [ignored("rdyVldSnd.rdyVldRelay_sndRelayN", NO_BACKPRESSURE), rate("uLaneN", "transfers 256 first 1 last 256")]
    return row(f"--delay 25 --delayMode {mode} +delayed", kind="oracle", labels=["delay", "delay_seed"],
               expect_lines=nobp + each(RV_ABC, [f"transfers 256 first 1 last {x}" for x in lasts])
               + [line(q("BENCH_ERROR"), 0)], seed=[seed] * count if count > 1 else seed, count=count)


assert RV_T1_RAND[1] != RV_T1_RAND[2] and RV_T1_INIT[1] != RV_T1_INIT[2], "seeds 1 and 2 must differ"
assert all((x - 1) % 255 == 0 for v in RV_T1_INIT.values() for x in v), "randInit keeps one draw"
assert all(any((x - 1) % 255 for x in v) for v in RV_T1_RAND.values()), "randFull draws per call"
T1.update(delay_seed1=seed_row("randFull", 1, RV_T1_RAND[1], count=2),
          delay_seed2=seed_row("randFull", 2, RV_T1_RAND[2]),
          delay_init=seed_row("randInit", 1, RV_T1_INIT[1]),
          delay_init2=seed_row("randInit", 2, RV_T1_INIT[2]))

# Ack families: the model's ack behind the src BFM holds ack low (T1). The
# model's request into the dst BFM waits idle clocks (T2), and the RTL acks
# before the BFM calls ack(), so that call ignores the delay. The randFull
# texts are (first, last) per lane A, B and C.
ABC = ("uLaneA", "uLaneB", "uLaneC")
for prefix, t1, t2, r1, r2 in (
        ("pushAck", PA_T1, PA_T2, ((2, 939), (5, 936), (4, 938)), (659, 679, 675)),
        ("notifyAck", NA_T1, NA_T2, ((4, 980), (5, 982), (2, 906)), (664, 657, 655)),
        ("reqAck", RA_T1, RA_T2, ((3, 928), (5, 952), (3, 969)), (658, 660, 665)),
        ("popAck", PO_T1, PO_T2, ((3, 978), (4, 976), (3, 946)), (689, 672, 660))):
    acks = [ignored(f"{prefix}Relay.{prefix}Rcv_relayRcv{x}_ack", HDL_COMPLETES) for x in "ABC"]
    t1.update(delay_rows(lanes(ABC, "transfers 256 first 6 last 1536"),
                         each(ABC, [f"transfers 256 first {f} last {l}" for f, l in r1])))
    t2.update(delay_rows(acks + lanes(ABC, "transfers 256 first 2 last 1022"),
                         acks + each(ABC, [f"transfers 256 first 2 last {l}" for l in r2])))

# apb: the model completer's answer shows as wait states (T1). The model
# requester's delay shows as idle clocks before psel (T2), and the completion
# the RTL has made ignores it.
AB = ("uLaneA", "uLaneB")
apb_done = [ignored(f"apbRelay.apbRcv_relayRcv{x}_data", HDL_COMPLETES) for x in "AB"]
AP_T1.update(delay_rows(lanes(AB, "transfers 256 first 7 last 1792"),
                        each(AB, ("transfers 256 first 4 last 1168", "transfers 256 first 4 last 1162"))))
AP_T2.update(delay_rows(apb_done + lanes(AB, "transfers 256 first 2 last 1022"),
                        apb_done + each(AB, ("transfers 256 first 2 last 677", "transfers 256 first 2 last 686"))))

# ahb: the model subordinate's sendResp() shows as wait states (T1). The
# model manager's sendAddr() shows as idle clocks before the address phase
# (T2), where the RTL subordinate's lane counts the clock of the last data
# phase, and behind ahb_dst_bfm the response sub-channel ignores the delay.
ahb_resp = [ignored(f"ahbRelay.ahbRcv_relayRcv{x}resp", HDL_COMPLETES) for x in "AB"]
AH_T1.update(delay_rows(lanes(AB, "transfers 1680 first 7 last 10144"),
                        each(AB, ("transfers 1680 first 6 last 6373", "transfers 1680 first 5 last 6358")),
                        limit=ahb_time_limit(N_DEFAULT)))
AH_T2.update(delay_rows(ahb_resp + lanes(AB, "transfers 1680 last 6742"),
                        ahb_resp + each(AB, ("transfers 1680 last 4609", "transfers 1680 last 4585")),
                        limit=ahb_time_limit(N_DEFAULT)))

# AXI: the model's receive calls hold ready low and its sends hold valid low,
# in both roles. In axi_write T2 the RTL completer's lane counts the clock of
# the last B the model takes. Under randFull its last B keeps the clock that a
# delay after the handshake gives, so the row also pins two B transfers that
# the model's ready, held low for the delay, moves one clock later.
AXI_D25 = 2 * axi_time_limit(N_DEFAULT)
AR_T1.update(delay_rows(lanes(AB, "beats 6950 first 5 last 20853"),
                        each(AB, ("beats 6950 first 3 last 11440", "beats 6950 first 3 last 11358")), limit=AXI_D25))
AR_T2.update(delay_rows(lanes(("uLaneA.ar", "uLaneB.ar"), "transfers 256 first 1 last 26696"),
                        each(("uLaneA.ar", "uLaneB.ar"),
                             ("transfers 256 first 1 last 15035", "transfers 256 first 1 last 15099")), limit=AXI_D25))
AW_T1.update(delay_rows(lanes(("uLaneA.b", "uLaneB.b"), "transfers 256 first 5 last 27801"),
                        each(("uLaneA.b", "uLaneB.b"),
                             ("transfers 256 first 4 last 15849", "transfers 256 first 2 last 15814")), limit=AXI_D25))
AW_T2.update(delay_rows(lanes(("uLaneA.b", "uLaneB.b"), "transfers 256 last 20850"),
                        each(("uLaneA.b", "uLaneB.b"), ("transfers 256 last 11357", "transfers 256 last 11358"))
                        + [xfer("uLaneA.b", 32, 3), xfer("uLaneB.b", 1094, 25)],
                        limit=AXI_D25))

# Fixed timing: every channel ignores the delay, and each lane keeps the
# clocks of the run without it.
for table, chans, names, text in (
        (ME_T1, [f"memorySnd.memoryRcv_sndRcv{x}_req" for x in "AB"], AB, "transfers 256 first 1 last 256"),
        (ME_T2, [f"memorySnd.memoryRcv_sndRcv{x}_req" for x in "AB"], AB, "transfers 256 first 1 last 256"),
        (ER_T1, [f"externalRegSnd.externalRegRcv_sndRcv{x}" for x in "AB"], AB, "transfers 256 first 1 last 256"),
        (ER_T2, [f"externalRegSnd.externalRegRcv_sndRcv{x}" for x in "AB"], AB, "transfers 256 first 1 last 256"),
        (ST_T1, [f"statusSnd.statusRcv_sndRcv{x}" for x in "ABC"], ABC, "transfers 256 first 1 last 256"),
        (ST_T2, [f"statusSnd.statusRcv_sndRcv{x}" for x in "ABC"], ABC, "transfers 256 first 2 last 257"),
        (RW_T1, [f"rawSnd.rawRcv_sndRcv{x}" for x in "ABC"], ABC, "transfers 256 first 1 last 256"),
        (RW_T2, [f"rawSnd.rawRcv_sndRcv{x}" for x in "ABC"], ABC, "transfers 256 first 2 last 257")):
    pinned = [ignored(c, FIXED_TIMING) for c in chans] + lanes(names, text)
    table.update(delay_rows(pinned, pinned))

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
        "args": "+seed=${RL_SEED} --seed ${RL_SEED}",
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
            "axi4_stream": bench("axi4_stream", {"T0": ("", AS_T0)}),
            "push_ack": bench("push_ack", {"T0": ("", PA_T0)}),
            "notify_ack": bench("notify_ack", {"T0": ("", NA_T0)}),
            "req_ack": bench("req_ack", {"T0": ("", RA_T0)}),
            "pop_ack": bench("pop_ack", {"T0": ("", PO_T0)}),
            "memory": bench("memory", {"T0": ("", ME_T0)}),
            "external_reg": bench("external_reg", {"T0": ("", ER_T0)}),
            "status": bench("status", {"T0": ("", ST_T0)}),
            "raw": bench("raw", {"T0": ("", RW_T0)}),
            "apb": bench("apb", {"T0": ("", AP_T0)}),
            "axi_read": bench("axi_read", {"T0": ("", AR_T0)}),
            "axi_write": bench("axi_write", {"T0": ("", AW_T0)}),
            "ahb": bench("ahb", {"T0": ("", AH_T0)}),
            "multicycle": bench("multicycle", {"T0": ("", MC_T0)}),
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
            "axi4_stream": bench("axi4_stream", {
                "T1": (f"--vlInst {AS}.uSnd", AS_T1),
                "T2": (f"--vlInst {AS}.uRcv", AS_T2),
                "T3": (f"--vlInst {AS}.uRelay", AS_T3),
                "T4": (f"--vlInst {AS} +rcv_first=2", AS_T4),
                "T5": (f"--vlInst {AS}.uEnds +rcv_first=2", AS_T5),
            }),
            # T1 runs the model relay's ack same-clock, as T4's same rows run
            # the RTL relay's, so the RTL sender's clocks match (pass
            # criterion 2). T3's RTL relay sees a same-clock ack from the BFM.
            "push_ack": bench("push_ack", {
                "T1": (f"--vlInst {PA}.uSnd +ack_mode=same", PA_T1),
                "T2": (f"--vlInst {PA}.uRcv", PA_T2),
                "T3": (f"--vlInst {PA}.uRelay +out_same", PA_T3),
                "T4": (f"--vlInst {PA}", PA_T4),
                "T5": (f"--vlInst {PA}.uEnds", PA_T5),
            }),
            "notify_ack": bench("notify_ack", {
                "T1": (f"--vlInst {NA}.uSnd +ack_mode=same", NA_T1),
                "T2": (f"--vlInst {NA}.uRcv", NA_T2),
                "T3": (f"--vlInst {NA}.uRelay +out_same", NA_T3),
                "T4": (f"--vlInst {NA}", NA_T4),
                "T5": (f"--vlInst {NA}.uEnds", NA_T5),
            }),
            "req_ack": bench("req_ack", {
                "T1": (f"--vlInst {RA}.uSnd +ack_mode=same", RA_T1),
                "T2": (f"--vlInst {RA}.uRcv", RA_T2),
                "T3": (f"--vlInst {RA}.uRelay +out_same", RA_T3),
                "T4": (f"--vlInst {RA}", RA_T4),
                "T5": (f"--vlInst {RA}.uEnds", RA_T5),
            }),
            "pop_ack": bench("pop_ack", {
                "T1": (f"--vlInst {PO}.uSnd +ack_mode=same", PO_T1),
                "T2": (f"--vlInst {PO}.uRcv", PO_T2),
                "T3": (f"--vlInst {PO}.uRelay +out_same", PO_T3),
                "T4": (f"--vlInst {PO}", PO_T4),
                "T5": (f"--vlInst {PO}.uEnds", PO_T5),
            }),
            # No relay, so no T3 or T5.
            "memory": bench("memory", {
                "T1": (f"--vlInst {ME}.uSnd", ME_T1),
                "T2": (f"--vlInst {ME}.uRcv", ME_T2),
                "T4": (f"--vlInst {ME}", ME_T4),
            }),
            # The RTL owner in T2 takes its first write at clock 1: the model
            # issues it in reset, and the dst BFM drives it one step after the
            # first edge out of reset, clock 0.
            "external_reg": bench("external_reg", {
                "T1": (f"--vlInst {ER}.uSnd", ER_T1),
                "T2": (f"--vlInst {ER}.uRcv +rcv_first=1", ER_T2),
                "T4": (f"--vlInst {ER}", ER_T4),
            }),
            # An RTL receiver sees the first value at clock 2, from a model
            # or an RTL sender that loads it at clock 1.
            "status": bench("status", {
                "T1": (f"--vlInst {ST}.uSnd", ST_T1),
                "T2": (f"--vlInst {ST}.uRcv +rcv_first=2", ST_T2),
                "T4": (f"--vlInst {ST} +rcv_first=2", ST_T4),
            }),
            "raw": bench("raw", {
                "T1": (f"--vlInst {RW}.uSnd", RW_T1),
                "T2": (f"--vlInst {RW}.uRcv +rcv_first=2", RW_T2),
                "T4": (f"--vlInst {RW} +rcv_first=2", RW_T4),
            }),
            # The bridge relays add a wait state, so the RTL endpoints of T4
            # and T5 expect one per transfer and a dead clock between
            # transfers.
            "apb": bench("apb", {
                "T1": (f"--vlInst {AP}.uSnd", AP_T1),
                "T2": (f"--vlInst {AP}.uRcv", AP_T2),
                "T3": (f"--vlInst {AP}.uRelay", AP_T3),
                "T4": (f"--vlInst {AP} +snd_wait=1 +rcv_dead=1", AP_T4),
                "T5": (f"--vlInst {AP}.uEnds +snd_wait=1 +rcv_dead=1 +rcv_first=2", AP_T5),
            }),
            "axi_read": bench("axi_read", {
                "T1": (f"--vlInst {AR}.uSnd", AR_T1),
                "T2": (f"--vlInst {AR}.uRcv", AR_T2),
                "T3": (f"--vlInst {AR}.uRelay", AR_T3),
                "T4": (f"--vlInst {AR} +rcv_first=2", AR_T4),
                "T5": (f"--vlInst {AR}.uEnds +rcv_first=2", AR_T5),
            }),
            "axi_write": bench("axi_write", {
                "T1": (f"--vlInst {AW}.uSnd", AW_T1),
                "T2": (f"--vlInst {AW}.uRcv", AW_T2),
                "T3": (f"--vlInst {AW}.uRelay", AW_T3),
                "T4": (f"--vlInst {AW} +rcv_first=2", AW_T4),
                "T5": (f"--vlInst {AW}.uEnds +rcv_first=2", AW_T5),
            }),
            # T1's RTL manager sees no wait state from the src BFM; T2's RTL
            # subordinate checks the clock of each take; T4's managers see
            # the relays' wait state.
            "ahb": bench("ahb", {
                "T1": (f"--vlInst {AH}.uSnd +snd_wait=0", AH_T1),
                "T2": (f"--vlInst {AH}.uRcv +rcv_dense", AH_T2),
                "T3": (f"--vlInst {AH}.uRelay", AH_T3),
                "T4": (f"--vlInst {AH} +snd_wait=1", AH_T4),
                "T5": (f"--vlInst {AH}.uEnds", AH_T5),
            }),
            "multicycle": bench("multicycle", {
                "T1": (f"--vlInst {MC}.uSnd", MC_T1),
                "T2": (f"--vlInst {MC}.uRcv", MC_T2),
                "T3": (f"--vlInst {MC}.uRelay", MC_T3),
                "T4": (f"--vlInst {MC} +rcv_first=2", MC_T4),
                "T5": (f"--vlInst {MC}.uEnds +rcv_first=2 +rcv_store_bursts +no_rate", MC_T5),
            }),
        },
    },
}


def vl_insts(node, found):
    """Every --vlInst path in the rows, in the order the rows first use it."""
    for k, v in node.items():
        if k == "args+":
            for m in re.finditer(r"--vlInst (\S+)", v):
                if m.group(1) not in found:
                    found.append(m.group(1))
        elif isinstance(v, dict):
            vl_insts(v, found)
    return found


# Xcelium and VCS build one snapshot per --vlInst path, and dutRun.py picks
# the snapshot from each row's arguments. Neither builds run_model: the
# selector and model_tests rows, which name no --vlInst, run on the native
# build only (regr_bfmBench.json), so the simulator files leave them out.
# Four runs at once is the licence count. Simulator start-up and a four-state kernel make a run slower than
# Verilator's, so the run timeout is longer; --scTimeLimit still ends a hung
# row first. A VCS run that finds no free runtime licence queues for one
# inside the run (SNPSLMD_QUEUE), and a queue has outlasted 900 s, so VCS rows
# allow an hour. The Xcelium rows are run; the VCS rows are generated and not
# run.
VENDOR = {
    "xcelium": ("make -j4 USE_XCELIUM=1 xrun_snapshots", "build_xrun/run", 900),
    "vcs": ("make -j4 USE_VCS=1 vcs_snapshots", "build/run", 3600),
}


# Xcelium and VCS print an RTL %m from sc_main and without the wrapper
# module's level: tb.<path>.dut_hdl.<block>_hdl_sv_wrapper.dut is
# sc_main.tb.<path>.dut_hdl.dut there.
HDL_PATH = re.compile(r"tb\\\.((?:\w+\\\.)*?)dut_hdl\\\.\w+_hdl_sv_wrapper\\\.")
# rate() and xfer() match an RTL lane's %m with a wildcard from tb.bfmBench.
# on, which also spans the wrapper level, so only the sc_main prefix differs.
RTL_WILD = re.compile(r"^((?:RATE|XFER)\\ )tb\\\.")
# The voter takes the done reports of an endpoint and its Ends twin in one
# delta, in the kernel's process order, and the run's last two lines repeat
# whichever failed last. Their BENCH_ERROR lines are counted together, except
# in rows order_agnostic() has rewritten, whose pins are already order-free.
ENDS = re.compile(r"(?:\(Ends\)\?|Ends)(?=(?:Snd|Rcv)Done)")
# The hdl_sc_wrapper starts its clocks low under Xcelium and VCS and high under
# Verilator (A2C_HDL_CLOCK_START), so each rising edge of the bench's 10 ns clk
# comes half a period earlier there, and a pinned time is 5 ns less.
AT_TIME = re.compile(r"at\\ (\d+)\\ (ns|ps)")


def vendor_lines(lines):
    out = {}
    for e in lines:
        rx = HDL_PATH.sub(r"sc_main\\.tb\\.\1dut_hdl\\.", e["regex"])
        rx = RTL_WILD.sub(r"\1sc_main\\.tb\\.", rx)
        rx = AT_TIME.sub(lambda m: f"at\\ {int(m[1]) - (5 if m[2] == 'ns' else 5000)}\\ {m[2]}", rx)
        key = ENDS.sub("", rx) if "BENCH_ERROR" in rx and "uVoter" in rx and q(TRAILER) not in rx else rx
        if key in out:
            out[key]["regex"] = re.sub(r"(?=(?:Snd|Rcv)Done)", "(Ends)?", key, count=1)
            out[key]["count"] += e["count"]
        else:
            out[key] = {"regex": rx, "count": e["count"]}
    return list(out.values())


# The Xcelium run script gives a +plusarg to the simulator only, and the
# models read theirs from sc_argv(), so each one also goes to sc_main as
# +systemc_args+<plusarg>.
def systemc_plusargs(args):
    return " ".join(f"{a} +systemc_args+{a}" if a.startswith("+") else a for a in args.split())


def vendor_rows(node, sim):
    for k, v in node.items():
        if k == "expect_lines":
            node[k] = vendor_lines(v)
        elif k in ("args", "args+") and sim == "xcelium":
            node[k] = systemc_plusargs(v)
        elif isinstance(v, dict):
            vendor_rows(v, sim)


def vendor(sim):
    build, binary, timeout = VENDOR[sim]
    # A JSON copy, so a row the tables share is rewritten once per use.
    v = json.loads(json.dumps(regr))
    del v["run"]["selector"], v["run"]["model_tests"]
    vendor_rows(v["run"], sim)
    v["session"].update(name=f"regr_bfmBench_{sim}", jobs=4)
    v["build"] = {"command": build,
                  "command+": [f"DUT_TOPOLOGIES+={i}:verif" for i in vl_insts(regr["run"], [])],
                  "timeout": 14400}
    # --unbufferedLogs flushes each line, so a simulator's own output cannot
    # split a line the rows match.
    v["run"].update(command=f"../../../dutRun.py {binary} bfmBench --unbufferedLogs", timeout=timeout,
                    rules=["default.json", f"{sim}.json"])
    return v


order_agnostic_rows(regr["run"])
out = sys.argv[1] if len(sys.argv) > 1 else "regr_bfmBench.json"
for path, data in [(out, regr)] + [(out.replace(".json", f"_{sim}.json"), vendor(sim)) for sim in VENDOR]:
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
