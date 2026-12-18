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
    a2c_rdy_vld_if.src outRL,
    a2c_rdy_vld_if.src outRK,
    a2c_axi4_stream_if.src outSF,
    a2c_axi4_stream_if.src outSL,
    a2c_axi4_stream_if.src outSK,
    a2c_rdy_vld_if.dst inRL,
    a2c_rdy_vld_if.dst inRK,
    a2c_axi4_stream_if.dst inSF,
    a2c_axi4_stream_if.dst inSL,
    a2c_axi4_stream_if.dst inSK,
    a2c_axi_read_if.src outAF,
    a2c_axi_read_if.src outAL,
    a2c_axi_write_if.src outWF,
    a2c_axi_write_if.src outWL,
    a2c_axi_read_if.dst inAF,
    a2c_axi_read_if.dst inAL,
    a2c_axi_write_if.dst inWF,
    a2c_axi_write_if.dst inWL,
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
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
