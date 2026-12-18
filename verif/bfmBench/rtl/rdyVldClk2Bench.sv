//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldClk2Bench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: rdyVldClk2Bench
module rdyVldClk2Bench
// Generated Import package statement(s)
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    input clk2, rst2_n
);

    // Default-domain aliases: the bare flop macros expand to clk / rst_n
    wire clk = clk2;
    wire rst_n = rst2_n;

    // Interface Instances, needed for between instanced modules inside this module
    a2c_rdy_vld_if #(.data_t(pay1St)) sndRelayA();
    a2c_rdy_vld_if #(.data_t(pay37St)) sndRelayB();
    a2c_rdy_vld_if #(.data_t(pay1St)) relayRcvA();
    a2c_rdy_vld_if #(.data_t(pay37St)) relayRcvB();

// Instances
rdyVldClk2Snd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .clk2 (clk2),
    .rst2_n (rst2_n)
);

rdyVldClk2Relay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .clk2 (clk2),
    .rst2_n (rst2_n)
);

rdyVldClk2Rcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .clk2 (clk2),
    .rst2_n (rst2_n)
);

// GENERATED_CODE_END

endmodule: rdyVldClk2Bench
