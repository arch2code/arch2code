#!/usr/bin/env python3
"""A reset during an ahb transfer abandons it in both BFMs and the next
transfer starts afresh (SIMULATOR_INTEGRATION.md section 9.11).

Every scenario has a 10 ns clock, a boot reset to 25 ns and a second reset
over the 80 and 90 ns rising edges. Each runs in its own process, so a
scenario that stops on an assert leaves the others' results intact.

Behind ahb_dst_bfm a two-thread model manager sends single transfers and an
HDL subordinate answers each with no wait state. A read returns its address
plus 1000.

- dstStall: eight singles at 0, 4, ..., 28, writes and reads in turn. The
  subordinate holds the data phase of the read of 4 in wait states until the
  reset. The model gets ERROR for that read and OKAY for the rest, and the
  NONSEQ at 8, pending in its address phase, goes on the pins after the
  reset.
- dstBurst: an INCR4 write at 0x40, then singles at 0x80, 0x84 and 0x88. The
  subordinate stalls the data phase of 0x44. The model gets ERROR for 0x44,
  for the SEQ at 0x48 in its address phase and for the SEQ at 0x4c it sends
  in reset. The first transfer after the reset is the NONSEQ at 0x80.
- dstCall: reads of 0 at start and of 4, 8 and 12 from 77 ns, in reset. The
  BFM drives hsel low on both edges in reset and the reads after them.
- dstSample: eight writes at 0, 4, ..., 28 with no wait state. The write of
  12 has HREADYOUT high at the last sample point before reset asserts at the
  75 ns falling edge, so the model gets OKAY for it, while the subordinate
  drops it on the 80 ns edge, in reset. The write of 16, whose sendAddr()
  completed at that sample point, gets ERROR.
- dstLock: dstBurst with the INCR4 locked and a locked single at 0x84. The
  lock drops in reset, and each transfer after it carries its own lock.
- dstLateSeq: a locked INCR4 write at 0x40 whose SEQ at 0x44 the model
  sends at 76 ns, in the low phase, so the BFM has BUSY with hsel and
  HMASTLOCK high on the pins. Reset asserts at 77 ns, before the 80 ns edge.
  The model gets ERROR for 0x44 and the SEQs after it, and the first
  transfer after the reset is the single read at 0x80.
- dstLateIdle: a locked single write at 0x40, so the BFM drives a locked
  IDLE, then a locked single at 0x44 the model sends at 76 ns and reset at
  77 ns. The single at 0x44 goes on the pins after the reset.

Each expects IDLE with hsel, HMASTLOCK and hwdata low one time-resolution
step after the reset asserts and IDLE with hsel and HMASTLOCK low on both
edges in reset, as AHB has HTRANS IDLE in reset, no transfer taken on an
edge in reset, no Q_ASSERT and no BFM contract report.

In front of ahb_src_bfm an HDL manager reads addresses 0 to 7 pipelined,
drops its transfers in reset and starts again from the first read it has
not completed. A model subordinate answers each read with its address plus
1000.

- srcAway: the subordinate is away on its second call, the read of 1, until
  120 ns. That call completes after the reset, the HDL gets no response for
  it, and wait states hold the HDL's repeat of the read until the BFM is
  back.
- srcNone: srcAway with an HDL that reads nothing after the reset.
- srcErrHigh: the subordinate answers the read of 1 with ERROR at 72 ns,
  while the clock is high, so the reset lands in the two-cycle ERROR.
- srcErrLow: the same answer at 76 ns, while the clock is low and before a
  reset of its own that asserts at 77 ns. The BFM would drive the answer one
  step after the 80 ns edge, which is in reset.
- srcLock: srcAway with HMASTLOCK high throughout, reset included. The model
  sees hmastUnlockEvent() in reset, before the first read after it, and
  every read locked.

Each expects the model to receive the abandoned read and then every read the
HDL makes after the reset, the HDL to get its own reads' data and no ERROR,
HREADYOUT high and HRESP low on the 90 ns edge, the second in reset,
HREADYOUT high on every edge out of reset that ends an IDLE's data phase,
as AHB-Lite's zero-wait OKAY for IDLE requires, no Q_ASSERT and no BFM
contract report.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe
from test_push_ack_reset_probe import Checker, bfmLines, parseRecords

PROBE_SRC = """
#include "systemc.h"
#include "logging.h"
#include "q_assert.h"
#include "ahb_bfm.h"
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <format>
#include <string>
#include <vector>

template <unsigned W>
struct pl
{
    static constexpr unsigned _bitWidth = W;
    static constexpr unsigned _byteWidth = (W + 7) / 8;
    static constexpr unsigned _packedSize = (_byteWidth + 7) >> 3;
    typedef uint64_t _packedSt[_packedSize];
    uint64_t value = 0;
    void pack(_packedSt &v) const { v[0] = value; }
    void unpack(const _packedSt &v) { value = v[0]; }
    static const char *getValueType() { return ""; }
    uint64_t getStructValue() const { return value; }
    std::string prt(bool = false) const { return std::to_string(value); }
    bool operator==(const pl &o) const { return value == o.value; }
    sc_bv<W> sc_pack() const { return sc_bv<W>(value); }
    void sc_unpack(const sc_bv<W> &v) { value = v.to_uint64(); }
};
using A = pl<32>;
using D = pl<32>;
using VA = sc_bv<32>;
using VD = sc_bv<32>;
using pinsT = ahb_hdl_if<VA, VD>;

std::uint64_t nowNs() { return sc_time_stamp().value() / 1000; }

std::string join( const std::vector<std::uint64_t> &v )
{
    std::string s;
    for (auto x : v) { s += std::format( "{},", x ); }
    return s;
}

bool isXfer( unsigned t ) { return t == AHBTRANS_NONSEQ || t == AHBTRANS_SEQ; }

struct xfer { std::uint32_t addr; bool write; _ahbTransT trans; _ahbBurstT burst; std::uint64_t atNs; bool lock = false; };

// A model manager behind ahb_dst_bfm and an HDL subordinate that stalls the
// data phase at stallAddr until reset.
SC_MODULE( dstScen )
{
    sc_in<bool> clk, rst_n;
    ahb_channel<A, D> ch;
    pinsT hdl;
    ahb_dst_bfm<A, D, VA, VD> bfm;
    std::vector<xfer> script;
    std::uint32_t stallAddr;
    std::vector<std::uint64_t> taken, takenTrans, takenAt, takenLock, wdata, hresp, rdata, selInReset, lockInReset,
        transInReset, busyAtFall;

    SC_HAS_PROCESS( dstScen );
    dstScen( sc_module_name n, std::vector<xfer> s, std::uint32_t stall )
      : sc_module( n ), ch( "ch", "tb" ), bfm( "bfm" ), script( s ), stallAddr( stall )
    {
        bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( sender ); SC_THREAD( receiver ); SC_THREAD( subordinate ); SC_THREAD( fallMonitor );
    }
    // 1 if anything but IDLE with hsel, HMASTLOCK and hwdata low is on the
    // pins one time-resolution step after the second reset asserts.
    void fallMonitor()
    {
        do { wait( rst_n.negedge_event() ); } while (nowNs() < 30);
        wait( sc_get_time_resolution() );
        busyAtFall.push_back( hdl.hsel.read() || hdl.htrans.read().to_uint() != AHBTRANS_IDLE || hdl.hmastlock.read() ||
                              hdl.hwdata.read().to_uint64() != 0 );
    }
    void sender()
    {
        bool locked = false;
        for (const xfer &x : script) {
            if (x.atNs > nowNs()) { wait( sc_time( x.atNs, SC_NS ) - sc_time_stamp() ); }
            if (x.lock != locked) {
                if (x.lock) { ch.hmastLock(); } else { ch.hmastUnlock(); }
                locked = x.lock;
            }
            ahbAddrSt<A> a;
            a.haddr.value = x.addr;
            a.hwrite = x.write;
            a.htrans = x.trans;
            a.hburst = x.burst;
            a.hsize = 2;
            D d;
            d.value = 0x100 + x.addr;
            ch.sendAddr( a, d, std::nullopt );
        }
    }
    void receiver()
    {
        for (size_t k = 0; k < script.size(); k++) {
            ahbRespSt<D> r;
            ch.receiveResp( r );
            hresp.push_back( r.hresp );
            rdata.push_back( script[k].write ? 0 : r.hrdata.value );
        }
    }
    void subordinate()
    {
        hdl.hreadyout = true; hdl.hresp = false; hdl.hrdata = VD( 0 );
        bool dp = false, dpWrite = false;
        std::uint32_t dpAddr = 0;
        while (true) {
            wait( clk.posedge_event() );
            if (!rst_n) {
                if (nowNs() > 30) {
                    selInReset.push_back( hdl.hsel.read() ); lockInReset.push_back( hdl.hmastlock.read() );
                    transInReset.push_back( hdl.htrans.read().to_uint() );
                }
                dp = false;
                hdl.hreadyout = true;
                continue;
            }
            if (dp && hdl.hreadyout.read()) {
                if (dpWrite) { wdata.push_back( hdl.hwdata.read().to_uint64() ); }
                dp = false;
            }
            const unsigned t = hdl.htrans.read().to_uint();
            if (hdl.hsel && hdl.hready && isXfer( t )) {
                dpAddr = hdl.haddr.read().to_uint64();
                dpWrite = hdl.hwrite;
                dp = true;
                taken.push_back( dpAddr ); takenTrans.push_back( t ); takenAt.push_back( nowNs() );
                takenLock.push_back( hdl.hmastlock.read() );
            }
            const bool stall = dp && dpAddr == stallAddr;
            hdl.hreadyout = !stall;
            hdl.hrdata = VD( dp && !dpWrite ? dpAddr + 1000 : 0 );
        }
    }
    void print()
    {
        std::printf( "rec %s taken=%s trans=%s takenAt=%s takenLock=%s wdata=%s hresp=%s rdata=%s selInReset=%s lockInReset=%s "
                     "transInReset=%s busyAtFall=%s\\n", name(),
                     join( taken ).c_str(), join( takenTrans ).c_str(), join( takenAt ).c_str(), join( takenLock ).c_str(), join( wdata ).c_str(),
                     join( hresp ).c_str(), join( rdata ).c_str(), join( selInReset ).c_str(), join( lockInReset ).c_str(),
                     join( transInReset ).c_str(), join( busyAtFall ).c_str() );
    }
};

// An HDL manager in front of ahb_src_bfm reading 0 to 7 pipelined, with
// HMASTLOCK high throughout, reset included, when `lock` is set, and a model
// subordinate that is away on its second call until backNs and answers it
// with ERROR when `error` is set. idleLow lists each edge out of reset that
// ends the data phase of an IDLE with HREADYOUT low.
SC_MODULE( srcScen )
{
    sc_in<bool> clk, rst_n;
    ahb_channel<A, D> ch;
    pinsT hdl;
    ahb_src_bfm<A, D, VA, VD> bfm;
    bool readAfter, error, lock;
    std::uint64_t backNs;
    std::vector<std::uint64_t> recv, recvAt, recvLock, unlockAt, done, doneAt, rdata, errs, readyInReset, respInReset,
        idleLow;

    SC_HAS_PROCESS( srcScen );
    srcScen( sc_module_name n, bool readAfter_, std::uint64_t backNs_, bool error_, bool lock_ = false )
      : sc_module( n ), ch( "ch", "tb" ), bfm( "bfm" ), readAfter( readAfter_ ), error( error_ ), lock( lock_ ),
        backNs( backNs_ )
    {
        bfm.if_p( ch ); bfm.hdl_if_p( hdl ); bfm.clk( clk ); bfm.rst_n( rst_n );
        SC_THREAD( subordinate ); SC_THREAD( manager ); SC_THREAD( unlocks );
        SC_METHOD( followReady ); sensitive << hdl.hreadyout;
    }
    void followReady() { hdl.hready = hdl.hreadyout.read(); }
    void subordinate()
    {
        while (true) {
            ahbAddrSt<A> a;
            D d;
            bool lock;
            ch.receiveAddr( a, d, lock );
            recv.push_back( a.haddr.value ); recvAt.push_back( nowNs() ); recvLock.push_back( lock );
            const bool slow = recv.size() == 2;
            if (slow && nowNs() < backNs) { wait( sc_time( backNs, SC_NS ) - sc_time_stamp() ); }
            ahbRespSt<D> r;
            r.hrdata.value = a.haddr.value + 1000;
            r.hresp = slow && error;
            ch.sendResp( r );
        }
    }
    void unlocks()
    {
        while (true) { wait( ch.hmastUnlockEvent() ); unlockAt.push_back( nowNs() ); }
    }
    void drive( int idx )
    {
        hdl.hsel = idx >= 0;
        hdl.htrans = idx >= 0 ? AHBTRANS_NONSEQ : AHBTRANS_IDLE;
        hdl.haddr = VA( idx >= 0 ? idx : 0 );
        hdl.hwrite = false; hdl.hsize = 2; hdl.hburst = AHBBURST_SINGLE; hdl.hprot = 0; hdl.hmastlock = lock;
        hdl.hwdata = VD( 0 );
    }
    void manager()
    {
        const int BEATS = 8;
        int ap = -1, dp = -1, next = 0, last = BEATS;
        bool resetSeen = false, dpIdle = true;
        drive( -1 );
        while (true) {
            wait( clk.posedge_event() );
            if (rst_n && nowNs() > 30 && dpIdle && !hdl.hreadyout.read()) { idleLow.push_back( nowNs() ); }
            if (!rst_n) {
                dpIdle = true;
                if (nowNs() > 30) {
                    readyInReset.push_back( hdl.hreadyout.read() );
                    respInReset.push_back( hdl.hresp.read() );
                    resetSeen = true;
                }
                ap = dp = -1;
                next = (int)done.size();
                if (resetSeen && !readAfter) { last = next; }
                drive( -1 );
                continue;
            }
            if (!hdl.hready) { continue; }
            if (dp >= 0) {
                done.push_back( dp ); doneAt.push_back( nowNs() );
                rdata.push_back( hdl.hrdata.read().to_uint64() );
                errs.push_back( hdl.hresp.read() );
            }
            dp = ap;
            dpIdle = dp < 0;
            ap = next < last ? next++ : -1;
            drive( ap );
        }
    }
    void print()
    {
        std::printf( "rec %s recv=%s recvAt=%s recvLock=%s unlockAt=%s done=%s doneAt=%s rdata=%s errs=%s readyInReset=%s "
                     "respInReset=%s idleLow=%s\\n", name(),
                     join( recv ).c_str(), join( recvAt ).c_str(), join( recvLock ).c_str(), join( unlockAt ).c_str(),
                     join( done ).c_str(), join( doneAt ).c_str(), join( rdata ).c_str(), join( errs ).c_str(),
                     join( readyInReset ).c_str(), join( respInReset ).c_str(), join( idleLow ).c_str() );
    }
};

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst;
    dstScen *dst = nullptr;
    srcScen *src = nullptr;
    std::uint64_t resetAt;

    SC_HAS_PROCESS( probe );
    probe( sc_module_name n, const std::string &scen ) : sc_module( n ), clk( "clk", 10, SC_NS ), resetAt( 75 )
    {
        const _ahbTransT NS = AHBTRANS_NONSEQ, SQ = AHBTRANS_SEQ;
        const _ahbBurstT SG = AHBBURST_SINGLE, I4 = AHBBURST_INCR4;
        if (scen == "dstStall") {
            std::vector<xfer> s;
            for (std::uint32_t k = 0; k < 8; k++) { s.push_back( { k * 4, k % 2 == 0, NS, SG, 0 } ); }
            dst = new dstScen( "dstStall", s, 4 );
        } else if (scen == "dstBurst") {
            dst = new dstScen( "dstBurst", { { 0x40, true, NS, I4, 0 }, { 0x44, true, SQ, I4, 0 }, { 0x48, true, SQ, I4, 0 },
                                             { 0x4c, true, SQ, I4, 0 }, { 0x80, false, NS, SG, 0 }, { 0x84, true, NS, SG, 0 },
                                             { 0x88, false, NS, SG, 0 } }, 0x44 );
        } else if (scen == "dstCall") {
            dst = new dstScen( "dstCall", { { 0, false, NS, SG, 0 }, { 4, false, NS, SG, 77 }, { 8, false, NS, SG, 0 },
                                            { 12, false, NS, SG, 0 } }, 0xffff );
        } else if (scen == "dstSample") {
            std::vector<xfer> s;
            for (std::uint32_t k = 0; k < 8; k++) { s.push_back( { k * 4, true, NS, SG, 0 } ); }
            dst = new dstScen( "dstSample", s, 0xffff );
        } else if (scen == "dstLock") {
            dst = new dstScen( "dstLock", { { 0x40, true, NS, I4, 0, true }, { 0x44, true, SQ, I4, 0, true },
                                            { 0x48, true, SQ, I4, 0, true }, { 0x4c, true, SQ, I4, 0, true },
                                            { 0x80, false, NS, SG, 0 }, { 0x84, true, NS, SG, 0, true },
                                            { 0x88, false, NS, SG, 0 } }, 0x44 );
        } else if (scen == "dstLateSeq") {
            dst = new dstScen( "dstLateSeq", { { 0x40, true, NS, I4, 0, true }, { 0x44, true, SQ, I4, 76, true },
                                               { 0x48, true, SQ, I4, 0, true }, { 0x4c, true, SQ, I4, 0, true },
                                               { 0x80, false, NS, SG, 0 } }, 0xffff );
            resetAt = 77;
        } else if (scen == "dstLateIdle") {
            dst = new dstScen( "dstLateIdle", { { 0x40, true, NS, SG, 0, true }, { 0x44, true, NS, SG, 76, true },
                                                { 0x80, false, NS, SG, 0 } }, 0xffff );
            resetAt = 77;
        } else if (scen == "srcAway") {
            src = new srcScen( "srcAway", true, 120, false );
        } else if (scen == "srcNone") {
            src = new srcScen( "srcNone", false, 120, false );
        } else if (scen == "srcErrHigh") {
            src = new srcScen( "srcErrHigh", true, 72, true );
        } else if (scen == "srcErrLow") {
            src = new srcScen( "srcErrLow", true, 76, true );
            resetAt = 77;
        } else if (scen == "srcLock") {
            src = new srcScen( "srcLock", true, 120, false, true );
        }
        if (dst) { dst->clk( clk ); dst->rst_n( rst ); }
        if (src) { src->clk( clk ); src->rst_n( rst ); }
        SC_THREAD( run );
    }

    void run()
    {
        rst = 0;
        wait( 25, SC_NS );
        rst = 1;
        wait( sc_time( resetAt, SC_NS ) - sc_time_stamp() );
        rst = 0;
        wait( 20, SC_NS );
        rst = 1;
        wait( 1, SC_US );
        if (dst) { dst->print(); }
        if (src) { src->print(); }
        sc_stop();
    }
};

int sc_main( int argc, char *argv[] )
{
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    probe p( "p", argc > 1 ? argv[1] : "" );
    sc_start();
    std::printf( "probe done\\n" );
    return 0;
}
"""

RESET_AT = 75  # the probe's resetAt, a falling edge
RESET_EDGES = (80, 90)
DST = {
    'dstStall': {'taken': [4 * k for k in range(8)], 'trans': [2] * 8,
                 'wdata': [0x100 + 4 * k for k in range(0, 8, 2)],
                 'hresp': [0, 1, 0, 0, 0, 0, 0, 0],
                 'rdata': [0, 0, 0, 12 + 1000, 0, 20 + 1000, 0, 28 + 1000]},
    'dstBurst': {'taken': [0x40, 0x44, 0x80, 0x84, 0x88], 'trans': [2, 3, 2, 2, 2],
                 'wdata': [0x140, 0x184],
                 'hresp': [0, 1, 1, 1, 0, 0, 0],
                 'rdata': [0, 0, 0, 0, 0x80 + 1000, 0, 0x88 + 1000]},
    'dstCall': {'taken': [0, 4, 8, 12], 'trans': [2] * 4, 'wdata': [],
                'hresp': [0, 0, 0, 0], 'rdata': [1000, 1004, 1008, 1012]},
    # The write of 12, taken at 70 ns, has HREADYOUT high at the last sample
    # point before reset asserts at the 75 ns falling edge, so the model gets
    # OKAY for it. Its data phase ends on the 80 ns edge, in reset, where the
    # subordinate drops it, so its word 0x10c never lands. The write of 16,
    # whose sendAddr() completed at that sample point, is abandoned.
    'dstSample': {'taken': [0, 4, 8, 12, 20, 24, 28], 'trans': [2] * 7,
                  'wdata': [0x100, 0x104, 0x108, 0x114, 0x118, 0x11c],
                  'hresp': [0, 0, 0, 0, 1, 0, 0, 0], 'rdata': [0] * 8},
    # dstBurst with the INCR4 locked and a locked SINGLE at 0x84.
    'dstLock': {'taken': [0x40, 0x44, 0x80, 0x84, 0x88], 'trans': [2, 3, 2, 2, 2], 'lock': [1, 1, 0, 1, 0],
                'wdata': [0x140, 0x184],
                'hresp': [0, 1, 1, 1, 0, 0, 0],
                'rdata': [0, 0, 0, 0, 0x80 + 1000, 0, 0x88 + 1000]},
    # The SEQ at 0x44 comes in the low phase before reset asserts at 77 ns,
    # with BUSY on the pins; the reset ends the burst before any edge takes it.
    'dstLateSeq': {'taken': [0x40, 0x80], 'trans': [2, 2], 'lock': [1, 0], 'wdata': [0x140],
                   'hresp': [0, 1, 1, 1, 0], 'rdata': [0, 0, 0, 0, 0x80 + 1000]},
    # The NONSEQ at 0x44 comes in the low phase of a locked IDLE before reset
    # asserts at 77 ns; it stays offered and goes on the pins after the reset.
    'dstLateIdle': {'taken': [0x40, 0x44, 0x80], 'trans': [2, 2, 2], 'lock': [1, 1, 0], 'wdata': [0x140, 0x144],
                    'hresp': [0, 0, 0], 'rdata': [0, 0, 0x80 + 1000]},
}
SRC = {
    'srcAway': [0, 1] + list(range(1, 8)),
    'srcNone': [0, 1],
    'srcErrHigh': [0, 1] + list(range(1, 8)),
    'srcErrLow': [0, 1] + list(range(1, 8)),
    'srcLock': [0, 1] + list(range(1, 8)),
}


def runScenario(binPath, scenario, check):
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    try:
        run = subprocess.run([binPath, scenario], capture_output=True, text=True, timeout=60,
                             env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
    except subprocess.TimeoutExpired:
        check(False, f"{scenario}: finishes within 60 s")
        return
    output = run.stdout + run.stderr
    before = len(check.failures)
    check(run.returncode == 0 and 'probe done' in output and '[Q_ASSERT]' not in output,
          f"{scenario}: runs to completion with no Q_ASSERT (status {run.returncode})")
    rec = parseRecords(output).get(scenario, {})
    if scenario in DST:
        want = DST[scenario]
        for key in ('taken', 'trans', 'wdata', 'hresp', 'rdata'):
            check(rec.get(key) == want[key], f"{scenario}: {key} is {want[key]} (got {rec.get(key)})")
        if 'lock' in want:
            check(rec.get('takenLock') == want['lock'],
                  f"{scenario}: HMASTLOCK of the taken transfers is {want['lock']} (got {rec.get('takenLock')})")
        takenAt = rec.get('takenAt', [])
        check(not any(t in RESET_EDGES for t in takenAt),
              f"{scenario}: no transfer is taken on an edge in reset (taken at {takenAt})")
        check(rec.get('busyAtFall') == [0],
              f"{scenario}: the dst BFM drives IDLE with hsel, HMASTLOCK and hwdata low one step after the reset "
              f"asserts (got {rec.get('busyAtFall')})")
        sel, lock, trans = rec.get('selInReset', []), rec.get('lockInReset', []), rec.get('transInReset', [])
        check(sel == [0, 0] and lock == [0, 0] and trans == [0, 0],
              f"{scenario}: IDLE with hsel and HMASTLOCK low on both edges in reset "
              f"(hsel {sel}, HMASTLOCK {lock}, HTRANS {trans})")
    else:
        want = SRC[scenario]
        check(rec.get('recv') == want, f"{scenario}: the model receives reads of {want} (got {rec.get('recv')})")
        doneWant = [0] + (list(range(1, 8)) if scenario != 'srcNone' else [])
        check(rec.get('done') == doneWant, f"{scenario}: the HDL completes reads {doneWant} (got {rec.get('done')})")
        check(rec.get('rdata') == [v + 1000 for v in doneWant],
              f"{scenario}: the HDL gets each read's own data (got {rec.get('rdata')})")
        check(rec.get('errs') == [0] * len(doneWant),
              f"{scenario}: no ERROR reaches the HDL (got {rec.get('errs')})")
        doneAt = rec.get('doneAt', [])
        check(not any(t in RESET_EDGES for t in doneAt),
              f"{scenario}: no read completes on an edge in reset (at {doneAt})")
        ready, resp = rec.get('readyInReset', []), rec.get('respInReset', [])
        check(ready[1:] == [1] and resp[1:] == [0],
              f"{scenario}: HREADYOUT high and HRESP low on the second edge in reset "
              f"(HREADYOUT {ready}, HRESP {resp} on the edges in reset)")
        check(rec.get('idleLow') == [],
              f"{scenario}: HREADYOUT is high on every edge out of reset that ends an IDLE's data phase "
              f"(low at {rec.get('idleLow')})")
        if scenario == 'srcLock':
            unlockAt, recvAt = rec.get('unlockAt', []), rec.get('recvAt', [])
            firstAfter = next((t for t in recvAt if t > RESET_EDGES[-1]), None)
            check(any(RESET_AT <= t <= RESET_EDGES[-1] for t in unlockAt) and firstAfter is not None
                  and min(unlockAt) < firstAfter,
                  f"{scenario}: hmastUnlockEvent() fires in reset, before the first transfer after it reaches "
                  f"the model (unlocks at {unlockAt}, first transfer after reset at {firstAfter})")
            check(rec.get('recvLock') == [1] * len(want),
                  f"{scenario}: every transfer reaches the model locked (got {rec.get('recvLock')})")
    check(bfmLines(output, scenario) == [],
          f"{scenario}: logs no BFM contract report (got {bfmLines(output, scenario)})")
    if len(check.failures) != before:
        print(output)


def main():
    check = Checker()
    tmpdir = tempfile.mkdtemp(prefix='a2c_ahb_reset_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"reset probe must build and link: {binPath}")
        else:
            for scenario in list(DST) + list(SRC):
                runScenario(binPath, scenario, check)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    if check.failures:
        print(f"\n  SOME TESTS FAILED ({len(check.failures)})")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")
    sys.exit(0)


if __name__ == '__main__':
    main()
