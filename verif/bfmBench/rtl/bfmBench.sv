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
    input clk, rst_n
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

// GENERATED_CODE_END

endmodule: bfmBench
