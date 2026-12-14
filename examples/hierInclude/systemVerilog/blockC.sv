// GENERATED_CODE_PARAM --block=blockC
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: blockC
module blockC
// Generated Import package statement(s)
import hierIncludeC_package::*;
import hierInclude_package::*;
(
    a2c_rdy_vld_if.dst eh2c,
    a2c_req_ack_if.dst b2C,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_rdy_vld_if #(.data_t(cSt)) cx2y();
    a2c_rdy_vld_if #(.data_t(cSt)) cx2z();

// Instances
blockCX uBlockCX (
    .anInterface (eh2c),
    .b2C (b2C),
    .cx2y (cx2y),
    .cx2z (cx2z),
    .clk (clk),
    .rst_n (rst_n)
);

blockCY uBlockCY (
    .x (cx2y),
    .clk (clk),
    .rst_n (rst_n)
);

blockCZ uBlockCZ (
    .x (cx2z),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: blockC