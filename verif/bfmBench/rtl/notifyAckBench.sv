//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=notifyAckBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: notifyAckBench
module notifyAckBench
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
    a2c_notify_ack_if #() sndRelayA();
    a2c_notify_ack_if #() sndRelayB();
    a2c_notify_ack_if #() sndRelayC();
    a2c_notify_ack_if #() relayRcvA();
    a2c_notify_ack_if #() relayRcvB();
    a2c_notify_ack_if #() relayRcvC();
    a2c_notify_ack_if #() endsRelayA();
    a2c_notify_ack_if #() endsRelayB();
    a2c_notify_ack_if #() endsRelayC();
    a2c_notify_ack_if #() relayEndsA();
    a2c_notify_ack_if #() relayEndsB();
    a2c_notify_ack_if #() relayEndsC();

// Instances
notifyAckSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .outC (sndRelayC),
    .clk (clk),
    .rst_n (rst_n)
);

notifyAckRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .inC (sndRelayC),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .outC (relayRcvC),
    .clk (clk),
    .rst_n (rst_n)
);

notifyAckRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .inC (relayRcvC),
    .clk (clk),
    .rst_n (rst_n)
);

notifyAckEnds uEnds (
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

notifyAckRelay uRelay2 (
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

endmodule: notifyAckBench
