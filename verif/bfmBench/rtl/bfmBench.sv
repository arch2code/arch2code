//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=bfmBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: bfmBench
module bfmBench
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    push_ack_if.src rdyVldSndDone,
    push_ack_if.src rdyVldRcvDone,
    push_ack_if.src rdyVldEndsSndDone,
    push_ack_if.src rdyVldEndsRcvDone,
    push_ack_if.src rdyVldClk2SndDone,
    push_ack_if.src rdyVldClk2RcvDone,
    push_ack_if.src axi4StreamSndDone,
    push_ack_if.src axi4StreamRcvDone,
    push_ack_if.src axi4StreamEndsSndDone,
    push_ack_if.src axi4StreamEndsRcvDone,
    push_ack_if.src pushAckSndDone,
    push_ack_if.src pushAckRcvDone,
    push_ack_if.src pushAckEndsSndDone,
    push_ack_if.src pushAckEndsRcvDone,
    push_ack_if.src notifyAckSndDone,
    push_ack_if.src notifyAckRcvDone,
    push_ack_if.src notifyAckEndsSndDone,
    push_ack_if.src notifyAckEndsRcvDone,
    input clk, clk2, rst_n, rst2_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
rdyVldBench uRdyVld (
    .sndDone (rdyVldSndDone),
    .rcvDone (rdyVldRcvDone),
    .endsSndDone (rdyVldEndsSndDone),
    .endsRcvDone (rdyVldEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

rdyVldClk2Bench uRdyVldClk2 (
    .sndDone (rdyVldClk2SndDone),
    .rcvDone (rdyVldClk2RcvDone),
    .clk2 (clk2),
    .rst2_n (rst2_n)
);

axi4StreamBench uAxi4Stream (
    .sndDone (axi4StreamSndDone),
    .rcvDone (axi4StreamRcvDone),
    .endsSndDone (axi4StreamEndsSndDone),
    .endsRcvDone (axi4StreamEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

pushAckBench uPushAck (
    .sndDone (pushAckSndDone),
    .rcvDone (pushAckRcvDone),
    .endsSndDone (pushAckEndsSndDone),
    .endsRcvDone (pushAckEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

notifyAckBench uNotifyAck (
    .sndDone (notifyAckSndDone),
    .rcvDone (notifyAckRcvDone),
    .endsSndDone (notifyAckEndsSndDone),
    .endsRcvDone (notifyAckEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: bfmBench
