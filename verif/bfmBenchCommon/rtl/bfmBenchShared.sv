// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// Set by a failed check in a bench's RTL relay lane, such as the ack, apb and
// axi lanes of verif/bfmBench. The relay has no done port, so the RTL
// receivers of those types fold it into their done report. It reaches a done
// report only when the receiver is RTL too, as in T4. Simulation only: under
// SYNTHESIS each receiver ties its copy to 0.
`ifndef SYNTHESIS
package benchRelay_package;
    bit failed = 1'b0;
endpackage
`endif

// An endpoint's done report to the voter, shared by every interface type's
// RTL sender and receiver. Once finished is high it pushes {pass, ran} and
// holds push until ack. ran is 1 when +bench= selected BENCH, and always
// under SYNTHESIS; an unselected endpoint's lanes finish at once, so it
// reports with ran 0. hold withholds the report of a selected endpoint
// (oracle control G17). If pass falls after a passing report, as when a
// request past the n-th arrives, it pushes a second report with pass 0, and
// the voter fails the run on it. The data is taken when push rises and held
// until the ack.
module benchDoneReport
    import bfmBenchTypes_package::*;
`ifndef SYNTHESIS
#(
    parameter string BENCH = ""
)
`endif
(
    a2c_push_ack_if.src done,
    input logic finished,
    input logic pass,
    input logic hold,
    input clk, rst_n
);
    `include "bfmBenchShared.svh"

`ifndef SYNTHESIS
    bit ran;

    initial begin
        ran = benchSelected(BENCH);
    end
`else
    localparam bit ran = 1'b1;
`endif

    `DFF_INST(logic, donePush)
    `DFF_INST(logic, doneSent)
    `DFF_INST(logic, sentPass)

    // Built in a doneSt first: Xcelium rejects an assignment pattern on
    // done.data, whose type is the interface's type parameter (*E,APTMAP).
    doneSt doneData;

    always_comb begin
        n_donePush = donePush;
        n_doneSent = doneSent;
        n_sentPass = sentPass;
        if (donePush && done.ack) begin
            n_donePush = 1'b0;
            n_doneSent = 1'b1;
        end else if (!donePush && ((finished && !doneSent && !(ran && hold)) || (doneSent && sentPass && !pass))) begin
            n_donePush = 1'b1;
            n_sentPass = pass;
        end
        done.push = donePush;
        doneData = '{pass: benchBit1T'(sentPass), ran: benchBit1T'(ran)};
        done.data = doneData;
    end

endmodule: benchDoneReport
