//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamEnds
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axi4StreamEnds
module axi4StreamEnds
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axi4Stream_package::*;
(
    axi4_stream_if.src outA,
    axi4_stream_if.src outB,
    axi4_stream_if.src outN,
    axi4_stream_if.dst inA,
    axi4_stream_if.dst inB,
    axi4_stream_if.dst inN,
    push_ack_if.src sndDone,
    push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
axi4StreamSnd uEndSnd (
    .outA (outA),
    .outB (outB),
    .outN (outN),
    .done (sndDone),
    .clk (clk),
    .rst_n (rst_n)
);

axi4StreamRcv uEndRcv (
    .inA (inA),
    .inB (inB),
    .inN (inN),
    .done (rcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: axi4StreamEnds
