# rdy_vld BFM test plan

This plan lists what the `rdy_vld` BFMs (`rdy_vld_src_bfm`, `rdy_vld_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`. Its regression is `verif/bfmBench/rundir/regr_bfmBench.json`, which `rundir/mkregr.py` writes (`make regr-json`). Run it with `make bfm-bench` from the base root or `make regr` from the bench rundir. The reset cases run in the unit test `unittest/test_rdy_vld_reset_probe.py`.

## Requirements

Each requirement names its source. A BFM requirement holds with a zero-time SystemC peer: RTL on a BFM's pins must see the timing it would see from RTL.

| ID | Requirement | Source |
| --- | --- | --- |
| Q1 | A beat transfers on each rising edge where `vld` and `rdy` are high. The source raises `vld` without waiting for `rdy`, and holds `vld` and `data` until the transfer. | `rtl-interfaces` skill, section 3 |
| Q2 | `rdy` may follow its own port's `vld` or `data` combinationally. It settles before the sample point and does not fall after it. | `rtl-interfaces` skill, section 5 |
| Q3 | No `rdy` depends combinationally on another port's input, except a pass-through of a downstream `rdy`. The dst BFM fails the run with `HDL lowered ready after the sample point where the model's call completed` when it does, and names the BFM ports that drove a pin from then to the edge. | `rtl-interfaces` skill, section 5; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q4 | `backpressure` defaults to true and a connection may override it. A `backpressure: false` receiver holds `rdy` high outside reset; the dst BFM logs `HDL stalled a backpressure: false interface` when it does not. A SystemC reader that stalls a `backpressure: false` producer is logged as `SystemC stalled a backpressure: false producer`. | `interfaces/rdy_vld/rdy_vld_if.yaml`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q5 | BFM pins change only between a rising edge and the last sample point, one time-resolution step before the falling edge. After a send that blocked across an edge, as under `--delay`, a src BFM may raise `rdy` in either clock phase. | `specs/SIMULATOR_INTEGRATION.md` section 9.10; `systemc-interfaces` skill, "Ports that face HDL" |
| Q6 | The dst BFM holds no beat of its own. A model's `write()` returns in the clock whose closing edge takes the beat, at the first point where `rdy` is high: one step after the BFM drove the pins or the offer point (halfway through the high phase), whichever is later; else the last sample point; else the rising edge. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q7 | A transactional model moves one beat per clock through either BFM, including a relay that reads and writes in one thread. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q8 | The src BFM samples every beat the HDL transfers, and logs `HDL transferred a beat the BFM did not sample` when it misses one. | `interfaces/rdy_vld/rdy_vld_bfm.h`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q9 | A model that waits on the clock between port calls gets one notice per port, `the model came back exactly one clock after each of 32 transfers in a row`, and the run passes. A `--delay` never makes a transactional model look clock-paced. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q10 | A reader that polls `isActive()` sees a beat the RTL holds and moves as fast as one that waits in `read()`. The src BFM withdraws the offer when reset asserts. | `specs/SIMULATOR_INTEGRATION.md` section 9.11; `systemc-interfaces` skill, "Ports that face HDL" |
| Q11 | Under `--delay` the design still works, with no throughput requirement. A `backpressure: false` channel ignores the delay. | `systemc-interfaces` skill, "Timed delays"; `verify-cosimulation` skill, "Build and run" |
| Q12 | Multicycle channels move whole bursts in order at one beat per clock. The dst BFM takes a burst from the model when its first beat goes on the pins; the src BFM hands a burst to the model once its last beat has transferred. | `interfaces/rdy_vld/rdy_vld_if.yaml`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q13 | In reset, valid-side outputs are low and nothing transfers. The model, its channels and its BFMs have no mid-run reset. | BFM testbench proposal, rule R8; `specs/SIMULATOR_INTEGRATION.md` section 10.1 |

## How the bench checks them

The bench has a shared part and one part per interface type.

- Shared: the seeded generator, the run options, the done report and the vote. The generator keys each payload by (stream, ID, transfer index), so request and response streams and per-ID AXI order fit the same key. These live in `verif/bfmBenchCommon`, a project every BFM bench opens. C++ is `model/bfmBenchShared.h` and `model/benchVote.h`, SystemVerilog is `rtl/bfmBenchShared.svh` and `rtl/bfmBenchShared.sv`. Global constants live in `yaml/bfmBenchTypes.yaml`; the SV package and the C++ module both read them from there.
- Per type: `yaml/rdyVld.yaml` (lanes, constants), `rtl/rdyVldLanes.sv` and `model/rdyVldLanes.h`.
- `+bench=<name>` selects one bench per run: `rdy_vld`, `rdy_vld_clk2`, `axi4_stream`, `push_ack` or `notify_ack`. Every other bench sends nothing and reports done at once with `ran 0`, and only the selected bench reads the other plusargs. A new type adds a YAML include, an instance under `bfmBench`, its done connections to `uVoter` and a bench name.
- The voter `uVoter` logs `DONE <port> pass <p> ran <r>` per endpoint. It fails the run when a selected endpoint fails, when no endpoint ran, when an endpoint reports twice, and when `+delayed` and `--delay` do not come together. It ends the run `BENCH_DRAIN_NS` (500 ns) after the last report. An RTL endpoint's report holds its data from push to ack. If a check of the endpoint fails after a passing report, it sends a second report with pass 0, and the voter fails the run on that.
- Every receiver, model or RTL, keeps reading after the n-th beat and fails on any further one. The RTL relay fails when either port passes its n-th transfer.
- An RTL endpoint prints `XFER <port> <clock> <data>` per transfer and `RATE` at its last. The clock counts edges after reset release, so the first edge that can transfer is clock 1.
- Exact clocks. A beat is due one clock after the previous one plus the sender's gap, and must transfer on the first clock at or after that on which ready is high. The RTL sender, relay input and receiver each check this where the patterns on their path allow it. The relay output must never be refused while the receiver does not refuse. The first beat is due on clock 1 at the sender and the relay input, and on `+rcv_first` at the receiver: 1 in T2, 2 in T4 and T5.
- A model sender or relay checks that each send into a dst BFM returns at one of the Q6 points, and in a clock its RTL peer's pattern accepts (G7, S3). Under `--delay` the drive time is not known to the model, so any point from the offer point to the last sample point passes there.
- An RTL receiver or relay asserts R3 and R8 on its input pins, and checks R1: no pin changes between the falling edge and the next rising edge. Under `+delayed` a `rdy` a src BFM drives may rise in the low phase but not fall.
- `rundir/default.json` fails a run on `BENCH_ERROR`, a Verilator `%Error`, and every BFM contract report. Misuse and oracle rows pin each line they expect, with its count, through `expect_exit` and `expect_lines`.

Lanes, each a separate channel: A carries a 1-bit struct, B and N a 37-bit struct, C a 130-bit struct, and M1, M2 and M4 64-bit beats in fixed bursts of 1, 2 and 4 beats. Lane N has `backpressure: false`. Lane B carries the faults. Every function row runs all seven lanes, so every row covers RV2.

## Topologies

| Topology | `+bench=rdy_vld` | `+bench=rdy_vld_clk2` (7 ns clock, lanes A and B) | BFMs |
| --- | --- | --- | --- |
| T0 | no `--vlInst` | no `--vlInst` | none, models only |
| T1 | `bfmBench.uRdyVld.uSnd` | `bfmBench.uRdyVldClk2.uSnd` | src BFMs, RTL sender into a model relay |
| T2 | `bfmBench.uRdyVld.uRcv` | `bfmBench.uRdyVldClk2.uRcv` | dst BFMs, model relay into an RTL receiver |
| T3 | `bfmBench.uRdyVld.uRelay` | `bfmBench.uRdyVldClk2.uRelay` | dst and src BFMs around an RTL relay |
| T4 | `bfmBench.uRdyVld` | `bfmBench.uRdyVldClk2` | none, RTL throughout (the reference) |
| T5 | `bfmBench.uRdyVld.uEnds` | none | src and dst BFMs around a model relay |

T5 rows add `+rcv_store_bursts`. A model relay that reads a burst channel from a src BFM gets the burst once its last beat has transferred, so the first beat of M2 reaches the receiver one clock later and M4 three clocks later. After that the lanes move a beat per clock. That is Q12, not a defect.

G16. A SystemC start lines up with an RTL start. The T2 receiver and the T3 relay input take their first beat on clock 1, as the T4 relay input does from the RTL sender. The T4 and T5 receivers take it on clock 2, one hop later. The exact-clock checks enforce these clocks on every function row.

## Test list

Kinds: Function rows use the interface correctly. Misuse rows break a rule on purpose and expect a BFM check to report it. Oracle rows break the bench on purpose and expect the bench's own checks to catch it.

Test names are regression paths under `/hdl_tests/<bench>/<topology>/`, `/model_tests/<bench>/T0/` or `/selector/`. Function rows run on seeds 1, 2 and 3. Misuse and oracle rows run on seed 1, because they pin payloads and counts. Function rows pass. Oracle and misuse rows pass when the run prints their pinned lines and ends with the pinned exit status.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| G1 | Function | Q1 | Every beat arrives once, in order and intact, and nothing after the n-th: 1, 37, 64 and 130 bits; all zeros, all ones, walking one, then random | T0 to T5 | `g1` |
| G2 | Function | Q7 | One beat per clock with ideal peers; the RTL endpoints check every transfer clock, the first included | T1 to T5 | `g1` |
| G3 | Function | Q1, Q7 | RTL receiver stalls every other clock, for 16 clocks, and on a random half; each beat lands on the first ready clock it is due, and the receiver must see a refused beat (R2) | T2, T4, T5; clk2 T2, T4 | `g3_stall_alt`, `g3_stall_long`, `g3_stall_rand` |
| G4 | Function | Q1, Q7 | RTL sender idles one clock between beats, 16 clocks once, and 0 to 3 clocks at random; sender and receiver check each transfer clock | T1, T4, T5; clk2 T1, T4 | `g4_gap_alt`, `g4_gap_long`, `g4_gap_rand` |
| G5 | Function | Q1 | 10,000 beats per lane, random gaps and stalls, data and completion only | T0 to T5 | `g5_long` |
| G6 | Function | Q11, Q9 | G1 under `--delay 10` and `--delay 7`, and G5 under `--delay 10 --delayMode randFull`, with `+delayed`; no clock-paced notice. `delay10` is the regression for D1 | T1, T2, T3, T5; `delay7` in clk2 T2, T3 | `delay10`, `delay7`, `delay_rand` |
| G7 | Function | Q6 | Each model send into a dst BFM returns at a Q6 point, in a clock the RTL peer accepts | T2, T3, T5; clk2 T2, T3 | every function row without `+no_rate` |
| G8 | Function | Q13 | Nothing transfers in reset; the first beat moves on clock 1 out of reset in T1, as in T4 | T1 to T5 | `g1` |
| G9 | Function | Q10, Q13 | Reset with a beat outstanding and stalled, with a reader away or polling, and inside a burst, on both BFMs | unit test | `unittest/test_rdy_vld_reset_probe.py` |
| G10 | Misuse | Q2, Q3, Q4 | One run per misuse control: RV7, RV8, R13 | T2; T3 and T5 for R13 | see RV7, RV8 and R13 |
| G11 | Function | Q10 | Lane A reader polls `isActive()` and must still move one beat per clock | T1, T3 | `g11_poll` |
| G12 | Function | Q5 | The rdy_vld chain on a second clock, 7 ns, which does not divide 10 ns | clk2 T0 to T4 | `/hdl_tests/rdy_vld_clk2/`, `/model_tests/rdy_vld_clk2/` |
| G13 | Function | Q1, Q5, Q13 | The RTL peer asserts R1, R3 and R8 on every clock a BFM drives it; R2 shows under a receiver or relay pattern | T1, T2, T3, T5 | `g1`, `g3_stall_*`, `g13_relay_stall_*` |
| G14 | Misuse | Q9 | Lane A reader waits on the clock after each read: one notice, run passes | T3, T5 | `g14_paced` |
| G15 | Oracle | Q13 | Lane A sender holds `vld` high in reset with its own R8 check off; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G16 | Function | Q1, Q7 | A beat after reset, and one after a 16-clock idle, transfers on the clock T4 shows | `g1` in T1 to T5; `g4_gap_long` in T1, T4, T5 | `g1`, `g4_gap_long` |
| G17 | Oracle | Q1 | The bench catches each fault on lane B: a dropped beat (n-1 sent), an extra beat (n+1), a duplicate, a corrupt beat, a reorder, one idle clock, and a withheld done report. Each row pins the payload received at transfer 128 and every line the fault causes | drop and extra in T0, T1, T3, T4; the rest in T4; `g17_corrupt_model` in T1 | `g17_drop`, `g17_extra`, `g17_dup`, `g17_corrupt`, `g17_reorder`, `g17_idle`, `g17_nodone`, `g17_corrupt_model` |
| G18 | Function | Q2, Q6 | Lanes B and C sent from one thread, the second send in the timestep the first returns, into a relay or receiver whose `rdy` follows its own data. The regression for M1 | T3, T5 | `g18_pair` |
| RV1 | Function | Q2, Q7 | RTL receiver with `rdy` following its own `vld`, one beat per clock | T2, T4 | `rv1_comb` |
| RV2 | Function | Q12 | Multicycle bursts of 1, 2 and 4 beats, lanes M1, M2 and M4 | T0 to T5 | every function row |
| RV3 | Function | Q4 | Lane N, `backpressure: false`, RTL receiver always ready, no stall report | T1, T2 | every function row |
| RV4 | Function | Q4 | Lane N RTL sender ignores `rdy` and every beat arrives | T1 | every function row |
| RV5 | Function | Q8 | No lost-beat report in any function run | T1, T3, T5 | every function row |
| RV6 | Function | Q1 | The RTL receiver or relay asserts R2 and R3 on the dst BFM's pins under a pattern that refuses | T2, T3, T5 | `g3_stall_*`, `g13_relay_stall_*` |
| RV7 | Misuse | Q2 | Lane B receiver lowers `rdy` after the sample point once, from a falling-edge flop (`+bad_lower`): one break. It also covers R1, a pin changing between the falling edge and the edge | T2 | `rv7_lower` |
| RV8 | Misuse | Q4 | Lane N receiver stalls 3 clocks (`+bad_stall`): one report, 3 clock edges, run passes | T2 | `rv8_stall` |
| RV9 | Misuse | Q4 | Lane N reader pauses 25 ns at beat 8 (`+sc_pause`): one report, beats lost, the receiver reports the gap, the run ends at `--scTimeLimit` | T1 | `rv9_pause` |
| R13 | Misuse | Q3 | Lane B `rdy` interlocked with lane C `vld` (`+bad_comb`, `+sc_pair`): the break names lane C's BFM | T3, T5 | `r13_comb` |
| S4 | Oracle | Q1, Q5 | The RTL sender breaks a rule on the pins and the next hop's check fires: R1 (`+bad_r1`, data changes on the falling edge), R2 (`+bad_r2`, `vld` waits for `rdy`), R3 (`+bad_r3`, `vld` withdrawn after a refusal), R8 (G15) | T4 | `r1_negedge`, `r2_wait_rdy`, `r3_withdraw`, `r8_reset_vld` |
| SEL | Oracle | none | No `+bench=`, and `+delayed` without `--delay` | none | `/selector/no_bench`, `/selector/delayed_alone` |

`drop` and `reorder` both deliver payload 129 at transfer 128. Their rows still differ: a drop leaves the relays waiting at clock 256 and the run ends premature, and a reorder finishes with failed done reports.

## Departures

- Bench RTL and rtl-core. The design logic uses the rtl-core flop macros and YAML types. Each lane module puts its checks in an `ifndef SYNTHESIS` region. In that region the falling-edge samplers and the `+bad_r1` and `+bad_lower` faults are raw processes, because a flop on the falling edge is what R1 forbids, so only a raw process can break it or see it broken. The plusarg reads are `initial` blocks.
- The RTL relay's `+rdy_mode=data` ready follows its data and its `held` flop, not its `vld`. The `+bad_r2` sender's `vld` follows `rdy`, so a `vld` term would make a loop.
- Q13 and the dst BFM. With no mid-run reset, the dst BFM keeps an outstanding beat on the pins, so `vld` stays high on both edges of a mid-run reset. The reset probe checks this (`vldInReset == [1, 1]` in `dstStalled` and `dstBurst`). It departs from R8 only for a reset after the boot reset, which the co-simulation wrapper never asserts.

## Seeds, run time and limits

- `regr_bfmBench.json` runs function rows on seeds 1, 2 and 3. A random sweep: `regrLauncher.py -j8 regr_bfmBench.json --attr run.seed=random --count 20 --labels function`. The launcher's random seeds are hex, and both generators read `+seed=0x...`.
- Each row gets one `--scTimeLimit`: n x 80 ns + 5 us, 25 us for 256 beats and 805 us for 10,000. A lost beat or a missing report ends the run as premature.
- Clean bench build with all five benches (`make clean`, then the regression's `make -j8 all VL_DUT=1`): about 65 s wall. Full regression, 799 runs at `-j16`: about 5 s wall.

## Rows not built

- G14 in T1. The paced model relay there writes each beat to the model receiver's channel between its clock wait and its next read. That write costs delta cycles, so the read reaches the src BFM in a later delta than the BFM's edge, which `bfmClockPaced::transfer()` does not count. The run passes with no notice. G14 runs in T3 and T5 instead.
- Exact clocks with a gap pattern and a stall pattern together, and with `+rdy_mode=data`. The checks turn themselves off there; G5 and G18 check data and completion.
