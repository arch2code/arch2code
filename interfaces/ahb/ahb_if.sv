// AMBA AHB-Lite Protocol, one manager and one subordinate on a point-to-point link.
// The src end is the manager with its decoder and response mux, so it drives hsel
// and the subordinate's hready input. With one subordinate on the link it drives
// hready = hreadyout.
interface ahb_if #(
        parameter type addr_t = logic [31:0],
        parameter type data_t = logic [31:0]
    );

    // Address phase
    /* verilator lint_off UNUSEDSIGNAL */
    addr_t          haddr;
    logic           hsel;
    logic [1:0]     htrans;
    logic           hwrite; // one write, zero read
    logic [2:0]     hsize;
    logic [2:0]     hburst;
    logic [3:0]     hprot;
    logic           hmastlock;

    // Data phase
    data_t          hwdata;
    logic           hready;    // into the subordinate
    logic           hreadyout; // from the subordinate
    data_t          hrdata;
    logic           hresp; // one ERROR, zero OKAY
    /* verilator lint_on UNUSEDSIGNAL */

    // Source
    modport src (
        output haddr, hsel, htrans, hwrite, hsize, hburst, hprot, hmastlock, hwdata, hready,
        input  hreadyout, hrdata, hresp
    );

    // Destination
    modport dst (
        input  haddr, hsel, htrans, hwrite, hsize, hburst, hprot, hmastlock, hwdata, hready,
        output hreadyout, hrdata, hresp
    );

endinterface : ahb_if
