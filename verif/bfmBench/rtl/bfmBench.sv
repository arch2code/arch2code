//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=bfmBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: bfmBench
module bfmBench
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src rdyVldSndDone,
    a2c_push_ack_if.src rdyVldRcvDone,
    a2c_push_ack_if.src rdyVldEndsSndDone,
    a2c_push_ack_if.src rdyVldEndsRcvDone,
    a2c_push_ack_if.src rdyVldClk2SndDone,
    a2c_push_ack_if.src rdyVldClk2RcvDone,
    a2c_push_ack_if.src axi4StreamSndDone,
    a2c_push_ack_if.src axi4StreamRcvDone,
    a2c_push_ack_if.src axi4StreamEndsSndDone,
    a2c_push_ack_if.src axi4StreamEndsRcvDone,
    a2c_push_ack_if.src pushAckSndDone,
    a2c_push_ack_if.src pushAckRcvDone,
    a2c_push_ack_if.src pushAckEndsSndDone,
    a2c_push_ack_if.src pushAckEndsRcvDone,
    a2c_push_ack_if.src notifyAckSndDone,
    a2c_push_ack_if.src notifyAckRcvDone,
    a2c_push_ack_if.src notifyAckEndsSndDone,
    a2c_push_ack_if.src notifyAckEndsRcvDone,
    a2c_push_ack_if.src reqAckSndDone,
    a2c_push_ack_if.src reqAckRcvDone,
    a2c_push_ack_if.src reqAckEndsSndDone,
    a2c_push_ack_if.src reqAckEndsRcvDone,
    a2c_push_ack_if.src popAckSndDone,
    a2c_push_ack_if.src popAckRcvDone,
    a2c_push_ack_if.src popAckEndsSndDone,
    a2c_push_ack_if.src popAckEndsRcvDone,
    a2c_push_ack_if.src memorySndDone,
    a2c_push_ack_if.src memoryRcvDone,
    a2c_push_ack_if.src externalRegSndDone,
    a2c_push_ack_if.src externalRegRcvDone,
    a2c_push_ack_if.src statusSndDone,
    a2c_push_ack_if.src statusRcvDone,
    a2c_push_ack_if.src rawSndDone,
    a2c_push_ack_if.src rawRcvDone,
    a2c_push_ack_if.src apbSndDone,
    a2c_push_ack_if.src apbRcvDone,
    a2c_push_ack_if.src apbEndsSndDone,
    a2c_push_ack_if.src apbEndsRcvDone,
    a2c_push_ack_if.src axiReadSndDone,
    a2c_push_ack_if.src axiReadRcvDone,
    a2c_push_ack_if.src axiReadEndsSndDone,
    a2c_push_ack_if.src axiReadEndsRcvDone,
    a2c_push_ack_if.src axiWriteSndDone,
    a2c_push_ack_if.src axiWriteRcvDone,
    a2c_push_ack_if.src axiWriteEndsSndDone,
    a2c_push_ack_if.src axiWriteEndsRcvDone,
    a2c_push_ack_if.src ahbSndDone,
    a2c_push_ack_if.src ahbRcvDone,
    a2c_push_ack_if.src ahbEndsSndDone,
    a2c_push_ack_if.src ahbEndsRcvDone,
    a2c_push_ack_if.src mcSndDone,
    a2c_push_ack_if.src mcRcvDone,
    a2c_push_ack_if.src mcEndsSndDone,
    a2c_push_ack_if.src mcEndsRcvDone,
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
