//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: mcBench
module mcBench
// Generated Import package statement(s)
import axiTypes_package::*;
import multicycle_package::*;
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    a2c_push_ack_if.src endsSndDone,
    a2c_push_ack_if.src endsRcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_rdy_vld_if #(.data_t(pay64St)) sndRelayRL();
    a2c_rdy_vld_if #(.data_t(pay64St)) sndRelayRK();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) sndRelaySF();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) sndRelaySL();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) sndRelaySK();
    a2c_rdy_vld_if #(.data_t(pay64St)) relayRcvRL();
    a2c_rdy_vld_if #(.data_t(pay64St)) relayRcvRK();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) relayRcvSF();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) relayRcvSL();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) relayRcvSK();
    a2c_rdy_vld_if #(.data_t(pay64St)) endsRelayRL();
    a2c_rdy_vld_if #(.data_t(pay64St)) endsRelayRK();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) endsRelaySF();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) endsRelaySL();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) endsRelaySK();
    a2c_rdy_vld_if #(.data_t(pay64St)) relayEndsRL();
    a2c_rdy_vld_if #(.data_t(pay64St)) relayEndsRK();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) relayEndsSF();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) relayEndsSL();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(mcIdSt), .tdest_t(mcDestSt)) relayEndsSK();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) sndRelayAF();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) sndRelayAL();
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) sndRelayWF();
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) sndRelayWL();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) relayRcvAF();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) relayRcvAL();
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) relayRcvWF();
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) relayRcvWL();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) endsRelayAF();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) endsRelayAL();
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) endsRelayWF();
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) endsRelayWL();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) relayEndsAF();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) relayEndsAL();
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) relayEndsWF();
    a2c_axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) relayEndsWL();

// Instances
mcSnd uSnd (
    .done (sndDone),
    .outRL (sndRelayRL),
    .outRK (sndRelayRK),
    .outSF (sndRelaySF),
    .outSL (sndRelaySL),
    .outSK (sndRelaySK),
    .outAF (sndRelayAF),
    .outAL (sndRelayAL),
    .outWF (sndRelayWF),
    .outWL (sndRelayWL),
    .clk (clk),
    .rst_n (rst_n)
);

mcRelay uRelay (
    .inRL (sndRelayRL),
    .inRK (sndRelayRK),
    .inSF (sndRelaySF),
    .inSL (sndRelaySL),
    .inSK (sndRelaySK),
    .outRL (relayRcvRL),
    .outRK (relayRcvRK),
    .outSF (relayRcvSF),
    .outSL (relayRcvSL),
    .outSK (relayRcvSK),
    .inAF (sndRelayAF),
    .inAL (sndRelayAL),
    .inWF (sndRelayWF),
    .inWL (sndRelayWL),
    .outAF (relayRcvAF),
    .outAL (relayRcvAL),
    .outWF (relayRcvWF),
    .outWL (relayRcvWL),
    .clk (clk),
    .rst_n (rst_n)
);

mcRcv uRcv (
    .done (rcvDone),
    .inRL (relayRcvRL),
    .inRK (relayRcvRK),
    .inSF (relayRcvSF),
    .inSL (relayRcvSL),
    .inSK (relayRcvSK),
    .inAF (relayRcvAF),
    .inAL (relayRcvAL),
    .inWF (relayRcvWF),
    .inWL (relayRcvWL),
    .clk (clk),
    .rst_n (rst_n)
);

mcEnds uEnds (
    .sndDone (endsSndDone),
    .rcvDone (endsRcvDone),
    .outRL (endsRelayRL),
    .outRK (endsRelayRK),
    .outSF (endsRelaySF),
    .outSL (endsRelaySL),
    .outSK (endsRelaySK),
    .inRL (relayEndsRL),
    .inRK (relayEndsRK),
    .inSF (relayEndsSF),
    .inSL (relayEndsSL),
    .inSK (relayEndsSK),
    .outAF (endsRelayAF),
    .outAL (endsRelayAL),
    .outWF (endsRelayWF),
    .outWL (endsRelayWL),
    .inAF (relayEndsAF),
    .inAL (relayEndsAL),
    .inWF (relayEndsWF),
    .inWL (relayEndsWL),
    .clk (clk),
    .rst_n (rst_n)
);

mcRelay uRelay2 (
    .inRL (endsRelayRL),
    .inRK (endsRelayRK),
    .inSF (endsRelaySF),
    .inSL (endsRelaySL),
    .inSK (endsRelaySK),
    .outRL (relayEndsRL),
    .outRK (relayEndsRK),
    .outSF (relayEndsSF),
    .outSL (relayEndsSL),
    .outSK (relayEndsSK),
    .inAF (endsRelayAF),
    .inAL (endsRelayAL),
    .inWF (endsRelayWF),
    .inWL (endsRelayWL),
    .outAF (relayEndsAF),
    .outAL (relayEndsAL),
    .outWF (relayEndsWF),
    .outWL (relayEndsWL),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: mcBench
