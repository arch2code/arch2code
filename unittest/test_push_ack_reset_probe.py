#!/usr/bin/env python3
"""The push_ack BFMs recover from a reset in the middle of a transfer (G9).

The BFM bench cannot reach this case: the co-simulation wrapper owns reset
and asserts it only at the start. The probe drives each BFM's hdl_if pins
from a SystemC thread that stands in for the RTL. Each stand-in honours
reset as RTL does: a sender drops push in reset and pushes the same request
again after it, and a receiver holds ack low in reset and counts no transfer
there. The receiver acks registered, one transfer per 2 clocks. The model
side has no reset (SIMULATOR_INTEGRATION.md section 10.1), so it keeps its
place in the sequence.

A second reset asserts while a transfer is outstanding:

- dstStalled: a model pusher behind a dst BFM, its request on the pins and
  the HDL receiver holding ack low across the reset;
- dstCall: a model pusher behind a dst BFM that makes its second call at
  77 ns, inside the reset. The BFM holds the call and raises the request only
  after the first edge out of reset;
- srcAway: an HDL sender behind a src BFM whose model receiver is away
  across the reset, so the BFM is inside the model's push() when reset
  asserts. The sender raises the same request again after the reset;
- srcEarly: as srcAway, but the model receiver comes back at 85 ns, while
  reset is still asserted, so the BFM sees reset low as the call returns;
- srcMidReset: as srcAway on a reset of its own that asserts at 81 ns, inside
  a high phase, with the model back at 83 ns. No edge in reset has passed
  when the call returns, so only the BFM's read of rst_n abandons the
  request;
- srcPoll: the same with a receiver that polls isActive();
- srcNone: as srcAway, but the sender raises no request after the reset;
- srcOther: as srcAway, but the sender raises requests with other data
  after the reset.

The reset abandons the request the src BFM is serving. The model, which has
no reset, still completes its call, but the BFM gives the HDL no ack for it
and takes the next request afresh. So behind a src BFM the model receives
the abandoned request and then each request the HDL raises after the reset,
no edge out of reset has ack high without a request, and no edge in reset
has ack high. Every scenario
expects the HDL side to see each of its requests transfer once and in
order, no transfer on an edge in reset, and no BFM contract report. In
dstStalled the dst BFM lowers push one time-resolution step after the reset
asserts, keeps it low on every edge in reset, and drives the request again
after the reset, where the HDL takes it once. In dstCall no request is on
the pins when the reset asserts, so push stays low on every edge in reset.

test_notify_ack_reset_probe.py, test_req_ack_reset_probe.py and
test_pop_ack_reset_probe.py run the same probe on the other _ack types.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = """
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>
#include <vector>

struct wordSt {
    std::uint64_t w = 0;
    static constexpr std::uint16_t _bitWidth = 64;
    static constexpr std::uint16_t _byteWidth = 8;
    typedef std::uint64_t _packedSt;
    static const char* getValueType() { return ""; }
    std::uint64_t getStructValue() const { return w; }
    void pack( _packedSt& v ) const { v = w; }
    void unpack( const _packedSt& v ) { w = v; }
    sc_bv<64> sc_pack() const { sc_bv<64> p; p = w; return p; }
    void sc_unpack( sc_bv<64> p ) { w = p.to_uint64(); }
    std::string prt( bool = false ) const { return std::format( "0x{:016x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};

sc_bv<64> bv( std::uint64_t v ) { sc_bv<64> b; b = v; return b; }
// The answer to a request: its data on req_ack, its call index on pop_ack.
std::uint64_t resp( std::uint64_t v ) { return v + 1000; }

#if defined(NOTIFY)
#include "notify_ack_bfm.h"
using chanT = notify_ack_channel<bool>;
using inT = notify_ack_in<bool>;
using outT = notify_ack_out<bool>;
using hdlT = notify_ack_hdl_if<bool>;
using srcBfmT = notify_ack_src_bfm<bool>;
using dstBfmT = notify_ack_dst_bfm<bool>;
// An event carries no data, so the k-th event stands for request k.
std::uint64_t take( inT &in, std::size_t k ) { in->waitNotify(); return k; }
void answer( inT &in, std::uint64_t ) { in->ack(); }
std::uint64_t send( outT &out, int ) { out->notify(); return 0; }
sc_signal<bool> &reqOf( hdlT &h ) { return h.notify; }
void setData( hdlT &, int ) {}
std::uint64_t dataOf( hdlT &, std::size_t k ) { return k; }
std::uint64_t rdataOf( hdlT & ) { return 0; }
void setRdata( hdlT &, std::uint64_t ) {}
#elif defined(POP)
#include "pop_ack_bfm.h"
using chanT = pop_ack_channel<wordSt>;
using inT = pop_ack_in<wordSt>;
using outT = pop_ack_out<wordSt>;
using hdlT = pop_ack_hdl_if<sc_bv<64>>;
using srcBfmT = pop_ack_src_bfm<wordSt, sc_bv<64>>;
using dstBfmT = pop_ack_dst_bfm<wordSt, sc_bv<64>>;
// A pop carries no data, so the k-th pop stands for request k.
std::uint64_t take( inT &in, std::size_t k ) { in->popReceive(); return k; }
void answer( inT &in, std::uint64_t v ) { wordSt r; r.w = resp( v ); in->ack( r ); }
std::uint64_t send( outT &out, int ) { wordSt r; out->pop( r ); return r.w; }
sc_signal<bool> &reqOf( hdlT &h ) { return h.pop; }
void setData( hdlT &, int ) {}
std::uint64_t dataOf( hdlT &, std::size_t k ) { return k; }
std::uint64_t rdataOf( hdlT &h ) { return h.rdata.read().to_uint64(); }
void setRdata( hdlT &h, std::uint64_t v ) { h.rdata = bv( v ); }
#elif defined(REQ)
#include "req_ack_bfm.h"
using chanT = req_ack_channel<wordSt, wordSt>;
using inT = req_ack_in<wordSt, wordSt>;
using outT = req_ack_out<wordSt, wordSt>;
using hdlT = req_ack_hdl_if<sc_bv<64>, sc_bv<64>>;
using srcBfmT = req_ack_src_bfm<wordSt, wordSt, sc_bv<64>, sc_bv<64>>;
using dstBfmT = req_ack_dst_bfm<wordSt, wordSt, sc_bv<64>, sc_bv<64>>;
std::uint64_t take( inT &in, std::size_t ) { wordSt v; in->reqReceive( v ); return v.w; }
void answer( inT &in, std::uint64_t v ) { wordSt r; r.w = resp( v ); in->ack( r ); }
std::uint64_t send( outT &out, int k ) { wordSt q, r; q.w = k; out->req( q, r ); return r.w; }
sc_signal<bool> &reqOf( hdlT &h ) { return h.req; }
void setData( hdlT &h, int k ) { h.data = bv( k ); }
std::uint64_t dataOf( hdlT &h, std::size_t ) { return h.data.read().to_uint64(); }
std::uint64_t rdataOf( hdlT &h ) { return h.rdata.read().to_uint64(); }
void setRdata( hdlT &h, std::uint64_t v ) { h.rdata = bv( v ); }
#else
#include "push_ack_bfm.h"
using chanT = push_ack_channel<wordSt>;
using inT = push_ack_in<wordSt>;
using outT = push_ack_out<wordSt>;
using hdlT = push_ack_hdl_if<sc_bv<64>>;
using srcBfmT = push_ack_src_bfm<wordSt, sc_bv<64>>;
using dstBfmT = push_ack_dst_bfm<wordSt, sc_bv<64>>;
std::uint64_t take( inT &in, std::size_t ) { wordSt v; in->pushReceive( v ); return v.w; }
void answer( inT &in, std::uint64_t ) { in->ack(); }
std::uint64_t send( outT &out, int k ) { wordSt v; v.w = k; out->push( v ); return 0; }
sc_signal<bool> &reqOf( hdlT &h ) { return h.push; }
void setData( hdlT &h, int k ) { h.data = bv( k ); }
std::uint64_t dataOf( hdlT &h, std::size_t ) { return h.data.read().to_uint64(); }
std::uint64_t rdataOf( hdlT & ) { return 0; }
void setRdata( hdlT &, std::uint64_t ) {}
#endif

constexpr int BEATS = 8;

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

// A model requester behind a dst BFM. The HDL completer acks registered: ack
// rises the clock after the request and drops for a clock after each
// transfer, with the answer to the request on rdata. It takes `stallAfter`
// requests, holds ack low from then until the first edge out of the second
// reset, and acks every request after. In reset ack is low and nothing
// transfers. With `callNs` the model makes its second call at that time.
// fallMonitor() records the request pin and data one time-resolution step
// after the second reset asserts.
SC_MODULE( dstReset )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    outT out;
    hdlT hdl;
    dstBfmT bfm;
    int stallAfter;
    std::uint64_t callNs;
    std::vector<std::uint64_t> times, vals, reqInReset, got, reqAtFall, dataAtFall;

    SC_HAS_PROCESS( dstReset );
    dstReset( sc_module_name n, int stallAfter_, std::uint64_t callNs_ = 0 )
      : sc_module( n ), ch( "ch", "tb" ), out( "out" ), bfm( "bfm" ), stallAfter( stallAfter_ ), callNs( callNs_ )
    {
        out( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( model ); SC_THREAD( hdlThread ); SC_THREAD( fallMonitor );
    }
    void model()
    {
        for (int i = 0; i < BEATS; i++) {
            if (i == 1 && callNs) { wait( sc_time( callNs, SC_NS ) - sc_time_stamp() ); }
            got.push_back( send( out, i ) );
        }
    }
    void fallMonitor()
    {
        do { wait( rst_n.negedge_event() ); } while (nowNs() < 30);
        wait( sc_get_time_resolution() );
        reqAtFall.push_back( reqOf( hdl ).read() );
        dataAtFall.push_back( dataOf( hdl, 0 ) );
    }
    void hdlThread()
    {
        bool released = false, resetSeen = false;
        hdl.ack = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (!times.empty()) { resetSeen = true; reqInReset.push_back( reqOf( hdl ).read() ); }
                hdl.ack = 0;
                continue;
            }
            if (reqOf( hdl ) && hdl.ack) {
                times.push_back( nowNs() );
                vals.push_back( dataOf( hdl, vals.size() ) );
            }
            released = released || resetSeen;
            const bool ack = reqOf( hdl ) && !hdl.ack.read() && (released || (int)vals.size() < stallAfter);
            hdl.ack = ack;
            if (ack) { setRdata( hdl, resp( dataOf( hdl, vals.size() ) ) ); }
        }
    }
    void print() { std::printf( "rec %s times=%s recv=%s reqInReset=%s got=%s reqAtFall=%s dataAtFall=%s\\n", name(), join( times ).c_str(), join( vals ).c_str(), join( reqInReset ).c_str(), join( got ).c_str(), join( reqAtFall ).c_str(), join( dataAtFall ).c_str() ); }
};

// What an HDL requester behind a src BFM raises after the second reset: the
// request the reset cut off again, no request at all, or requests with other
// data, 100 up.
enum afterReset { SAME, NONE, OTHER };

// An HDL requester behind a src BFM. It holds each request until the edge
// that takes it and raises the next one at once, and drops the request in
// reset. The model completer takes `awayAfter` requests, then is away until
// `backNs`, so the BFM is inside the model's call when reset asserts. With
// poll it takes a request only while isActive() is true, and the probe
// samples isActive() in reset. The HDL records each edge out of reset with
// ack high and no request.
SC_MODULE( srcReset )
{
    sc_in<bool> clk, rst_n;
    chanT ch;
    inT in;
    hdlT hdl;
    srcBfmT bfm;
    bool poll;
    afterReset after;
    int awayAfter;
    std::uint64_t backNs;
    sc_event offered;
    std::vector<std::uint64_t> times, recv, activeInReset, rdatas, ackNoReq, ackInReset;

    SC_HAS_PROCESS( srcReset );
    srcReset( sc_module_name n, bool poll_, afterReset after_, int awayAfter_, std::uint64_t backNs_ )
      : sc_module( n ), ch( "ch", "tb" ), in( "in" ), bfm( "bfm" ), poll( poll_ ), after( after_ ),
        awayAfter( awayAfter_ ), backNs( backNs_ )
    {
        in( ch ); bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        if (poll) { ch.setExternalEvent( &offered ); }
        SC_THREAD( model ); SC_THREAD( hdlThread ); SC_THREAD( activeMonitor );
    }
    void model()
    {
        while (true) {
            if ((int)recv.size() == awayAfter && nowNs() < backNs) { wait( sc_time( backNs, SC_NS ) - sc_time_stamp() ); }
            while (poll && !ch.isActive()) { wait( offered ); }
            const std::uint64_t v = take( in, recv.size() );
            recv.push_back( v );
            answer( in, v );
        }
    }
    void hdlThread()
    {
        int sent = 0, atReset = -1;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (hdl.ack) { ackInReset.push_back( nowNs() ); }
                if (sent > 0 && atReset < 0) { atReset = sent; }
                reqOf( hdl ) = 0;
                continue;
            }
            if (hdl.ack && !reqOf( hdl )) { ackNoReq.push_back( nowNs() ); }
            if (reqOf( hdl ) && hdl.ack) { times.push_back( nowNs() ); rdatas.push_back( rdataOf( hdl ) ); sent++; }
            const bool resetDone = atReset >= 0;
            reqOf( hdl ) = sent < (after == NONE && resetDone ? atReset : BEATS);
            setData( hdl, after == OTHER && resetDone ? 100 + sent - atReset : sent );
        }
    }
    // isActive() at the falling edge after each rising edge in the second
    // reset, where the BFM and the HDL have both seen it.
    void activeMonitor()
    {
        while (true) {
            wait( clk.posedge_event() );
            const bool inReset = !rst_n && nowNs() > 30;
            wait( clk.negedge_event() );
            if (inReset) { activeInReset.push_back( ch.isActive() ); }
        }
    }
    void print() { std::printf( "rec %s times=%s recv=%s activeInReset=%s rdata=%s ackNoReq=%s ackInReset=%s\\n", name(), join( times ).c_str(), join( recv ).c_str(), join( activeInReset ).c_str(), join( rdatas ).c_str(), join( ackNoReq ).c_str(), join( ackInReset ).c_str() ); }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst;
    sc_signal<bool> rstMid;
    dstReset dstStalled;
    dstReset dstCall;
    srcReset srcAway;
    srcReset srcEarly;
    srcReset srcMidReset;
    srcReset srcPoll;
    srcReset srcNone;
    srcReset srcOther;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n )
      : sc_module( n ), clk( "clk", 10, SC_NS ),
        dstStalled( "dstStalled", 3 ), dstCall( "dstCall", BEATS, 77 ), srcAway( "srcAway", false, SAME, 3, 120 ),
        srcEarly( "srcEarly", false, SAME, 3, 85 ), srcMidReset( "srcMidReset", false, SAME, 3, 83 ),
        srcPoll( "srcPoll", true, SAME, 3, 120 ), srcNone( "srcNone", false, NONE, 3, 120 ),
        srcOther( "srcOther", false, OTHER, 3, 120 )
    {
        for (dstReset *d : { &dstStalled, &dstCall }) { d->clk( clk ); d->rst_n( rst ); }
        for (srcReset *s : { &srcAway, &srcEarly, &srcPoll, &srcNone, &srcOther }) { s->clk( clk ); s->rst_n( rst ); }
        srcMidReset.clk( clk ); srcMidReset.rst_n( rstMid );
        SC_THREAD( run ); SC_THREAD( runMid );
    }

    void runMid();

    // The boot reset lasts to 25 ns. The second reset asserts from 75 to
    // 95 ns, over the 80 and 90 ns edges.
    void run()
    {
        rst = 0;
        wait( 25, SC_NS );
        rst = 1;
        wait( 50, SC_NS );
        rst = 0;
        wait( 20, SC_NS );
        rst = 1;
        wait( 1, SC_US );
        dstStalled.print(); dstCall.print(); srcAway.print(); srcEarly.print(); srcMidReset.print(); srcPoll.print(); srcNone.print(); srcOther.print();
        sc_stop();
    }
};

// srcMidReset's reset: the boot reset to 25 ns, then a second one from 81 ns,
// inside the 80 ns edge's high phase, to 95 ns, over the 90 ns edge.
void probe::runMid()
{
    rstMid = 0;
    wait( 25, SC_NS );
    rstMid = 1;
    wait( 56, SC_NS );
    rstMid = 0;
    wait( 14, SC_NS );
    rstMid = 1;
}

int sc_main( int, char *[] )
{
    // A BFM reads the default verbosity when it is built, as sc_main does in a real run.
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p" );
    sc_start();
    std::printf( "probe done\\n" );
    return 0;
}
"""

BEATS = 8
IN_ORDER = list(range(BEATS))
RESET_EDGES = (80, 90)
# The src BFM is inside the model's call for request 3 when reset asserts.
ABANDONED = 3
# dstStalled's request on the pins when reset asserts. The registered ack
# takes requests 0 and 1 at 50 and 70 ns, so request 2 is up at 75 ns.
STALLED = 2
# Kinds whose requests carry data, and kinds whose completer answers with rdata.
DATA_KINDS = ('push', 'req')
RESPOND_KINDS = ('req', 'pop')


def parseRecords(output):
    def ints(s):
        return [int(v) for v in s.split(',') if v]
    return {m.group(1): {k: ints(v) for k, v in re.findall(r'(\w+)=([\d,]*)', m.group(2))}
            for m in re.finditer(r'^rec p\.(\w+) (.*)$', output, re.M)}


def bfmLines(output, scenario):
    return [line for line in output.splitlines() if line.startswith(f'p.{scenario}.bfm:')]


def expectedRecv(kind, scenario):
    """What the other side receives. Behind a src BFM the model completes the
    request the reset abandoned, then every request the HDL raises after the
    reset. A kind without data numbers each request by its call."""
    if scenario.startswith('dst'):
        return IN_ORDER
    before = list(range(ABANDONED + 1))
    if scenario == 'srcNone':
        return before
    if scenario == 'srcOther':
        return before + [100 + i for i in range(BEATS - ABANDONED)]
    first = ABANDONED if kind in DATA_KINDS else ABANDONED + 1
    return before + list(range(first, first + BEATS - ABANDONED))


def runAckProbe(kind, src, scenarios, check):
    """Builds and runs `src`, then checks each scenario. `kind` names the
    request pin in messages."""
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix=f'a2c_{kind}_reset_')
    try:
        binPath = buildProbe(tmpdir, src)
        if not os.path.isfile(binPath):
            check(False, f"reset probe must build and link: {binPath}")
            return
        try:
            run = subprocess.run([binPath], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
        except subprocess.TimeoutExpired:
            check(False, "reset probe finishes within 60 s")
            return
        output = run.stdout + run.stderr
        check(run.returncode == 0 and 'probe done' in output, f"reset probe runs to completion (status {run.returncode})")
        records = parseRecords(output)

        for scenario in scenarios:
            rec = records.get(scenario, {})
            want = expectedRecv(kind, scenario)
            check(rec.get('recv') == want, f"{scenario} delivers {want} in order (got {rec.get('recv')})")
            hdlTransfers = ABANDONED if scenario == 'srcNone' else BEATS
            times = rec.get('times', [])
            check(len(times) == hdlTransfers and not any(t in RESET_EDGES for t in times),
                  f"{scenario} transfers {hdlTransfers} requests on the HDL side, none on an edge in reset (times={times})")
            check(bfmLines(output, scenario) == [],
                  f"{scenario} logs no BFM contract report (got {bfmLines(output, scenario)})")
            if scenario.startswith('src'):
                # The BFM answers no request the reset abandoned, so ack never
                # rises without a request.
                check(rec.get('ackNoReq') == [],
                      f"{scenario}: no edge out of reset has ack high with {kind} low (edges: {rec.get('ackNoReq')})")
                check(rec.get('ackInReset') == [],
                      f"{scenario}: no edge in reset has ack high (edges: {rec.get('ackInReset')})")
            if kind in RESPOND_KINDS:
                if scenario.startswith('dst'):
                    wantData, gotData, who = [v + 1000 for v in IN_ORDER], rec.get('got'), 'model'
                else:
                    # The HDL gets the answer to each request it raised, never
                    # the answer to the abandoned one.
                    wantData = [v + 1000 for i, v in enumerate(want) if i != ABANDONED]
                    gotData, who = rec.get('rdata'), 'HDL'
                check(gotData == wantData, f"{scenario}: the {who} gets rdata {wantData} (got {gotData})")

        # The request is low in reset. The dst BFM lowers the stalled request
        # one step after the reset asserts, so neither edge in reset sees it.
        # It stays the BFM's and transfers once after the reset. push_ack
        # idles data to 0 with push; req_ack's idle state keeps data.
        rec = records.get('dstStalled', {})
        check(rec.get('reqAtFall') == [0],
              f"dstStalled: the dst BFM lowers {kind} one step after the reset asserts (got {rec.get('reqAtFall')})")
        if kind == 'push':
            check(rec.get('dataAtFall') == [0],
                  f"dstStalled: the dst BFM drives data to 0 with push (got {rec.get('dataAtFall')})")
        check(rec.get('reqInReset') == [0, 0],
              f"dstStalled: {kind} is low on both edges of the reset "
              f"({kind} on the edges in reset: {rec.get('reqInReset')})")
        times = rec.get('times', [])
        check(len(times) > STALLED and times[STALLED] > RESET_EDGES[-1] and rec.get('recv', [])[STALLED:STALLED + 1] == [STALLED],
              f"dstStalled: the request on the pins when the reset asserted transfers once, after the reset "
              f"(request {STALLED}, times={times})")

        # A call made in reset waits for the first edge out of it, as the
        # boot reset's does.
        rec = records.get('dstCall', {})
        check(rec.get('reqInReset') == [0, 0],
              f"dstCall: a call made in reset drives no {kind} on an edge in reset "
              f"({kind} on the edges in reset: {rec.get('reqInReset')})")
        check(rec.get('times', [])[1:2] == [120],
              f"dstCall: the request called in reset transfers at 120 ns, the registered ack's clock after the "
              f"first edge out of reset (times={rec.get('times')})")

        # The src BFM is inside the model's call when reset asserts, so the
        # request stays offered to the model across the reset.
        rec = records.get('srcPoll', {})
        check(rec.get('activeInReset') == [1, 1],
              f"srcPoll: the request the src BFM took before the reset stays active in the channel "
              f"(isActive() at the falling edges in reset: {rec.get('activeInReset')})")
        if not all(check.passed):
            print(output)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


class Checker:
    def __init__(self):
        self.passed = []
        self.failures = []

    def __call__(self, condition, message):
        print(f"  {'PASS' if condition else 'FAIL'}: {message}")
        self.passed.append(bool(condition))
        if not condition:
            self.failures.append(message)


def main(kind, src, scenarios):
    check = Checker()
    runAckProbe(kind, src, scenarios, check)
    if check.failures:
        print(f"\n  SOME TESTS FAILED ({len(check.failures)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)


if __name__ == '__main__':
    main('push', PROBE_SRC, ['dstStalled', 'dstCall', 'srcAway', 'srcEarly', 'srcMidReset', 'srcPoll', 'srcNone', 'srcOther'])
