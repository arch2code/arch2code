//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=popAckEnds
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: popAckEnds
module popAckEnds
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    pop_ack_if.src outA,
    pop_ack_if.src outB,
    pop_ack_if.src outC,
    pop_ack_if.dst inA,
    pop_ack_if.dst inB,
    pop_ack_if.dst inC,
    push_ack_if.src sndDone,
    push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
popAckSnd uEndSnd (
    .outA (outA),
    .outB (outB),
    .outC (outC),
    .done (sndDone),
    .clk (clk),
    .rst_n (rst_n)
);

popAckRcv uEndRcv (
    .inA (inA),
    .inB (inB),
    .inC (inC),
    .done (rcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: popAckEnds
