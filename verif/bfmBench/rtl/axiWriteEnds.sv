//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteEnds
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axiWriteEnds
module axiWriteEnds
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axiTypes_package::*;
(
    a2c_axi_write_if.src outA,
    a2c_axi_write_if.src outB,
    a2c_axi_write_if.dst inA,
    a2c_axi_write_if.dst inB,
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
axiWriteSnd uEndSnd (
    .outA (outA),
    .outB (outB),
    .done (sndDone),
    .clk (clk),
    .rst_n (rst_n)
);

axiWriteRcv uEndRcv (
    .inA (inA),
    .inB (inB),
    .done (rcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: axiWriteEnds
