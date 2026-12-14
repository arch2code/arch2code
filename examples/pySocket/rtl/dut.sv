//

// GENERATED_CODE_PARAM --block=dut
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: dut
module dut
// Generated Import package statement(s)
import pySocket_tb_package::*;
(
    a2c_req_ack_if.dst test_req_ack,
    a2c_req_ack_if.dst test2Python_req_ack,
    a2c_req_ack_if.src dut2Python_req_ack,
    a2c_push_ack_if.dst test_push_ack,
    a2c_pop_ack_if.dst test_pop_ack,
    a2c_push_ack_if.src dut2Python_push_ack,
    a2c_pop_ack_if.src dut2Python_pop_ack,
    a2c_notify_ack_if.dst test_notify_ack,
    a2c_notify_ack_if.src dut2Python_notify_ack,
    a2c_rdy_vld_if.dst test_rdy_vld,
    a2c_rdy_vld_if.src dut2Python_rdy_vld,
    a2c_axi4_stream_if.dst test_axi4_stream,
    a2c_axi4_stream_if.src dut2Python_axi4_stream,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module

// Instances
// GENERATED_CODE_END

endmodule: dut
