//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldEnds
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldEnds
module rdyVldEnds
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    rdy_vld_if.src outA,
    rdy_vld_if.src outB,
    rdy_vld_if.src outC,
    rdy_vld_if.src outN,
    rdy_vld_if.src outM1,
    rdy_vld_if.src outM2,
    rdy_vld_if.src outM4,
    rdy_vld_if.dst inA,
    rdy_vld_if.dst inB,
    rdy_vld_if.dst inC,
    rdy_vld_if.dst inN,
    rdy_vld_if.dst inM1,
    rdy_vld_if.dst inM2,
    rdy_vld_if.dst inM4,
    push_ack_if.src sndDone,
    push_ack_if.src rcvDone,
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
