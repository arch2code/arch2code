//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=uvmReuseTock
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: uvmReuseTock
module uvmReuseTock
// Generated Import package statement(s)
import uvmReuse_package::*;
(
    a2c_push_ack_if.dst in,
    input clkTock, rstTock_n
);

    // Default-domain aliases: the bare flop macros expand to clk / rst_n
    wire clk = clkTock;
    wire rst_n = rstTock_n;

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    // ack is registered: it rises the cycle after push and drops for a cycle
    // after each transfer, so the port takes one count every 2 clkTock clocks.
    `DFF_INST(logic, inAck)

    assign n_inAck = in.push && !inAck;
    assign in.ack = inAck;

endmodule: uvmReuseTock
