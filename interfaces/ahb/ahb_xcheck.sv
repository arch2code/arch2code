// Fails the run on the first X or Z at an ahb port of an HDL wrapper.
// hsel, htrans, hready, hreadyout and hresp are always checked. An address
// phase that is not IDLE, hsel high and htrans NONSEQ, SEQ or BUSY, qualifies
// haddr, hwrite, hsize, hburst, hprot and hmastlock. A NONSEQ or SEQ address
// phase that hreadyout takes starts a data phase, which qualifies hwdata on a
// write on every clock until hreadyout ends it, and hrdata on a read in its
// last clock, hreadyout high, when hresp is OKAY, as a read answered ERROR
// has no data.
`include "a2c_if_names.svh"
module ahb_xcheck (
    input logic clk,
    input logic rst_n,
    `A2C_IF(ahb)  intf
);
`include "a2c_xcheck.svh"

    // A transfer is in its data phase, and whether it is a write.
    bit dataPhase;
    bit dataWrite;

    always @(negedge clk) begin
        if (!xzCheckEnabled()) begin
            dataPhase = 1'b0;
        end else begin
            if ($isunknown(intf.hsel)) begin
                xzFail("hsel");
            end else if ($isunknown(intf.htrans)) begin
                xzFail("htrans");
            end else if ($isunknown(intf.hready)) begin
                xzFail("hready");
            end else if ($isunknown(intf.hreadyout)) begin
                xzFail("hreadyout");
            end else if ($isunknown(intf.hresp)) begin
                xzFail("hresp");
            end else if (intf.hsel && intf.htrans != 2'b00 && $isunknown(intf.haddr)) begin
                xzFail("haddr");
            end else if (intf.hsel && intf.htrans != 2'b00 && $isunknown(intf.hwrite)) begin
                xzFail("hwrite");
            end else if (intf.hsel && intf.htrans != 2'b00 && $isunknown(intf.hsize)) begin
                xzFail("hsize");
            end else if (intf.hsel && intf.htrans != 2'b00 && $isunknown(intf.hburst)) begin
                xzFail("hburst");
            end else if (intf.hsel && intf.htrans != 2'b00 && $isunknown(intf.hprot)) begin
                xzFail("hprot");
            end else if (intf.hsel && intf.htrans != 2'b00 && $isunknown(intf.hmastlock)) begin
                xzFail("hmastlock");
            end else if (dataPhase && dataWrite && $isunknown(intf.hwdata)) begin
                xzFail("hwdata");
            end else if (dataPhase && !dataWrite && intf.hreadyout && !intf.hresp && $isunknown(intf.hrdata)) begin
                xzFail("hrdata");
            end
            if (intf.hreadyout === 1'b1) begin
                dataPhase = intf.hsel === 1'b1 && intf.htrans[1] === 1'b1;
                dataWrite = intf.hwrite === 1'b1;
            end
        end
    end

endmodule : ahb_xcheck
