//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadRcv
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axiReadRcv
module axiReadRcv
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import axiTypes_package::*;
(
    a2c_axi_read_if.dst inA,
    a2c_axi_read_if.dst inB,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "axi_read";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [AX_LANES-1:0] finished, pass;

    axiRdRcvLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_A), .AW($bits(inA.araddr)), .DW($bits(inA.rdata)), .IW($bits(inA.arid)),
                   .AUW($bits(inA.aruser)), .DUW($bits(inA.ruser)), .HAS_USER(1'b0), .FAULTS(1'b0)) uLaneA (
        .arvalid(inA.arvalid), .arready(inA.arready), .arid(inA.arid), .araddr(inA.araddr), .arlen(inA.arlen),
        .arsize(inA.arsize), .arburst(inA.arburst), .aruser(inA.aruser), .rvalid(inA.rvalid), .rready(inA.rready),
        .rid(inA.rid), .rdata(inA.rdata), .rresp(inA.rresp), .rlast(inA.rlast), .ruser(inA.ruser), .cyc,
        .finished(finished[AX_LANE_A]), .pass(pass[AX_LANE_A]), .clk, .rst_n);
    axiRdRcvLane #(`BENCH_NAME(BENCH) .STREAM(AX_LANE_B), .AW($bits(inB.araddr)), .DW($bits(inB.rdata)), .IW($bits(inB.arid)),
                   .AUW($bits(inB.aruser)), .DUW($bits(inB.ruser)), .HAS_USER(1'b1), .FAULTS(1'b1)) uLaneB (
        .arvalid(inB.arvalid), .arready(inB.arready), .arid(inB.arid), .araddr(inB.araddr), .arlen(inB.arlen),
        .arsize(inB.arsize), .arburst(inB.arburst), .aruser(inB.aruser), .rvalid(inB.rvalid), .rready(inB.rready),
        .rid(inB.rid), .rdata(inB.rdata), .rresp(inB.rresp), .rlast(inB.rlast), .ruser(inB.ruser), .cyc,
        .finished(finished[AX_LANE_B]), .pass(pass[AX_LANE_B]), .clk, .rst_n);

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

endmodule: axiReadRcv
