#!/usr/bin/env python3
"""Multicycle channels move whole bursts of the size the design gives.

The probe checks each case on its own channel:
- fixed: a fixed_size rdy_vld channel moves maxTransferSize bytes per burst,
  rounded up to whole beats. 8, 16, 25 and 32 bytes of 8-byte beats are 1, 2,
  4 and 4 beats. An axi4_stream fixed_size channel counts maxTransferSize in
  beats, so 3 is 3 beats.
- axis: an api_list_size axi4_stream channel behind a dst BFM. A model sends
  bursts of 3, 1, 4 and 2 beats with sendInfo(info, count), TLAST set on each
  burst's last beat. The dst BFM drives TLAST as the model set it. A src BFM
  on the same pins ends each burst at TLAST and hands it to a model that
  queues no sizes and receives each burst whole, in order, with get_context()
  giving its beat count.
- axisBadTlast: as axis, with TLAST forced low on the last beat of the second
  burst on its way to the src BFM. TLAST alone ends a burst on api_list_size,
  so the second and third bursts arrive as one of 5 beats, with no BFM
  report.
- axisModelTlast: as axis, with the model setting TLAST on a middle beat of
  the first burst. The dst BFM's channel stops the run and names the beat.
- fixedBadTlast: a fixed_size channel of 4-beat packets through both BFMs,
  with TLAST forced high on the second beat. The src BFM reports it, and the
  receiving model still gets TLAST on each packet's last beat only.
- axiRd: an api_list_size axi_read channel between two models, one side on the
  cycle API. A slave that sends 3-beat bursts with sendData(data, 3) reaches a
  master that reads beats with receiveDataCycle(), and a slave that sends
  beats with sendDataCycle() reaches a master that reads each burst with
  receiveData(); sendAddr() queues the burst's beat count from arlen. The side
  on the cycle API keeps the burst buffer, so each burst arrives whole and in
  order.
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
#include "rdy_vld_channel.h"
#include "axi4_stream_bfm.h"
#include "axi_read_channel.h"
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
using axHdl = axi4_stream_hdl_if<sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>>;
using axChan = axi4_stream_channel<wordSt, wordSt, wordSt>;
using rdChan = axi_read_channel<wordSt, wordSt>;
using rT = axiReadRespSt<wordSt>;

std::string mode;
const std::vector<int> AXIS_BURSTS = { 3, 1, 4, 2 };

// fixed: one burst per channel, written whole and read a beat at a time.
SC_MODULE( fixedProbe )
{
    std::vector<std::unique_ptr<rdy_vld_channel<wordSt>>> chans;
    sc_vector<rdy_vld_out<wordSt>> outs;
    sc_vector<rdy_vld_in<wordSt>> ins;
    axChan ax;
    axi4_stream_out<wordSt, wordSt, wordSt> axOut;
    axi4_stream_in<wordSt, wordSt, wordSt> axIn;
    std::vector<int> sizes = { 8, 16, 25, 32 };
    SC_HAS_PROCESS( fixedProbe );
    fixedProbe( sc_module_name n ) : sc_module( n ), outs( "outs", 4 ), ins( "ins", 4 ),
        ax( "ax", "tb", BACKPRESSURE_ALLOWED, "fixed_size", 3, "" ), axOut( "axOut" ), axIn( "axIn" )
    {
        for (int i = 0; i < 4; i++) {
            chans.push_back( std::make_unique<rdy_vld_channel<wordSt>>( std::format( "ch{}", i ).c_str(), "tb",
                                                                       BACKPRESSURE_ALLOWED, "fixed_size", sizes[i], "" ) );
            outs[i]( *chans[i] );
            ins[i]( *chans[i] );
            sc_spawn( [this, i] { writer( i ); } );
            sc_spawn( [this, i] { reader( i ); } );
        }
        axOut( ax ); axIn( ax );
        SC_THREAD( axWriter ); SC_THREAD( axReader );
    }
    void writer( int i )
    {
        wordSt *buf = (wordSt *)outs[i]->getWritePtr();
        for (int b = 0; b < (sizes[i] + 7) / 8; b++) { buf[b].w = 10 * i + b; }
        outs[i]->write( buf[0] );
    }
    void reader( int i )
    {
        std::string got;
        wordSt v;
        do {
            ins[i]->readClocked( v );
            got += std::format( "{},", v.w );
        } while (ins[i]->getReadCycle() != 0);
        std::printf( "fixed rdy_vld %d bytes: %s\\n", sizes[i], got.c_str() );
    }
    void axWriter()
    {
        infoT *buf = (infoT *)axOut->getWritePtr();
        for (int b = 0; b < 3; b++) { buf[b] = infoT(); buf[b].tdata.w = 100 + b; buf[b].tlast = b == 2; }
        axOut->sendInfo( buf[0] );
    }
    void axReader()
    {
        std::string got;
        infoT v;
        do {
            axIn->receiveInfoCycle( v );
            got += std::format( "{}{},", v.tdata.w, v.tlast ? "L" : "" );
        } while (!v.tlast);
        std::printf( "fixed axi4_stream 3 beats: %s\\n", got.c_str() );
    }
};

// axis and axisBadTlast: model, dst BFM, pins, src BFM, model.
SC_MODULE( axisProbe )
{
    sc_clock clk;
    sc_signal<bool> rst_n;
    axChan txCh, rxCh;
    axi4_stream_out<wordSt, wordSt, wordSt> txOut;
    axi4_stream_in<wordSt, wordSt, wordSt> rxIn;
    axHdl txPins, rxPins;
    axi4_stream_dst_bfm<wordSt, wordSt, wordSt, sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>> dst;
    axi4_stream_src_bfm<wordSt, wordSt, wordSt, sc_bv<64>, sc_bv<64>, sc_bv<64>, sc_bv<8>, sc_bv<8>> src;
    int pinBeat = 0;
    std::string pinTlast;
    SC_HAS_PROCESS( axisProbe );
    axisProbe( sc_module_name n ) : sc_module( n ), clk( "clk", 10, SC_NS ),
        txCh( "txCh", "tb", BACKPRESSURE_ALLOWED, mode == "fixedBadTlast" ? "fixed_size" : "api_list_size",
              mode == "fixedBadTlast" ? 4 : 8, "" ),
        rxCh( "rxCh", "tb", BACKPRESSURE_ALLOWED, mode == "fixedBadTlast" ? "fixed_size" : "api_list_size",
              mode == "fixedBadTlast" ? 4 : 8, "" ),
        txOut( "txOut" ), rxIn( "rxIn" ), dst( "dst" ), src( "src" )
    {
        txOut( txCh ); dst.if_p( txCh ); dst.hdl_if_p( txPins ); dst.clk( clk ); dst.rst_n( rst_n );
        rxIn( rxCh ); src.if_p( rxCh ); src.hdl_if_p( rxPins ); src.clk( clk ); src.rst_n( rst_n );
        SC_THREAD( resetThread );
        SC_METHOD( wire );
        sensitive << txPins.tvalid << txPins.tdata << txPins.tlast << rxPins.tready;
        SC_METHOD( pins );
        sensitive << clk.posedge_event();
        dont_initialize();
        SC_THREAD( sender ); SC_THREAD( receiver );
    }
    void resetThread() { rst_n = 0; wait( 25, SC_NS ); rst_n = 1; }
    // Beat 3, counting from 0, is the second burst's only beat; beat 1 is a
    // middle beat of the first fixed_size packet.
    void wire()
    {
        rxPins.tvalid = txPins.tvalid.read();
        rxPins.tdata = txPins.tdata.read();
        rxPins.tlast = (txPins.tlast.read() && !(mode == "axisBadTlast" && pinBeat == 3))
                       || (mode == "fixedBadTlast" && pinBeat == 1);
        txPins.tready = rxPins.tready.read();
    }
    void pins()
    {
        if (rst_n && txPins.tvalid && txPins.tready) {
            pinTlast += txPins.tlast ? "1" : "0";
            pinBeat++;
        }
    }
    std::vector<int> bursts() const
    {
        if (mode == "fixedBadTlast") { return { 4, 4 }; }
        return AXIS_BURSTS;
    }
    void sender()
    {
        std::uint64_t next = 0;
        for (int count : bursts()) {
            infoT *buf = (infoT *)txOut->getWritePtr();
            for (int b = 0; b < count; b++) {
                buf[b] = infoT();
                buf[b].tdata.w = next++;
                buf[b].tlast = b == count - 1 || (mode == "axisModelTlast" && next == 2);
            }
            if (mode == "fixedBadTlast") {
                txOut->sendInfo( buf[0] );
            } else {
                txOut->sendInfo( buf[0], count );
            }
        }
    }
    void receiver()
    {
        std::string got, contexts;
        const std::size_t packets = mode == "axisBadTlast" ? 3 : bursts().size();
        for (std::size_t k = 0; k < packets; k++) {
            infoT h;
            rxIn->receiveInfo( h );
            const infoT *buf = (const infoT *)rxIn->getReadPtr();
            got += "[";
            for (std::uint32_t b = 0; b < rxIn->getReceiveBeatCount(); b++) {
                got += std::format( "{}{},", buf[b].tdata.w, buf[b].tlast ? "L" : "" );
            }
            got += "]";
            if (mode != "fixedBadTlast") { contexts += std::format( "{},", rxIn->get_context() ); }
        }
        std::printf( "axis contexts %s\\n", contexts.c_str() );
        wait( 50, SC_NS );
        std::printf( "axis received %s\\n", got.c_str() );
        std::printf( "axis pin tlast %s\\n", pinTlast.c_str() );
        sc_stop();
    }
};

// axiRd: one side of each channel on the cycle API.
SC_MODULE( axiRdProbe )
{
    rdChan chA, chB;
    axi_read_out<wordSt, wordSt> mA, mB;
    axi_read_in<wordSt, wordSt> sA, sB;
    SC_HAS_PROCESS( axiRdProbe );
    axiRdProbe( sc_module_name n ) : sc_module( n ),
        chA( "chA", "tb", "api_list_size", 4, "" ), chB( "chB", "tb", "api_list_size", 4, "" ),
        mA( "mA" ), mB( "mB" ), sA( "sA" ), sB( "sB" )
    {
        mA( chA ); sA( chA ); mB( chB ); sB( chB );
        SC_THREAD( masterCycle ); SC_THREAD( slaveBurst ); SC_THREAD( masterBurst ); SC_THREAD( slaveCycle );
    }
    void end_of_elaboration() override
    {
        mA->setCycleTransaction( PORTTYPE_OUT );
        sB->setCycleTransaction( PORTTYPE_IN );
    }
    static axiReadAddressSt<wordSt> ar( int k )
    {
        axiReadAddressSt<wordSt> a;
        a.arid = 0; a.araddr.w = 0x100 * k; a.arlen = 2; a.arsize = 3; a.arburst = AXIBURST_INCR;
        return a;
    }
    void masterCycle()
    {
        std::string got;
        for (int k = 0; k < 2; k++) {
            mA->sendAddr( ar( k ), std::nullopt );
            for (int b = 0; b < 3; b++) {
                rT r;
                mA->receiveDataCycle( r );
                got += std::format( "{}{},", r.rdata.w, r.rlast ? "L" : "" );
            }
        }
        std::printf( "axiRd cycle master %s\\n", got.c_str() );
    }
    void slaveBurst()
    {
        for (int k = 0; k < 2; k++) {
            axiReadAddressSt<wordSt> a;
            sA->receiveAddr( a );
            rT *buf = (rT *)sA->getWritePtr();
            for (int b = 0; b < 3; b++) { buf[b] = rT(); buf[b].rid = 0; buf[b].rdata.w = a.araddr.w + b; buf[b].rlast = b == 2; }
            sA->sendData( buf[0], 3 );
        }
    }
    void masterBurst()
    {
        std::string got;
        for (int k = 0; k < 2; k++) {
            mB->sendAddr( ar( k ), std::nullopt );
            rT r;
            mB->receiveData( r );
            const rT *buf = (const rT *)mB->getReadPtr();
            for (int b = 0; b < 3; b++) { got += std::format( "{}{},", buf[b].rdata.w, buf[b].rlast ? "L" : "" ); }
        }
        std::printf( "axiRd burst master %s\\n", got.c_str() );
        wait( 10, SC_NS );
        sc_stop();
    }
    void slaveCycle()
    {
        while (true) {
            axiReadAddressSt<wordSt> a;
            sB->receiveAddr( a );
            for (int b = 0; b < 3; b++) {
                rT r;
                r.rid = 0; r.rdata.w = a.araddr.w + b; r.rlast = b == 2;
                sB->sendDataCycle( r );
            }
        }
    }
};

int sc_main( int, char *argv[] )
{
    mode = argv[1];
    logging::GetInstance().setDefaultVerbosity( VERBOSITY_MEDIUM );
    std::unique_ptr<sc_module> top;
    if (mode == "fixed") {
        top = std::make_unique<fixedProbe>( "p" );
    } else if (mode == "axiRd") {
        top = std::make_unique<axiRdProbe>( "p" );
    } else {
        top = std::make_unique<axisProbe>( "p" );
    }
    sc_start( 10, SC_US );
    std::printf( "probe done\\n" );
    return errorCode::getExitCode() > 0 ? 1 : 0;
}
"""

FAILURES = []


def check(condition, message):
    print(f"  {'PASS' if condition else 'FAIL'}: {message}")
    if not condition:
        FAILURES.append(message)


def line(output, prefix):
    found = re.search(rf'^{re.escape(prefix)} (.*)$', output, re.M)
    return found.group(1) if found else None


def main():
    scLibdir = os.environ.get('SYSTEMC_LIBDIR', '')
    tmpdir = tempfile.mkdtemp(prefix='a2c_multicycle_bursts_')
    try:
        binPath = buildProbe(tmpdir, PROBE_SRC)
        if not os.path.isfile(binPath):
            check(False, f"the probe builds and links: {binPath}")
            return
        runs = {}
        for mode in ['fixed', 'axis', 'axisBadTlast', 'axisModelTlast', 'fixedBadTlast', 'axiRd']:
            run = subprocess.run([binPath, mode], capture_output=True, text=True, timeout=60,
                                 env=dict(os.environ, LD_LIBRARY_PATH=scLibdir))
            runs[mode] = (run.returncode, run.stdout + run.stderr)

        status, out = runs['fixed']
        print("\n[fixed] a fixed_size burst is maxTransferSize, rounded up to whole beats")
        check(status == 0 and 'probe done' in out, f"the fixed probe runs clean (status {status})\n{out}")
        for size, beats in [(8, '0,'), (16, '10,11,'), (25, '20,21,22,23,'), (32, '30,31,32,33,')]:
            check(line(out, f'fixed rdy_vld {size} bytes:') == beats,
                  f"rdy_vld {size} bytes of 8-byte beats is {beats.count(',')} beat(s) "
                  f"(got {line(out, f'fixed rdy_vld {size} bytes:')})")
        check(line(out, 'fixed axi4_stream 3 beats:') == '100,101,102L,',
              f"axi4_stream maxTransferSize 3 is 3 beats, TLAST on the last "
              f"(got {line(out, 'fixed axi4_stream 3 beats:')})")

        status, out = runs['axis']
        print("\n[axis] api_list_size bursts through both axi4_stream BFMs")
        check(status == 0 and 'probe done' in out, f"the axis probe runs clean (status {status})\n{out}")
        check(line(out, 'axis received') == '[0,1,2L,][3L,][4,5,6,7L,][8,9L,]',
              f"the receiving model gets each burst whole and in order, sized by TLAST "
              f"(got {line(out, 'axis received')})")
        check(line(out, 'axis contexts') == '3,1,4,2,',
              f"get_context() gives each burst's beat count (got {line(out, 'axis contexts')})")
        check(line(out, 'axis pin tlast') == '0011000101',
              f"TLAST is high on each burst's last beat and low on the others (got {line(out, 'axis pin tlast')})")
        check('TLAST' not in out.replace('axis pin tlast', ''), "the src BFM reports no TLAST break")

        status, out = runs['axisBadTlast']
        print("\n[axisBadTlast] TLAST low on a burst's last beat: TLAST alone ends a burst")
        check(status == 0 and 'probe done' in out, f"the probe runs clean (status {status})\n{out}")
        check(line(out, 'axis received') == '[0,1,2L,][3,4,5,6,7L,][8,9L,]',
              f"the second and third bursts arrive as one (got {line(out, 'axis received')})")

        status, out = runs['axisModelTlast']
        print("\n[axisModelTlast] a model sets TLAST on a middle beat")
        check(status != 0 and re.search(r'^\[Q_ASSERT\]\[p\.txCh\] the writer set TLAST 1 on a middle beat of a burst; '
                                        r'TLAST must be 1 on the last beat and 0 on the others', out, re.M),
              f"the dst BFM's channel stops the run and names the beat (status {status})\n{out}")

        status, out = runs['fixedBadTlast']
        print("\n[fixedBadTlast] fixed_size: TLAST high on a middle beat")
        check(status != 0 and re.search(r'^p\.src:HDL drove TLAST off the end of a burst at [\d.]+ ns, '
                                        r'TLAST 1 on a middle beat$', out, re.M),
              f"the src BFM fails the run and names the beat (status {status})\n{out}")
        check(line(out, 'axis received') == '[0,1,2,3L,][4,5,6,7L,]',
              f"the model gets TLAST on each packet's last beat only (got {line(out, 'axis received')})")

        status, out = runs['axiRd']
        print("\n[axiRd] one side on the cycle API keeps the burst buffer")
        check(status == 0 and 'probe done' in out, f"the axiRd probe runs clean (status {status})\n{out}")
        check(line(out, 'axiRd cycle master') == '0,1,2L,256,257,258L,',
              f"sendData(data, 3) reaches receiveDataCycle() as 3 beats, RLAST on the last "
              f"(got {line(out, 'axiRd cycle master')})")
        check(line(out, 'axiRd burst master') == '0,1,2L,256,257,258L,',
              f"sendDataCycle() beats reach receiveData() as one 3-beat burst "
              f"(got {line(out, 'axiRd burst master')})")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    if FAILURES:
        print(f"\n{len(FAILURES)} check(s) failed")
        sys.exit(1)
    print("\n  ALL TESTS PASSED!")


if __name__ == '__main__':
    main()
