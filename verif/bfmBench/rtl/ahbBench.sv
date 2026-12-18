//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: ahbBench
module ahbBench
// Generated Import package statement(s)
import ahb_package::*;
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    a2c_push_ack_if.src endsSndDone,
    a2c_push_ack_if.src endsRcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_ahb_if #(.addr_t(ahbLaneAAddrSt), .data_t(ahbLaneADataSt)) sndRelayA();
    a2c_ahb_if #(.addr_t(ahbLaneBAddrSt), .data_t(ahbLaneBDataSt)) sndRelayB();
    a2c_ahb_if #(.addr_t(ahbLaneAAddrSt), .data_t(ahbLaneADataSt)) relayRcvA();
    a2c_ahb_if #(.addr_t(ahbLaneBAddrSt), .data_t(ahbLaneBDataSt)) relayRcvB();
    a2c_ahb_if #(.addr_t(ahbLaneAAddrSt), .data_t(ahbLaneADataSt)) endsRelayA();
    a2c_ahb_if #(.addr_t(ahbLaneBAddrSt), .data_t(ahbLaneBDataSt)) endsRelayB();
    a2c_ahb_if #(.addr_t(ahbLaneAAddrSt), .data_t(ahbLaneADataSt)) relayEndsA();
    a2c_ahb_if #(.addr_t(ahbLaneBAddrSt), .data_t(ahbLaneBDataSt)) relayEndsB();

// Instances
ahbSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .clk (clk),
    .rst_n (rst_n)
);

ahbRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

ahbRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

ahbEnds uEnds (
    .sndDone (endsSndDone),
    .rcvDone (endsRcvDone),
    .outA (endsRelayA),
    .outB (endsRelayB),
    .inA (relayEndsA),
    .inB (relayEndsB),
    .clk (clk),
    .rst_n (rst_n)
);

ahbRelay uRelay2 (
    .inA (endsRelayA),
    .inB (endsRelayB),
    .outA (relayEndsA),
    .outB (relayEndsB),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: ahbBench
