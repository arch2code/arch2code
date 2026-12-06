# rdy_vld BFM test plan

This plan lists what the `rdy_vld` BFMs (`rdy_vld_src_bfm`, `rdy_vld_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`. Its regression is `verif/bfmBench/rundir/regr_bfmBench.json`, run with `make bfm-bench` from the base root or `make regr` from the bench rundir. The reset cases run in the unit test `unittest/test_rdy_vld_reset_probe.py`.

## Requirements

Each requirement names its source. A BFM requirement holds with a zero-time SystemC peer: RTL on a BFM's pins must see the timing it would see from RTL.

| ID | Requirement | Source |
| --- | --- | --- |
| Q1 | A beat transfers on each rising edge where `vld` and `rdy` are high. The source raises `vld` without waiting for `rdy`, and holds `vld` and `data` until the transfer. | `rtl-interfaces` skill, section 3 |
| Q2 | `rdy` may follow its own port's `vld` or `data` combinationally. It settles before the sample point and does not fall after it. | `rtl-interfaces` skill, section 5 |
| Q3 | No `rdy` depends combinationally on another port's input, except a pass-through of a downstream `rdy`. The dst BFM fails the run with `HDL lowered ready after the sample point where the model's call completed` when it does. | `rtl-interfaces` skill, section 5; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q4 | `backpressure` defaults to true and a connection may override it. A `backpressure: false` receiver holds `rdy` high outside reset; the dst BFM logs `HDL stalled a backpressure: false interface` when it does not. A SystemC reader that stalls a `backpressure: false` producer is logged as `SystemC stalled a backpressure: false producer`. | `interfaces/rdy_vld/rdy_vld_if.yaml`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q5 | BFM pins change only between a rising edge and the sample point, one time-resolution step before the falling edge. After a send that blocked across an edge, as under `--delay`, a src BFM sets `rdy` one step after the send returns, in either clock phase. | `specs/SIMULATOR_INTEGRATION.md` section 9.10; `systemc-interfaces` skill, "Ports that face HDL" |
| Q6 | The dst BFM holds no beat of its own. A model's `write()` returns at the sample point of the clock whose closing edge takes the beat. | `specs/SIMULATOR_INTEGRATION.md` section 9.11; `systemc-interfaces` skill, "A send returns before the handshake edge" |
| Q7 | A transactional model moves one beat per clock through either BFM, including a relay that reads and writes in one thread. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q8 | The src BFM samples every beat the HDL transfers, and logs `HDL transferred a beat the BFM did not sample` when it misses one. | `interfaces/rdy_vld/rdy_vld_bfm.h`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q9 | A model that waits on the clock between port calls gets one notice per port, `the model came back exactly one clock after each of 32 transfers in a row`, and the run passes. A `--delay` never makes a transactional writer look clock-paced. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q10 | A reader that polls `isActive()` sees a beat the RTL holds and moves as fast as one that waits in `read()`. The src BFM withdraws the offer when reset asserts. | `specs/SIMULATOR_INTEGRATION.md` section 9.11; `systemc-interfaces` skill, "Ports that face HDL" |
| Q11 | Under `--delay` the design still works, with no throughput requirement. A `backpressure: false` channel ignores the delay. | `systemc-interfaces` skill, "Timed delays"; `verify-cosimulation` skill, "Build and run" |
| Q12 | Multicycle channels (`fixed_size`, `api_list_tracker`, `api_list_size`) move whole bursts in order at one beat per clock. The dst BFM takes a burst from the model when its first beat goes on the pins. | `interfaces/rdy_vld/rdy_vld_if.yaml`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q13 | In reset, valid-side outputs are low and nothing transfers. The model, its channels and its BFMs have no mid-run reset. | BFM testbench proposal, rule R8; `specs/SIMULATOR_INTEGRATION.md` section 10.1 |

## How the bench checks them

- Every endpoint knows the expected sequence from one seeded generator, written in C++ (`model/bfmBenchGen.h`) and in SystemVerilog (`rtl/bfmBenchGen.svh`). A receiver fails on a lost, extra, duplicated, reordered or corrupted beat.
- An RTL endpoint prints `XFER <port> <clock> <data>` per transfer and a `RATE` line at its last one. With an ideal peer it fails on any clock that should have transferred and did not.
- An RTL receiver asserts Q1 (R3) and Q13 (R8) on the pins a BFM drives, and checks that pins do not change between the falling edge and the next rising edge (Q5, R1).
- A model writer checks that each `write()` to a BFM port returns at a sample point (Q6, G7).
- Each endpoint reports pass or fail and its transfer count to the voter `uVoter` in the External, which ends the run once all four reports are in (pass criterion 6).
- `rundir/default.json` fails a run on `BENCH_ERROR`, a Verilator `%Error`, and every BFM contract report, so a function run must be clean. Misuse and oracle rows state their outcome with `expect_exit` and `expect_lines`.

Lane A carries a 1-bit struct, lanes B and N a 37-bit struct, and lane C a 130-bit struct. Lane N has `backpressure: false`.

## Topologies

| Topology | `--vlInst` | BFMs |
| --- | --- | --- |
| T0 | none | none, models only |
| T1 | `bfmBench.uRdyVld.uSnd` | src BFMs, RTL sender into a model relay |
| T2 | `bfmBench.uRdyVld.uRcv` | dst BFMs, model relay into an RTL receiver |
| T3 | `bfmBench.uRdyVld.uRelay` | dst and src BFMs around an RTL relay |
| T4 | `bfmBench.uRdyVld` | none, RTL throughout (the reference) |
| T5 | `bfmBench.uRdyVld.uEnds` | src and dst BFMs around a model relay |

## Test list

Kinds: Function rows use the interface correctly. Misuse rows break a rule on purpose and expect a BFM check to report it. Oracle rows break the bench on purpose and expect the bench's own checks to catch it.

Test names are regression paths under `/hdl_tests/rdy_vld/<topology>/`, or `/model_tests/` for T0. Status is from the regression run that closed the pilot.

| ID | Kind | Requirement | Case | Topologies | Tests | Status |
| --- | --- | --- | --- | --- | --- | --- |
| G1 | Function | Q1 | Every beat arrives once, in order and intact: 1, 37 and 130 bits; all zeros, all ones, walking one, then random | T0 to T5 | `g1` | pass |
| G2 | Function | Q7 | One beat per clock with ideal peers; the RTL endpoint fails on a missed clock | T1 to T5 | `g1` | pass |
| G3 | Function | Q1, Q7 | RTL receiver stalls every other clock, for 16 clocks, and on a random half; the BFM transfers on every clock the receiver allows, and the receiver must see a refused beat (R2) | T2, T4, T5 | `g3_stall_alt`, `g3_stall_long`, `g3_stall_rand` | pass |
| G4 | Function | Q1, Q7 | RTL sender idles one clock between beats, 16 clocks once, and 0 to 3 clocks at random; the sender checks each transfer clock | T1, T4, T5 | `g4_gap_alt`, `g4_gap_long`, `g4_gap_rand` | pass |
| G5 | Function | Q1 | 10,000 beats per lane, random gaps and stalls, data and completion only | T0 to T5 | `g5_long` | pass |
| G6 | Function | Q11 | G1 under `--delay 10` and `--delay 7`, and G5 under `--delay 10 --delayMode randFull`, with `+delayed` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` | pass, except `T3/delay10` and `T5/delay10` (BFM defect D1) |
| G7 | Function | Q6 | Each model `write()` to a dst BFM returns at a sample point | T2, T3, T5 | every function test without `+no_rate` | pass |
| G8 | Function | Q13 | Nothing transfers in reset; the first beat moves on the first clock out of reset in T1, as in T4 | T1 to T5 | `g1` | pass |
| G9 | Function | Q10, Q13 | Reset with a beat outstanding and stalled, with a reader away or polling, and inside a burst, on both BFMs | unit test | `unittest/test_rdy_vld_reset_probe.py` | pass |
| G10 | Misuse | Q2, Q3, Q4 | One run per misuse control: RV7, RV8, R13 | T2; T3 and T5 for R13 | see RV7, RV8 and R13 | pass |
| G11 | Function | Q10 | Lane A reader polls `isActive()` and must still move one beat per clock | T1, T3 | `g11_poll` | pass |
| G12 | Function | Q5 | A port on a second clock | n/a | none | not built: see "Rows not built" |
| G13 | Function | Q1, Q5, Q13 | The RTL peer asserts R1, R3 and R8 on every clock a BFM drives it; R2 shows only under a stall pattern | T1, T2, T3, T5 | `g1`, `g3_stall_*` | pass |
| G14 | Misuse | Q9 | Lane A reader waits on the clock after each read: one notice, run passes | T3, T5 | `g14_paced` | pass |
| G15 | Oracle | Q13 | Lane A sender holds `vld` high in reset; the R8 assertion stops the run | T1 | `r8_reset_vld` | pass |
| G16 | Function | Q1, Q7 | A single beat after reset, and one after a 16-clock idle, transfers on the clock T4 shows | T1, T4, T5 | `g1`, `g4_gap_long` | pass |
| G17 | Oracle | Q1 | The receivers, the throughput checks and the voter each catch a fault: drop, duplicate, corrupt and reorder lane B's beat n/2, one idle clock, and a withheld done report. `g17_corrupt_model` proves the model receiver | T4; T1 for the model receiver | `g17_drop`, `g17_dup`, `g17_corrupt`, `g17_reorder`, `g17_idle`, `g17_nodone`, `g17_corrupt_model` | pass |
| G18 | Function | Q2, Q6 | Lanes B and C sent from one thread, the second write in the timestep the first returns, into a receiver whose `rdy` follows its own data | T3, T5 | `g18_pair` | T3 pass; T5 fails on M1 |
| RV1 | Function | Q2, Q7 | RTL receiver with `rdy` following its own `vld`, one beat per clock | T2, T4 | `rv1_comb` | pass |
| RV2 | Function | Q12 | Multicycle bursts of 1 beat, 2 beats and the maximum | T1, T2, T3, T5 | none | not built: see "Rows not built" |
| RV3 | Function | Q4 | Lane N, `backpressure: false`, RTL receiver always ready, no stall report | T1, T2 | every function test | pass |
| RV4 | Function | Q4 | Lane N RTL sender ignores `rdy` and every beat arrives | T1 | every function test | pass |
| RV5 | Function | Q8 | No lost-beat report in any function run | T1, T3, T5 | every function test | pass |
| RV6 | Function | Q1 | The RTL receiver asserts R2 and R3 on the dst BFM's pins | T2, T3, T5 | `g1`, `g3_stall_*` | pass |
| RV7 | Misuse | Q2 | Lane B receiver lowers `rdy` after the sample point once, from a falling-edge flop (`+bad_lower`): run fails with one break | T2 | `rv7_lower` | pass |
| RV8 | Misuse | Q4 | Lane N receiver stalls 3 clocks (`+bad_stall`): one report, 3 clock edges, run passes | T2 | `rv8_stall` | pass |
| RV9 | Misuse | Q4 | Lane N reader pauses 25 ns at beat 8 (`+sc_pause`): one report, beats lost, the receiver reports the gap, the run ends at `--scTimeLimit` | T1 | `rv9_pause` | pass |
| R13 | Misuse | Q3 | Lane B `rdy` interlocked with lane C `vld` (`+bad_comb`, `+sc_pair`): the break names lane C's BFM | T3, T5 | `r13_comb` | pass |

`known_fail` labels the three rows that record open BFM defects, so `--labels ~known_fail` leaves them out.

## Open BFM defects

- D1. Under `--delay 10`, one clock period, transactional models get the clock-paced notice. The src BFM's `writeClocked()` waits out the channel delay, so the model's `read()` returns on the next edge.
  - `T5/delay10`: the model relay reads from a src BFM and writes to a dst BFM. The notice names the dst BFM port `uEnds.inA` to `inC`, so a `--delay` makes a transactional writer look clock-paced, which Q9 rules out.
  - `T3/delay10`: the model receiver reads in a loop with no wait. The notice names the src BFM port `uRelay.outA` to `outC` and tells the user to remove a wait the model does not have.
  - `--delay 7` and `--delay 10 --delayMode randFull` get no notice.
- M1. `T5/g18_pair` fails with `HDL lowered ready` on `uEnds.inC`. This is the open M1 item on the sample-point return.

## Rows not built

- G12. The SC wrapper drives each Verilated block's clock at the period its YAML declares, so a second clock needs a second set of block types on that clock. The pilot has one clock.
- RV2. The bench has no multicycle lane yet. The G9 probe covers a burst across a reset, and `unittest/test_bfm_backpressure_checks.py` covers burst throughput.
- R1 misuse (`+bad_negedge`). The R1 check runs on every function row, but no control drives a boundary pin from a falling-edge flop.
- G14 in T1. The paced model relay there writes each beat to the model receiver's channel between its clock wait and its next read. That write costs delta cycles, so the read reaches the src BFM in a later delta than the BFM's edge, which `bfmClockPaced::transfer()` does not count. The run passes with no notice. G14 runs in T3 and T5 instead.
