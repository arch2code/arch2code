//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbRcv
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: ahbRcv
module ahbRcv
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
import ahb_package::*;
(
    a2c_ahb_if.dst inA,
    a2c_ahb_if.dst inB,
    a2c_push_ack_if.src done,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END


    `include "bfmBenchName.svh"
`ifndef SYNTHESIS
    localparam string BENCH = "ahb";
`endif

    // Edges since reset release; the first edge that can transfer is clock
    // BENCH_FIRST_CLOCK.
    `DFF_INST(benchCountT, cyc)
    assign n_cyc = cyc + 32'd1;

    logic [AH_LANES-1:0] finished, pass;

    ahbRcvLane #(`BENCH_NAME(BENCH) .STREAM(AH_LANE_A), .AW($bits(ahbLaneAAddrSt)), .DW($bits(ahbLaneADataSt)), .FAULTS(1'b0)) uLaneA (
        .hsel(inA.hsel), .haddr(inA.haddr), .htrans(inA.htrans), .hwrite(inA.hwrite), .hsize(inA.hsize),
        .hburst(inA.hburst), .hprot(inA.hprot), .hmastlock(inA.hmastlock), .hwdata(inA.hwdata), .hready(inA.hready),
        .hreadyout(inA.hreadyout), .hrdata(inA.hrdata), .hresp(inA.hresp), .cyc,
        .finished(finished[AH_LANE_A]), .pass(pass[AH_LANE_A]), .clk, .rst_n);
    ahbRcvLane #(`BENCH_NAME(BENCH) .STREAM(AH_LANE_B), .AW($bits(ahbLaneBAddrSt)), .DW($bits(ahbLaneBDataSt)), .FAULTS(1'b1)) uLaneB (
        .hsel(inB.hsel), .haddr(inB.haddr), .htrans(inB.htrans), .hwrite(inB.hwrite), .hsize(inB.hsize),
        .hburst(inB.hburst), .hprot(inB.hprot), .hmastlock(inB.hmastlock), .hwdata(inB.hwdata), .hready(inB.hready),
        .hreadyout(inB.hreadyout), .hrdata(inB.hrdata), .hresp(inB.hresp), .cyc,
        .finished(finished[AH_LANE_B]), .pass(pass[AH_LANE_B]), .clk, .rst_n);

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

endmodule: ahbRcv
