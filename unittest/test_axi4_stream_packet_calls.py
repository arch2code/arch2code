#!/usr/bin/env python3
"""A model written for one axi4_stream beat per call stops on a multicycle channel.

On a channel with multiCycleMode, sendInfo() sends one whole packet whose
beats the sender wrote through getWritePtr(), and receiveInfo() receives one
whole packet whose beats sit behind getReadPtr(). On a channel without
multiCycleMode each call moves one beat, so a model written that way, moved
onto a multicycle channel, would send stale buffer contents or drop every
beat after a packet's first. The channel stops the run instead.

Each mode is one model sender and one model receiver on their own channel:
- sendOld: a fixed_size sender calls sendInfo() once per beat and never
  getWritePtr(). The run stops at the first send.
- rcvOld: a fixed_size receiver calls receiveInfo() once per beat and never
  getReadPtr(). The run stops at the second receive, which names the 4 beats
  of the first packet.
- sendTagOld: an api_list_tracker sender calls sendInfo(info), which carries
  no tag. The run stops at the first send.
- rcvTagOld: an api_list_tracker receiver calls receiveInfo() once per beat
  and never get_context(). The run stops at the second receive.
- goodFixed, goodList, goodTag: a packet sender and receiver on fixed_size,
  api_list_size and api_list_tracker run clean and move every beat. The
  api_list_size receiver skips getReadPtr() on a 1-beat packet, whose one
  beat receiveInfo() gave.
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
#include "tracker.h"
#include "axi4_stream_channel.h"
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
    std::string prt( bool = false ) const { return std::format( "0x{:x}", w ); }
    bool operator==( const wordSt& o ) const { return w == o.w; }
};

using infoT = axi4StreamInfoSt<wordSt, wordSt, wordSt>;
using axChan = axi4_stream_channel<wordSt, wordSt, wordSt>;

std::string mode;

std::shared_ptr<trackerBase> tags() { return trackerCollection::GetInstance().getTracker( "tagT" ); }

infoT beat( std::uint64_t k, bool last )
{
    infoT b;
    b.tdata.w = k;
    b.tlast = last;
    return b;
}

SC_MODULE( probe )
{
    axChan ch;
    axi4_stream_out<wordSt, wordSt, wordSt> out;
    axi4_stream_in<wordSt, wordSt, wordSt> in;
    SC_HAS_PROCESS( probe );
    probe( sc_module_name n, const char *channelMode ) : sc_module( n ),
        ch( "ch", "tb", BACKPRESSURE_ALLOWED, channelMode, 4, std::string( channelMode ) == "api_list_tracker" ? "tagT" : "" ),
        out( "out" ), in( "in" )
    {
        out( ch ); in( ch );
        SC_THREAD( sender ); SC_THREAD( receiver );
    }
    bool fixed() const { return mode == "sendOld" || mode == "rcvOld" || mode == "goodFixed"; }
    bool tagged() const { return mode == "sendTagOld" || mode == "rcvTagOld" || mode == "goodTag"; }
    std::vector<int> bursts() const { return fixed() ? std::vector<int>{ 4, 4, 4 } : std::vector<int>{ 3, 1, 4, 2 }; }
    void sender()
    {
        std::uint64_t k = 0;
        int t = 0;
        for (int count : bursts()) {
            if (mode == "sendOld" || mode == "sendTagOld") {
                for (int b = 0; b < count; b++, k++) { out->sendInfo( beat( k, b == count - 1 ) ); }
                continue;
            }
            if (tagged()) {
                tags()->autoAlloc( t, std::format( "p{}", t ) );
                tags()->setLen( t, count * sizeof(infoT) );
                infoT *buf = (infoT *)tags()->getBackdoorPtr( t );
                for (int b = 0; b < count; b++, k++) { buf[b] = beat( k, b == count - 1 ); }
                out->sendInfo( buf[0], t++ );
                continue;
            }
            infoT *buf = (infoT *)out->getWritePtr();
            for (int b = 0; b < count; b++, k++) { buf[b] = beat( k, b == count - 1 ); }
            if (fixed()) {
                out->sendInfo( buf[0] );
            } else {
                out->sendInfo( buf[0], count );
            }
        }
    }
    void receiver()
    {
        std::string got;
        if (mode == "sendOld" || mode == "sendTagOld") {
            for (std::size_t p = 0; p < bursts().size(); p++) {
                infoT h;
                in->receiveInfo( h );
                got += "[";
                if (tagged()) {
                    const int t = in->get_context();
                    const infoT *buf = (const infoT *)tags()->getBackdoorPtr( t );
                    for (std::uint64_t b = 0; b < tags()->getLen( t ) / sizeof(infoT); b++) { got += std::format( "{},", buf[b].tdata.w ); }
                } else {
                    const infoT *buf = (const infoT *)in->getReadPtr();
                    for (std::uint32_t b = 0; b < in->getReceiveBeatCount(); b++) { got += std::format( "{},", buf[b].tdata.w ); }
                }
                got += "]";
            }
        } else if (mode == "rcvOld" || mode == "rcvTagOld") {
            int beats = 0;
            for (int count : bursts()) { beats += count; }
            for (int b = 0; b < beats; b++) {
                infoT h;
                in->receiveInfo( h );
                std::printf( "beat %llu\\n", (unsigned long long)h.tdata.w );
            }
        } else {
            for (std::size_t p = 0; p < bursts().size(); p++) {
                infoT h;
                in->receiveInfo( h );
                got += "[";
                if (tagged()) {
                    const int t = in->get_context();
                    const infoT *buf = (const infoT *)tags()->getBackdoorPtr( t );
                    for (std::uint64_t b = 0; b < tags()->getLen( t ) / sizeof(infoT); b++) {
                        got += std::format( "{}{},", buf[b].tdata.w, buf[b].tlast ? "L" : "" );
                    }
                    tags()->autoDealloc( t );
                } else if (in->getReceiveBeatCount() == 1) {
                    got += std::format( "{}{},", h.tdata.w, h.tlast ? "L" : "" );
                } else {
                    const infoT *buf = (const infoT *)in->getReadPtr();
                    for (std::uint32_t b = 0; b < in->getReceiveBeatCount(); b++) {
                        got += std::format( "{}{},", buf[b].tdata.w, buf[b].tlast ? "L" : "" );
                    }
                }
                got += "]";
            }
        }
        std::printf( "received %s\\n", got.c_str() );
        sc_stop();
    }
};

int sc_main( int, char *argv[] )
{
    mode = argv[1];
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    trackerCollection::GetInstance().addTracker( "tagT",
        std::make_shared<tracker<simpleString>>( 8, "tagT", "T#", [](int tag) { return std::format( " tag:{}", tag ); },
                                                 4 * sizeof(infoT) ) );
    const bool tagged = mode == "sendTagOld" || mode == "rcvTagOld" || mode == "goodTag";
    const bool fixed = mode == "sendOld" || mode == "rcvOld" || mode == "goodFixed";
    probe p( "p", tagged ? "api_list_tracker" : fixed ? "fixed_size" : "api_list_size" );
    sc_start( 10, SC_US );
    std::printf( "probe done\\n" );
    return errorCode::getExitCode() > 0 ? 1 : 0;
}
"""

WAYS_OUT_SEND = ("or call setCycleTransaction(PORTTYPE_OUT) and send one beat at a time with sendInfoCycle(), TLAST "
                 "on the last; or remove multiCycleMode from the interface to move one beat per sendInfo()")
WAYS_OUT_RCV = ("or call setCycleTransaction(PORTTYPE_IN) and read one beat at a time with receiveInfoCycle(); or "
                "remove multiCycleMode from the interface to move one beat per receiveInfo()")

STOPS = {
    'sendOld': ("[Q_ASSERT][p.ch] on a channel with multiCycleMode, sendInfo() sends one whole packet from the "
                "getWritePtr() buffer, and getWritePtr() was not called since the last packet, so the packet would "
                "carry stale beats. Fill getWritePtr() with each packet and send it with one sendInfo(); "
                + WAYS_OUT_SEND),
    'rcvOld': ("[Q_ASSERT][p.ch] on a channel with multiCycleMode, receiveInfo() receives one whole packet and gives "
               "its first beat, and the previous packet's 4 beats were not read: getReadPtr() was not called for "
               "it. Read each packet's beats through getReadPtr() and getReceiveBeatCount(); " + WAYS_OUT_RCV),
    'sendTagOld': ("[Q_ASSERT][p.ch] on an api_list_tracker channel, sendInfo(info) has no tracker tag for the "
                   "packet. Send each whole packet with sendInfo(first, tag) from the tag's tracker buffer; "
                   + WAYS_OUT_SEND),
    'rcvTagOld': ("[Q_ASSERT][p.ch] on a channel with multiCycleMode, receiveInfo() receives one whole packet and "
                  "gives its first beat, and the previous packet's 3 beats were not read: get_context() was not "
                  "called for it. Read each packet's beats from the tracker tag that get_context() gives; "
                  + WAYS_OUT_RCV),
}

GOOD = {
    'goodFixed': '[0,1,2,3L,][4,5,6,7L,][8,9,10,11L,]',
    'goodList': '[0,1,2L,][3L,][4,5,6,7L,][8,9L,]',
    'goodTag': '[0,1,2L,][3L,][4,5,6,7L,][8,9L,]',
}

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def main():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_axi4_stream_packet_calls_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"the probe builds and links: {binPath}")
            sys.exit(1)
        for mode in list(STOPS) + list(GOOD):
            run = subprocess.run([binPath, mode], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
            out = run.stdout + run.stderr
            if mode in STOPS:
                print(f"\n[{mode}] a call written for one beat stops the run")
                check(run.returncode != 0 and STOPS[mode] in out and 'received' not in out,
                      f"the channel stops the run and names the three ways forward (status {run.returncode})\n{out}")
                if mode.startswith('rcv'):
                    beats = re.findall(r'^beat (\d+)$', out, re.M)
                    check(beats == ['0'], f"the receiver got the first packet's first beat, then the run stopped "
                                          f"(got beats {beats})")
            else:
                print(f"\n[{mode}] a packet sender and receiver")
                got = re.search(r'^received (.*)$', out, re.M)
                check(run.returncode == 0 and 'Q_ASSERT' not in out and got and got.group(1) == GOOD[mode],
                      f"every packet arrives whole and in order, {GOOD[mode]} (status {run.returncode})\n{out}")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    if FAILURES:
        print(f"\n{len(FAILURES)} check(s) failed")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")


if __name__ == '__main__':
    main()
