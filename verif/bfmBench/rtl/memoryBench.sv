//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=memoryBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: memoryBench
module memoryBench
// Generated Import package statement(s)
import memory_package::*;
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_memory_if #(.addr_t(meAddrSt), .data_t(pay37St)) sndRcvA();
    a2c_memory_if #(.addr_t(meAddrSt), .data_t(pay130St)) sndRcvB();

// Instances
memorySnd uSnd (
    .done (sndDone),
    .outA (sndRcvA),
    .outB (sndRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

memoryRcv uRcv (
    .done (rcvDone),
    .inA (sndRcvA),
    .inB (sndRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: memoryBench
