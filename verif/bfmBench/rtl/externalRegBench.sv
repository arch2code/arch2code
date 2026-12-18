//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=externalRegBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: externalRegBench
module externalRegBench
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_external_reg_if #(.data_t(pay37St)) sndRcvA();
    a2c_external_reg_if #(.data_t(pay130St)) sndRcvB();

// Instances
externalRegSnd uSnd (
    .done (sndDone),
    .outA (sndRcvA),
    .outB (sndRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

externalRegRcv uRcv (
    .done (rcvDone),
    .inA (sndRcvA),
    .inB (sndRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: externalRegBench
