# axi4_stream BFM test plan

This plan lists what the `axi4_stream` BFMs (`axi4_stream_src_bfm`, `axi4_stream_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the model return-point check, the rules file, and the T0 to T5 topologies. This plan gives only what axi4_stream adds. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/axi4_stream/` and `/model_tests/axi4_stream/`. The reset cases run in `unittest/test_axi4_stream_reset_probe.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| X1 | A beat transfers on each rising edge where TVALID and TREADY are high. The source raises TVALID without waiting for TREADY, and holds TVALID and every payload signal until the transfer. | ARM IHI 0051 section 2.2; `rtl-interfaces` skill, section 3 |
| X2 | TDATA, TSTRB, TKEEP, TLAST, TID, TDEST and TUSER pass through unchanged, whatever their values, the reserved TKEEP low, TSTRB high combination included. TLAST marks packet boundaries, so it must arrive on the beat that carried it. | ARM IHI 0051 sections 2.4 to 2.7; `axi4_stream_if.yaml` |
| X3 | TUSER is optional. A port that binds no `tuser_t` has no TUSER, and one that binds it carries it. | `axi4_stream_if.yaml` |
| X4 | Q2 to Q11 and Q13 of the rdy_vld plan hold with TVALID as `vld` and TREADY as `rdy`. A beat already on the pins when a reset asserts stays high until the HDL takes it, as under Q13. | `specs/SIMULATOR_INTEGRATION.md` sections 9.10 and 9.11 |

## How the bench checks them

- `yaml/axi4Stream.yaml` declares three lanes. A has 40-bit TDATA, 4-bit TID and TDEST, and no TUSER. B has 64-bit TDATA and an 8-bit TUSER, and carries the faults. N has 64-bit TDATA, no TUSER, and `backpressure: false`.
- Beat k of a lane is the generator's payload for transfer k, cut into TDATA, TSTRB, TKEEP, TLAST, TID, TDEST and TUSER from bit 0 up. `model/axi4StreamLanes.h` builds it in C++. `rtl/axi4StreamLanes.sv` packs the same signals into one word and runs it through the rdy_vld lane modules of `rtl/rdyVldLanes.sv`, so every rdy_vld check, pattern and fault applies unchanged. A T1 model receiver passing every RTL beat proves the two packings agree.
- The generator's first beats are all zeros, all ones and a walking one, then random. So TKEEP and TSTRB are null, full, a walking one and random values, and TLAST is set on about half the random beats. Every beat is checked in order with its TLAST, so every packet boundary is checked.
- The RTL lanes print the packed word, `{TUSER, TDEST, TID, TLAST, TKEEP, TSTRB, TDATA}`, in `XFER` and `BENCH_ERROR` lines, under the lane path `.uLane`.

## Topologies

| Topology | `--vlInst` | Extra arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uAxi4Stream.uSnd` | none |
| T2 | `bfmBench.uAxi4Stream.uRcv` | none |
| T3 | `bfmBench.uAxi4Stream.uRelay` | none |
| T4 | `bfmBench.uAxi4Stream` | `+rcv_first=2` |
| T5 | `bfmBench.uAxi4Stream.uEnds` | `+rcv_first=2` |

T5 needs no `+rcv_store_bursts`, because the channel has no burst mode.

## Test list

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1. Function rows pass. Oracle and misuse rows pass when the run prints their pinned lines and ends with the pinned exit status.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| G1, AS1, AS2, AS3 | Function | X1, X2 | Every beat once, in order and intact, every field compared, nothing after the n-th | T0 to T5 | `g1` |
| AS4 | Function | X3 | Lane A binds no TUSER, lane B binds one, in one bench | T0 to T5 | every function row |
| G2, G8, G16 | Function | X1, X4 | One beat per clock with ideal peers, the first on clock 1 out of reset, every transfer clock checked | T1 to T5 | `g1` |
| G3 | Function | X1 | Receiver stalls every other clock, 16 clocks, and on a random half | T2, T4, T5 | `g3_stall_alt`, `g3_stall_long`, `g3_stall_rand` |
| G4 | Function | X1 | Sender idles one clock, 16 clocks, and 0 to 3 clocks | T1, T4, T5 | `g4_gap_alt`, `g4_gap_long`, `g4_gap_rand` |
| G13 | Function | X4 | Relay input stalls with the same three patterns | T3, T4 | `g13_relay_stall_alt`, `g13_relay_stall_long`, `g13_relay_stall_rand` |
| G5 | Function | X1 | 10,000 beats per lane, random gaps and stalls | T0 to T5 | `g5_long` |
| G6 | Function | X4 | G1 under `--delay 10` and `--delay 7`, G5 under `--delay 10 --delayMode randFull`, with `+delayed` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G7 | Function | X4 | Each model send into a dst BFM returns at a Q6 point, in a clock the RTL peer accepts | T2, T3, T5 | every function row without `+no_rate` |
| G11 | Function | X4 | Lane A reader polls `isActive()` | T1, T3 | `g11_poll` |
| G18 | Function | X4 | Lanes B and A sent from one thread, the second send in the timestep the first returns, into a relay or receiver whose TREADY follows its own data | T3, T5 | `g18_pair` |
| RV1 | Function | X4 | RTL receiver TREADY follows its own TVALID | T2, T4 | `rv1_comb` |
| AS5 | Function | X4 | Lane N, `backpressure: false`: the receiver never stalls it and every beat arrives | T0 to T5 | every function row |
| AS6 | Function | X1 | The RTL receiver or relay asserts R2 and R3 on the dst BFM's pins under a pattern that refuses | T2, T3, T5 | `g3_stall_*`, `g13_relay_stall_*` |
| AS7, RV7 | Misuse | X4 | Lane B receiver lowers TREADY after the sample point once (`+bad_lower`): one break, run fails | T2 | `rv7_lower` |
| AS7, RV8 | Misuse | X4 | Lane N receiver stalls 3 clocks (`+bad_stall`): one report, run passes | T2 | `rv8_stall` |
| AS7, RV9 | Misuse | X4 | Lane N reader pauses 25 ns at beat 8 (`+sc_pause`): one report, the receiver reports the lost beats | T1 | `rv9_pause` |
| R13 | Misuse | X4 | Lane B TREADY interlocked with lane A TVALID (`+bad_comb`, `+sc_pair`): the break names the BFM that drove lane A | T3, T5 | `r13_comb` |
| G14 | Misuse | X4 | Lane A reader waits on the clock after each read: one notice, run passes | T3, T5 | `g14_paced` |
| G15 | Oracle | X4 | Lane A sender raises TVALID in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | X1, X2 | Lane B: a dropped beat, an extra beat, a duplicate, a corrupt beat, a reorder, one idle clock, a withheld done report | drop and extra in T0, T1, T3, T4; the rest in T4; `g17_corrupt_model` in T1 | `g17_drop`, `g17_extra`, `g17_dup`, `g17_corrupt`, `g17_reorder`, `g17_idle`, `g17_nodone`, `g17_corrupt_model` |
| G9 | Function | X4 | Reset with a beat outstanding and stalled, with a beat the model sends in reset, with a reader away, and with a reader polling | unit test | `unittest/test_axi4_stream_reset_probe.py` |

rdy_vld pairs lanes B and C. axi4_stream has no lane C, so `+sc_pair` pairs lanes B and A, and `+bad_comb` interlocks lane B's TREADY with lane A's TVALID.

## BFM defects

- Fixed: the dst BFM waited for reset only at start-up, so a beat the model sent during a later reset went on the pins at once, with `tvalid` high in that reset. At its drive point the BFM now waits for the first rising edge out of reset (`bfmDriveOutOfReset` in `common/systemc/bfmContractCheck.h`, in `axi4_stream_bfm.h`). dstCall in `unittest/test_axi4_stream_reset_probe.py` failed before the fix, with `tvalid` high at 90 ns, and passes after it.

- AS5, multicycle. `axi4_stream_if.yaml` lists `multicycle_types` for the channel, but the multicycle constructor in `axi4_stream_channel.h` drops `multiCycleType_`, `pingpong_size_` and `trackerName_`. `make db` and `make gen` accept an axi4_stream interface with `multiCycleMode: fixed_size` and `maxTransferSize: 9`, and the generated model passes both values to that constructor. With lane B declared that way the bench builds, and its T0 and T1 runs pass as plain single-beat channels. A design that declares a multicycle axi4_stream gets no bursts and no error. The bench adds an AS5 multicycle row once the channel is fixed.

## Departures from the proposal

- AS1 and AS2 use generated beats instead of fixed packets of 1, 2 and 17 beats and named strobe patterns. The BFMs treat TLAST as one bit of each beat and build no packets, so a packet is only a run of beats that ends with TLAST high. The walking-one prefix gives one long packet at every seed: 51 beats on lane A and 81 on lanes B and N. The random beats set TLAST on about half of them, so the other packets are mostly short, and no row is sure to carry a 17-beat packet. Each beat is checked whole, TLAST included.
- AS4 runs one bench with a bound and an unbound lane instead of two bench instances. It covers both cases in every topology, T0 to T5, where the proposal asked for T1 and T2.
- AS5 multicycle has no row. See BFM defects.
- G12 (a second clock) is not built for axi4_stream. `rdy_vld_clk2` covers the shared clock handling, and the axi4_stream BFMs use the same clock helpers.
- S4 (`+bad_r1`, `+bad_r2`, `+bad_r3`) is not built for axi4_stream. The rows would exercise the shared rdy_vld lane checks again with no new BFM behaviour.

## Seeds, run time and limits

As in the rdy_vld plan: n x 80 ns + 5 us per row, seeds 1, 2 and 3 for function rows, and a random sweep with `--attr run.seed=random --count 20 --labels function`.
