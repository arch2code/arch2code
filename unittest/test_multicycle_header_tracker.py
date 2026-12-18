#!/usr/bin/env python3
"""A header_tracker rdy_vld channel moves each burst its first beat's tag names.

The beat structure has a tracker field, so getStructValue() gives the tag and
getValueType() the tracker's name, as the generator writes a structure with a
generator: tracker(tagT) field. The channel is built as generated code builds
it for trackerType: tagT, and in the noType runs as it builds it with no
trackerType, where the channel takes the tracker from the beat's tracker
field. A writer sends bursts of 3, 1, 4 and 2 beats of 8
bytes in tags 0 to 3, each tag's length set with setLen(). Beat b of burst k
carries 10*k+b and tag k. The reader prints each burst as [bytes:data,...],
taking the size from the tag's length. Each run pairs one writer with one
reader:
- TT: write(first) to read(first) and the tag's backdoor buffer.
- TTa: write(first, tag) to read(first).
- CT: writeClocked() per beat to read(first).
- TC: write(first) to readClocked() per beat.
- BFM: write(first), a dst BFM, the pins, a src BFM, then read(first).
- TT and BFM again, with no trackerType.
"""

import os
import shutil
import subprocess
import sys
import tempfile

from test_watchdog_no_terminator import buildProbe

PROBE_SRC = """
#include "systemc.h"
#include "logging.h"
#include "tracker.h"
#include "rdy_vld_channel.h"
#include "rdy_vld_bfm.h"
#include <cstdint>
#include <cstdio>
#include <format>
#include <string>
#include <vector>

std::string mode;
std::string trackerName;
const std::vector<int> BURSTS = { 3, 1, 4, 2 };

struct tagSt {
    std::uint32_t tag = 0;
    std::uint32_t w = 0;
    static constexpr std::uint16_t _bitWidth = 64;
    static constexpr std::uint16_t _byteWidth = 8;
    typedef std::uint64_t _packedSt;
    static const char* getValueType() { return "tagT"; }
    std::uint64_t getStructValue() const { return tag; }
    void pack( _packedSt& v ) const { v = (std::uint64_t(tag) << 32) | w; }
    void unpack( const _packedSt& v ) { tag = v >> 32; w = v & 0xffffffff; }
    sc_bv<64> sc_pack() const { sc_bv<64> p; p = (std::uint64_t(tag) << 32) | w; return p; }
    void sc_unpack( sc_bv<64> p ) { std::uint64_t v = p.to_uint64(); tag = v >> 32; w = v & 0xffffffff; }
    std::string prt( bool = false ) const { return std::format( "tag {} w {}", tag, w ); }
    bool operator==( const tagSt& o ) const { return tag == o.tag && w == o.w; }
};

std::shared_ptr<trackerBase> tags() { return trackerCollection::GetInstance().getTracker( "tagT" ); }

SC_MODULE( probe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    rdy_vld_channel<tagSt> txCh, rxCh;
    rdy_vld_out<tagSt> out;
    rdy_vld_in<tagSt> in;
    rdy_vld_hdl_if<sc_bv<64>> txPins, rxPins;
    std::unique_ptr<rdy_vld_dst_bfm<tagSt, sc_bv<64>>> dst;
    std::unique_ptr<rdy_vld_src_bfm<tagSt, sc_bv<64>>> src;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n ) : sc_module( n ), clk( "clk", 10, SC_NS ),
        txCh( "txCh", "tb", BACKPRESSURE_ALLOWED, "header_tracker", 32, trackerName ),
        rxCh( "rxCh", "tb", BACKPRESSURE_ALLOWED, "header_tracker", 32, trackerName ),
        out( "out" ), in( "in" )
    {
        out( txCh );
        if (mode == "BFM") {
            dst = std::make_unique<rdy_vld_dst_bfm<tagSt, sc_bv<64>>>( "dst" );
            src = std::make_unique<rdy_vld_src_bfm<tagSt, sc_bv<64>>>( "src" );
            dst->if_p( txCh ); dst->hdl_if_p( txPins ); dst->clk( clk ); dst->rst_n( rst_n );
            in( rxCh ); src->if_p( rxCh ); src->hdl_if_p( rxPins ); src->clk( clk ); src->rst_n( rst_n );
            SC_METHOD( wire );
            sensitive << txPins.vld << txPins.data << rxPins.rdy;
        } else {
            in( txCh );
        }
        SC_THREAD( resetThread );
        SC_THREAD( writer ); SC_THREAD( reader );
    }
    void resetThread() { rst_n = 0; wait( 25, SC_NS ); rst_n = 1; }
    void wire()
    {
        rxPins.vld = txPins.vld.read();
        rxPins.data = txPins.data.read();
        txPins.rdy = rxPins.rdy.read();
    }
    tagSt beat( int k, int b )
    {
        tagSt v;
        v.tag = k;
        v.w = 10 * k + b;
        return v;
    }
    void writer()
    {
        for (int k = 0; k < (int)BURSTS.size(); k++) {
            tags()->autoAlloc( k, "probe", 2 );
            tags()->setLen( k, BURSTS[k] * 8 );
            if (mode == "CT") {
                for (int b = 0; b < BURSTS[k]; b++) { out->writeClocked( beat( k, b ) ); }
                continue;
            }
            tagSt *buf = (tagSt *)tags()->getBackdoorPtr( k );
            for (int b = 0; b < BURSTS[k]; b++) { buf[b] = beat( k, b ); }
            if (mode == "TTa") {
                out->write( buf[0], k );
            } else {
                out->write( buf[0] );
            }
        }
    }
    void reader()
    {
        std::string got;
        for (int k = 0; k < (int)BURSTS.size(); k++) {
            got += "[";
            if (mode == "TC") {
                tagSt v;
                std::string beats;
                int n = 0;
                do {
                    in->readClocked( v );
                    beats += std::format( "{},", v.w );
                    n++;
                } while (in->getReadCycle() != 0);
                got += std::format( "{}:{}", n * 8, beats );
            } else {
                tagSt h;
                in->read( h );
                const tagSt *buf = (const tagSt *)tags()->getBackdoorPtr( h.tag );
                const std::uint32_t size = tags()->getLen( h.tag );
                got += std::format( "{}:", size );
                for (std::uint32_t b = 0; b < (size + 7) / 8; b++) { got += std::format( "{},", buf[b].w ); }
            }
            got += "]";
        }
        std::printf( "received %s\\n", got.c_str() );
        wait( 50, SC_NS );
        sc_stop();
    }
};

int sc_main( int, char *argv[] )
{
    mode = argv[1];
    trackerName = argv[2];
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    trackerCollection::GetInstance().addTracker( "tagT",
        std::make_shared<tracker<simpleString>>( 8, "tagT", "T#", [](int tag) { return std::format( " tag:{}", tag ); }, 64 ) );
    probe p( "p" );
    sc_start( 10, SC_US );
    std::printf( "probe done\\n" );
    return errorCode::getExitCode() > 0 ? 1 : 0;
}
"""

EXPECTED = '[24:0,1,2,][8:10,][32:20,21,22,23,][16:30,31,]'

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def main():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_multicycle_header_tracker_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"the probe builds and links: {binPath}")
            sys.exit(1)
        typed = 'tracker:tagT'
        for mode, tracker, label in [('TT', typed, 'write(first) to read(first)'),
                                     ('TTa', typed, 'write(first, tag) to read(first)'),
                                     ('CT', typed, 'writeClocked() to read(first)'),
                                     ('TC', typed, 'write(first) to readClocked()'),
                                     ('BFM', typed, 'a model through both BFMs to a model'),
                                     ('TT', '', 'write(first) to read(first), no trackerType'),
                                     ('BFM', '', 'a model through both BFMs to a model, no trackerType')]:
            run = subprocess.run([binPath, mode, tracker], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
            out = run.stdout + run.stderr
            got = next((l[len('received '):] for l in out.splitlines() if l.startswith('received ')), None)
            print(f"\n[{mode}] {label}")
            check(run.returncode == 0 and 'probe done' in out, f"the probe runs clean (status {run.returncode})\n{out}")
            check(got == EXPECTED, f"each burst arrives whole, in order, sized by its tag (got {got})")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    if FAILURES:
        print(f"\n{len(FAILURES)} check(s) failed")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")


if __name__ == '__main__':
    main()
