// GENERATED_CODE_PARAM --block=mixed
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: mixed
module mixed
// Generated Import package statement(s)
import mixedBlockC_package::*;
import mixed_package::*;
(
    a2c_apb_if.dst cpu_main,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_req_ack_if #(.data_t(aSt), .rdata_t(aASt)) aStuffIf();
    a2c_rdy_vld_if #(.data_t(seeSt)) cStuffIf();
    a2c_notify_ack_if #() startDone();
    a2c_rdy_vld_if #(.data_t(seeSt)) dupIf();
    a2c_apb_if #(.addr_t(apbAddrSt), .data_t(apbDataSt)) apbReg_uBlockA();
    a2c_apb_if #(.addr_t(apbAddrSt), .data_t(apbDataSt)) apbReg_uBlockB();
    a2c_apb_if #(.addr_t(apbAddrSt), .data_t(apbDataSt)) apbReg_uBlockG();

// Instances
blockA uBlockA (
    .aStuffIf (aStuffIf),
    .cStuffIf (cStuffIf),
    .startDone (startDone),
    .dupIf (dupIf),
    .apbReg (apbReg_uBlockA),
    .clk (clk),
    .rst_n (rst_n)
);

apbDecode uAPBDecode (
    .cpu_main (cpu_main),
    .apbReg_uBlockA (apbReg_uBlockA),
    .apbReg_uBlockB (apbReg_uBlockB),
    .apbReg_uBlockG (apbReg_uBlockG),
    .clk (clk),
    .rst_n (rst_n)
);

blockC uBlockC (
    .see (cStuffIf),
    .clk (clk),
    .rst_n (rst_n)
);

blockB uBlockB (
    .btod (aStuffIf),
    .startDone (startDone),
    .dupIf (dupIf),
    .apbReg (apbReg_uBlockB),
    .clk (clk),
    .rst_n (rst_n)
);

blockG #(.fred(0)) uBlockG (
    .apbReg (apbReg_uBlockG),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: mixed