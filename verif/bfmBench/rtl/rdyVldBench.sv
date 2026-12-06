//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldBench
module rdyVldBench
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    push_ack_if.src sndDone,
    push_ack_if.src rcvDone,
    push_ack_if.src endsSndDone,
    push_ack_if.src endsRcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    rdy_vld_if #(.data_t(pay1St)) sndRelayA();
    rdy_vld_if #(.data_t(pay37St)) sndRelayB();
    rdy_vld_if #(.data_t(pay130St)) sndRelayC();
    rdy_vld_if #(.data_t(pay37St)) sndRelayN();
    rdy_vld_if #(.data_t(pay64St)) sndRelayM1();
    rdy_vld_if #(.data_t(pay64St)) sndRelayM2();
    rdy_vld_if #(.data_t(pay64St)) sndRelayM4();
    rdy_vld_if #(.data_t(pay1St)) relayRcvA();
    rdy_vld_if #(.data_t(pay37St)) relayRcvB();
    rdy_vld_if #(.data_t(pay130St)) relayRcvC();
    rdy_vld_if #(.data_t(pay37St)) relayRcvN();
    rdy_vld_if #(.data_t(pay64St)) relayRcvM1();
    rdy_vld_if #(.data_t(pay64St)) relayRcvM2();
    rdy_vld_if #(.data_t(pay64St)) relayRcvM4();
    rdy_vld_if #(.data_t(pay1St)) endsRelayA();
    rdy_vld_if #(.data_t(pay37St)) endsRelayB();
    rdy_vld_if #(.data_t(pay130St)) endsRelayC();
    rdy_vld_if #(.data_t(pay37St)) endsRelayN();
    rdy_vld_if #(.data_t(pay64St)) endsRelayM1();
    rdy_vld_if #(.data_t(pay64St)) endsRelayM2();
    rdy_vld_if #(.data_t(pay64St)) endsRelayM4();
    rdy_vld_if #(.data_t(pay1St)) relayEndsA();
    rdy_vld_if #(.data_t(pay37St)) relayEndsB();
    rdy_vld_if #(.data_t(pay130St)) relayEndsC();
    rdy_vld_if #(.data_t(pay37St)) relayEndsN();
    rdy_vld_if #(.data_t(pay64St)) relayEndsM1();
    rdy_vld_if #(.data_t(pay64St)) relayEndsM2();
    rdy_vld_if #(.data_t(pay64St)) relayEndsM4();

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
