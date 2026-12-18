//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldEnds
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldEnds
module rdyVldEnds
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_rdy_vld_if.src outA,
    a2c_rdy_vld_if.src outB,
    a2c_rdy_vld_if.src outC,
    a2c_rdy_vld_if.src outN,
    a2c_rdy_vld_if.src outM1,
    a2c_rdy_vld_if.src outM2,
    a2c_rdy_vld_if.src outM4,
    a2c_rdy_vld_if.dst inA,
    a2c_rdy_vld_if.dst inB,
    a2c_rdy_vld_if.dst inC,
    a2c_rdy_vld_if.dst inN,
    a2c_rdy_vld_if.dst inM1,
    a2c_rdy_vld_if.dst inM2,
    a2c_rdy_vld_if.dst inM4,
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
rdyVldSnd uEndSnd (
    .outA (outA),
    .outB (outB),
    .outC (outC),
    .outN (outN),
    .outM1 (outM1),
    .outM2 (outM2),
    .outM4 (outM4),
    .done (sndDone),
    .clk (clk),
    .rst_n (rst_n)
);

rdyVldRcv uEndRcv (
    .inA (inA),
    .inB (inB),
    .inC (inC),
    .inN (inN),
    .inM1 (inM1),
    .inM2 (inM2),
    .inM4 (inM4),
    .done (rcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: rdyVldEnds
