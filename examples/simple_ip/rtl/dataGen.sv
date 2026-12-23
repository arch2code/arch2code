//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=dataGen
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: dataGen
module dataGen
// Generated Import package statement(s)
import simple_ip_package::*;
(
    push_ack_if.src out,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    // Push one marked word on out, as the model's driveOut does: data 0xA5,
    // marker 1. The firmware reads the 0xA5 back through uIp's ipLastData.
    localparam simpleData8T DATA_GEN_MARKER_DATA = simpleData8T'(8'hA5);

    // push comes from state and reset only, never from ack: it is held with
    // its data until the cycle where push && ack, then drops for good.
    `DFF_INST(logic, pushed)

    assign out.push        = rst_n && !pushed;
    assign out.data.marker = 1'b1;
    assign out.data.data   = DATA_GEN_MARKER_DATA;

    always_comb begin
        n_pushed = pushed;
        if (out.push && out.ack) begin
            n_pushed = 1'b1;
        end
    end

endmodule: dataGen
