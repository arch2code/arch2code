//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=pushAckBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: pushAckBench
module pushAckBench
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
    a2c_push_ack_if #(.data_t(pay1St)) sndRelayA();
    a2c_push_ack_if #(.data_t(pay37St)) sndRelayB();
    a2c_push_ack_if #(.data_t(pay130St)) sndRelayC();
    a2c_push_ack_if #(.data_t(pay1St)) relayRcvA();
    a2c_push_ack_if #(.data_t(pay37St)) relayRcvB();
    a2c_push_ack_if #(.data_t(pay130St)) relayRcvC();
    a2c_push_ack_if #(.data_t(pay1St)) endsRelayA();
    a2c_push_ack_if #(.data_t(pay37St)) endsRelayB();
    a2c_push_ack_if #(.data_t(pay130St)) endsRelayC();
    a2c_push_ack_if #(.data_t(pay1St)) relayEndsA();
    a2c_push_ack_if #(.data_t(pay37St)) relayEndsB();
    a2c_push_ack_if #(.data_t(pay130St)) relayEndsC();

// Instances
pushAckSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .outC (sndRelayC),
    .clk (clk),
    .rst_n (rst_n)
);

pushAckRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .inC (sndRelayC),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .outC (relayRcvC),
    .clk (clk),
    .rst_n (rst_n)
);

pushAckRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .inC (relayRcvC),
    .clk (clk),
    .rst_n (rst_n)
);

pushAckEnds uEnds (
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

pushAckRelay uRelay2 (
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

endmodule: pushAckBench
