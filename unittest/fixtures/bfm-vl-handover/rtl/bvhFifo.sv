//

// GENERATED_CODE_PARAM --block=bvhFifo
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: bvhFifo
module bvhFifo
// Generated Import package statement(s)
import bvh_package::*;
(
    a2c_rdy_vld_if.dst in,
    a2c_rdy_vld_if.src out,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

    // A push at an edge is visible on out the next cycle, so a beat leaves one
    // clock after it enters. in.rdy depends on the fill level, never on
    // out.rdy, so a full FIFO stops the source until the sink pops.
    // The pointers wrap by overflowing, so the depth has to be a power of two.
    // in.rdy also follows in.vld and in.data in the same clock: a beat with
    // its top bit set is refused at its first edge and taken at the next.
    // Only the refuse run sends such beats.
    localparam int unsigned PTR_W = $clog2(BVH_FIFO_DEPTH);
    localparam int unsigned REFUSE_BIT = $bits(bvhDataT) - 1;
    typedef bvhBeat [BVH_FIFO_DEPTH-1:0] entriesT;

    if ((BVH_FIFO_DEPTH & (BVH_FIFO_DEPTH - 1)) != 0) begin : gen_depthCheck
        $error("BVH_FIFO_DEPTH %0d is not a power of two", BVH_FIFO_DEPTH);
    end

    `DFFNR_INST(entriesT, entries)
    `DFF_INST(logic [PTR_W-1:0], wrPtr)
    `DFF_INST(logic [PTR_W-1:0], rdPtr)
    `DFF_INST(logic [PTR_W:0], count)
    `DFF_INST(logic, refused)

    logic push, pop;

    assign in.rdy  = (count != (PTR_W+1)'(BVH_FIFO_DEPTH)) && !(in.vld && in.data.data[REFUSE_BIT] && !refused);
    assign out.vld = (count != '0);
    assign out.data = entries[rdPtr];
    assign push = in.vld && in.rdy;
    assign pop  = out.vld && out.rdy;

    always_comb begin
        n_entries = entries;
        n_wrPtr   = wrPtr;
        n_rdPtr   = rdPtr;
        n_count   = count;
        if (push) begin
            n_entries[wrPtr] = in.data;
            n_wrPtr = wrPtr + PTR_W'(1);
        end
        if (pop) begin
            n_rdPtr = rdPtr + PTR_W'(1);
        end
        n_count = count + (PTR_W+1)'(push) - (PTR_W+1)'(pop);
        n_refused = in.vld && !in.rdy;
    end

endmodule: bvhFifo
