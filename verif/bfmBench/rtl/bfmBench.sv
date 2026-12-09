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
    push_ack_if.src reqAckSndDone,
    push_ack_if.src reqAckRcvDone,
    push_ack_if.src reqAckEndsSndDone,
    push_ack_if.src reqAckEndsRcvDone,
    push_ack_if.src popAckSndDone,
    push_ack_if.src popAckRcvDone,
    push_ack_if.src popAckEndsSndDone,
    push_ack_if.src popAckEndsRcvDone,
    push_ack_if.src memorySndDone,
    push_ack_if.src memoryRcvDone,
    push_ack_if.src externalRegSndDone,
    push_ack_if.src externalRegRcvDone,
    push_ack_if.src statusSndDone,
    push_ack_if.src statusRcvDone,
    push_ack_if.src rawSndDone,
    push_ack_if.src rawRcvDone,
    push_ack_if.src apbSndDone,
    push_ack_if.src apbRcvDone,
    push_ack_if.src apbEndsSndDone,
    push_ack_if.src apbEndsRcvDone,
    push_ack_if.src axiReadSndDone,
    push_ack_if.src axiReadRcvDone,
    push_ack_if.src axiReadEndsSndDone,
    push_ack_if.src axiReadEndsRcvDone,
    push_ack_if.src axiWriteSndDone,
    push_ack_if.src axiWriteRcvDone,
    push_ack_if.src axiWriteEndsSndDone,
    push_ack_if.src axiWriteEndsRcvDone,
    push_ack_if.src ahbSndDone,
    push_ack_if.src ahbRcvDone,
    push_ack_if.src ahbEndsSndDone,
    push_ack_if.src ahbEndsRcvDone,
    push_ack_if.src mcSndDone,
    push_ack_if.src mcRcvDone,
    push_ack_if.src mcEndsSndDone,
    push_ack_if.src mcEndsRcvDone,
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

reqAckBench uReqAck (
    .sndDone (reqAckSndDone),
    .rcvDone (reqAckRcvDone),
    .endsSndDone (reqAckEndsSndDone),
    .endsRcvDone (reqAckEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

popAckBench uPopAck (
    .sndDone (popAckSndDone),
    .rcvDone (popAckRcvDone),
    .endsSndDone (popAckEndsSndDone),
    .endsRcvDone (popAckEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

memoryBench uMemory (
    .sndDone (memorySndDone),
    .rcvDone (memoryRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

externalRegBench uExternalReg (
    .sndDone (externalRegSndDone),
    .rcvDone (externalRegRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

statusBench uStatus (
    .sndDone (statusSndDone),
    .rcvDone (statusRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

rawBench uRaw (
    .sndDone (rawSndDone),
    .rcvDone (rawRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

apbBench uApb (
    .sndDone (apbSndDone),
    .rcvDone (apbRcvDone),
    .endsSndDone (apbEndsSndDone),
    .endsRcvDone (apbEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

axiReadBench uAxiRead (
    .sndDone (axiReadSndDone),
    .rcvDone (axiReadRcvDone),
    .endsSndDone (axiReadEndsSndDone),
    .endsRcvDone (axiReadEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

axiWriteBench uAxiWrite (
    .sndDone (axiWriteSndDone),
    .rcvDone (axiWriteRcvDone),
    .endsSndDone (axiWriteEndsSndDone),
    .endsRcvDone (axiWriteEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

ahbBench uAhb (
    .sndDone (ahbSndDone),
    .rcvDone (ahbRcvDone),
    .endsSndDone (ahbEndsSndDone),
    .endsRcvDone (ahbEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

mcBench uMulticycle (
    .sndDone (mcSndDone),
    .rcvDone (mcRcvDone),
    .endsSndDone (mcEndsSndDone),
    .endsRcvDone (mcEndsRcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: bfmBench
