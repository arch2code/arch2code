//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=pushAckEnds
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: pushAckEnds
module pushAckEnds
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src outA,
    a2c_push_ack_if.src outB,
    a2c_push_ack_if.src outC,
    a2c_push_ack_if.dst inA,
    a2c_push_ack_if.dst inB,
    a2c_push_ack_if.dst inC,
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
pushAckSnd uEndSnd (
    .outA (outA),
    .outB (outB),
    .outC (outC),
    .done (sndDone),
    .clk (clk),
    .rst_n (rst_n)
);

pushAckRcv uEndRcv (
    .inA (inA),
    .inB (inB),
    .inC (inC),
    .done (rcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: pushAckEnds
