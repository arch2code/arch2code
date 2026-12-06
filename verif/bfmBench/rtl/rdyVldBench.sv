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
    rdy_vld_if #(.data_t(pay1St)) relayRcvA();
    rdy_vld_if #(.data_t(pay37St)) relayRcvB();
    rdy_vld_if #(.data_t(pay130St)) relayRcvC();
    rdy_vld_if #(.data_t(pay37St)) relayRcvN();
    rdy_vld_if #(.data_t(pay1St)) endsRelayA();
    rdy_vld_if #(.data_t(pay37St)) endsRelayB();
    rdy_vld_if #(.data_t(pay130St)) endsRelayC();
    rdy_vld_if #(.data_t(pay37St)) endsRelayN();
    rdy_vld_if #(.data_t(pay1St)) relayEndsA();
    rdy_vld_if #(.data_t(pay37St)) relayEndsB();
    rdy_vld_if #(.data_t(pay130St)) relayEndsC();
    rdy_vld_if #(.data_t(pay37St)) relayEndsN();

// Instances
rdyVldSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .outC (sndRelayC),
    .outN (sndRelayN),
    .clk (clk),
    .rst_n (rst_n)
);

rdyVldRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .inC (sndRelayC),
    .inN (sndRelayN),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .outC (relayRcvC),
    .outN (relayRcvN),
    .clk (clk),
    .rst_n (rst_n)
);

rdyVldRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .inC (relayRcvC),
    .inN (relayRcvN),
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
    .inA (relayEndsA),
    .inB (relayEndsB),
    .inC (relayEndsC),
    .inN (relayEndsN),
    .clk (clk),
    .rst_n (rst_n)
);

rdyVldRelay uRelay2 (
    .inA (endsRelayA),
    .inB (endsRelayB),
    .inC (endsRelayC),
    .inN (endsRelayN),
    .outA (relayEndsA),
    .outB (relayEndsB),
    .outC (relayEndsC),
    .outN (relayEndsN),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: rdyVldBench
