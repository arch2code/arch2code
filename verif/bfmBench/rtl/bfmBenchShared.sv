// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// An endpoint's done report to the voter, shared by every interface type's
// RTL sender and receiver. Once finished is high it pushes {pass, ran} and
// holds push until ack, once. ran is 1 when +bench= selected BENCH; an
// unselected endpoint's lanes finish at once, so it reports with ran 0.
// hold withholds the report of a selected endpoint (oracle control G17).
module benchDoneReport
    import bfmBenchTypes_package::*;
#(
    parameter string BENCH = ""
) (
    push_ack_if.src done,
    input logic finished,
    input logic pass,
    input logic hold,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

    bit ran;

    initial begin
        ran = benchSelected(BENCH);
    end

    `DFF_INST(logic, donePush)
    `DFF_INST(logic, doneSent)

    always_comb begin
        n_donePush = donePush;
        n_doneSent = doneSent;
        if (donePush && done.ack) begin
            n_donePush = 1'b0;
            n_doneSent = 1'b1;
        end else if (finished && !doneSent && !donePush && !(ran && hold)) begin
            n_donePush = 1'b1;
        end
        done.push = donePush;
        done.data = '{pass: benchBit1T'(pass), ran: benchBit1T'(ran)};
    end

endmodule: benchDoneReport
