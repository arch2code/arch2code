//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldBench
module rdyVldBench
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    a2c_push_ack_if.src endsSndDone,
    a2c_push_ack_if.src endsRcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_rdy_vld_if #(.data_t(pay1St)) sndRelayA();
    a2c_rdy_vld_if #(.data_t(pay37St)) sndRelayB();
    a2c_rdy_vld_if #(.data_t(pay130St)) sndRelayC();
    a2c_rdy_vld_if #(.data_t(pay37St)) sndRelayN();
    a2c_rdy_vld_if #(.data_t(pay64St)) sndRelayM1();
    a2c_rdy_vld_if #(.data_t(pay64St)) sndRelayM2();
    a2c_rdy_vld_if #(.data_t(pay64St)) sndRelayM4();
    a2c_rdy_vld_if #(.data_t(pay1St)) relayRcvA();
    a2c_rdy_vld_if #(.data_t(pay37St)) relayRcvB();
    a2c_rdy_vld_if #(.data_t(pay130St)) relayRcvC();
    a2c_rdy_vld_if #(.data_t(pay37St)) relayRcvN();
    a2c_rdy_vld_if #(.data_t(pay64St)) relayRcvM1();
    a2c_rdy_vld_if #(.data_t(pay64St)) relayRcvM2();
    a2c_rdy_vld_if #(.data_t(pay64St)) relayRcvM4();
    a2c_rdy_vld_if #(.data_t(pay1St)) endsRelayA();
    a2c_rdy_vld_if #(.data_t(pay37St)) endsRelayB();
    a2c_rdy_vld_if #(.data_t(pay130St)) endsRelayC();
    a2c_rdy_vld_if #(.data_t(pay37St)) endsRelayN();
    a2c_rdy_vld_if #(.data_t(pay64St)) endsRelayM1();
    a2c_rdy_vld_if #(.data_t(pay64St)) endsRelayM2();
    a2c_rdy_vld_if #(.data_t(pay64St)) endsRelayM4();
    a2c_rdy_vld_if #(.data_t(pay1St)) relayEndsA();
    a2c_rdy_vld_if #(.data_t(pay37St)) relayEndsB();
    a2c_rdy_vld_if #(.data_t(pay130St)) relayEndsC();
    a2c_rdy_vld_if #(.data_t(pay37St)) relayEndsN();
    a2c_rdy_vld_if #(.data_t(pay64St)) relayEndsM1();
    a2c_rdy_vld_if #(.data_t(pay64St)) relayEndsM2();
    a2c_rdy_vld_if #(.data_t(pay64St)) relayEndsM4();

// Instances
rdyVldSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .outC (sndRelayC),
    .outN (sndRelayN),
    .outM1 (sndRelayM1),
    .outM2 (sndRelayM2),
    .outM4 (sndRelayM4),
    .clk (clk),
    .rst_n (rst_n)
);

rdyVldRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .inC (sndRelayC),
    .inN (sndRelayN),
    .inM1 (sndRelayM1),
    .inM2 (sndRelayM2),
    .inM4 (sndRelayM4),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .outC (relayRcvC),
    .outN (relayRcvN),
    .outM1 (relayRcvM1),
    .outM2 (relayRcvM2),
    .outM4 (relayRcvM4),
    .clk (clk),
    .rst_n (rst_n)
);

rdyVldRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .inC (relayRcvC),
    .inN (relayRcvN),
    .inM1 (relayRcvM1),
    .inM2 (relayRcvM2),
    .inM4 (relayRcvM4),
    .clk (clk),
    .rst_n (rst_n)
);

rdyVldEnds uEnds (
    .sndDone (endsSndDone),
    .rcvDone (endsRcvDone),
    .outA (endsRelayA),
    .outB (endsRelayB),
    .outC (endsRelayC),
    .outN (endsRelayN),
    .outM1 (endsRelayM1),
    .outM2 (endsRelayM2),
    .outM4 (endsRelayM4),
    .inA (relayEndsA),
    .inB (relayEndsB),
    .inC (relayEndsC),
    .inN (relayEndsN),
    .inM1 (relayEndsM1),
    .inM2 (relayEndsM2),
    .inM4 (relayEndsM4),
    .clk (clk),
    .rst_n (rst_n)
);

rdyVldRelay uRelay2 (
    .inA (endsRelayA),
    .inB (endsRelayB),
    .inC (endsRelayC),
    .inN (endsRelayN),
    .inM1 (endsRelayM1),
    .inM2 (endsRelayM2),
    .inM4 (endsRelayM4),
    .outA (relayEndsA),
    .outB (relayEndsB),
    .outC (relayEndsC),
    .outN (relayEndsN),
    .outM1 (relayEndsM1),
    .outM2 (relayEndsM2),
    .outM4 (relayEndsM4),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: rdyVldBench
