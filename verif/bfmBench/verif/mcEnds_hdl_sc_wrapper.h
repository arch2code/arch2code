#ifndef MCENDS_HDL_SC_WRAPPER_H_
#define MCENDS_HDL_SC_WRAPPER_H_

// GENERATED_CODE_PARAM --block=mcEnds
// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=preamble
#include "systemc.h"
#include "blockBase.h"
import bfmBench_mcEnds.base;

// A non-templated wrapper names its RTL top concretely, so it includes the
// simulator's DUT header directly.
#if defined(VCS_DUT)
#include "mcEnds_hdl_sv_wrapper.h"
#elif defined(XCELIUM_DUT)
#include "mcEnds_hdl_sv_wrapper_xcelium.h"
#elif defined(QUESTA_DUT)
#include "mcEnds_hdl_sv_wrapper_questa.h"
#else
#include "VmcEnds_hdl_sv_wrapper.h"
#endif
// GENERATED_CODE_END

// GENERATED_CODE_BEGIN --template=module_hdl_sc_wrapper --section=hdl_sc_wrapper_class

#ifdef VERILATOR
#include "verilated_vcd_c.h"
#endif
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;
import bfmBench_multicycle;
using namespace bfmBench_multicycle_ns;
import bfmBench_axiTypes;
using namespace bfmBench_axiTypes_ns;
#include "axi4_stream_bfm.h"
#include "axi_read_bfm.h"
#include "axi_write_bfm.h"
#include "push_ack_bfm.h"
#include "rdy_vld_bfm.h"

#include "socketSync.h"
// clock_step() and toggle_clock() run the BFMs' falling-edge callbacks
// (bfmDirectFall), also in a wrapper with no BFM header.
#include "bfmClockEdge.h"
// Time-0 levels of the generated clocks and resets. The 4-state simulators
// start the clocks low with the resets asserted, so no flop sees a clock edge
// at time 0 while its reset is X; Verilator keeps a rising clock edge and a
// reset negedge at time 0, which its 2-state flops need to be reset then.
#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#define A2C_HDL_CLOCK_START false
#define A2C_HDL_RESET_BORN false
#else
#define A2C_HDL_CLOCK_START true
#define A2C_HDL_RESET_BORN true
#endif
class mcEnds_hdl_sc_wrapper: public sc_module, public blockBase, public mcEndsBase {

public:

#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
    mcEnds_hdl_sv_wrapper *dut_hdl;
#else
    VmcEnds_hdl_sv_wrapper *dut_hdl;
#endif

    a2c_clock_signal clk;

    rdy_vld_src_bfm<pay64St, sc_bv<64>> outRL_bfm_inst;
    rdy_vld_src_bfm<pay64St, sc_bv<64>> outRK_bfm_inst;
    axi4_stream_src_bfm<pay64St, mcIdSt, mcDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, bool> outSF_bfm_inst;
    axi4_stream_src_bfm<pay64St, mcIdSt, mcDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, bool> outSL_bfm_inst;
    axi4_stream_src_bfm<pay64St, mcIdSt, mcDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, bool> outSK_bfm_inst;
    rdy_vld_dst_bfm<pay64St, sc_bv<64>> inRL_bfm_inst;
    rdy_vld_dst_bfm<pay64St, sc_bv<64>> inRK_bfm_inst;
    axi4_stream_dst_bfm<pay64St, mcIdSt, mcDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, bool> inSF_bfm_inst;
    axi4_stream_dst_bfm<pay64St, mcIdSt, mcDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, bool> inSL_bfm_inst;
    axi4_stream_dst_bfm<pay64St, mcIdSt, mcDestSt, sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>, bool> inSK_bfm_inst;
    axi_read_src_bfm<axiAddrASt, axiDataASt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>> outAF_bfm_inst;
    axi_read_src_bfm<axiAddrASt, axiDataASt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>> outAL_bfm_inst;
    axi_write_src_bfm<axiAddrASt, axiDataASt, axiStrbASt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>> outWF_bfm_inst;
    axi_write_src_bfm<axiAddrASt, axiDataASt, axiStrbASt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>> outWL_bfm_inst;
    axi_read_dst_bfm<axiAddrASt, axiDataASt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>> inAF_bfm_inst;
    axi_read_dst_bfm<axiAddrASt, axiDataASt, sc_bv<32>, sc_bv<32>, bool, bool, sc_bv<4>> inAL_bfm_inst;
    axi_write_dst_bfm<axiAddrASt, axiDataASt, axiStrbASt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>> inWF_bfm_inst;
    axi_write_dst_bfm<axiAddrASt, axiDataASt, axiStrbASt, sc_bv<32>, sc_bv<32>, sc_bv<4>, bool, bool, bool, sc_bv<4>> inWL_bfm_inst;
    push_ack_src_bfm<doneSt, sc_bv<2>> sndDone_bfm_inst;
    push_ack_src_bfm<doneSt, sc_bv<2>> rcvDone_bfm_inst;

    SC_HAS_PROCESS (mcEnds_hdl_sc_wrapper);

    mcEnds_hdl_sc_wrapper(sc_module_name modulename, const char *variant, blockBaseMode bbMode) :
        sc_module(modulename),
        blockBase("mcEnds_hdl_sc_wrapper", name(), bbMode),
        mcEndsBase(name(), variant),
        clk("clk"),
        outRL_bfm_inst("outRL_bfm_inst"),
        outRK_bfm_inst("outRK_bfm_inst"),
        outSF_bfm_inst("outSF_bfm_inst"),
        outSL_bfm_inst("outSL_bfm_inst"),
        outSK_bfm_inst("outSK_bfm_inst"),
        inRL_bfm_inst("inRL_bfm_inst"),
        inRK_bfm_inst("inRK_bfm_inst"),
        inSF_bfm_inst("inSF_bfm_inst"),
        inSL_bfm_inst("inSL_bfm_inst"),
        inSK_bfm_inst("inSK_bfm_inst"),
        outAF_bfm_inst("outAF_bfm_inst"),
        outAL_bfm_inst("outAL_bfm_inst"),
        outWF_bfm_inst("outWF_bfm_inst"),
        outWL_bfm_inst("outWL_bfm_inst"),
        inAF_bfm_inst("inAF_bfm_inst"),
        inAL_bfm_inst("inAL_bfm_inst"),
        inWF_bfm_inst("inWF_bfm_inst"),
        inWL_bfm_inst("inWL_bfm_inst"),
        sndDone_bfm_inst("sndDone_bfm_inst"),
        rcvDone_bfm_inst("rcvDone_bfm_inst"),
        rst_n("rst_n", A2C_HDL_RESET_BORN),
        clk_half_(sc_time(10, SC_NS) / 2)
    {
#if defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
        dut_hdl = new mcEnds_hdl_sv_wrapper("dut_hdl");
#else
        dut_hdl = new VmcEnds_hdl_sv_wrapper("dut_hdl");
#endif

        dut_hdl->outRL_vld(outRL_hdl_inst.vld);
        dut_hdl->outRL_data(outRL_hdl_inst.data);
        dut_hdl->outRL_rdy(outRL_hdl_inst.rdy);
        dut_hdl->outRK_vld(outRK_hdl_inst.vld);
        dut_hdl->outRK_data(outRK_hdl_inst.data);
        dut_hdl->outRK_rdy(outRK_hdl_inst.rdy);
        dut_hdl->outSF_tvalid(outSF_hdl_inst.tvalid);
        dut_hdl->outSF_tready(outSF_hdl_inst.tready);
        dut_hdl->outSF_tdata(outSF_hdl_inst.tdata);
        dut_hdl->outSF_tstrb(outSF_hdl_inst.tstrb);
        dut_hdl->outSF_tkeep(outSF_hdl_inst.tkeep);
        dut_hdl->outSF_tlast(outSF_hdl_inst.tlast);
        dut_hdl->outSF_tid(outSF_hdl_inst.tid);
        dut_hdl->outSF_tdest(outSF_hdl_inst.tdest);
        dut_hdl->outSF_tuser(outSF_hdl_inst.tuser);
        dut_hdl->outSL_tvalid(outSL_hdl_inst.tvalid);
        dut_hdl->outSL_tready(outSL_hdl_inst.tready);
        dut_hdl->outSL_tdata(outSL_hdl_inst.tdata);
        dut_hdl->outSL_tstrb(outSL_hdl_inst.tstrb);
        dut_hdl->outSL_tkeep(outSL_hdl_inst.tkeep);
        dut_hdl->outSL_tlast(outSL_hdl_inst.tlast);
        dut_hdl->outSL_tid(outSL_hdl_inst.tid);
        dut_hdl->outSL_tdest(outSL_hdl_inst.tdest);
        dut_hdl->outSL_tuser(outSL_hdl_inst.tuser);
        dut_hdl->outSK_tvalid(outSK_hdl_inst.tvalid);
        dut_hdl->outSK_tready(outSK_hdl_inst.tready);
        dut_hdl->outSK_tdata(outSK_hdl_inst.tdata);
        dut_hdl->outSK_tstrb(outSK_hdl_inst.tstrb);
        dut_hdl->outSK_tkeep(outSK_hdl_inst.tkeep);
        dut_hdl->outSK_tlast(outSK_hdl_inst.tlast);
        dut_hdl->outSK_tid(outSK_hdl_inst.tid);
        dut_hdl->outSK_tdest(outSK_hdl_inst.tdest);
        dut_hdl->outSK_tuser(outSK_hdl_inst.tuser);
        dut_hdl->inRL_vld(inRL_hdl_inst.vld);
        dut_hdl->inRL_data(inRL_hdl_inst.data);
        dut_hdl->inRL_rdy(inRL_hdl_inst.rdy);
        dut_hdl->inRK_vld(inRK_hdl_inst.vld);
        dut_hdl->inRK_data(inRK_hdl_inst.data);
        dut_hdl->inRK_rdy(inRK_hdl_inst.rdy);
        dut_hdl->inSF_tvalid(inSF_hdl_inst.tvalid);
        dut_hdl->inSF_tready(inSF_hdl_inst.tready);
        dut_hdl->inSF_tdata(inSF_hdl_inst.tdata);
        dut_hdl->inSF_tstrb(inSF_hdl_inst.tstrb);
        dut_hdl->inSF_tkeep(inSF_hdl_inst.tkeep);
        dut_hdl->inSF_tlast(inSF_hdl_inst.tlast);
        dut_hdl->inSF_tid(inSF_hdl_inst.tid);
        dut_hdl->inSF_tdest(inSF_hdl_inst.tdest);
        dut_hdl->inSF_tuser(inSF_hdl_inst.tuser);
        dut_hdl->inSL_tvalid(inSL_hdl_inst.tvalid);
        dut_hdl->inSL_tready(inSL_hdl_inst.tready);
        dut_hdl->inSL_tdata(inSL_hdl_inst.tdata);
        dut_hdl->inSL_tstrb(inSL_hdl_inst.tstrb);
        dut_hdl->inSL_tkeep(inSL_hdl_inst.tkeep);
        dut_hdl->inSL_tlast(inSL_hdl_inst.tlast);
        dut_hdl->inSL_tid(inSL_hdl_inst.tid);
        dut_hdl->inSL_tdest(inSL_hdl_inst.tdest);
        dut_hdl->inSL_tuser(inSL_hdl_inst.tuser);
        dut_hdl->inSK_tvalid(inSK_hdl_inst.tvalid);
        dut_hdl->inSK_tready(inSK_hdl_inst.tready);
        dut_hdl->inSK_tdata(inSK_hdl_inst.tdata);
        dut_hdl->inSK_tstrb(inSK_hdl_inst.tstrb);
        dut_hdl->inSK_tkeep(inSK_hdl_inst.tkeep);
        dut_hdl->inSK_tlast(inSK_hdl_inst.tlast);
        dut_hdl->inSK_tid(inSK_hdl_inst.tid);
        dut_hdl->inSK_tdest(inSK_hdl_inst.tdest);
        dut_hdl->inSK_tuser(inSK_hdl_inst.tuser);
        dut_hdl->outAF_araddr(outAF_hdl_inst.araddr);
        dut_hdl->outAF_arid(outAF_hdl_inst.arid);
        dut_hdl->outAF_arlen(outAF_hdl_inst.arlen);
        dut_hdl->outAF_arsize(outAF_hdl_inst.arsize);
        dut_hdl->outAF_arburst(outAF_hdl_inst.arburst);
        dut_hdl->outAF_aruser(outAF_hdl_inst.aruser);
        dut_hdl->outAF_arvalid(outAF_hdl_inst.arvalid);
        dut_hdl->outAF_arready(outAF_hdl_inst.arready);
        dut_hdl->outAF_rdata(outAF_hdl_inst.rdata);
        dut_hdl->outAF_rid(outAF_hdl_inst.rid);
        dut_hdl->outAF_rresp(outAF_hdl_inst.rresp);
        dut_hdl->outAF_rlast(outAF_hdl_inst.rlast);
        dut_hdl->outAF_ruser(outAF_hdl_inst.ruser);
        dut_hdl->outAF_rvalid(outAF_hdl_inst.rvalid);
        dut_hdl->outAF_rready(outAF_hdl_inst.rready);
        dut_hdl->outAL_araddr(outAL_hdl_inst.araddr);
        dut_hdl->outAL_arid(outAL_hdl_inst.arid);
        dut_hdl->outAL_arlen(outAL_hdl_inst.arlen);
        dut_hdl->outAL_arsize(outAL_hdl_inst.arsize);
        dut_hdl->outAL_arburst(outAL_hdl_inst.arburst);
        dut_hdl->outAL_aruser(outAL_hdl_inst.aruser);
        dut_hdl->outAL_arvalid(outAL_hdl_inst.arvalid);
        dut_hdl->outAL_arready(outAL_hdl_inst.arready);
        dut_hdl->outAL_rdata(outAL_hdl_inst.rdata);
        dut_hdl->outAL_rid(outAL_hdl_inst.rid);
        dut_hdl->outAL_rresp(outAL_hdl_inst.rresp);
        dut_hdl->outAL_rlast(outAL_hdl_inst.rlast);
        dut_hdl->outAL_ruser(outAL_hdl_inst.ruser);
        dut_hdl->outAL_rvalid(outAL_hdl_inst.rvalid);
        dut_hdl->outAL_rready(outAL_hdl_inst.rready);
        dut_hdl->outWF_awaddr(outWF_hdl_inst.awaddr);
        dut_hdl->outWF_awid(outWF_hdl_inst.awid);
        dut_hdl->outWF_awlen(outWF_hdl_inst.awlen);
        dut_hdl->outWF_awsize(outWF_hdl_inst.awsize);
        dut_hdl->outWF_awburst(outWF_hdl_inst.awburst);
        dut_hdl->outWF_awuser(outWF_hdl_inst.awuser);
        dut_hdl->outWF_awvalid(outWF_hdl_inst.awvalid);
        dut_hdl->outWF_awready(outWF_hdl_inst.awready);
        dut_hdl->outWF_wdata(outWF_hdl_inst.wdata);
        dut_hdl->outWF_wid(outWF_hdl_inst.wid);
        dut_hdl->outWF_wstrb(outWF_hdl_inst.wstrb);
        dut_hdl->outWF_wlast(outWF_hdl_inst.wlast);
        dut_hdl->outWF_wuser(outWF_hdl_inst.wuser);
        dut_hdl->outWF_wvalid(outWF_hdl_inst.wvalid);
        dut_hdl->outWF_wready(outWF_hdl_inst.wready);
        dut_hdl->outWF_bresp(outWF_hdl_inst.bresp);
        dut_hdl->outWF_bid(outWF_hdl_inst.bid);
        dut_hdl->outWF_buser(outWF_hdl_inst.buser);
        dut_hdl->outWF_bvalid(outWF_hdl_inst.bvalid);
        dut_hdl->outWF_bready(outWF_hdl_inst.bready);
        dut_hdl->outWL_awaddr(outWL_hdl_inst.awaddr);
        dut_hdl->outWL_awid(outWL_hdl_inst.awid);
        dut_hdl->outWL_awlen(outWL_hdl_inst.awlen);
        dut_hdl->outWL_awsize(outWL_hdl_inst.awsize);
        dut_hdl->outWL_awburst(outWL_hdl_inst.awburst);
        dut_hdl->outWL_awuser(outWL_hdl_inst.awuser);
        dut_hdl->outWL_awvalid(outWL_hdl_inst.awvalid);
        dut_hdl->outWL_awready(outWL_hdl_inst.awready);
        dut_hdl->outWL_wdata(outWL_hdl_inst.wdata);
        dut_hdl->outWL_wid(outWL_hdl_inst.wid);
        dut_hdl->outWL_wstrb(outWL_hdl_inst.wstrb);
        dut_hdl->outWL_wlast(outWL_hdl_inst.wlast);
        dut_hdl->outWL_wuser(outWL_hdl_inst.wuser);
        dut_hdl->outWL_wvalid(outWL_hdl_inst.wvalid);
        dut_hdl->outWL_wready(outWL_hdl_inst.wready);
        dut_hdl->outWL_bresp(outWL_hdl_inst.bresp);
        dut_hdl->outWL_bid(outWL_hdl_inst.bid);
        dut_hdl->outWL_buser(outWL_hdl_inst.buser);
        dut_hdl->outWL_bvalid(outWL_hdl_inst.bvalid);
        dut_hdl->outWL_bready(outWL_hdl_inst.bready);
        dut_hdl->inAF_araddr(inAF_hdl_inst.araddr);
        dut_hdl->inAF_arid(inAF_hdl_inst.arid);
        dut_hdl->inAF_arlen(inAF_hdl_inst.arlen);
        dut_hdl->inAF_arsize(inAF_hdl_inst.arsize);
        dut_hdl->inAF_arburst(inAF_hdl_inst.arburst);
        dut_hdl->inAF_aruser(inAF_hdl_inst.aruser);
        dut_hdl->inAF_arvalid(inAF_hdl_inst.arvalid);
        dut_hdl->inAF_arready(inAF_hdl_inst.arready);
        dut_hdl->inAF_rdata(inAF_hdl_inst.rdata);
        dut_hdl->inAF_rid(inAF_hdl_inst.rid);
        dut_hdl->inAF_rresp(inAF_hdl_inst.rresp);
        dut_hdl->inAF_rlast(inAF_hdl_inst.rlast);
        dut_hdl->inAF_ruser(inAF_hdl_inst.ruser);
        dut_hdl->inAF_rvalid(inAF_hdl_inst.rvalid);
        dut_hdl->inAF_rready(inAF_hdl_inst.rready);
        dut_hdl->inAL_araddr(inAL_hdl_inst.araddr);
        dut_hdl->inAL_arid(inAL_hdl_inst.arid);
        dut_hdl->inAL_arlen(inAL_hdl_inst.arlen);
        dut_hdl->inAL_arsize(inAL_hdl_inst.arsize);
        dut_hdl->inAL_arburst(inAL_hdl_inst.arburst);
        dut_hdl->inAL_aruser(inAL_hdl_inst.aruser);
        dut_hdl->inAL_arvalid(inAL_hdl_inst.arvalid);
        dut_hdl->inAL_arready(inAL_hdl_inst.arready);
        dut_hdl->inAL_rdata(inAL_hdl_inst.rdata);
        dut_hdl->inAL_rid(inAL_hdl_inst.rid);
        dut_hdl->inAL_rresp(inAL_hdl_inst.rresp);
        dut_hdl->inAL_rlast(inAL_hdl_inst.rlast);
        dut_hdl->inAL_ruser(inAL_hdl_inst.ruser);
        dut_hdl->inAL_rvalid(inAL_hdl_inst.rvalid);
        dut_hdl->inAL_rready(inAL_hdl_inst.rready);
        dut_hdl->inWF_awaddr(inWF_hdl_inst.awaddr);
        dut_hdl->inWF_awid(inWF_hdl_inst.awid);
        dut_hdl->inWF_awlen(inWF_hdl_inst.awlen);
        dut_hdl->inWF_awsize(inWF_hdl_inst.awsize);
        dut_hdl->inWF_awburst(inWF_hdl_inst.awburst);
        dut_hdl->inWF_awuser(inWF_hdl_inst.awuser);
        dut_hdl->inWF_awvalid(inWF_hdl_inst.awvalid);
        dut_hdl->inWF_awready(inWF_hdl_inst.awready);
        dut_hdl->inWF_wdata(inWF_hdl_inst.wdata);
        dut_hdl->inWF_wid(inWF_hdl_inst.wid);
        dut_hdl->inWF_wstrb(inWF_hdl_inst.wstrb);
        dut_hdl->inWF_wlast(inWF_hdl_inst.wlast);
        dut_hdl->inWF_wuser(inWF_hdl_inst.wuser);
        dut_hdl->inWF_wvalid(inWF_hdl_inst.wvalid);
        dut_hdl->inWF_wready(inWF_hdl_inst.wready);
        dut_hdl->inWF_bresp(inWF_hdl_inst.bresp);
        dut_hdl->inWF_bid(inWF_hdl_inst.bid);
        dut_hdl->inWF_buser(inWF_hdl_inst.buser);
        dut_hdl->inWF_bvalid(inWF_hdl_inst.bvalid);
        dut_hdl->inWF_bready(inWF_hdl_inst.bready);
        dut_hdl->inWL_awaddr(inWL_hdl_inst.awaddr);
        dut_hdl->inWL_awid(inWL_hdl_inst.awid);
        dut_hdl->inWL_awlen(inWL_hdl_inst.awlen);
        dut_hdl->inWL_awsize(inWL_hdl_inst.awsize);
        dut_hdl->inWL_awburst(inWL_hdl_inst.awburst);
        dut_hdl->inWL_awuser(inWL_hdl_inst.awuser);
        dut_hdl->inWL_awvalid(inWL_hdl_inst.awvalid);
        dut_hdl->inWL_awready(inWL_hdl_inst.awready);
        dut_hdl->inWL_wdata(inWL_hdl_inst.wdata);
        dut_hdl->inWL_wid(inWL_hdl_inst.wid);
        dut_hdl->inWL_wstrb(inWL_hdl_inst.wstrb);
        dut_hdl->inWL_wlast(inWL_hdl_inst.wlast);
        dut_hdl->inWL_wuser(inWL_hdl_inst.wuser);
        dut_hdl->inWL_wvalid(inWL_hdl_inst.wvalid);
        dut_hdl->inWL_wready(inWL_hdl_inst.wready);
        dut_hdl->inWL_bresp(inWL_hdl_inst.bresp);
        dut_hdl->inWL_bid(inWL_hdl_inst.bid);
        dut_hdl->inWL_buser(inWL_hdl_inst.buser);
        dut_hdl->inWL_bvalid(inWL_hdl_inst.bvalid);
        dut_hdl->inWL_bready(inWL_hdl_inst.bready);
        dut_hdl->sndDone_push(sndDone_hdl_inst.push);
        dut_hdl->sndDone_data(sndDone_hdl_inst.data);
        dut_hdl->sndDone_ack(sndDone_hdl_inst.ack);
        dut_hdl->rcvDone_push(rcvDone_hdl_inst.push);
        dut_hdl->rcvDone_data(rcvDone_hdl_inst.data);
        dut_hdl->rcvDone_ack(rcvDone_hdl_inst.ack);
        dut_hdl->clk(clk);
        dut_hdl->rst_n(rst_n);

        outRL_bfm_inst.if_p(this->outRL);
        outRL_bfm_inst.hdl_if_p(outRL_hdl_inst);
        outRL_bfm_inst.clk(clk);
        outRL_bfm_inst.rst_n(rst_n);

        outRK_bfm_inst.if_p(this->outRK);
        outRK_bfm_inst.hdl_if_p(outRK_hdl_inst);
        outRK_bfm_inst.clk(clk);
        outRK_bfm_inst.rst_n(rst_n);

        outSF_bfm_inst.if_p(this->outSF);
        outSF_bfm_inst.hdl_if_p(outSF_hdl_inst);
        outSF_bfm_inst.clk(clk);
        outSF_bfm_inst.rst_n(rst_n);

        outSL_bfm_inst.if_p(this->outSL);
        outSL_bfm_inst.hdl_if_p(outSL_hdl_inst);
        outSL_bfm_inst.clk(clk);
        outSL_bfm_inst.rst_n(rst_n);

        outSK_bfm_inst.if_p(this->outSK);
        outSK_bfm_inst.hdl_if_p(outSK_hdl_inst);
        outSK_bfm_inst.clk(clk);
        outSK_bfm_inst.rst_n(rst_n);

        inRL_bfm_inst.if_p(this->inRL);
        inRL_bfm_inst.hdl_if_p(inRL_hdl_inst);
        inRL_bfm_inst.clk(clk);
        inRL_bfm_inst.rst_n(rst_n);

        inRK_bfm_inst.if_p(this->inRK);
        inRK_bfm_inst.hdl_if_p(inRK_hdl_inst);
        inRK_bfm_inst.clk(clk);
        inRK_bfm_inst.rst_n(rst_n);

        inSF_bfm_inst.if_p(this->inSF);
        inSF_bfm_inst.hdl_if_p(inSF_hdl_inst);
        inSF_bfm_inst.clk(clk);
        inSF_bfm_inst.rst_n(rst_n);

        inSL_bfm_inst.if_p(this->inSL);
        inSL_bfm_inst.hdl_if_p(inSL_hdl_inst);
        inSL_bfm_inst.clk(clk);
        inSL_bfm_inst.rst_n(rst_n);

        inSK_bfm_inst.if_p(this->inSK);
        inSK_bfm_inst.hdl_if_p(inSK_hdl_inst);
        inSK_bfm_inst.clk(clk);
        inSK_bfm_inst.rst_n(rst_n);

        outAF_bfm_inst.if_p(this->outAF);
        outAF_bfm_inst.hdl_if_p(outAF_hdl_inst);
        outAF_bfm_inst.clk(clk);
        outAF_bfm_inst.rst_n(rst_n);

        outAL_bfm_inst.if_p(this->outAL);
        outAL_bfm_inst.hdl_if_p(outAL_hdl_inst);
        outAL_bfm_inst.clk(clk);
        outAL_bfm_inst.rst_n(rst_n);

        outWF_bfm_inst.if_p(this->outWF);
        outWF_bfm_inst.hdl_if_p(outWF_hdl_inst);
        outWF_bfm_inst.clk(clk);
        outWF_bfm_inst.rst_n(rst_n);

        outWL_bfm_inst.if_p(this->outWL);
        outWL_bfm_inst.hdl_if_p(outWL_hdl_inst);
        outWL_bfm_inst.clk(clk);
        outWL_bfm_inst.rst_n(rst_n);

        inAF_bfm_inst.if_p(this->inAF);
        inAF_bfm_inst.hdl_if_p(inAF_hdl_inst);
        inAF_bfm_inst.clk(clk);
        inAF_bfm_inst.rst_n(rst_n);

        inAL_bfm_inst.if_p(this->inAL);
        inAL_bfm_inst.hdl_if_p(inAL_hdl_inst);
        inAL_bfm_inst.clk(clk);
        inAL_bfm_inst.rst_n(rst_n);

        inWF_bfm_inst.if_p(this->inWF);
        inWF_bfm_inst.hdl_if_p(inWF_hdl_inst);
        inWF_bfm_inst.clk(clk);
        inWF_bfm_inst.rst_n(rst_n);

        inWL_bfm_inst.if_p(this->inWL);
        inWL_bfm_inst.hdl_if_p(inWL_hdl_inst);
        inWL_bfm_inst.clk(clk);
        inWL_bfm_inst.rst_n(rst_n);

        sndDone_bfm_inst.if_p(this->sndDone);
        sndDone_bfm_inst.hdl_if_p(sndDone_hdl_inst);
        sndDone_bfm_inst.clk(clk);
        sndDone_bfm_inst.rst_n(rst_n);

        rcvDone_bfm_inst.if_p(this->rcvDone);
        rcvDone_bfm_inst.hdl_if_p(rcvDone_hdl_inst);
        rcvDone_bfm_inst.clk(clk);
        rcvDone_bfm_inst.rst_n(rst_n);

        clk.write(A2C_HDL_CLOCK_START);
        clock_gen_clk_fall_->gatable = clock_gen_gatable();
        clock_gen_clk_fall_->sharedTiming = !clock_gen_clk_fall_->gatable;
        if (clock_gen_gatable()) { SC_THREAD(clock_gen_clk); } else { SC_METHOD(clock_gen_clk__m); }
        SC_THREAD(reset_driver_rst_n);

        end_ctor_init();

    }

public:

#ifdef VERILATOR
    void vl_trace(VerilatedVcdC* tfp, int levels, int options = 0) override {
        clock_gen_clk_fall_->sleepBlocked = true;
        dut_hdl->trace(tfp, levels, options);
    }
#endif

private:

    rdy_vld_hdl_if<sc_bv<64>> outRL_hdl_inst;
    rdy_vld_hdl_if<sc_bv<64>> outRK_hdl_inst;
    axi4_stream_hdl_if<sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>> outSF_hdl_inst;
    axi4_stream_hdl_if<sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>> outSL_hdl_inst;
    axi4_stream_hdl_if<sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>> outSK_hdl_inst;
    rdy_vld_hdl_if<sc_bv<64>> inRL_hdl_inst;
    rdy_vld_hdl_if<sc_bv<64>> inRK_hdl_inst;
    axi4_stream_hdl_if<sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>> inSF_hdl_inst;
    axi4_stream_hdl_if<sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>> inSL_hdl_inst;
    axi4_stream_hdl_if<sc_bv<64>, sc_bv<4>, sc_bv<4>, sc_bv<8>, sc_bv<8>> inSK_hdl_inst;
    axi_read_hdl_if<sc_bv<32>, sc_bv<32>> outAF_hdl_inst;
    axi_read_hdl_if<sc_bv<32>, sc_bv<32>> outAL_hdl_inst;
    axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>> outWF_hdl_inst;
    axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>> outWL_hdl_inst;
    axi_read_hdl_if<sc_bv<32>, sc_bv<32>> inAF_hdl_inst;
    axi_read_hdl_if<sc_bv<32>, sc_bv<32>> inAL_hdl_inst;
    axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>> inWF_hdl_inst;
    axi_write_hdl_if<sc_bv<32>, sc_bv<32>, sc_bv<4>> inWL_hdl_inst;
    push_ack_hdl_if<sc_bv<2>> sndDone_hdl_inst;
    push_ack_hdl_if<sc_bv<2>> rcvDone_hdl_inst;

    sc_signal<bool> rst_n;
    sc_time clk_half_;

    // Free-run: toggle every half period until gated lockstep begins. Gated
    // lockstep: the quantum thread broadcasts one edge request per
    // socketSyncClockHalfPeriod() of advanced time, and a clock toggles once
    // its own half period has accumulated, so a slower clock keeps its period
    // at quantum resolution and no clock can free-run during wait(ack). A half
    // period that is not a whole number of lockstep steps would be silently
    // moved onto the step grid, so it is fatal on entry to gated mode. Losing
    // the sync link ends gating for good and wakes the gated wait without an
    // edge, so the clock returns to free-running.
    // The free-running clock_gen() as a method, one timed trigger per half
    // period and no thread switch, for a run in which gating cannot start
    // (clock_gen_gatable()). The first call, at initialization, arms it, as
    // clock_gen() first waits, and records time 0 as the first rise of a clock
    // that starts high. A clock woken in a nominal high phase its pin skipped
    // ends that phase at the nominal fall with no pin change
    // (a2c_clock_signal::endVirtualHigh()).
    void clock_step(a2c_clock_signal &sig, const sc_time &half, bool &started, bfmDirectFall::rec *fall) {
        if (fall && fall->resuming) {
            fall->resuming = false;
            const sc_time now = sc_time_stamp();
            if (now < fall->nextEdgeAt) {
                next_trigger(fall->nextEdgeAt - now);
                return;
            }
        }
        if (started && fall && fall->fallPending) {
            sig.endVirtualHigh();
            fall->onFall();
            if (fall->trySleep()) {
                next_trigger(fall->wakeEvent);
            } else {
                next_trigger(half);
            }
            return;
        }
        if (!started && fall && A2C_HDL_CLOCK_START) {
            fall->onRise(half);
        }
        if (started) {
            const bool rising = !sig.pinValue();
            sig.write(rising);
            if (rising) {
                if (fall) {
                    fall->onRise(half);
                }
            } else {
                if (fall) {
                    fall->onFall();
                    if (fall->trySleep()) {
                        next_trigger(fall->wakeEvent);
                        return;
                    }
                }
            }
        }
        started = true;
        if (socketSyncTimeGated()) {
            Q_ASSERT(false, std::string("clock ") + sig.name() + " runs free while lockstep gating has started: "
                     "the sync socket was not connected when the design was built. Connect it before the "
                     "testbench builds the design.");
            return;
        }
        next_trigger(half);
    }
    // Gating can start only with lockstep on and the sync socket connected.
    static bool clock_gen_gatable() {
        return socketSyncLockstepEnabled() && socketSyncSocketConnected();
    }
    // Writes the clock's next level. A fall runs the falling-edge callbacks of
    // BFMs on this clock, fall (bfmDirectFall in bfmClockEdge.h).
    void toggle_clock(sc_signal<bool> &sig, const bfmDirectFall::rec *fall) {
        const bool rising = !sig.read();
        sig.write(rising);
        if (!rising) {
            bfmDirectFall::run(fall);
        }
    }
    void clock_gen(sc_signal<bool> &sig, const sc_time &half, const bfmDirectFall::rec *fall) {
        while (!socketSyncTimeGated()) {
            wait(half);
            toggle_clock(sig, fall);
        }
        const sc_time step = socketSyncClockHalfPeriod();
        Q_ASSERT(half.value() % step.value() == 0,
                 std::string("clock ") + sig.name() + " half period "
                 + half.to_string() + " is not a whole multiple of the lockstep step "
                 + step.to_string() + "; lockstep co-simulation cannot represent it. "
                 "Declare a period that is a whole multiple of " + (step + step).to_string()
                 + ", or set PYSOCKET_LOCKSTEP=0 to run free-running.");
        sc_time gated = SC_ZERO_TIME;
        while (true) {
            socketSyncWaitClockEdge();
            if (!socketSyncTimeGated()) {
                break;
            }
            gated += step;
            if (gated >= half) {
                gated -= half;
                toggle_clock(sig, fall);
            }
        }
        while (true) {
            wait(half);
            toggle_clock(sig, fall);
        }
    }

    // Lockstep with a connected partner: follow socketSyncRstN (boot release
    // and mid-sim MSG_RESET) and never wait on a clock, since gated time does
    // not advance before the first quantum. Otherwise assert, hold for the
    // declared releaseCycles edges of the reset's own clock, then release.
    // The clock parameter is named reset_driver_clk, not clk: a block whose
    // own default clock is literally named clk declares a same-named member,
    // which a parameter named clk would otherwise shadow (-Wshadow).
    void reset_driver(sc_signal<bool> &rst, sc_signal<bool> &reset_driver_clk, int cycles) {
        bfmClockActive _rstAct(reset_driver_clk);
        if (socketSyncLockstepActive()) {
            rst.write(socketSyncRstN());
            while (true) {
                wait(socketSyncRstNEvent());
                rst.write(socketSyncRstN());
            }
        } else {
            rst.write(false);
            for (int cycle = 0; cycle < cycles; cycle++) {
                wait(reset_driver_clk.posedge_event());
            }
            rst.write(true);
        }
    }

    void clock_gen_clk() { clock_gen(clk, clk_half_, clock_gen_clk_fall_); }
    bool clock_gen_clk_started_ = false;
    bfmDirectFall::rec *clock_gen_clk_fall_ = bfmDirectFall::add(&clk);
    void clock_gen_clk__m() { clock_step(clk, clk_half_, clock_gen_clk_started_, clock_gen_clk_fall_); }
    void reset_driver_rst_n() { reset_driver(rst_n, clk, 3); }

// GENERATED_CODE_END

    // Callback executed at the end of module constructor
    void end_ctor_init() {
        // Register synchLock,...
    }

};

#endif // MCENDS_HDL_SC_WRAPPER_H_
