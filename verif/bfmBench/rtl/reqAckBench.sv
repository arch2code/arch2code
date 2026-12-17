//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: reqAckBench
module reqAckBench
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
    req_ack_if #(.data_t(pay1St), .rdata_t(pay1St)) sndRelayA();
    req_ack_if #(.data_t(pay37St), .rdata_t(pay37St)) sndRelayB();
    req_ack_if #(.data_t(pay130St), .rdata_t(pay130St)) sndRelayC();
    req_ack_if #(.data_t(pay1St), .rdata_t(pay1St)) relayRcvA();
    req_ack_if #(.data_t(pay37St), .rdata_t(pay37St)) relayRcvB();
    req_ack_if #(.data_t(pay130St), .rdata_t(pay130St)) relayRcvC();
    req_ack_if #(.data_t(pay1St), .rdata_t(pay1St)) endsRelayA();
    req_ack_if #(.data_t(pay37St), .rdata_t(pay37St)) endsRelayB();
    req_ack_if #(.data_t(pay130St), .rdata_t(pay130St)) endsRelayC();
    req_ack_if #(.data_t(pay1St), .rdata_t(pay1St)) relayEndsA();
    req_ack_if #(.data_t(pay37St), .rdata_t(pay37St)) relayEndsB();
    req_ack_if #(.data_t(pay130St), .rdata_t(pay130St)) relayEndsC();

// Instances
reqAckSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .outC (sndRelayC),
    .clk (clk),
    .rst_n (rst_n)
);

reqAckRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .inC (sndRelayC),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .outC (relayRcvC),
    .clk (clk),
    .rst_n (rst_n)
);

reqAckRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .inC (relayRcvC),
    .clk (clk),
    .rst_n (rst_n)
);

reqAckEnds uEnds (
    .sndDone (endsSndDone),
    .rcvDone (endsRcvDone),
    .outA (endsRelayA),
    .outB (endsRelayB),
    .outC (endsRelayC),
    .inA (relayEndsA),
    .inB (relayEndsB),
    .inC (relayEndsC),
    .clk (clk),
    .rst_n (rst_n)
);

reqAckRelay uRelay2 (
    .inA (endsRelayA),
    .inB (endsRelayB),
    .inC (endsRelayC),
    .outA (relayEndsA),
    .outB (relayEndsB),
    .outC (relayEndsC),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: reqAckBench
