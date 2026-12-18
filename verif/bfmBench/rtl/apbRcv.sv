//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=apbRcv
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: apbRcv
module apbRcv
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import apb_package::*;
(
    a2c_apb_if.dst inA,
    a2c_apb_if.dst inB,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END


    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "apb";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [AP_LANES-1:0] finished, pass;

    apbRcvLane #(`BENCH_NAME(BENCH) .STREAM(AP_LANE_A), .AW($bits(apbAddr8St)), .DW($bits(apbData32St)), .FAULTS(1'b0)) uLaneA (
        .psel(inA.psel), .penable(inA.penable), .pwrite(inA.pwrite), .paddr(inA.paddr), .pwdata(inA.pwdata),
        .pready(inA.pready), .prdata(inA.prdata), .pslverr(inA.pslverr), .cyc,
        .finished(finished[AP_LANE_A]), .pass(pass[AP_LANE_A]), .clk, .rst_n);
    apbRcvLane #(`BENCH_NAME(BENCH) .STREAM(AP_LANE_B), .AW($bits(apbAddr12St)), .DW($bits(apbData37St)), .FAULTS(1'b1)) uLaneB (
        .psel(inB.psel), .penable(inB.penable), .pwrite(inB.pwrite), .paddr(inB.paddr), .pwdata(inB.pwdata),
        .pready(inB.pready), .prdata(inB.prdata), .pslverr(inB.pslverr), .cyc,
        .finished(finished[AP_LANE_B]), .pass(pass[AP_LANE_B]), .clk, .rst_n);

    // Oracle control G17: +bad_nodone withholds the done report.
`ifndef SYNTHESIS
    bit noDone;
    initial begin
        noDone = $test$plusargs("bad_nodone");
    end
`else
    localparam bit noDone = 1'b0;
`endif

    // A failed check in an RTL relay lane fails this report too.
    // benchRelay_package exists only in simulation.
    logic relayFailed;
`ifndef SYNTHESIS
    assign relayFailed = benchRelay_package::failed;
`else
    assign relayFailed = 1'b0;
`endif

    benchDoneReport `BENCH_NAME_ONLY(BENCH) uDone (.done, .finished(&finished), .pass(&pass && !relayFailed),
                                                   .hold(noDone), .clk, .rst_n);

endmodule: apbRcv
