//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=twoClkSink
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: twoClkSink
module twoClkSink
// Generated Import package statement(s)
import twoClkIp_package::*;
(
    a2c_rdy_vld_if.dst in,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    // Mirrors the model: accept a word on every clock, so rdy is tied high.
    // lastData and received are kept only so the handshake is observable in
    // a waveform.
    `DFF_INST(logic[$clog2(TWO_CLK_BURST_WORDS+1)-1:0], received)
    `DFF_INST(twoClkDataT, lastData)

    assign in.rdy = 1'b1;

    always_comb begin
        n_received = received;
        n_lastData = lastData;
        if (in.vld) begin
            n_lastData = in.data.data;
            if (32'(received) < TWO_CLK_BURST_WORDS) begin
                n_received = received + 1'b1;
            end
        end
    end

endmodule: twoClkSink
