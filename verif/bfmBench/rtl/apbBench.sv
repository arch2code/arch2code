//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=apbBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: apbBench
module apbBench
// Generated Import package statement(s)
import apb_package::*;
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    a2c_push_ack_if.src endsSndDone,
    a2c_push_ack_if.src endsRcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_apb_if #(.addr_t(apbAddr8St), .data_t(apbData32St)) sndRelayA();
    a2c_apb_if #(.addr_t(apbAddr12St), .data_t(apbData37St)) sndRelayB();
    a2c_apb_if #(.addr_t(apbAddr8St), .data_t(apbData32St)) relayRcvA();
    a2c_apb_if #(.addr_t(apbAddr12St), .data_t(apbData37St)) relayRcvB();
    a2c_apb_if #(.addr_t(apbAddr8St), .data_t(apbData32St)) endsRelayA();
    a2c_apb_if #(.addr_t(apbAddr12St), .data_t(apbData37St)) endsRelayB();
    a2c_apb_if #(.addr_t(apbAddr8St), .data_t(apbData32St)) relayEndsA();
    a2c_apb_if #(.addr_t(apbAddr12St), .data_t(apbData37St)) relayEndsB();

// Instances
apbSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .clk (clk),
    .rst_n (rst_n)
);

apbRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

apbRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .clk (clk),
    .rst_n (rst_n)
);

apbEnds uEnds (
    .sndDone (endsSndDone),
    .rcvDone (endsRcvDone),
    .outA (endsRelayA),
    .outB (endsRelayB),
    .inA (relayEndsA),
    .inB (relayEndsB),
    .clk (clk),
    .rst_n (rst_n)
);

apbRelay uRelay2 (
    .inA (endsRelayA),
    .inB (endsRelayB),
    .outA (relayEndsA),
    .outB (relayEndsB),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: apbBench
