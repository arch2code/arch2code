//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadEnds
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axiReadEnds
module axiReadEnds
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axiTypes_package::*;
(
    a2c_axi_read_if.src outA,
    a2c_axi_read_if.src outB,
    a2c_axi_read_if.dst inA,
    a2c_axi_read_if.dst inB,
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
axiReadSnd uEndSnd (
    .outA (outA),
    .outB (outB),
    .done (sndDone),
    .clk (clk),
    .rst_n (rst_n)
);

axiReadRcv uEndRcv (
    .inA (inA),
    .inB (inB),
    .done (rcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: axiReadEnds
