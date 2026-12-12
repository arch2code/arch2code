//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbEnds
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: ahbEnds
module ahbEnds
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import ahb_package::*;
(
    ahb_if.src outA,
    ahb_if.src outB,
    ahb_if.dst inA,
    ahb_if.dst inB,
    push_ack_if.src sndDone,
    push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
ahbSnd uEndSnd (
    .outA (outA),
    .outB (outB),
    .done (sndDone),
    .clk (clk),
    .rst_n (rst_n)
);

ahbRcv uEndRcv (
    .inA (inA),
    .inB (inB),
    .done (rcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: ahbEnds
