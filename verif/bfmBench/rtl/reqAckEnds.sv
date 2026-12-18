//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckEnds
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: reqAckEnds
module reqAckEnds
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    req_ack_if.src outA,
    req_ack_if.src outB,
    req_ack_if.src outC,
    req_ack_if.dst inA,
    req_ack_if.dst inB,
    req_ack_if.dst inC,
    push_ack_if.src sndDone,
    push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
reqAckSnd uEndSnd (
    .outA (outA),
    .outB (outB),
    .outC (outC),
    .done (sndDone),
    .clk (clk),
    .rst_n (rst_n)
);

reqAckRcv uEndRcv (
    .inA (inA),
    .inB (inB),
    .inC (inC),
    .done (rcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: reqAckEnds
