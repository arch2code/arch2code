# rdy_vld BFM test plan

This plan lists what the `rdy_vld` BFMs (`rdy_vld_src_bfm`, `rdy_vld_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`. Its regression is `verif/bfmBench/rundir/regr_bfmBench.json`, which `rundir/mkregr.py` writes (`make regr-json`). Run it with `make bfm-bench` from the base root or `make regr` from the bench rundir. The reset cases run in the unit test `unittest/test_rdy_vld_reset_probe.py`.

## Requirements

Each requirement names its source. A BFM requirement holds with a zero-time SystemC peer: RTL on a BFM's pins must see the timing it would see from RTL.

| ID | Requirement | Source |
| --- | --- | --- |
| Q1 | A beat transfers on each rising edge where `vld` and `rdy` are high. The source raises `vld` without waiting for `rdy`, and holds `vld` and `data` until the transfer. | `rtl-interfaces` skill, section 3 |
| Q2 | `rdy` may follow its own port's `vld` or `data` combinationally. It settles before the sample point and does not fall after it. | `rtl-interfaces` skill, section 5 |
| Q3 | No `rdy` depends combinationally on another port's input, except a pass-through of a downstream `rdy`. The dst BFM fails the run with `HDL lowered ready after the sample point where the model's call completed` when it does, and names the BFM ports that drove a pin from then to the edge. | `rtl-interfaces` skill, section 5; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q4 | `backpressure` defaults to true, and an `interfaces:` entry or a `ports:` row may turn it off. A `backpressure: false` receiver holds `rdy` high outside reset; the dst BFM logs `HDL stalled a backpressure: false interface` when it does not. A SystemC reader that stalls a `backpressure: false` producer is logged as `SystemC stalled a backpressure: false producer`. | `interfaces/rdy_vld/rdy_vld_if.yaml`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q5 | BFM pins change only between a rising edge and the last sample point, one time-resolution step before the falling edge. After a send that blocked across an edge, as under `--delay`, a src BFM may raise `rdy` in either clock phase. | `specs/SIMULATOR_INTEGRATION.md` section 9.10; `systemc-interfaces` skill, "Ports that face HDL" |
| Q6 | The dst BFM holds no beat of its own. A model's `write()` returns in the clock whose closing edge takes the beat, at the first point where `rdy` is high: one step after the BFM drove the pins or the offer point (halfway through the high phase), whichever is later; else the last sample point; else the rising edge. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q7 | A transactional model moves one beat per clock through either BFM, including a relay that reads and writes in one thread. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q8 | The src BFM samples every beat the HDL transfers, and logs `HDL transferred a beat the BFM did not sample` when it misses one. | `interfaces/rdy_vld/rdy_vld_bfm.h`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q9 | A model that waits on the clock between port calls gets one notice per port, `the model came back exactly one clock after each of 32 transfers in a row`, and the run passes. A `--delay` never makes a transactional model look clock-paced. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q10 | A reader that polls `isActive()` sees a beat the RTL holds and moves as fast as one that waits in `read()`. The src BFM withdraws the offer when reset asserts. | `specs/SIMULATOR_INTEGRATION.md` section 9.11; `systemc-interfaces` skill, "Ports that face HDL" |
| Q11 | Under `--delay` the design still works, with no throughput requirement. A `backpressure: false` channel ignores the delay. | `systemc-interfaces` skill, "Timed delays"; `verify-cosimulation` skill, "Build and run" |
| Q12 | Multicycle channels move whole bursts in order at one beat per clock. The dst BFM takes a burst from the model when its first beat goes on the pins; the src BFM hands a burst to the model once its last beat has transferred. | `interfaces/rdy_vld/rdy_vld_if.yaml`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q13 | In reset, valid-side outputs are low and nothing transfers. The dst BFM drives `vld` and `data` to 0 in the timestep where reset asserts, and drives the outstanding beat again one step after the first rising edge out of reset. The model and its channels have no mid-run reset. | rule R8, which `verif/bfmBench/rtl/rdyVldLanes.sv` asserts; `specs/SIMULATOR_INTEGRATION.md` section 10.1 |
| Q14 | Every `multiCycleMode` that `rdy_vld_if.yaml` lists moves bursts through both BFMs: `fixed_size`, `api_list_size`, `api_list_tracker` and `header_tracker`. On `api_list_size` the writer gives each burst's size in bytes with its `write()`. A model reader queues each burst's size with `push_context()` before the burst's first beat, because the pins carry no size; the channel ignores the queue when the writer is a model, so the reader does not ask what faces it. On `api_list_tracker` a model reader whose writer is a BFM allocates and queues each tag, which is the one case a model asks whether a BFM faces it (limit, below). On `api_list_tracker` each burst travels as a tag of the tracker the interface names. On `header_tracker` each beat carries its burst's tag, and `unittest/test_multicycle_header_tracker.py`, not the bench, proves it through both BFMs. `make db` rejects a mode the type does not list, so `header_size` is refused. | `interfaces/rdy_vld/rdy_vld_if.yaml`; `pysrc/processYaml.py`; `unittest/test_multicycle_header_tracker.py`; `document/source/modules/ROOT/pages/trackersAndInterfaces.adoc` |

## How the bench checks them

The bench has a shared part and one part per interface type.

- Shared: the seeded generator, the run options, the done report and the vote. The generator keys each payload by (stream, ID, transfer index), so request and response streams and per-ID AXI order fit the same key. These live in `verif/bfmBenchCommon`, a project every BFM bench opens. C++ is `model/bfmBenchShared.h` and `model/benchVote.h`, SystemVerilog is `rtl/bfmBenchShared.svh` and `rtl/bfmBenchShared.sv`. Global constants live in `yaml/bfmBenchTypes.yaml`; the SV package and the C++ module both read them from there.
- Per type: `yaml/rdyVld.yaml` (lanes, constants), `rtl/rdyVldLanes.sv` and `model/rdyVldLanes.h`.
- `+bench=<name>` selects one bench per run: an interface type's name, `rdy_vld_clk2` for the rdy_vld chain on a second clock, or `multicycle`. Every other bench sends nothing and reports done at once with `ran 0`, and only the selected bench reads the other plusargs. A new type adds a YAML include, an instance under `bfmBench`, its done connections to `uVoter` and a bench name.
- The voter `uVoter` logs `DONE <port> pass <p> ran <r>` per endpoint. It fails the run when a selected endpoint fails, when no endpoint ran, when an endpoint reports twice, and when `+delayed` and `--delay` do not come together. It ends the run `BENCH_DRAIN_NS` (500 ns) after the last report. An RTL endpoint's report holds its data from push to ack. If a check of the endpoint fails after a passing report, it sends a second report with pass 0, and the voter fails the run on that.
- Every receiver, model or RTL, keeps reading after the n-th beat and fails on any further one. The RTL relay fails when either port passes its n-th transfer.
- An RTL endpoint prints `XFER <port> <clock> <data>` per transfer and `RATE` at its last. The clock counts edges after reset release, so the first edge that can transfer is clock 1.
- Exact clocks. A beat is due one clock after the previous one plus the sender's gap, and must transfer on the first clock at or after that on which ready is high. The RTL sender, relay input and receiver each check this where the patterns on their path allow it. The relay output must never be refused while the receiver does not refuse. The first beat is due on clock 1 at the sender and the relay input, and on `+rcv_first` at the receiver: 1 in T2, 2 in T4 and T5.
- A model sender or relay checks that each send into a dst BFM returns at one of the Q6 points, and in a clock its RTL peer's pattern accepts (G7). Under `--delay` the drive time is not known to the model, so any point from the offer point to the last sample point passes there.
- An RTL receiver or relay asserts R3 and R8 on its input pins, and checks R1: no pin changes between the falling edge and the next rising edge. Under `+delayed` a `rdy` a src BFM drives may rise in the low phase but not fall. The check, in every bench's lanes, assumes reset asserts only at boot, because a reset in mid-run takes a BFM's beat off the pins in the delta after `rst_n` falls, which can be a low phase.
- `rundir/default.json` fails a run on `BENCH_ERROR`, a Verilator `%Error`, every BFM contract report and the clock-paced notice, which the BFM itself logs without failing the run. Misuse and oracle rows pin each line they expect, with its count, through `expect_exit` and `expect_lines`.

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
| G5 | Function | Q1 | 10,000 beats per lane, random gaps and stalls, data and completion only. The T0 row has no RTL to pace, so it runs the 10,000 beats alone | T0 to T5 | `g5_long` |
| G6 | Function | Q11, Q9 | G1 under `--delay 10` and `--delay 7`, and G5 under `--delay 10 --delayMode randFull`, with `+delayed`; no clock-paced notice. `delay10` is the regression for a fixed defect where a src BFM's `writeClocked()` waited out the channel delay, so a transactional model under `--delay 10` got the clock-paced notice | T1, T2, T3, T5; `delay7` in clk2 T2, T3 | `delay10`, `delay7`, `delay_rand` |
| G7 | Function | Q6 | Each model send into a dst BFM returns at a Q6 point, in a clock the RTL peer accepts | T2, T3, T5; clk2 T2, T3 | every function row without `+no_rate` |
| G8 | Function | Q13 | Nothing transfers in reset; the first beat moves on clock 1 out of reset in T1, as in T4 | T1 to T5 | `g1` |
| G9 | Function | Q10, Q13 | Reset with a beat outstanding and stalled, with a reader away or polling, and inside a burst, on both BFMs. On the dst BFM `vld` and `data` are 0 one step after reset asserts and `vld` is low on every edge in reset, and the held beat transfers once, in order, after the reset | unit test | `unittest/test_rdy_vld_reset_probe.py` |
| G10 | Misuse | Q2, Q3, Q4 | One run per misuse control: RV7, RV8, R13 | T2; T3 and T5 for R13 | see RV7, RV8 and R13 |
| G11 | Function | Q10 | Lane A reader polls `isActive()` and must still move one beat per clock | T1, T3 | `g11_poll` |
| G12 | Function | Q5 | The rdy_vld chain on a second clock, 7 ns, which does not divide 10 ns | clk2 T0 to T4 | `/hdl_tests/rdy_vld_clk2/`, `/model_tests/rdy_vld_clk2/` |
| G13 | Function | Q1, Q5, Q13 | The RTL peer asserts R1, R3 and R8 on every clock a BFM drives it; R2 shows under a receiver or relay pattern | T1, T2, T3, T5 | `g1`, `g3_stall_*`, `g13_relay_stall_*` |
| G14 | Misuse | Q9 | Lane A reader waits on the clock after each read: one notice, run passes | T3, T5 | `g14_paced` |
| G15 | Oracle | Q13 | Lane A sender holds `vld` high in reset with its own R8 check off; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G16 | Function | Q1, Q7 | A beat after reset, and one after a 16-clock idle, transfers on the clock T4 shows | `g1` in T1 to T5; `g4_gap_long` in T1, T4, T5 | `g1`, `g4_gap_long` |
| G17 | Oracle | Q1 | The bench catches each fault on lane B: a dropped beat (n-1 sent), an extra beat (n+1), a duplicate, a corrupt beat, a reorder, one idle clock, and a withheld done report. The drop, duplicate, corrupt and reorder rows pin the payload received at transfer 128, the extra rows the beat beyond transfer 256, the idle row the clocks of transfer 128, and the nodone row the done reports. Each row also pins every other line the fault causes | drop and extra in T0, T1, T3, T4; the rest in T4; `g17_corrupt_model` in T1 | `g17_drop`, `g17_extra`, `g17_dup`, `g17_corrupt`, `g17_reorder`, `g17_idle`, `g17_nodone`, `g17_corrupt_model` |
| G18 | Function | Q2, Q6 | Lanes B and C sent from one thread, the second send in the timestep the first returns, into a relay or receiver whose `rdy` follows its own data. The regression for a fixed defect where a dst BFM read `rdy` in the timestep it drove the send, and `T5/g18_pair` failed with `HDL lowered ready` | T3, T5 | `g18_pair` |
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

## Multicycle lanes

`+bench=multicycle` runs one lane per multicycle mode that a type lists, for rdy_vld, axi4_stream, axi_read and axi_write. The files are `yaml/multicycle.yaml`, `model/mcLanes.h`, `model/mcSnd.cppm`, `model/mcRelay.cppm`, `model/mcRcv.cppm`, `rtl/mcSnd.sv`, `rtl/mcRelay.sv` and `rtl/mcRcv.sv`. The lanes run in two chains, `uSnd` to `uRelay` to `uRcv`, and `uEnds` to `uRelay2` and back to `uEnds`. The second chain puts a src and a dst BFM face to face around a model relay when `uEnds` runs as RTL. This plan covers the shared part and the rdy_vld lanes. The axi4_stream, axi_read and axi_write plans give their own lanes and rows.

- rdy_vld lanes: RL is `api_list_size` with 64-bit beats and bursts of up to 32 bytes. RK is `api_list_tracker`, its bursts held in the `mcTag` tracker (256 tags of 1024 bytes, registered in `tb/bfmBench/bfmBenchConfig.cpp`). `fixed_size` is the rdy_vld bench's lanes M1, M2 and M4 (RV2).
- Bursts follow `mcBursts()`: 3, 1, 4 and 2 beats in turn, the last burst cut to the lane's n beats. Beat k is the generator's payload for transfer k, so the RTL needs no burst table to check the data. Transfer 128 opens burst 51, of 2 beats, at every seed.
- Every model lane moves whole bursts with the transactional API. A model reader on lane RL pushes each burst's size one burst ahead, whatever its writer is. A model that fills a tag allocates it from its own range of 8 tags, and the last model to read the tag frees it.
- Limit, `api_list_tracker`: the pins carry no tag, so a model reader whose writer is a BFM allocates and queues each tag, and a model writer whose reader is a BFM frees each tag after the BFM reads it. Lane RK's models ask `bfmClocks::of()` whether a BFM faces them for this alone. Queuing tags whatever the writer is would leak them, because a model writer allocates its own. `trackersAndInterfaces.adoc` gives the same limit.
- A model receiver checks each burst's beat count, then every beat in order, and fails on a burst beyond the n-th beat. An RTL receiver checks every beat in order. A rdy_vld pin carries no burst boundary, so the RTL cannot check one there.
- Each fault row proves one checker. A model fault takes `+<fault>=<instance>` to reach one model only, and `+no_rate` or `+no_sc_check` (the AXI model checks) turns off a second checker the fault would reach; the row that proves that checker is named in the type's plan. In T0, where one fault reaches the same checker in both chains, `mc1_drop` to `mc3_tag` pin both instances and both voter ports. The T1 and T2 rows name `uSnd`, so the other chain runs clean.
- Every multicycle row runs all `MC_LANES` lanes (`yaml/multicycle.yaml`), so each row covers every type. Rows take the AXI time limit, n x 840 ns + 5 us, because the AXI lanes are the slowest.

| Topology | `--vlInst` | Extra arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uMulticycle.uSnd` | none |
| T2 | `bfmBench.uMulticycle.uRcv` | none |
| T3 | `bfmBench.uMulticycle.uRelay` | none |
| T4 | `bfmBench.uMulticycle` | `+rcv_first=2` |
| T5 | `bfmBench.uMulticycle.uEnds` | `+rcv_first=2 +rcv_store_bursts +no_rate` |

The rows are under `/model_tests/multicycle/T0/` and `/hdl_tests/multicycle/`, label `multicycle`. Each control row's fault-free twin is the `g1` row of the same topology, which passes.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| MC | Function | Q12, Q14 | Lanes RL and RK: every burst whole, in order, at one beat per clock, under each gap, stall and relay pattern | T0 to T5 | `g1`, `g3_stall_*`, `g4_gap_*`, `g13_relay_stall_*`, `g5_long` |
| MC1 | Oracle | Q14 | The sender leaves transfer 128 out of burst 51 (`+bad_drop`). In T0 model receivers behind a model sender report `burst 51 has 1 beats, expected 2`. In T1 only the RTL sender uSnd drops it (`+bad_drop=uSnd`), and the model receiver reports transfer 128's payload. In T2 only the model sender uSnd drops it, and the RTL receiver reports transfer 128's payload | T0, T1, T2 | `mc1_drop` |
| MC2 | Oracle | Q14 | The model sender ends burst 51 one beat late (`+bad_size`). In T0 the model receivers report `burst 51 has 3 beats, expected 2` on lanes RL and SL. In T3 the model receiver uRcv behind the src BFM reports it on SL only, where TLAST ends the burst, because on RL it takes the sizes it queued; the all-model uEnds chain reports it on both lanes. The T2 row (`+bad_size=uSnd`) pins no RL line from the RTL receiver, which sees a correct stream | T0, T2, T3 | `mc2_size`, `as5_size` |
| MC3 | Oracle | Q14 | The model sender sends a spare tag that holds burst 0's data (`+bad_tag`). In T0 model receivers report beat 0 of burst 51. In T2 only uSnd sends it (`+bad_tag=uSnd`), and the RTL receiver reports transfer 128's payload | T0, T2 | `mc3_tag` |

## UVM rows

These rows run the relay block `rdyVldRelay` as the DUT of its generated UVM bench (`verif/bfmBench/uvm/`) on Xcelium or VCS. They need a commercial simulator, so neither `make bfm-bench` nor `make regr` runs them. Run `make regr_uvm_xcelium` or `make regr_uvm_vcs` from `verif/bfmBench/rundir`, on a host with the simulator licences. The files are `regr_bfmBench_uvm_xcelium.json` and `regr_bfmBench_uvm_vcs.json`, which `rundir/mkregr_uvm.py` writes (`make regr-json-uvm`). A VCS build needs the site's patched `systemc_user.h` ahead of VCS's own, through `EXTRA_CPP_INCLUDES=-I$A2C_TOOLS_LOCAL/include/vcs`. With Pro, `a2cProEnv.mk` adds the same path to `A2C_LAYER_CPP_INCLUDES`.

Each run gives the agents' pins one DUT: `--uvmDut model` puts the SystemC relay behind a src and a dst BFM per lane, `rtl` the RTL relay, and `both` the RTL as the DUT with the model as its reference. Every row passes `+bench=rdy_vld +no_rate`. Without `+bench=rdy_vld` the model relay's lane threads return at once. `+no_rate` turns off the bench's own exact-clock checks, which assume the bench's RTL sender and receiver patterns, not the agents'. Xcelium hands only non-`+` arguments to SystemC, so its file also passes both as `+systemc_args++bench=rdy_vld +systemc_args++no_rate`. Model-DUT rows add `+a2c_rt_on_model=1`, so the real-time checkers judge the model too.

Each lane has its own scoreboard. It checks every beat against the sequence sent, in order, and counts the beats against the number the test declared. In `both` a second scoreboard checks the model lane the same way.

| Row | DUT | What it checks | Control | Why UVM |
| --- | --- | --- | --- | --- |
| `smoke` | model, rtl, both | Q1, Q12: 136 beats per lane, all zeros, all ones, a one walking across the payload width, then random payloads, with every sink always ready. Every beat arrives once, in order and intact | `smoke_corrupt_RVR_SB`: `+rvr_corrupt_at=5` inverts lane B's expected fifth beat. The scoreboard raises one `RVR_SB` on lane B, two in `both` (DUT lane and model lane) | none; it is the base the generated `fail`, `rt_fire` and `model_mismatch` tests extend |
| `random` | model, rtl | Q1, Q12: 192 random beats per lane under a seeded random source gap per lane (0 to 2 clocks, with an occasional 8 to 24 clock pause) and random sink readiness on lanes A, B, M1, M2 and M4 (30 to 75 % ready, each level held 1 to `burst_max` clocks, `burst_max` drawn from 6 to 16); lane C's sink follows a fixed 12-clock pattern with 8 clocks refused. Three random seeds per run of the regression. The test fails unless the relay refused input on every backpressured lane, so a stall did fill it | `random_alwaysready_RVR_RANDOM`: `+uvm_set_type_override` makes every drawn sink always ready, and `RVR_RANDOM` names the five lanes A, B, M1, M2 and M4. Lane C keeps its pattern: the test installs it by instance override, which a type override does not replace, and lane C's check is the same `check_filled()` call | clock-level stall and gap patterns on the RTL's pins, and a large random space with a repeatable seed (`verify-test-plan` section 4) |
| `rt` | model, rtl, both | Q7, Q12: 256 back-to-back beats per lane with every sink ready, judged in units of 8 beats: no idle clock inside a unit (`rt_gap_cycles` 1), no refused input beat (`rt_refusal_cycles` 1), each output unit ends within `rt_lag_cycles` 2 of its input unit. On the model DUT the bound for M2 is 3 and for M4 5, because the src BFM hands a burst to the model only once its last beat has transferred (Q12). The test raises `RVR_RT` for a checker that did not judge or judged other than 32 units | Deadline: `smoke_lag1_A2C_RT_DEADLINE`, `+a2c_rt_lag_cycles=1`, below the relay's lag of 1 clock plus 1; it raises 70 `A2C_RT_DEADLINE` plus the 7 `A2C_RT` tally lines. Gap and refusal on the RTL: `rt_relay_stall_A2C_RT_GAP_REFUSAL` in `rtl` and `both`, `+relay_stall=alt`, so the RTL relay lowers its input ready every other clock with every sink ready: 30 `A2C_RT_GAP`, 30 `A2C_RT_REFUSAL` and 6 `A2C_RT` tallies (lane N ignores the pattern, having `backpressure: false`). Gap and refusal on the model: `rt_delay10_A2C_RT_GAP_REFUSAL`, `--delay 10` on the model DUT: 18 `A2C_RT_GAP`, 24 `A2C_RT_REFUSAL`, 18 `A2C_RT_DEADLINE` and 6 `A2C_RT` tallies (lane N's channel ignores the delay). The guard: `rt_unjudged_RVR_RT`, the model DUT without `+a2c_rt_on_model=1`, raises 7 `RVR_RT`. The generated `rt_fire` test also misses every deadline, with its errors demoted and counted | throughput measured on the pins clock by clock, on the RTL and on the model behind its BFMs |
| `fail` | model, rtl, both | the generated counter test: the first output owes one beat more than the relay delivers | `fail_nomissing_A2C_FAIL_TEST`: `+a2c_fail_missing_count=0` | generated by the flow |
| `sb_fault` | model, rtl, both | the scoreboard's own check: lane B's fifth beat is expected inverted, and the test declares the one `RVR_SB` error per lane (two in `both`) through `a2c_expected_error` | `sb_fault_nofault_A2C_EXPECTED_ERROR`: `+rvr_corrupt_at=0` removes the fault, and the declared error never comes | negative control of the scoreboard |
| `rt_fire` | model, rtl, both | the generated real-time wiring test: every checker fails each unit it paired once at `rt_lag_cycles` 1 | `rt_fire_ruleoff_A2C_RT_FIRE`: `+a2c_rt_lag_cycles=0` turns the rule off | generated by the flow |
| `model_mismatch` | both | the generated paired-mode test: a planted mismatch between the model lane and the DUT lane is caught | `mismatch_beyond_A2C_MISMATCH_TEST`: `+a2c_model_mismatch_at=100000` plants it past the last beat | generated by the flow |
| `seed_repro` | model, rtl | the `random` test run twice on one random seed under `seedRepro.py`, which compares the two runs' `A2C_DIGEST` lines (`specs/SIMULATOR_INTEGRATION.md` section 9.7) | `random_newseed_A2C_SEED_REPRO_rtl`: `--seed random` makes the run script draw a new seed for each run, and the verdict is `A2C_SEED_REPRO FAIL: the same seed gave different digests` | a seed must repeat a failing random run |

The control rows are in `verif/bfmBench/rundir/ctl_bfmBench_uvm_xcelium.json`. Run it with `../../../regrLauncher.py --build ctl_bfmBench_uvm_xcelium.json` from the rundir. Each row is its test with the fault forced or removed, as listed. It sets `expect_exit` to `nonzero` and pins, through `expect_lines`, the count of each error ID it raises, the total `UVM_ERROR` lines, no `UVM_FATAL`, the summary count and `sc_main`'s `exit code : 1` line. So a control row passes only when the check fires exactly as pinned. `make bfm-bench` runs only each bench's `make regr`, which runs `regr_bfmBench.json`, so it runs neither the UVM rows nor the controls. The row each control comes from passes in the row files.

Measured on Xcelium. The RTL and the model relay each move 1.000 beat per clock on every lane at full rate, with no idle clock inside a unit and no refused input. Their lag is 1 clock on lanes A, B, C, N and M1. On M2 and M4 the RTL lag is 1 and the model's 2 and 4.

On Dec 8 the Xcelium row file passed all 24 of this block's runs, the `seed_repro` group included (147 of 147 runs in all), and the control file passed 117 of 117 on Xcelium. The control file now holds 120 controls, 23 of them this block's. The VCS row file last passed 24 of 24 on Dec 7, before the random checks took the DUT lane only, and has not run since. To repeat these, run `make regr_uvm_xcelium` or `make regr_uvm_vcs`, and `../../../regrLauncher.py --build ctl_bfmBench_uvm_xcelium.json` for the controls, from `verif/bfmBench/rundir`.

Rows not built:

- `random` in `both`; see Departures.
- Reset in the middle of a run. The model has no mid-run reset (Q13).

## Departures

- Bench RTL and rtl-core. The design logic uses the rtl-core flop macros and YAML types. Each lane module puts its checks in an `ifndef SYNTHESIS` region. In that region the falling-edge samplers and the `+bad_r1` and `+bad_lower` faults are raw processes, because a flop on the falling edge is what R1 forbids, so only a raw process can break it or see it broken. The plusarg reads are `initial` blocks.
- The RTL relay's `+rdy_mode=data` ready follows its data and its `held` flop, not its `vld`. The `+bad_r2` sender's `vld` follows `rdy`, so a `vld` term would make a loop.
- Departs from verify-uvm: no `random` row in `both` because the bench's model relay is shallower than its RTL relay. The RTL relay holds two beats per lane and the model relay one, since the model reads and writes in one thread (Q7). In paired mode each agent waits for the model lane, so the RTL relay never fills, and the agents raise `A2C_MODEL_THROTTLE` within the first clocks of a stall. A model relay as deep as the RTL would drop the one-thread relay that Q7 covers. `random` runs in `model` and `rtl`, and `smoke` and `rt` run in `both`.

- The multicycle T5 rows run `+no_rate`. The model relay there stores each burst before it sends it, and bursts of changing length make it hold off the RTL sender, which then misses its exact-clock checks (`transfer 4 at clock 7, expected clock 5`). Data, burst counts and completion are still checked.
- MC2 has no RTL check on lane RL. A rdy_vld pin carries no burst boundary, so a burst that ends one beat late leaves the RTL stream correct. Only a model receiver whose writer is a model catches it: both receivers in T0, and the uEnds chain in T3. In T3 uRcv takes the sizes it queued and sees a correct stream.

## Fixed

- Fixed, Q14: a `fixed_size` burst whose `maxTransferSize` is a whole number of beats moved one beat too many. The ping-pong buffer took its default transfer size from its capacity, which has one beat less a byte of spare room for a part beat, so 16 bytes of 8-byte beats moved 3 beats. `pingPongBuffer` now keeps the size and the capacity apart (`common/systemc/pingPongBuffer.h`). `unittest/test_multicycle_bursts.py` (`fixed`) checks 8, 16, 25 and 32 bytes.
- Fixed: on `api_list_tracker` a cycle-based writer whose beat structure has no tracker field, with no `push_context()` from the reader, took -1 as the tag, and the tracker read `valid_[-1]`. The channel now stops the run with `no tracker field in the first beat, and no push_context` (`common/systemc/tracker.h`, `multiCycleTracker::initWrite`). `unittest/test_multicycle_tracker_no_tag.py` failed before the fix with `Attempted to use unallocated tag 0x-1` and passes after it.

## Seeds, run time and limits

- `regr_bfmBench.json` runs function rows on seeds 1, 2 and 3. A random sweep: `regrLauncher.py -j8 regr_bfmBench.json --attr run.seed=random --count 20 --labels function`. The launcher's random seeds are hex, and both generators read `+seed=0x...`.
- Each row gets one `--scTimeLimit`: n x 80 ns + 5 us, 25 us for 256 beats and 805 us for 10,000. A lost beat or a missing report ends the run as premature.
- When the bench had five benches, a clean build (`make clean`, then the regression's `make -j8 all VL_DUT=1`) took about 65 s wall, and the full regression, then 799 runs at `-j16`, about 5 s wall. Neither has been timed since the bench grew.

## Rows not built

- G14 in T1. The paced model relay there writes each beat to the model receiver's channel between its clock wait and its next read. That write costs delta cycles, so the read reaches the src BFM in a later delta than the BFM's edge, which `bfmClockPaced::transfer()` does not count. The run passes with no notice. G14 runs in T3 and T5 instead.
- Exact clocks with a gap pattern and a stall pattern together, and with `+rdy_mode=data`. The checks turn themselves off there; G5 and G18 check data and completion.
