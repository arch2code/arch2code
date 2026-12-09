#!/usr/bin/env python3
"""A BFM moves each beat between the model and the RTL with no beat of its own.

The BFMs follow the sample-point contract. In each clock's high phase the
offer point is halfway through and the last sample point is one
time-resolution step before the falling edge. A src BFM hands the model what
the RTL offers at the offer point. A dst BFM reads ready one step after it
drives a send, or at the offer point if that is later, and again at the last
sample point if ready was low. A dst BFM drives a model call only while the
clock is high: at once if the call reaches it then, or one step after the
next rising edge if the call comes while the clock is low.

Rule 1, no hidden buffer. Model to RTL (dst): the model's write returns at a
sample point of the clock whose closing edge is the handshake, where vld and
rdy are both high and the transfer is certain, or at that edge. A write never
returns ahead of that clock's offer point. RTL to model (src): the RTL sees
rdy high at an edge only if the model called read() by the last sample point
before that edge, and each read returns at its handshake.

Rule 2, no lost throughput. With the RTL always ready, or the model reading
back to back, there is one handshake per clock. dst drives vld at once if the
model sends while the clock is high, and the RTL takes the first beat at the
next edge. A send made while the clock is low, which includes one in an
edge's own timestep before the clock changes, goes on the pins one step after
the next rising edge and costs that clock. src hands the first beat over at
the first edge after vld rises and the model's read() starts by the last
sample point; a later read() raises rdy one step after the next edge.

A src model that waits on setExternalEvent() and reads only an active port
(rtl=arb) must not deadlock, and moves as fast as a model that waits in
read(). The BFM offers it a beat at the offer point after vld rises, so the
RTL takes the first beat at the next rising edge. In rtl=arbreset such a
model must not see a beat that reset took off the wire, and in rtl=arbdrop a
beat the RTL dropped with no handshake. rtl=arbdroplate drops it after the
offer point, so the BFM withdraws it at the rising edge instead.

Every run also checks that it ends without a hang or a Q_ASSERT, that no
pin the BFM drives changes in the timestep of a rising edge, raise or drop,
that order holds and no beat is lost, and, with no delay, that no model call returns on
a reset edge. The no-backpressure contract checks still report a stall.

A BFM never reads ready in the timestep where it drove the beat's pins.
RTL ready may follow the port's own valid and data, and settles some deltas
after them, so a send driven at the last sample point has no sample point.
In rtl=slowcomb the dst model sends each beat at the last sample point, and
ready follows the lane's own pins four deltas later. The RTL refuses each
odd beat at its first edge, so ready, high since the last beat left, falls
for the new beat. The BFM must end each send at the edge, or at the offer
point after a refusal. It must not add a clock or break the BFM contract.
The _ack slowcomb rows cannot show the stale ready: ack is high only while
the request is, so the ack read before the request settles is low. They
cover only the refusal and the edge fallback. In rtl=passrdy ready passes
through a downstream src BFM's rdy, which rises four deltas into each last
sample point's timestep. The BFM ends each send at the edge, one beat per
clock.

A model woken at the offer point sends in that timestep, and the dst BFM
reads that send's ready one step later, so a model can chain sends within a
clock. family=chain runs one model thread that chains port calls against
flop-driven RTL: peek, send, read; take a push, send, ack; take and ack a
push, then send on two ports; read, then send on two ports; peek, send on
two ports, read; take a push, send on two ports, ack. Each lane moves one
beat per clock. rtl=samplereset runs the mid-run reset with the model
sending each beat at the last sample point, so a send lands just before a
reset edge.

pop_ack, push_ack, notify_ack and req_ack run as handshake lanes, the
request as vld and ack as rdy; their src handshake must follow the model's
ack, on the next edge.

memory, apb and ahb run four operations each way. Each is served once with
the right data, a dst call that waits returns at a sample point before its
completion edge (a memory read at the offer point after its access edge) and
a posted write at its call, a src completes on the edge after the model, and
first-write and first-read latency and throughput meet the protocol minimum.
The mid-run reset meets an operation in flight. In error runs an apb PSLVERR
or ahb HRESP ERROR reaches the model, or the RTL, on its own transfer and not
the next, and an ahb error takes two cycles. In edge runs a dst model's first
request, or a src model's completion, comes in the timestep of a rising edge,
and the RTL sees it, and a memory RTL the read data, at the next edge.

status, raw and external_reg drive a level through values 1 to 8. The far
side sees every value that stays on the wire across an edge out of reset,
once and in order, on the edge after it is driven; external_reg also checks
the model's mirror and the values it publishes back. memory and the level
channels ignore setTimed(), so they run at delay 0 only.

The probes are the handover section of fixtures/bfm-delayed-call. Where
today's BFM breaks a rule, EXPECTED_FAILURES names the check, the BFM line
and, for most rows, how the check fails: which beats are lost or repeated,
how many writes return ahead of their handshakes, the first beat taken
before the model asked, the clocks of latency added, a hang, or the
Q_ASSERT message. A marked check that passes, or fails another way than its
row pins, fails the suite, so a fix has to change its marker. Rows for a
check that fails only one way, and the dst rows in reset runs, accept any
failure.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import namedtuple
from concurrent.futures import ThreadPoolExecutor

from test_watchdog_no_terminator import buildProbe

test_dir = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(test_dir, 'fixtures', 'bfm-delayed-call', 'bfm_delayed_call.cpp')

PERIOD = 10000                   # ps
BEATS = 8
BURST = 4                        # beats per rvmulti transaction
OPS = 4
IN_ORDER = list(range(BEATS))
DELAYS = (0, 15)
RUN_END = 3_000_000              # ps; a level holds its last value to the end of the run
TIMEOUT = 5                      # s; a probe runs in a few ms
STALL = 'HDL stalled a backpressure: false interface'
SC_STALL = 'SystemC stalled a backpressure: false producer'

# push_ack, pop_ack, notify_ack and req_ack run as handshake lanes, the
# request as vld and ack as rdy. Their src model takes a request in two
# calls, receive then ack(), so the RTL's handshake follows the model's ack.
TWO_PHASE = ('pushack', 'popack', 'notifyack', 'reqack')
HANDSHAKE = ('rv', 'axis', 'ar', 'r', 'aw', 'w', 'b') + TWO_PHASE
BUS = ('mem', 'apb', 'ahb')
LEVEL = ('status', 'raw', 'extreg')
RTL_MODES = ('always', 'hold', 'every3', 'random', 'comb', 'reset')
# Always-valid src runs: the model first reads half a clock after vld rises
# (always), is already in read() when vld rises (waiting), or first reads
# 15 ns after vld rises, so beat 0 sits on the wire across an edge (parked).
# In edge runs the model's first send, or first read, starts in the timestep
# of a rising edge, ahead of the clock. The RTL must not see it at that edge,
# on any simulator. edgegated runs the same on a clock that changes a delta
# after its timed wake, as the gated lockstep clock_gen does.
EDGE = ('edge', 'edgegated')
FULL_RATE = ('always', 'waiting', 'parked', 'passrdy') + EDGE
# (rtl, busy ns) for src runs: each RTL mode with a model that reads back to
# back, and slow models against an always-valid or random RTL.
SRC_RUNS = ([(m, 0) for m in RTL_MODES] + [('waiting', 0), ('parked', 0)]
            + [('always', 25), ('always', 100), ('random', 25)])

Case = namedtuple('Case', 'family dir rtl busy bp delay')
CASES = [Case(f, 'dst', m, 0, 'allowed', d) for f in HANDSHAKE for m in RTL_MODES for d in DELAYS]
# An _ack src RTL never raises its request because ack is high, so comb is a
# dst mode for those.
CASES += [Case(f, 'src', m, b, 'allowed', d) for f in HANDSHAKE for m, b in SRC_RUNS for d in DELAYS
          if not (f in TWO_PHASE and m == 'comb')]
CASES += [Case('rvmulti', dr, 'always', 0, 'allowed', d) for dr in ('dst', 'src') for d in DELAYS]
CASES += [Case(f, dr, m, 0, 'allowed', 0) for f in HANDSHAKE for dr in ('dst', 'src') for m in EDGE]
# Ready settles some deltas after a pin changes. slowcomb: the model sends at
# the last sample point and ready follows the lane's own vld and beat four
# deltas later. passrdy: ready passes through a downstream rdy, which rises
# four deltas into the last sample point's timestep.
CASES += [Case(f, 'dst', m, 0, 'allowed', 0) for f in HANDSHAKE for m in ('slowcomb', 'passrdy')]
# One model thread chains port calls against RTL whose ready and valid come
# from flops: peek, then send, then read; take a push, send, then ack; take
# and ack a push, then send on two ports. read2, peek2 and push2 send on two
# ports between taking an input and the next input call.
CHAIN_LOOPS = {'peek': ('hs', 'hsout'), 'pushack': ('hs', 'hsout'), 'pushack2': ('hs', 'hsout', 'hsout2'),
               'read2': ('hs', 'hsout', 'hsout2'), 'peek2': ('hs', 'hsout', 'hsout2'),
               'push2': ('hs', 'hsout', 'hsout2')}
CASES += [Case('chain', 'dst', m, 0, 'allowed', 0) for m in CHAIN_LOOPS]
# The mid-run reset, with the model sending each beat at the last sample
# point, so a send lands just before a reset edge.
CASES += [Case('rv', 'dst', 'samplereset', 0, 'allowed', 0)]
CASES += [Case('wfirst', 'src', 'always', 0, 'allowed', d) for d in DELAYS]
# A delayed aw or w src run moves a beat every other edge. Its reset, 55 ns
# after the lane starts, lands while a delayed model call blocks. resetlate
# starts the reset an edge later, where vld and ready are high.
CASES += [Case(f, 'src', 'resetlate', 0, 'allowed', 15) for f in ('aw', 'w')]
CASES += [Case(f, 'dst', 'hold', 0, 'none', 0) for f in ('rv', 'axis')]
CASES += [Case(f, 'src', 'always', 25, 'none', 0) for f in ('rv', 'axis')]
# Bus runs: a completer with wait states or a master with idle edges (slow),
# a parked src model, and errors on operations 1 and 2 (apb and ahb).
BUS_MODES = {'dst': ('always', 'slow', 'reset', 'error'), 'src': ('always', 'parked', 'slow', 'reset', 'error')}
# memory, status, raw and external_reg channels ignore setTimed(), so they run at delay 0 only.
UNTIMED = ('mem',) + LEVEL
# A model that waits on setExternalEvent() and reads only an active port.
CASES += [Case(f, 'src', 'arb', 0, 'allowed', d) for f in ('rv', 'axis', 'ar', 'r', 'aw', 'w', 'b') for d in DELAYS]
# The same model, busy 25 ns after each read, and a reset that meets a beat
# offered to it.
CASES += [Case(f, 'src', 'arbreset', 25, 'allowed', d) for f in ('rv', 'axis', 'ar', 'aw') for d in DELAYS]
# The same busy model, with an RTL that lowers vld on an offered beat for two
# edges, with no handshake.
CASES += [Case(f, 'src', 'arbdrop', 25, 'allowed', 0) for f in ('rv', 'axis', 'ar', 'aw')]
# The same, with vld lowered after the offer point that offered the beat.
CASES += [Case(f, 'src', 'arbdroplate', 25, 'allowed', 0) for f in ('rv', 'axis', 'ar', 'aw')]
CASES += [Case(f, dr, m, 0, 'allowed', d) for f in BUS for dr in BUS_MODES for m in BUS_MODES[dr] for d in DELAYS
          if not (m == 'error' and f == 'mem') and not (m == 'slow' and f == 'mem' and dr == 'dst')
          and not (f in UNTIMED and d > 0)]
# A dst model's first request, or a src model's completion, in the timestep of
# a rising edge.
CASES += [Case(f, dr, m, 0, 'allowed', 0) for f in BUS for dr in ('dst', 'src') for m in EDGE]
LEVEL_MODES = {'dst': ('always', 'reset'), 'src': ('always', 'every3', 'reset')}
CASES += [Case(f, dr, m, 0, 'allowed', 0) for f in LEVEL for dr in LEVEL_MODES for m in LEVEL_MODES[dr]]

RESET_DST = "ends the beat on an edge with ready high whether or not reset is low"
RESET_SRC = "delivers a beat it samples on a reset edge, and the RTL sends that beat again after reset"
R_DRAIN = ("axi_read_bfm.h:124-156 drops the R beat on the wire at reset and returns the model's remaining "
           "sendDataCycle() calls with no handshake, to drain the burst")
B_DROP = ("axi_write_bfm.h:201-206 takes the model's B on a reset edge and drops it, and 213-221 drops the B "
          "on the wire at reset")
DUMMY_W = ("axi_write_bfm.h:167-184 drains the burst of the last AW at reset: it sends the model a zero W beat, "
           "with that AW's ID, for each beat left, and the model reads them as data. This is a defect in the reset "
           "drain, left for the reset work")
TAKE_IN_RESET = f"rdy_vld_src_driver.h:90-101 {RESET_SRC}"
R_TAKE_IN_RESET = f"axi_read_bfm.h:269 adds no reset handling, and {TAKE_IN_RESET}"
B_TAKE_IN_RESET = f"axi_write_bfm.h:388 adds no reset handling, and {TAKE_IN_RESET}"
DST_RULE_1 = ('dst write returns never run ahead of handshakes',
              'dst write returns at a sample point before its handshake edge')
SRC_RULE_1 = 'src handshake only while the model waits in read()'
SRC_RETURN = 'src read returns at its handshake edge'
SRC_COUNT = 'src read count matches handshakes'
ORDER = 'order kept, no beat lost'
RESET_RETURN = 'no model return on a reset edge'
ACK_RULE_1 = "src handshake only after the model's ack"
RESET_CALL = 'no request reaches the model while reset is asserted'
ACK_RETURN = "src handshake on the first edge after the model's ack reaches the pins"
DONE = 'probe runs to completion'
EDGE_WRITE = "no BFM pin changes in a rising edge's timestep"
NO_ASSERT = 'no Q_ASSERT stops the run'
ARB_FIRST = 'an arbitrating reader gets the first beat at the first edge after vld and its read()'
ARB_RATE = 'an arbitrating reader moves as fast as a reader that waits in read()'
# Handshake gap of a reader that waits in read(), per delay: a delayed send
# holds ready low until it returns.
WAITING_GAP = {0: PERIOD, 15: 2 * PERIOD}


def anyCase(case):
    return True


def busy(case):
    return case.busy > 0


def inReset(case):
    return case.rtl == 'reset'


def resetDelayed(case):
    return case.rtl == 'reset' and case.delay > 0


def resetLate(case):
    return case.rtl == 'resetlate'


def sampleReset(case):
    return case.rtl == 'samplereset'


# The src families whose delayed reset the fixture moves off the default 45 ns.
MOVED_RESET = ('rv', 'axis', 'ar', 'aw', 'w')


# A row marks checks that fail today: (families, direction, checks, applies
# to case, how the check fails, reason naming the BFM line). how pins the
# failure, for example which beats are lost, and None accepts any failure.
XFail = namedtuple('XFail', 'families dir checks applies how reason')
EXPECTED_FAILURES = [
    XFail(('rv',), 'dst', DST_RULE_1, inReset, None, f"rdy_vld_bfm.h:201 {RESET_DST}"),
    XFail(('rv',), 'dst', (ORDER,), inReset, 'hs missing, model ok', f"rdy_vld_bfm.h:201 {RESET_DST}"),
    XFail(('axis',), 'dst', DST_RULE_1, inReset, None, f"axi4_stream_bfm.h:231 {RESET_DST}"),
    XFail(('axis',), 'dst', (ORDER,), inReset, 'hs missing, model ok', f"axi4_stream_bfm.h:231 {RESET_DST}"),
    XFail(('ar',), 'dst', DST_RULE_1, inReset, None, f"axi_read_bfm.h:255 {RESET_DST}"),
    XFail(('ar',), 'dst', (ORDER,), inReset, 'hs missing, model ok', f"axi_read_bfm.h:255 {RESET_DST}"),
    XFail(('aw',), 'dst', DST_RULE_1, inReset, None, f"axi_write_bfm.h:330 {RESET_DST}"),
    XFail(('aw',), 'dst', (ORDER,), inReset, 'hs missing, model ok', f"axi_write_bfm.h:330 {RESET_DST}"),
    XFail(('w',), 'dst', DST_RULE_1, inReset, None, f"axi_write_bfm.h:374 {RESET_DST}"),
    XFail(('w',), 'dst', (ORDER,), inReset, 'hs missing, model ok', f"axi_write_bfm.h:374 {RESET_DST}"),
    XFail(('r',), 'dst', DST_RULE_1 + (RESET_RETURN,), inReset, None, R_DRAIN),
    XFail(('r',), 'dst', (ORDER,), inReset, 'hs missing, model ok', R_DRAIN),
    XFail(('b',), 'dst', DST_RULE_1 + (RESET_RETURN,), inReset, None, B_DROP),
    XFail(('b',), 'dst', (ORDER,), inReset, 'hs missing, model ok', B_DROP),

    XFail(('rv',), 'src', (ORDER,), inReset, 'hs missing, model missing+duplicate', TAKE_IN_RESET),
    XFail(('rv',), 'src', (RESET_RETURN, SRC_COUNT), inReset, None, TAKE_IN_RESET),
    XFail(('rv',), 'src', (SRC_RETURN,), inReset, 'count', TAKE_IN_RESET),
    XFail(('axis',), 'src', (ORDER,), inReset, 'hs missing, model missing+duplicate', TAKE_IN_RESET),
    XFail(('axis',), 'src', (RESET_RETURN, SRC_COUNT), inReset, None, TAKE_IN_RESET),
    XFail(('axis',), 'src', (SRC_RETURN,), inReset, 'count', TAKE_IN_RESET),
    XFail(('r',), 'src', (ORDER,), inReset, 'hs missing, model missing+duplicate', R_TAKE_IN_RESET),
    XFail(('r',), 'src', (RESET_RETURN,), inReset, None, R_TAKE_IN_RESET),
    XFail(('r',), 'src', (SRC_RETURN,), inReset, 'edge', R_TAKE_IN_RESET),
    XFail(('r',), 'src', (NO_ASSERT,), inReset, '[Q_ASSERT][p.dut.ch] last set incorrectly (axi_read_channel.h)',
          f"{R_TAKE_IN_RESET}, so the burst's eighth beat is not the one with rlast"),
    XFail(('b',), 'src', (ORDER,), inReset, 'hs missing, model missing',
          "the assert below stops the run before every B is in"),
    XFail(('b',), 'src', (RESET_RETURN,), inReset, None, B_TAKE_IN_RESET),
    XFail(('b',), 'src', (SRC_RETURN,), inReset, 'edge', B_TAKE_IN_RESET),
    XFail(('b',), 'src', (NO_ASSERT,), inReset, '[Q_ASSERT][p.dut.ch] B id matches no write burst waiting for a response (axi_write_channel.h)',
          f"{B_TAKE_IN_RESET}, so the second B finds no write waiting for its ID"),
    XFail(('w',), 'src', (ORDER,), lambda c: inReset(c) or resetLate(c), 'hs missing, model missing+duplicate',
          DUMMY_W),
    XFail(('w',), 'src', (RESET_RETURN, SRC_COUNT), lambda c: inReset(c) or resetLate(c), None, DUMMY_W),
    XFail(('w',), 'src', (SRC_RETURN,), lambda c: inReset(c) or resetLate(c), 'count', DUMMY_W),
]

# The _ack BFMs: (family, dst lines, how a dst reset run loses order, src
# line, how a src reset run loses order).
ACK_BFMS = (
    ('pushack', 'push_ack_bfm.h:147-155', 'hs missing, model ok', 'push_ack_bfm.h:58',
     'hs missing, model missing+duplicate'),
    ('popack', 'pop_ack_bfm.h:142-158', 'hs missing, model missing+duplicate', 'pop_ack_bfm.h:57', 'hs missing, model ok'),
    ('notifyack', 'notify_ack_bfm.h:139-147', 'hs missing, model ok', 'notify_ack_bfm.h:56', 'hs missing, model ok'),
    ('reqack', 'req_ack_bfm.h:147-163', 'hs missing, model missing+duplicate', 'req_ack_bfm.h:59',
     'hs missing, model missing+duplicate'),
)
# The fixture asserts the mid-run reset at a falling edge, after the offer
# point where an _ack src BFM takes a request.
ACK_SRC_RESET = ("takes the request at the offer point, before the falling edge where reset asserts, so "
                 "the model has served a request the RTL drops at the reset edge. The BFM gives the RTL no ack "
                 "for it but cannot take it back from the model")
ACK_SRC_RESET_DELAYED = (f"{ACK_SRC_RESET}. With a 15 ns channel delay, the request taken at the 72500 ps offer "
                         "point, before reset asserts at 75000 ps, reaches the model at 87500 ps, inside reset")
# With the delay, the reset abandons the request inside the model's call: the
# model completes it, the BFM gives the RTL no ack for it, and the model then
# serves the RTL's repeat of it.
ACK_SRC_ABANDONED = (f"{ACK_SRC_RESET_DELAYED}. The reset abandons that request, so the BFM gives the RTL no ack "
                     "for it and the model also serves the RTL's repeat")
for fam, dstLines, dstOrder, srcLine, srcOrder in ACK_BFMS:
    EXPECTED_FAILURES += [
        XFail((fam,), 'src', (ORDER,), resetDelayed, srcOrder, f"{srcLine} {ACK_SRC_ABANDONED}"),
        XFail((fam,), 'src', (ACK_RULE_1,), resetDelayed, 'count', f"{srcLine} {ACK_SRC_ABANDONED}"),
        XFail((fam,), 'dst', DST_RULE_1, lambda c: inReset(c) and c.delay == 0, None, f"{dstLines} {RESET_DST}"),
        XFail((fam,), 'dst', (ORDER,), lambda c: inReset(c) and c.delay == 0, dstOrder, f"{dstLines} {RESET_DST}"),
        XFail((fam,), 'src', (ORDER,), lambda c: inReset(c) and c.delay == 0, srcOrder, f"{srcLine} {ACK_SRC_RESET}"),
        XFail((fam,), 'src', (ACK_RULE_1, ACK_RETURN), lambda c: inReset(c) and c.delay == 0, 'count',
              f"{srcLine} {ACK_SRC_RESET}"),
        XFail((fam,), 'src', (RESET_CALL,), resetDelayed, None, f"{srcLine} {ACK_SRC_RESET_DELAYED}"),
    ]

# A send at the last sample point just before a reset edge is not ended
# there, so its edge fallback meets the reset edge.
SAMPLE_RESET = ("bfmContractCheck.h:361 ends a send at the first edge with ready high whether or not reset is low. "
                "A send made at the last sample point is ended at the next edge, so the model returns on a reset "
                "edge too")
EXPECTED_FAILURES += [
    XFail(('rv',), 'dst', DST_RULE_1 + (RESET_RETURN,), sampleReset, None, SAMPLE_RESET),
    XFail(('rv',), 'dst', (ORDER,), sampleReset, 'hs missing, model ok', SAMPLE_RESET),
]

# memory_testplan.md M5: a memory has no reset, so the memory BFMs serve an
# access on a reset edge, as memory_sp.sv does. This fixture's RTL drops
# operations on reset edges, as handshake RTL does, so for memory its counts
# and values differ from the model's by design. test_memory_reset_probe.py
# checks M5 against a memory that keeps them.
MEM_RESET = ("serves accesses on reset edges, which memory_testplan.md M5 requires; the fixture's RTL drops "
             "them, so this is the fixture's reset model, not a BFM defect")
BUS_RESET = "never reads rst_n after the first reset, so a transfer in flight at the reset is lost or completes later"
APB_SRC_RESET = ("apb_bfm.h:59-106 abandons a transfer when reset lands inside the model's call and gives the "
                 "HDL no PREADY for it. The model has already served it and cannot take it back, so it also "
                 "serves the RTL's repeat of it as the next operation")
# The ahb dst BFM reads HREADYOUT and the response at the last sample point
# before the edge that ends a data phase. The fixture asserts reset at the
# falling edge after that point.
AHB_DST_SAMPLE = ("ahb_bfm.h:462-475 reads the response at the last sample point before the edge that ends the data "
                  "phase. The transfer taken at 70 ns has HREADYOUT high at 74999 ps, before reset asserts at the "
                  "75 ns falling edge, so the model is told OKAY, while the fixture's RTL drops the transfer on the "
                  "80 ns edge, in reset. This is SAMPLE_RESET for ahb")
# The ahb src BFM takes a transfer at the edge that samples its address
# phase, as ACK_SRC_RESET's BFMs take a request at the offer point.
AHB_SRC_RESET = ("ahb_bfm.h:94-143 takes the transfer at the edge that samples its address phase, before the "
                 "falling edge where reset asserts, so the model has served a transfer whose data phase ends on the "
                 "reset edge, where the RTL drops it. The BFM gives the RTL no response for it but cannot take it "
                 "back from the model, as in ACK_SRC_RESET")
AHB_SRC_RESET_DELAYED = (f"{AHB_SRC_RESET}. With a 15 ns channel delay, the model's call for the write taken at 40 ns "
                         "returns at 74999 ps, and ahb_bfm.h:215-227 abandons it at the 80 ns reset edge")
EXPECTED_FAILURES += [
    XFail(('apb',), 'dst', ('served once',), lambda c: inReset(c) and c.delay == 0, None, f"apb_bfm.h:201-258 {BUS_RESET}"),
    XFail(('apb',), 'src', ('served once',), resetDelayed, 'RTL 4/3, model 4', APB_SRC_RESET),
    XFail(('apb',), 'src', ('values',), resetDelayed, None, APB_SRC_RESET),
    XFail(('apb',), 'src', ('an error reaches the RTL on its own transfer',), resetDelayed, '[0, 0, 0]', APB_SRC_RESET),
    XFail(('ahb',), 'dst', ('served once',), lambda c: inReset(c) and c.delay == 0, 'RTL 4/3, model 4', AHB_DST_SAMPLE),
    XFail(('ahb',), 'src', ('served once',), lambda c: inReset(c) and c.delay == 0, 'RTL 4/3, model 4', AHB_SRC_RESET),
    XFail(('ahb',), 'src', ('values',), lambda c: inReset(c) and c.delay == 0, None, AHB_SRC_RESET),
    XFail(('ahb',), 'src', ('an error reaches the RTL on its own transfer',), lambda c: inReset(c) and c.delay == 0,
          '[0, 0, 0]', AHB_SRC_RESET),
    XFail(('ahb',), 'src', ('served once',), resetDelayed, 'RTL 4/2, model 3', AHB_SRC_RESET_DELAYED),
    XFail(('ahb',), 'src', ('values',), resetDelayed, None, AHB_SRC_RESET_DELAYED),
    XFail(('ahb',), 'src', ('an error reaches the RTL on its own transfer',), resetDelayed, '[0, 0]',
          AHB_SRC_RESET_DELAYED),
    XFail(('mem',), 'dst', ('served once',), inReset, 'RTL 2/2, model 4',
          f"memory_dst_bfm {MEM_RESET}: it drives operations 2 and 3 on reset edges, where the fixture's RTL "
          "takes neither, and the model's calls return"),
    XFail(('mem',), 'dst', ('values',), inReset, None,
          f"memory_dst_bfm {MEM_RESET}: it completes the read the fixture's RTL never took with the previous "
          "read's word, 0x11"),
    XFail(('mem',), 'src', ('values',), inReset, None,
          f"memory_src_bfm {MEM_RESET}: it takes operation 2 on a reset edge and sends it to the model, and "
          "the fixture's RTL, which dropped the access, sees read data it did not ask for"),
    XFail(('mem',), 'src', ('src completes on the edge after the model',), inReset, '+2 clock',
          f"memory_src_bfm {MEM_RESET}: it takes operation 2 on a reset edge and sends it to the model"),
]


def expectedFailure(case, check):
    """The row that marks `check` on `case` as failing today, or None."""
    for row in EXPECTED_FAILURES:
        if case.family in row.families and case.dir == row.dir and check in row.checks and row.applies(case):
            return row
    return None


FAILURES = []
XFAILS = []
NUMBERS = []


def check(case, name, condition, detail, how='fails'):
    """Records a check; a marked check passes the suite only by failing as its row says."""
    row = expectedFailure(case, name)
    message = f"{caseTag(case)}: {name} ({detail})"
    if row is None:
        print(f"  {'PASS' if condition else 'FAIL'}: {message}")
        if not condition:
            FAILURES.append(message)
    elif condition:
        print(f"  XPASS: {message}; marked expected failure: {row.reason}")
        FAILURES.append(f"unexpected pass, {message}")
    elif row.how is not None and row.how != how:
        print(f"  FAIL: {message}; fails as '{how}', marked to fail as '{row.how}': {row.reason}")
        FAILURES.append(f"fails differently, {message}")
    else:
        print(f"  XFAIL: {message}; {row.reason}")
        XFAILS.append(message)


def caseTag(case):
    tag = f"{case.family} {case.dir} rtl={case.rtl} delay={case.delay}"
    if case.busy:
        tag += f" busy={case.busy}"
    if case.bp == 'none':
        tag += ' bp=none'
    return tag


def nextEdge(t):
    return (t // PERIOD + 1) * PERIOD


# The clock is high for the first half of each period. The offer point is
# halfway through the high phase, OFFER_LEAD before the next rising edge. The
# last sample point is one time-resolution step before the falling edge,
# SAMPLE_LEAD before the next rising edge.
STEP = 1
HIGH = PERIOD // 2
OFFER_LEAD = PERIOD - HIGH // 2
SAMPLE_LEAD = HIGH + STEP


def driveEdge(t):
    """The edge where the RTL first sees a pin a BFM drives for a model call at t.

    A call while the clock is high goes on the pins at once. One in the low
    phase goes on them one step after the next rising edge.
    """
    return nextEdge(t) if t % PERIOD < HIGH else nextEdge(t) + PERIOD


def readyEdge(t):
    """The edge where the RTL first sees ready a src BFM raises for a read() at t.

    A read by the last sample point raises ready in that clock. A later one raises
    it one step after the next rising edge.
    """
    return nextEdge(t) if t % PERIOD <= HIGH - STEP else nextEdge(t) + PERIOD


def dstReturns(h, c):
    """Where a dst send called at c with no delay may return, for its handshake at h.

    At the offer point of the handshake's clock, one step after a drive later
    in that clock, at the last sample point when ready was low before it, or
    at the edge.
    """
    times = {h, h - OFFER_LEAD, h - SAMPLE_LEAD}
    if h - OFFER_LEAD < c + STEP < h - SAMPLE_LEAD:
        times.add(c + STEP)
    return times


def liveEdge(t, resetEdges):
    """The first edge after t out of reset."""
    edge = nextEdge(t)
    while edge in resetEdges:
        edge += PERIOD
    return edge


def events(output):
    """Each kind's (value, ps) list."""
    ev = {}
    for kind, value, ps in re.findall(r'^ev (\w+) (\d+) (\d+) \d+$', output, re.M):
        ev.setdefault(kind, []).append((int(value), int(ps)))
    return ev


def beatsHow(values):
    """How a list of beats differs from 0..BEATS-1: missing, duplicate, reordered, or ok."""
    if values == IN_ORDER:
        return 'ok'
    faults = [name for name, fault in (('missing', set(IN_ORDER) - set(values)),
                                       ('duplicate', len(set(values)) < len(values))) if fault]
    return '+'.join(faults) or 'reordered'


def chainChecks(case, ev):
    """Each lane of a chained model moves every beat, in order, one per clock."""
    for kind in CHAIN_LOOPS[case.rtl]:
        lane = ev.get(kind, [])
        times = [t for _, t in lane]
        gaps = sorted({b - a for a, b in zip(times, times[1:])})
        check(case, f'a chained model moves one beat per clock on {kind}',
              [v for v, _ in lane] == IN_ORDER and gaps == [PERIOD],
              f"beats {[v for v, _ in lane]} at gaps {gaps} ps", f"gaps {gaps}")


def handshakeChecks(case, ev, output):
    hs, calls, rets, vld = (ev.get(k, []) for k in ('hs', 'call', 'ret', 'vld'))
    if case.rtl == 'arbreset':
        r0 = min(t for _, t in ev['rst'])
        # The BFM offers the beat at the offer point, so the model sees it
        # active at the falling edge, half a clock before the reset edge.
        check(case, 'the reset meets a beat offered to the model',
              r0 in {t for _, t in ev.get('rstvld', [])} - {t for _, t in ev.get('rsths', [])}
              and r0 - PERIOD // 2 in {t for _, t in ev.get('act', [])},
              f"first reset edge {r0}, vld {ev.get('rstvld', [])}, vld and ready {ev.get('rsths', [])}, "
              f"active {[t for _, t in ev.get('act', [])]}")
        check(case, 'an arbitrating reader sees no beat reset took off the wire', not ev.get('rstact'),
              f"isActive() mid-clock after a reset edge at {[t for _, t in ev.get('rstact', [])]}")
    if case.rtl == 'arbdrop':
        # The model sees the beat active at the falling edge, half a clock
        # before the RTL lowers vld. The BFM sees vld low at the next sample
        # point and withdraws the beat, so it is not active at that falling
        # edge.
        drops, act = ev.get('drop', []), {t for _, t in ev.get('act', [])}
        check(case, 'the RTL drops a beat offered to the model', bool(drops) and drops[0][1] - PERIOD // 2 in act,
              f"drops {drops}, active {sorted(act)}")
        if drops:
            gap = drops[0][1] + PERIOD // 2
            check(case, 'an arbitrating reader sees no beat the RTL dropped', gap not in act,
                  f"drop at {drops[0][1]}, active at {gap}: {gap in act}")
    if case.rtl == 'arbdroplate':
        # The model sees the beat active at the falling edge before the RTL
        # lowers vld, after the offer point. The BFM sees vld low at the
        # next rising edge and
        # withdraws the beat, so it is not active just after that edge.
        drops, act = ev.get('drop', []), {t for _, t in ev.get('act', [])}
        actr = {t for _, t in ev.get('actr', [])}
        offered = drops[0][1] // PERIOD * PERIOD + PERIOD // 2 if drops else None
        check(case, 'the RTL drops a beat offered to the model after the offer point',
              bool(drops) and drops[0][1] > offered and offered in act, f"drops {drops}, active {sorted(act)}")
        if drops:
            edge = nextEdge(drops[0][1])
            check(case, 'an arbitrating reader sees no beat the RTL dropped', edge not in actr,
                  f"drop at {drops[0][1]}, active just after {edge}: {edge in actr}")
    if case.rtl == 'reset' and case.dir == 'src' and case.family in TWO_PHASE:
        check(case, RESET_CALL, not ev.get('rstcall'),
              f"model gets a request at {[t for _, t in ev.get('rstcall', [])]}, reset edges "
              f"{[t for _, t in ev.get('rst', [])]}")
    hsTimes = [t for _, t in hs]
    hsValues, retValues = [v for v, _ in hs], [v for v, _ in rets]
    check(case, ORDER, hsValues == IN_ORDER and retValues == IN_ORDER,
          f"hs={hsValues} model={retValues}", f"hs {beatsHow(hsValues)}, model {beatsHow(retValues)}")
    if case.rtl in ('reset', 'samplereset') and case.delay == 0 and rets:
        resetEdges = {t for _, t in ev.get('rst', [])}
        # A dst BFM takes the next model call at the drive point, one step
        # after the edge where it ended the last beat, so a return there
        # belongs to that edge.
        check(case, RESET_RETURN, not resetEdges & {t - STEP if t % PERIOD == STEP else t for _, t in rets},
              f"reset edges {sorted(resetEdges)}, model returns {[t for _, t in rets]}")
    judged = case.family != 'rvmulti' and rets
    if case.family == 'rvmulti' and case.delay == 0 and len(rets) == len(hs) == BEATS:
        # A burst crosses the ping-pong buffer as one transaction. The dst
        # BFM takes it from the writer when the first beat goes on the pins
        # and reads the other beats from the buffer, so the write that ends a
        # burst returns there. A burst taken in the timestep of a rising edge
        # goes on the pins one step later, so its write returns one step
        # before the pins change. The src BFM writes the beats into the
        # buffer and hands the transaction over with the last one.
        starts = range(0, BEATS, BURST)
        if case.dir == 'dst':
            firstVld = {}
            for v, t in vld:
                firstVld.setdefault(v, t)
            name, got, want = ('a burst write returns as its first beat goes on the pins, or one step before '
                               'when the pins change one step after an edge',
                               [rets[k + BURST - 1][1] for k in starts], [firstVld.get(k) for k in starts])
            ok = all(w is not None and (g == w or (g == w - STEP and w % PERIOD == STEP)) for g, w in zip(got, want))
        else:
            name, got, want = ('a burst read returns at the handshake of its last beat',
                               [rets[k][1] for k in starts], [hsTimes[k + BURST - 1] for k in starts])
            ok = got == want
        check(case, name, ok, f"returns {got}, handshakes {want}")
    if judged and case.dir == 'dst':
        # A dst BFM completes the model's write at a sample point before the
        # edge that transfers the beat, where the transfer is certain, or at
        # that edge when ready rose with no sample point before it.
        lead = max(i + 1 - sum(h <= t + OFFER_LEAD for h in hsTimes) for i, (_, t) in enumerate(rets))
        check(case, DST_RULE_1[0], lead <= 0, f"returns at most {lead} ahead of handshakes", f"{lead} ahead")
        if case.delay == 0:
            check(case, DST_RULE_1[1],
                  len(rets) == len(hs) == len(calls)
                  and all(r in dstReturns(h, c) for (_, r), (_, h), (_, c) in zip(rets, hs, calls)),
                  f"returns={[t for _, t in rets]} hs={hsTimes} calls={[t for _, t in calls]}", f"{lead} ahead")
        if case.rtl == 'slowcomb' and len(rets) == len(hs) == len(calls):
            # Each send goes on the pins at the last sample point, where
            # ready has not settled, so the BFM ends it at the edge instead.
            # The RTL refuses an odd beat at its first edge, and the BFM ends
            # it at the next offer point, where ready has settled.
            want = [nextEdge(c) + (k % 2) * PERIOD for k, (_, c) in enumerate(calls)]
            late = [k for k, (h, w) in enumerate(zip(hsTimes, want)) if h != w]
            check(case, 'the RTL takes each beat at the first edge it accepts it', not late,
                  f"calls={[t for _, t in calls]} hs={hsTimes}, expected {want}",
                  f"first at beat {late[0]}" if late else '')
            want = [h - OFFER_LEAD * (k % 2) for k, h in enumerate(hsTimes)]
            wrong = [k for k, ((_, r), w) in enumerate(zip(rets, want)) if r != w]
            check(case, "a send that goes on the pins at the last sample point is not ended there", not wrong,
                  f"returns={[t for _, t in rets]}, expected {want}", f"first at beat {wrong[0]}" if wrong else '')
        if case.rtl == 'passrdy' and len(rets) == len(hs):
            # Ready is low at the offer point and at the last sample point,
            # and rises later in that timestep, so the BFM ends each send at
            # the edge.
            check(case, "a send whose ready rises in the last sample point's timestep ends at its handshake edge",
                  [t for _, t in rets] == hsTimes, f"returns={[t for _, t in rets]} hs={hsTimes}")
    elif judged and case.family in TWO_PHASE:
        early = [i for i, (h, r) in enumerate(zip(hsTimes, rets)) if h <= r[1]]
        check(case, ACK_RULE_1, len(rets) == len(hs) and not early,
              f"handshakes at or before the model's ack: {early}, acks={[t for _, t in rets]} hs={hsTimes}",
              f"first at beat {early[0]}" if early else 'count')
        if case.delay == 0:
            check(case, ACK_RETURN, len(rets) == len(hs) and all(h == driveEdge(r[1]) for h, r in zip(hsTimes, rets)),
                  f"acks={[t for _, t in rets]} hs={hsTimes}", 'count' if len(rets) != len(hs) else 'edge')
    elif judged:
        # A read that starts in an edge's timestep reaches the RTL at the next
        # edge, on every simulator and with a clock that changes in any delta
        # of its timestep, so its handshake comes after that timestep.
        unwaited = [i for i, t in enumerate(hsTimes) if i >= len(calls) or calls[i][1] >= t]
        check(case, SRC_RULE_1, not unwaited,
              f"handshakes with no read waiting: {unwaited}, reads={[t for _, t in calls]} hs={hsTimes}",
              f"first at beat {unwaited[0]}" if unwaited else '')
        if case.delay == 0:
            check(case, SRC_RETURN,
                  len(rets) == len(hs) and all(r[1] == h[1] for r, h in zip(rets, hs)),
                  f"returns={[t for _, t in rets]} hs={hsTimes}", 'count' if len(rets) != len(hs) else 'edge')
        else:
            check(case, SRC_COUNT, len(rets) == len(hs),
                  f"{len(rets)} reads returned, {len(hs)} handshakes")
    if case.rtl == 'arb' and hs and vld:
        # The BFM offers each beat at the offer point after vld rises, so the
        # model's read() raises ready before the next rising edge. A model
        # that first reads later, in the low phase, raises it a clock later.
        first = max(nextEdge(vld[0][1]), readyEdge(calls[0][1]))
        check(case, ARB_FIRST, hsTimes[0] == first,
              f"vld {vld[0][1]}, first handshake {hsTimes[0]}, expected {first}")
        gaps = sorted({b - a for a, b in zip(hsTimes, hsTimes[1:])})
        check(case, ARB_RATE, gaps == [WAITING_GAP[case.delay]],
              f"handshake gaps {gaps} ps, expected {WAITING_GAP[case.delay]}")
        NUMBERS.append(f"{case.family} src rtl=arb delay={case.delay}: handshake gap {gaps} ps; vld {vld[0][1]} ps, "
                       f"first handshake {hsTimes[0]} ps")
    if case.rtl in FULL_RATE and case.delay == 0 and case.busy == 0 and case.bp == 'allowed':
        gaps = sorted({b - a for a, b in zip(hsTimes, hsTimes[1:])})
        check(case, 'throughput', gaps == [PERIOD], f"handshake gaps {gaps} ps")
        if case.family == 'rvmulti' or not hs or not calls or not vld:
            return
        NUMBERS.append(f"{case.family} {case.dir} rtl={case.rtl}: handshake gap {gaps} ps; model call {calls[0][1]} ps, "
                       f"vld {vld[0][1]} ps, first handshake {hsTimes[0]} ps")
        if case.dir == 'dst':
            first = driveEdge(calls[0][1])
            check(case, 'dst latency', nextEdge(vld[0][1]) == first and hsTimes[0] == first,
                  f"send {calls[0][1]}, vld {vld[0][1]}, first handshake {hsTimes[0]}, expected {first}")
        else:
            first = max(readyEdge(calls[0][1]), nextEdge(vld[0][1]))
            check(case, 'src latency', hsTimes[0] == first,
                  f"read {calls[0][1]}, vld {vld[0][1]}, first handshake {hsTimes[0]}, expected {first}",
                  f"{(hsTimes[0] - first) // PERIOD:+d} clock")
    if case.dir == 'src' and case.rtl in ('reset', 'resetlate') and case.delay > 0 and case.family in MOVED_RESET:
        # The fixture times these resets to a phase, so a timing change that
        # moves the reset off it fails here.
        r0 = min(t for _, t in ev['rst'])
        if case.rtl == 'resetlate' or case.family in ('rv', 'axis', 'ar'):
            check(case, 'the reset starts on an edge with vld and ready high',
                  r0 in {t for _, t in ev.get('rsths', [])},
                  f"first reset edge {r0}, vld and ready {ev.get('rsths', [])}")
        else:
            inFlight = [hv for hv, h in hs for rv, r in rets if hv == rv and h < r0 < r]
            check(case, 'the reset starts while a delayed model call blocks', bool(inFlight),
                  f"first reset edge {r0}, hs={hs} model={rets}")
    if case.dir == 'src' and case.rtl in ('reset', 'resetlate'):
        # A src BFM has ready high at a reset edge unless the edge falls between
        # a handshake and the return of that beat's delayed model call. Ready
        # is low then, so the reset meets the next beat with vld alone. A
        # resetlate run must meet vld and ready high. An _ack src BFM samples
        # the request alone.
        if case.family in TWO_PHASE:
            met = ev.get('rstvld', [])
        elif case.rtl == 'resetlate':
            met = ev.get('rsths', [])
        else:
            met = ev.get('rsths', []) + [(v, t) for v, t in ev.get('rstvld', [])
                                         if any(hv == rv and h < t < r for hv, h in hs for rv, r in rets)]
        check(case, 'the reset meets a beat on the wire', bool(met), f"reset edges with the beat on the wire: {met}")
    if case.bp == 'none':
        line = STALL if case.dir == 'dst' else SC_STALL
        check(case, 'no-backpressure check reports the stall', f'p.dut.bfm:{line} at ' in output,
              f"'{line}'")


# What a bus run returns: model read data (dst) or RTL completion data (src).
DST_VALUES = [0x11, 0x11, 0x22, 0x22]
SRC_VALUES = [0, 0x11, 0, 0x22]
# Fewest edges between operations: memory and pipelined ahb take one per
# clock, apb a setup and an access phase.
MIN_GAP = {'mem': PERIOD, 'apb': 2 * PERIOD, 'ahb': PERIOD}
# An RTL master's request reaches the model in the timestep of the edge after
# the master drives it: the memory access, the apb setup phase, or the ahb
# address phase. An ahb write's data goes on the wire only after that edge,
# and ahb_src_bfm reads it at the last sample point of that clock.
ERROR_OPS = [0, 1, 1, 0]
# Where a dst bus call that waits for the RTL returns, against the RTL's
# completion edge. apb completes the model's call at the offer point before
# the edge where PREADY is high, its first sample point in the access phase,
# and memory a read at the offer point after the edge that takes the access,
# where the read data has settled. ahb completes it at the last sample point
# before the edge that ends the data phase.
DST_BUS_OFFSET = {'apb': -OFFER_LEAD, 'mem': HIGH // 2, 'ahb': -SAMPLE_LEAD}
DST_BUS_RETURN = {'apb': 'dst call returns at the offer point before its completion edge',
                  'mem': 'dst read returns at the offer point after its access edge',
                  'ahb': 'dst call returns at the last sample point before its completion edge'}


def awaitsResponse(case, k):
    """A dst model call that waits for the RTL: a read, or a response-aware write in error runs. Every ahb
    transfer has a response, so an ahb write that request() posts waits for it too."""
    return case.family == 'ahb' or k % 2 == 1 or (case.rtl == 'error' and k != 2)


def busChecks(case, ev):
    req, ack, calls, rets, rerr = (ev.get(k, []) for k in ('req', 'ack', 'call', 'ret', 'rerr'))
    resetEdges = {t for _, t in ev.get('rst', [])}
    # A src RTL logs its operation index, and starts an operation a reset cut off again.
    reqs = len({v for v, _ in req}) if case.dir == 'src' else len(req)
    served = reqs == OPS and len(ack) == OPS and len(rets) == OPS
    check(case, 'served once', served,
          f"RTL requests {req}, RTL completions {len(ack)}, model completions {len(rets)}",
          f"RTL {reqs}/{len(ack)}, model {len(rets)}")
    errorRun = case.rtl == 'error'
    if case.dir == 'dst':
        got = [v for k, (v, _) in enumerate(rets) if not (errorRun and ERROR_OPS[k] and k % 2)]
        want = [v for k, v in enumerate(DST_VALUES[:len(rets)]) if not (errorRun and ERROR_OPS[k] and k % 2)]
        check(case, 'values', got == want, f"model got {[v for v, _ in rets]}")
        if errorRun:
            errs = [v for v, _ in ev.get('err', [])]
            check(case, 'an error reaches the model on its own transfer', errs == [0, 1, 0],
                  f"model errors {errs} for operations 0, 1 and 3; 2 is posted", f"{errs}")
    else:
        check(case, 'values', [v for v, _ in ack] == SRC_VALUES[:len(ack)] and len(ack) == OPS,
              f"RTL got {[v for v, _ in ack]}")
        if case.family != 'mem':
            want = ERROR_OPS if errorRun else [0] * OPS
            check(case, 'an error reaches the RTL on its own transfer', [v for v, _ in rerr] == want,
                  f"RTL errors {[v for v, _ in rerr]}, expected {want}", f"{[v for v, _ in rerr]}")
        if case.family == 'ahb' and errorRun and len(ack) == OPS:
            first = ev.get('errfirst', [])
            want = [(k, ack[k][1] - PERIOD) for k in (1, 2)]
            check(case, 'an ahb error takes two cycles', first == want,
                  f"first error cycles {first}, expected {want}", f"{first}")
    if case.rtl == 'reset':
        # Operations started before the first reset edge outnumber those completed before it.
        r0 = min(t for _, t in ev['rst'])
        started = len([t for _, t in calls if t < r0]) if case.dir == 'dst' else len({v for v, t in req if t < r0})
        done = len([t for _, t in ack if t < r0])
        check(case, 'the reset meets an operation in flight', started > done,
              f"first reset edge {r0}, operations started {started}, completed {done}")
    if not served:
        return
    if case.dir == 'dst':
        waits = [k for k in range(OPS) if awaitsResponse(case, k)]
        if case.delay == 0:
            check(case, DST_BUS_RETURN[case.family],
                  all(rets[k][1] == ack[k][1] + DST_BUS_OFFSET[case.family] for k in waits),
                  f"model returns {[rets[k][1] for k in waits]}, RTL completion edges {[ack[k][1] for k in waits]}")
            posted = [k for k in range(OPS) if not awaitsResponse(case, k)]
            if posted:
                check(case, 'a posted write returns at its call', all(rets[k][1] == calls[k][1] for k in posted),
                      f"calls {[calls[k][1] for k in posted]}, returns {[rets[k][1] for k in posted]}")
        else:
            check(case, 'dst call returns no earlier than its completion',
                  all(rets[k][1] >= ack[k][1] + DST_BUS_OFFSET[case.family] for k in waits),
                  f"model returns {[rets[k][1] for k in waits]}, RTL completion edges {[ack[k][1] for k in waits]}")
        if (case.rtl == 'always' or case.rtl in EDGE) and case.delay == 0:
            check(case, 'dst latency', req[0][1] == nextEdge(calls[0][1]),
                  f"call {calls[0][1]}, RTL sees it {req[0][1]}", f"{(req[0][1] - nextEdge(calls[0][1])) // PERIOD:+d} clock")
            gap = req[1][1] - req[0][1]
            check(case, 'throughput', gap == MIN_GAP[case.family],
                  f"a posted write then a read: RTL sees them {gap} ps apart, protocol minimum {MIN_GAP[case.family]}",
                  f"{gap // PERIOD} edges")
            NUMBERS.append(f"{case.family} dst rtl={case.rtl}: request gap {gap} ps; model call {calls[0][1]} ps, "
                           f"RTL sees the request {req[0][1]} ps, completes it {ack[0][1]} ps")
        return
    rcalls, rcvs = ev.get('rcall', []), ev.get('rcv', [])
    late = [k for k in range(OPS) if ack[k][1] <= rets[k][1]]
    check(case, 'src completes only after the model', not late, f"RTL completions before the model's: {late}")
    if case.delay == 0:
        # An ahb error response takes a second cycle. The apb BFM drives
        # PREADY one step after an edge, so an answer later than that waits
        # for the next edge.
        # ahb_src_bfm changes HREADYOUT only between a rising edge and the
        # next falling edge, because the monitors sample at the falling edge
        # (rules/dev-skills/authoring-interface-definitions.md). An answer
        # after the sample point shows after the next rising edge, a clock
        # later.
        def answered(t):
            if case.family == 'ahb':
                return t if t % PERIOD <= HIGH - STEP else nextEdge(t)
            return nextEdge(t) if case.family == 'apb' and t % PERIOD > STEP else t
        want = [liveEdge(answered(rets[k][1]), resetEdges)
                + (PERIOD if case.family == 'ahb' and errorRun and ERROR_OPS[k] else 0) for k in range(OPS)]
        lag = max(a[1] - w for a, w in zip(ack, want))
        check(case, 'src completes on the edge after the model', [t for _, t in ack] == want,
              f"model completes {[t for _, t in rets]}, RTL completion edges {[t for _, t in ack]}, expected {want}",
              f"{lag // PERIOD:+d} clock")
    if case.family == 'mem' and case.rtl in EDGE:
        # The model completes each read in the timestep of a rising edge, and
        # the RTL sees the data at the next edge.
        smp = ev.get('smp', [])
        want = [(SRC_VALUES[k], nextEdge(rets[k][1])) for k in range(OPS) if k % 2]
        check(case, 'read data the model completes on an edge reaches the RTL at the next edge', smp == want,
              f"model completes {[t for _, t in rets]}, RTL sees read data {smp}, expected {want}")
    if case.rtl in ('always', 'parked') and case.delay == 0:
        # Operation 0 is the first write, and operation 1 the first read. An ahb write's HWDATA goes on the
        # wire in the data phase, after the edge that takes the address phase, and ahb_src_bfm reads it at
        # the sample point of that clock, so the HREADYOUT it drives changes before the falling edge where
        # the monitors sample (rules/dev-skills/authoring-interface-definitions.md). An ahb address phase is
        # taken only at the edge that ends the previous transfer's data phase.
        for name, k in (('src latency', 0), ('src read latency', 1)):
            hwdata = HIGH - STEP if case.family == 'ahb' and k == 0 else 0
            previous = ack[k - 1][1] if case.family == 'ahb' and k > 0 else 0
            first = max(req[k][1] + PERIOD + hwdata, rcalls[k][1], previous)
            check(case, name, rcvs[k][1] == first,
                  f"RTL request {req[k][1]}, model asks {rcalls[k][1]}, model gets it {rcvs[k][1]}, expected {first}",
                  f"{(rcvs[k][1] - first) // 1000:+d} ns")
    if case.rtl == 'always' and case.delay == 0:
        gaps = sorted({b[1] - a[1] for a, b in zip(ack, ack[1:])})
        check(case, 'throughput', gaps == [MIN_GAP[case.family]],
              f"RTL completion gaps {gaps} ps, protocol minimum {MIN_GAP[case.family]}",
              f"{[g // PERIOD for g in gaps]} edges")
        NUMBERS.append(f"{case.family} src rtl=always: completion gap {gaps} ps; model asks {rcalls[0][1]} ps, "
                       f"RTL request {req[0][1]} ps, model receives it {rcvs[0][1]} ps")


def levelHow(got, want):
    """How a list of values differs from the expected list."""
    if got == want:
        return 'ok'
    faults = [name for name, fault in (('missing', set(want) - set(got)), ('extra', set(got) - set(want)),
                                       ('duplicate', len(set(got)) < len(got))) if fault]
    return '+'.join(faults) or 'reordered'


def lagHow(times, want):
    """The first value that arrives late, or early, against its expected time."""
    off = [(k, t - w) for k, (t, w) in enumerate(zip(times, want)) if t != w]
    return f"value {off[0][0]} {off[0][1] // 1000:+d} ns" if off else 'ok'


def visible(writes, resetEdges, end):
    """Values that stay on a level across an edge out of reset: writes is (value, time) in order."""
    seen = []
    for k, (v, t) in enumerate(writes):
        until = writes[k + 1][1] if k + 1 < len(writes) else end
        if any(e not in resetEdges for e in range(nextEdge(t), until + 1, PERIOD)):
            seen.append(v)
    return seen


def inOrderAcrossReset(case, who, got, want):
    """external_reg loses a write whose strobe edge finds the RTL in reset; the dst BFM holds a write
    issued in reset until reset releases (external_reg_bfm.h:160-165). The src BFM drives rdata 0 in reset
    (external_reg_bfm.h:62-65). So across a reset this checks that the values seen come in order,
    none extra or repeated, and the last one arrives."""
    seen = [v for v in got if v]
    rest = iter(want)
    check(case, f'across a reset the {who} sees values in order and the last one',
          all(v in rest for v in seen) and seen[-1:] == want[-1:], f"sent {want}, {who} saw {got}")


def levelChecks(case, ev):
    """Levels: each value arrives once, in order, on the edge after it is driven."""
    calls, rets, drv, smp, pin = (ev.get(k, []) for k in ('call', 'ret', 'drv', 'smp', 'pin'))
    resetEdges = {t for _, t in ev.get('rst', [])}
    if case.dir == 'dst':
        wire = pin if case.family != 'extreg' else calls
        want = visible(wire, resetEdges, RUN_END)
        got = [v for v, _ in smp]
        if case.family == 'extreg' and case.rtl == 'reset':
            # The RTL's reset loses a write whose strobe edge falls in reset. Every write issued out of
            # reset must reach the RTL.
            kept = [v for v, t in calls if nextEdge(t) not in resetEdges and nextEdge(t) - PERIOD not in resetEdges]
            lost = [v for v in kept if v not in got]
            check(case, 'the RTL sees every write issued out of reset', not lost,
                  f"writes issued out of reset {kept}, RTL saw {got}", f"missing {lost}")
            inOrderAcrossReset(case, 'RTL', got, [v for v, _ in calls])
            return
        check(case, 'the RTL sees every value once, in order', got == want, f"on the wire {want}, RTL saw {got}",
              f"RTL {levelHow(got, want)}")
        if case.family != 'extreg' and case.delay == 0:
            check(case, 'the pin follows the first write in its timestep', pin[0][1] == calls[0][1],
                  f"write {calls[0][1]}, pin {pin[0][1]}")
        if case.rtl == 'always' and case.delay == 0 and got == want:
            check(case, 'the RTL sees each value on the edge after the write',
                  [t for _, t in smp] == [nextEdge(t) for _, t in wire],
                  f"on the wire {[t for _, t in wire]}, RTL samples {[t for _, t in smp]}",
                  lagHow([t for _, t in smp], [nextEdge(t) for _, t in wire]))
            if case.family == 'raw':
                gaps = sorted({b[1] - a[1] for a, b in zip(smp, smp[1:])})
                check(case, 'throughput', gaps == [PERIOD], f"RTL sample gaps {gaps} ps")
        if case.family == 'extreg':
            mirror = [(v, t) for v, t in ev.get('mir', []) if v]
            check(case, "the model's mirror follows the RTL's rdata", [v for v, _ in mirror] == [v for v, _ in drv],
                  f"RTL rdata {[v for v, _ in drv]}, mirror {[v for v, _ in mirror]}")
            if case.delay == 0 and [v for v, _ in mirror] == [v for v, _ in drv]:
                # The BFM reads rdata at the offer point of the strobe edge's
                # clock, after an owner that drives it late, as UVM does.
                check(case, "the mirror updates at the offer point after the RTL's rdata",
                      [t for _, t in mirror] == [t + HIGH // 2 for _, t in drv],
                      f"RTL rdata {[t for _, t in drv]}, mirror {[t for _, t in mirror]}",
                      lagHow([t for _, t in mirror], [t + HIGH // 2 for _, t in drv]))
        return
    if case.family == 'raw':
        # raw has no handshake: the model gets the RTL's value from every edge.
        def valueAt(t):
            return [v for v, d in drv if d <= t][-1]
        first = rets[:BEATS + 4]
        # The read at time 0 gets the value driven at time 0.
        want = [valueAt(max(t - PERIOD, 0)) for _, t in first]
        gaps = sorted({b[1] - a[1] for a, b in zip(first, first[1:])})
        check(case, "the model gets the RTL's value from every edge", [v for v, _ in first] == want and gaps == [PERIOD],
              f"model got {[v for v, _ in first]} at gaps {gaps}, RTL values {want}")
        return
    driven = [v for v, _ in drv]
    if case.family == 'extreg':
        want = driven
    else:
        want = visible(drv, set(), RUN_END)
    got = [v for v, _ in rets]
    if case.family == 'extreg' and case.rtl == 'reset':
        inOrderAcrossReset(case, 'model', got, want)
        inOrderAcrossReset(case, 'RTL', [v for v, _ in smp], [v for v, _ in ev.get('pub', [])])
        return
    check(case, 'the model sees every value once, in order', got == want, f"RTL drove {want}, model got {got}",
          f"model {levelHow(got, want)}")
    if case.delay == 0 and got == want:
        # The model reads the value at time 0 before any edge.
        times = [t for v, t in drv if v in want] if case.family == 'status' else [t for _, t in drv]
        expect = [t + PERIOD if t else 0 for t in times]
        check(case, 'the model sees each value on the edge after the RTL drives it',
              [t for _, t in rets] == expect, f"RTL drives {times}, model gets {[t for _, t in rets]}",
              lagHow([t for _, t in rets], expect))
    if case.family == 'extreg':
        pub, seen = ev.get('pub', []), smp
        check(case, "the RTL sees the model's every published value", [v for v, _ in seen] == [v for v, _ in pub],
              f"model published {[v for v, _ in pub]}, RTL saw {[v for v, _ in seen]}")
        if case.delay == 0 and [v for v, _ in seen] == [v for v, _ in pub]:
            check(case, 'the RTL sees a published value on the edge after it',
                  [t for _, t in seen] == [nextEdge(t) for _, t in pub],
                  f"published {[t for _, t in pub]}, RTL samples {[t for _, t in seen]}",
                  lagHow([t for _, t in seen], [nextEdge(t) for _, t in pub]))


def runCase(binPath, case, scLibdir):
    """Runs one probe; status is None when it hangs, with what it printed before."""
    argv = [binPath, str(case.delay), case.family, case.dir, case.rtl, str(case.busy), case.bp]
    try:
        run = subprocess.run(argv, capture_output=True, text=True, timeout=TIMEOUT,
                             env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        return case, run.returncode, run.stdout + run.stderr
    except subprocess.TimeoutExpired as hang:
        return case, None, ((hang.stdout or b'') + (hang.stderr or b'')).decode()


def test_bfm_handover():
    scLibdir = os.environ['SYSTEMC_LIBDIR']
    tmpdir = tempfile.mkdtemp(prefix='a2c_bfm_handover_')
    try:
        with open(FIXTURE) as fh:
            binPath = buildProbe(tmpdir, fh.read())
        if not os.path.isfile(binPath):
            FAILURES.append(f"probe must build and link: {binPath}")
            print(f"  FAIL: probe must build and link: {binPath}")
            return
        with ThreadPoolExecutor(max_workers=os.cpu_count()) as pool:
            results = list(pool.map(lambda c: runCase(binPath, c, scLibdir), CASES))
        for case, status, output in results:
            before = len(FAILURES)
            check(case, DONE, status is not None and 'probe done' in output,
                  f"status {status}", 'hang' if status is None else f"exit {status}")
            if status is not None:
                asserted = re.search(r'^probe assert (.*)$', output, re.M)
                how = re.sub(r'\((?:\S*/)?([^/:]+):\d+\)', r'(\1)', asserted.group(1)) if asserted else f"exit {status}"
                check(case, NO_ASSERT, status == 0 and not asserted, f"status {status}, {how}", how)
                edgeWrites = re.findall(r'^pinedge (\w+) (\d+)$', output, re.M)
                check(case, EDGE_WRITE, not edgeWrites, f"pin changes at {edgeWrites[:8]}")
                ev = events(output)
                if case.family in BUS:
                    busChecks(case, ev)
                elif case.family == 'chain':
                    chainChecks(case, ev)
                elif case.family in LEVEL:
                    levelChecks(case, ev)
                else:
                    handshakeChecks(case, ev, output)
            if len(FAILURES) > before:
                print(output)
        print("\n  Throughput and latency today (RTL always ready or valid, model back to back, no delay):")
        for line in NUMBERS:
            print(f"    {line}")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    assert not FAILURES, f"{len(FAILURES)} checks failed"


if __name__ == '__main__':
    try:
        test_bfm_handover()
    except AssertionError:
        pass
    print(f"\n  {len(XFAILS)} expected failures")
    if FAILURES:
        print(f"\n  SOME TESTS FAILED ({len(FAILURES)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)
