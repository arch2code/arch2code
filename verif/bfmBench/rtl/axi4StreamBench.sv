//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axi4StreamBench
// GENERATED_CODE_BEGIN --template=moduleInterfacesInstances
//module as defined by block: axi4StreamBench
module axi4StreamBench
// Generated Import package statement(s)
import axi4Stream_package::*;
import bfmBenchTypes_package::*;
(
    a2c_push_ack_if.src sndDone,
    a2c_push_ack_if.src rcvDone,
    a2c_push_ack_if.src endsSndDone,
    a2c_push_ack_if.src endsRcvDone,
    input clk, rst_n
);

    // Interface Instances, needed for between instanced modules inside this module
    a2c_axi4_stream_if #(.tdata_t(asData40St), .tid_t(asIdSt), .tdest_t(asDestSt)) sndRelayA();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt), .tuser_t(asUserSt)) sndRelayB();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt)) sndRelayN();
    a2c_axi4_stream_if #(.tdata_t(asData40St), .tid_t(asIdSt), .tdest_t(asDestSt)) relayRcvA();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt), .tuser_t(asUserSt)) relayRcvB();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt)) relayRcvN();
    a2c_axi4_stream_if #(.tdata_t(asData40St), .tid_t(asIdSt), .tdest_t(asDestSt)) endsRelayA();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt), .tuser_t(asUserSt)) endsRelayB();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt)) endsRelayN();
    a2c_axi4_stream_if #(.tdata_t(asData40St), .tid_t(asIdSt), .tdest_t(asDestSt)) relayEndsA();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt), .tuser_t(asUserSt)) relayEndsB();
    a2c_axi4_stream_if #(.tdata_t(pay64St), .tid_t(asIdSt), .tdest_t(asDestSt)) relayEndsN();

// Instances
axi4StreamSnd uSnd (
    .done (sndDone),
    .outA (sndRelayA),
    .outB (sndRelayB),
    .outN (sndRelayN),
    .clk (clk),
    .rst_n (rst_n)
);

axi4StreamRelay uRelay (
    .inA (sndRelayA),
    .inB (sndRelayB),
    .inN (sndRelayN),
    .outA (relayRcvA),
    .outB (relayRcvB),
    .outN (relayRcvN),
    .clk (clk),
    .rst_n (rst_n)
);

axi4StreamRcv uRcv (
    .done (rcvDone),
    .inA (relayRcvA),
    .inB (relayRcvB),
    .inN (relayRcvN),
    .clk (clk),
    .rst_n (rst_n)
);

axi4StreamEnds uEnds (
    .sndDone (endsSndDone),
    .rcvDone (endsRcvDone),
    .outA (endsRelayA),
    .outB (endsRelayB),
    .outN (endsRelayN),
    .inA (relayEndsA),
    .inB (relayEndsB),
    .inN (relayEndsN),
    .clk (clk),
    .rst_n (rst_n)
);

axi4StreamRelay uRelay2 (
    .inA (endsRelayA),
    .inB (endsRelayB),
    .inN (endsRelayN),
    .outA (relayEndsA),
    .outB (relayEndsB),
    .outN (relayEndsN),
    .clk (clk),
    .rst_n (rst_n)
);

// GENERATED_CODE_END

endmodule: axi4StreamBench
