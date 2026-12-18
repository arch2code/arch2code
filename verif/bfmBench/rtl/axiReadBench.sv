//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axiReadBench
module axiReadBench
// Generated Import package statement(s)
import axiTypes_package::*;
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    a2c_push_ack_if.src endsSndDone,
    a2c_push_ack_if.src endsRcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) sndRelayA();
    a2c_axi_read_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .aruser_t(axiUser5St), .ruser_t(axiUser3St), .id_t(axiIdB2T)) sndRelayB();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) relayRcvA();
    a2c_axi_read_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .aruser_t(axiUser5St), .ruser_t(axiUser3St), .id_t(axiIdB2T)) relayRcvB();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) endsRelayA();
    a2c_axi_read_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .aruser_t(axiUser5St), .ruser_t(axiUser3St), .id_t(axiIdB2T)) endsRelayB();
    a2c_axi_read_if #(.addr_t(axiAddrASt), .data_t(axiDataASt)) relayEndsA();
    a2c_axi_read_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .aruser_t(axiUser5St), .ruser_t(axiUser3St), .id_t(axiIdB2T)) relayEndsB();

// Instances
axiReadSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .clk (clk),
    .rst_n (rst_n)
);

axiReadRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

axiReadRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

axiReadEnds uEnds (
    .sndDone (endsSndDone),
    .rcvDone (endsRcvDone),
    .outA (endsRelayA),
    .outB (endsRelayB),
    .inA (relayEndsA),
    .inB (relayEndsB),
    .clk (clk),
    .rst_n (rst_n)
);

axiReadRelay uRelay2 (
    .inA (endsRelayA),
    .inB (endsRelayB),
    .outA (relayEndsA),
    .outB (relayEndsB),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: axiReadBench
