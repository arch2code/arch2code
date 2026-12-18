//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=popAckBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: popAckBench
module popAckBench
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
    pop_ack_if #(.rdata_t(pay1St)) sndRelayA();
    pop_ack_if #(.rdata_t(pay37St)) sndRelayB();
    pop_ack_if #(.rdata_t(pay130St)) sndRelayC();
    pop_ack_if #(.rdata_t(pay1St)) relayRcvA();
    pop_ack_if #(.rdata_t(pay37St)) relayRcvB();
    pop_ack_if #(.rdata_t(pay130St)) relayRcvC();
    pop_ack_if #(.rdata_t(pay1St)) endsRelayA();
    pop_ack_if #(.rdata_t(pay37St)) endsRelayB();
    pop_ack_if #(.rdata_t(pay130St)) endsRelayC();
    pop_ack_if #(.rdata_t(pay1St)) relayEndsA();
    pop_ack_if #(.rdata_t(pay37St)) relayEndsB();
    pop_ack_if #(.rdata_t(pay130St)) relayEndsC();

// Instances
popAckSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .outC (sndRelayC),
    .clk (clk),
    .rst_n (rst_n)
);

popAckRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .inC (sndRelayC),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .outC (relayRcvC),
    .clk (clk),
    .rst_n (rst_n)
);

popAckRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .inC (relayRcvC),
    .clk (clk),
    .rst_n (rst_n)
);

popAckEnds uEnds (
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

popAckRelay uRelay2 (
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

endmodule: popAckBench
