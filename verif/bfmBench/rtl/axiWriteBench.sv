//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axiWriteBench
module axiWriteBench
// Generated Import package statement(s)
import axiTypes_package::*;
import bfmBenchTypes_package::*;
(
    push_ack_if.src sndDone,
    push_ack_if.src rcvDone,
    push_ack_if.src endsSndDone,
    push_ack_if.src endsRcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) sndRelayA();
    axi_write_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .strb_t(axiStrbBSt), .awuser_t(axiUser5St), .wuser_t(axiUser3St), .buser_t(axiUser3St), .id_t(axiIdB2T)) sndRelayB();
    axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) relayRcvA();
    axi_write_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .strb_t(axiStrbBSt), .awuser_t(axiUser5St), .wuser_t(axiUser3St), .buser_t(axiUser3St), .id_t(axiIdB2T)) relayRcvB();
    axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) endsRelayA();
    axi_write_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .strb_t(axiStrbBSt), .awuser_t(axiUser5St), .wuser_t(axiUser3St), .buser_t(axiUser3St), .id_t(axiIdB2T)) endsRelayB();
    axi_write_if #(.addr_t(axiAddrASt), .data_t(axiDataASt), .strb_t(axiStrbASt)) relayEndsA();
    axi_write_if #(.addr_t(axiAddrBSt), .data_t(axiDataBSt), .strb_t(axiStrbBSt), .awuser_t(axiUser5St), .wuser_t(axiUser3St), .buser_t(axiUser3St), .id_t(axiIdB2T)) relayEndsB();

// Instances
axiWriteSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .clk (clk),
    .rst_n (rst_n)
);

axiWriteRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

axiWriteRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

axiWriteEnds uEnds (
    .sndDone (endsSndDone),
    .rcvDone (endsRcvDone),
    .outA (endsRelayA),
    .outB (endsRelayB),
    .inA (relayEndsA),
    .inB (relayEndsB),
    .clk (clk),
    .rst_n (rst_n)
);

axiWriteRelay uRelay2 (
    .inA (endsRelayA),
    .inB (endsRelayB),
    .outA (relayEndsA),
    .outB (relayEndsB),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: axiWriteBench
