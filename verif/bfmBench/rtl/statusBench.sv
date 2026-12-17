//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=statusBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: statusBench
module statusBench
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    push_ack_if.src sndDone,
    push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    status_if #(.data_t(pay37St)) sndRcvA();
    status_if #(.data_t(pay1St)) sndRcvB();
    status_if #(.data_t(pay130St)) sndRcvC();

// Instances
statusSnd uSnd (
    .done (sndDone),
    .outA (sndRcvA),
    .outB (sndRcvB),
    .outC (sndRcvC),
    .clk (clk),
    .rst_n (rst_n)
);

statusRcv uRcv (
    .done (rcvDone),
    .inA (sndRcvA),
    .inB (sndRcvB),
    .inC (sndRcvC),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: statusBench
