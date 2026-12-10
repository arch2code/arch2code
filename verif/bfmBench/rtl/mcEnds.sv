//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcEnds
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: mcEnds
module mcEnds
// Generated Import package statement(s)
import axiTypes_package::*;
import multicycle_package::*;
import bfmBenchTypes_package::*;
(
    rdy_vld_if.src outRL,
    rdy_vld_if.src outRK,
    axi4_stream_if.src outSF,
    axi4_stream_if.src outSL,
    axi4_stream_if.src outSK,
    rdy_vld_if.dst inRL,
    rdy_vld_if.dst inRK,
    axi4_stream_if.dst inSF,
    axi4_stream_if.dst inSL,
    axi4_stream_if.dst inSK,
    axi_read_if.src outAF,
    axi_read_if.src outAL,
    axi_write_if.src outWF,
    axi_write_if.src outWL,
    axi_read_if.dst inAF,
    axi_read_if.dst inAL,
    axi_write_if.dst inWF,
    axi_write_if.dst inWL,
    push_ack_if.src sndDone,
    push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
mcSnd uEndSnd (
    .outRL (outRL),
    .outRK (outRK),
    .outSF (outSF),
    .outSL (outSL),
    .outSK (outSK),
    .outAF (outAF),
    .outAL (outAL),
    .outWF (outWF),
    .outWL (outWL),
    .done (sndDone),
    .clk (clk),
    .rst_n (rst_n)
);

mcRcv uEndRcv (
    .inRL (inRL),
    .inRK (inRK),
    .inSF (inSF),
    .inSL (inSL),
    .inSK (inSK),
    .inAF (inAF),
    .inAL (inAL),
    .inWF (inWF),
    .inWL (inWL),
    .done (rcvDone),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: mcEnds
