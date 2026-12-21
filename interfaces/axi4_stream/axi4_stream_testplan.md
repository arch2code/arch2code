# axi4_stream BFM test plan

This plan lists what the `axi4_stream` BFMs (`axi4_stream_src_bfm`, `axi4_stream_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the model return-point check, the rules file, and the T0 to T5 topologies. This plan gives only what axi4_stream adds. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/axi4_stream/` and `/model_tests/axi4_stream/`. The reset cases run in `unittest/test_axi4_stream_reset_probe.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| X1 | A beat transfers on each rising edge where TVALID and TREADY are high. The source raises TVALID without waiting for TREADY, and holds TVALID and every payload signal until the transfer. | ARM IHI 0051 section 2.2; `rtl-interfaces` skill, section 3 |
| X2 | TDATA, TSTRB, TKEEP, TLAST, TID, TDEST and TUSER pass through unchanged, whatever their values, the reserved TKEEP low, TSTRB high combination included. TLAST marks packet boundaries, so it must arrive on the beat that carried it. | ARM IHI 0051 sections 2.4 to 2.7; `axi4_stream_if.yaml` |
| X3 | TUSER is optional. A port that binds no `tuser_t` has no TUSER, and one that binds it carries it. | `axi4_stream_if.yaml` |
| X4 | Q2 to Q11, Q13 and Q15 of the rdy_vld plan hold with TVALID as `vld` and TREADY as `rdy`. TVALID is low in reset, as AXI4-Stream (ARM IHI 0051) requires: the dst BFM drives TVALID and the payload to 0 in the timestep where reset asserts, and drives the outstanding beat again one step after the first rising edge out of reset, as under Q13. The co-simulation wrapper asserts reset only at the start, so only the reset probe shows a mid-run reset. | `specs/SIMULATOR_INTEGRATION.md` sections 9.10 and 9.11 |
| X5 | Every `multiCycleMode` that `axi4_stream_if.yaml` lists moves bursts through both BFMs: `fixed_size`, `api_list_size` and `api_list_tracker`. A burst is one packet, with TLAST on its last beat and on no other. A model writer sets TLAST; when the dst BFM reads a beat with TLAST anywhere else, the channel stops the run with `the writer set TLAST`. On `api_list_size` the src BFM ends each burst at TLAST and sizes it from the beats it saw, so no model reader queues sizes. On `fixed_size` and `api_list_tracker` the src BFM reports `HDL drove TLAST off the end of a burst` when TLAST does not close the burst; on `fixed_size` it then passes the beat on with the TLAST the burst position gives. On `api_list_tracker` each burst travels as a tag of the tracker the interface names, and a model reader whose writer is a BFM allocates and queues each tag, which is the one case a model asks whether a BFM faces it (limit, under Multicycle lanes). `get_context()` gives a burst's beat count on `api_list_size` and its tag on `api_list_tracker`, and stops the run on `fixed_size`, as `push_context()` does. | `interfaces/axi4_stream/axi4_stream_if.yaml`; owner ruling for #218; Q12 and Q14 of the rdy_vld plan |
| X6 | On a multicycle channel a model written for one beat per call stops the run, and the message names the three fixes: `sendInfo()` on `fixed_size` or `api_list_size` with no `getWritePtr()` call since the previous packet, `sendInfo(info)` on `api_list_tracker`, and `receiveInfo()` after a packet of more than one beat from a receiver that has never called `getReadPtr()`, `getReceiveBeatCount()`, `get_context()` or `push_context()`, with the same report at the end of the simulation for the last packet. A packet sender and receiver run clean on each mode. | owner ruling for #218: no design that set `multiCycleMode` before may get wrong data silently |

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

T5 needs no `+rcv_store_bursts`, because this bench's lanes move single beats. The multicycle lanes below run it.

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
| G5 | Function | X1 | 10,000 beats per lane, random gaps and stalls. The T0 row has no RTL to pace, so it runs the 10,000 beats alone | T0 to T5 | `g5_long` |
| G6 | Function | X4 | G1 under `--delay 10` and `--delay 7`, G5 under `--delay 10 --delayMode randFull`, with `+delayed` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G6L | Oracle | X4 | `--delay 25`, fixed and randFull. T1: the model's read holds `tready` low before the handshake, 4 clocks a beat at fixed. T2: the model's write holds `tvalid` low, 3 clocks a beat at fixed. Lane N, with backpressure off, logs `no backpressure` once and keeps one beat a clock. The RATE lines are pinned at fixed; at randFull a delayed lane takes longer than without the delay | T1, T2 | `delay_legal`, `delay_legal_rand` |
| G7 | Function | X4 | Each model send into a dst BFM returns at a Q6 point, in a clock the RTL peer accepts | T2, T3, T5 | every function row without `+no_rate` |
| G11 | Function | X4 | Lane A reader polls `isActive()` | T1, T3 | `g11_poll` |
| G18 | Function | X4 | Lanes B and A sent from one thread, the second send in the timestep the first returns, into a relay or receiver whose TREADY follows its own data | T3, T5 | `g18_pair` |
| RV1 | Function | X4 | RTL receiver TREADY follows its own TVALID | T2, T4 | `rv1_comb` |
| AS5 | Function | X4 | Lane N, `backpressure: false`: the receiver never stalls it and every beat arrives | T0 to T5 | every function row |
| AS6 | Function | X1 | The RTL receiver or relay asserts R2 and R3 on the dst BFM's pins under a pattern that refuses | T2, T3, T5 | `g3_stall_*`, `g13_relay_stall_*` |
| AS7, RV7 | Misuse | X4 | Lane B receiver lowers TREADY after the sample point once (`+bad_lower`): one break, run fails | T2 | `rv7_lower` |
| AS7, RV8 | Misuse | X4 | Lane N receiver stalls 3 clocks (`+bad_stall`): one report, run passes | T2 | `rv8_stall` |
| AS7, RV9 | Misuse | X4 | Lane N reader pauses 25 ns at beat 8 (`+sc_pause`): one report that fails the run, the receiver reports the lost beats | T1 | `rv9_pause` |
| AS7, RV11 | Misuse | X4 | Lane N RTL holds each beat until `TREADY` (`+honour_rdy`, which a `backpressure: false` producer may do) while the reader pauses 25 ns at beat 8 (`+sc_pause`, `+no_rate`): no beat is lost and no other check fires, so the stall report alone fails the run | T1 | `rv11_honour` |
| AS7, RV10 | Misuse | X4 | Lane B RTL sender lowers a waiting TVALID for a clock (`+bad_r3`) while `--delay 10` makes the model refuse beats: one break, `HDL lowered TVALID or changed the beat between an edge with TREADY low and the next edge`, that fails the run | T1 | `r3_withdraw` |
| R13 | Misuse | X4 | Lane B TREADY interlocked with lane A TVALID (`+bad_comb`, `+sc_pair`): the break names the BFM that drove lane A | T3, T5 | `r13_comb` |
| G14 | Misuse | X4 | Lane A reader waits on the clock after each read: one notice, run passes | T3, T5 | `g14_paced` |
| G15 | Oracle | X4 | Lane A sender raises TVALID in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | X1, X2 | Lane B: a dropped beat, an extra beat, a duplicate, a corrupt beat, a reorder, one idle clock, a withheld done report | drop and extra in T0, T1, T3, T4; the rest in T4; `g17_corrupt_model` in T1 | `g17_drop`, `g17_extra`, `g17_dup`, `g17_corrupt`, `g17_reorder`, `g17_idle`, `g17_nodone`, `g17_corrupt_model` |
| G9 | Function | X4 | Reset with a beat outstanding and stalled, with a beat the model sends in reset, with a reader away, and with a reader polling. With the beat stalled, TVALID and TDATA are 0 one step after reset asserts, TVALID is low on every edge in reset, and the held beat transfers once, in order, after the reset | unit test | `unittest/test_axi4_stream_reset_probe.py` |

rdy_vld pairs lanes B and C. axi4_stream has no lane C, so `+sc_pair` pairs lanes B and A, and `+bad_comb` interlocks lane B's TREADY with lane A's TVALID.

## Multicycle lanes

The multicycle bench (`+bench=multicycle`) and its topologies are described under "Multicycle lanes" in the rdy_vld plan. These lanes close AS5. The multicycle constructor in `axi4_stream_channel.h` used to drop the mode, the burst size and the tracker name, so a multicycle axi4_stream moved single beats with no error. It now keeps them. The bench has three axi4_stream lanes, each with 64-bit TDATA, 4-bit TID and TDEST, and no TUSER:

- SF, `fixed_size`, bursts of 4 beats.
- SL, `api_list_size`, bursts of 3, 1, 4 and 2 beats in turn, at most 4. It carries the drop and size faults.
- SK, `api_list_tracker`, the same bursts in tags of the `mcTag` tracker. It carries the tag fault.

Every beat's TLAST is set on the last beat of its burst and clear on the others, so TLAST is checked at every hop. A model receiver checks each burst's beat count and every beat, TLAST included. The RTL receiver checks every beat and its TLAST against the burst table (`asBurstLast` in `rtl/axi4StreamLanes.sv`). On lanes SF and SK the src BFM checks TLAST against the burst position; on lane SL TLAST sets the burst, so the model receiver's beat count checks it. The dst BFM's channel checks the TLAST a model writer set. Lane SF carries the TLAST faults (`TLAST_FAULT`), because on lane SL the src BFM has no TLAST check to prove. Lane SL carries one TLAST fault, `+bad_tlast_run`, which proves the channel's limit on a packet with no TLAST.

Limit, `api_list_tracker`: the pins carry no tag, so a model reader whose writer is a BFM allocates and queues each tag, and a model writer whose reader is a BFM frees each tag after the BFM reads it. Lane SK's models ask `bfmClocks::of()` whether a BFM faces them for this alone, as lane RK's do in the rdy_vld plan. Queuing tags whatever the writer is would leak them, because a model writer allocates its own. Lane SL's models do not ask, because TLAST ends each burst.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| AS5, MC | Function | X5 | Lanes SF, SL and SK: every burst whole, in order, at one beat per clock, with TLAST on its last beat, under each gap, stall and relay pattern | T0 to T5 | `g1`, `g3_stall_*`, `g4_gap_*`, `g13_relay_stall_*`, `g5_long` |
| AS5, MC1 | Oracle | X5 | The sender leaves transfer 128 out of burst 51 on lane SL (`+bad_drop`). In T0 model receivers behind a model sender report `burst 51 has 1 beats, expected 2`. In T1 only the RTL sender uSnd drops it (`+bad_drop=uSnd`); its TLAST still follows the burst table, so the model receiver reports transfer 129's beat in place of 128's. In T2 only the model sender uSnd drops it, and the RTL receiver reports `TLAST 1 on transfer 128, expected 0` and the beat | T0, T1, T2 | `mc1_drop` |
| AS5, MC2 | Oracle | X5 | The model sender ends burst 51 of lane SL one beat late (`+bad_size`). In T0 model receivers report `burst 51 has 3 beats, expected 2`. In T2 only uSnd's burst is late (`+bad_size=uSnd`), and the RTL receiver reports `TLAST 0 on transfer 129, expected 1`. In T3 the src BFM after the RTL relay ends the burst at TLAST, so the model receiver there reports `burst 51 has 3 beats, expected 2` too | T0, T2, T3 | `mc2_size`, `as5_size` |
| AS5, MC3 | Oracle | X5 | The model sender sends lane SK a spare tag that holds burst 0's data (`+bad_tag`). In T0 model receivers report beat 0 of burst 51. In T2 only uSnd sends it (`+bad_tag=uSnd`), and the RTL receiver reports transfer 128 | T0, T2 | `mc3_tag` |
| AS5, MC7 | Oracle | X5 | The RTL sender of lane SL clears TLAST on transfers 128 to 135 (`+bad_tlast_run`), so the packet runs past `maxTransferSize`. The src BFM's channel stops the run with `a packet has more than maxTransferSize 4 beats with no TLAST` | T1 | `as7_tlast_run` |
| AS5, MC5 | Oracle | X5 | The RTL sender of lane SF drives TLAST on transfer 128, a middle beat (`+bad_tlast`). In T5 the src BFM reports `HDL drove TLAST off the end of a burst`, `TLAST 1 on a middle beat`, at 1330 ns, and passes the beat on with TLAST clear, so no other check fires. In T4 both RTL receivers report `TLAST 1 on transfer 128, expected 0` | T4, T5 | `as5_tlast` |
| AS5, MC5 | Oracle | X5 | The RTL sender of lane SF clears TLAST on transfer 131, the last beat of its burst (`+bad_tlast_end`). The src BFM reports `TLAST 0 on the last beat` at 1360 ns, and no other check fires | T5 | `as5_tlast_end` |
| AS5, MC6 | Oracle | X5 | uSnd's model sender sets TLAST on transfer 128 of lane SF, a middle beat (`+bad_sc_tlast=uSnd`). The dst BFM's channel stops the run with `the writer set TLAST 1 on a middle beat of a burst` before the beat reaches the pins. `+no_rate` keeps the RTL receiver's clock check off for the beat that never comes | T2 | `as6_sc_tlast` |
| AS5, MC6 | Oracle | X5 | uSnd's model sender clears TLAST on the last beat of lane SF's burst that holds transfer 128 (`+bad_sc_tlast_end=uSnd`). The dst BFM's channel stops the run with `the writer set TLAST 0 on the last beat of a burst` | T2 | `as6_sc_tlast_end` |
| AS5, MC8 | Oracle | X6 | Model to model, each case on its own channel: a `fixed_size` sender calls `sendInfo()` per beat, an `api_list_size` sender calls `sendInfo(first, beats)` with no `getWritePtr()`, an `api_list_tracker` sender calls `sendInfo(info)`, a `fixed_size` and an `api_list_tracker` receiver call `receiveInfo()` per beat, and a `fixed_size` receiver calls `receiveInfo()` once. A sender stops at its first send. A per-beat receiver stops at its second `receiveInfo()`, and the one-call receiver at the end of the simulation. On the code before the checks the `fixed_size` cases ran clean: the receiver got three packets of zeros, and the per-beat receiver got beats 0, 4 and 8 of 12 | unit test | `unittest/test_axi4_stream_packet_calls.py` |
| AS5, MC8 | Function | X6 | A packet sender and receiver on `fixed_size`, `api_list_size` and `api_list_tracker` move every beat and run clean. The `api_list_size` receiver reads a 1-beat packet from `info` alone. An `api_list_tracker` receiver behind a `sendInfoCycle()` sender reads the tags it queued with `push_context()`, and a `fixed_size` receiver reads only `getReceiveBeatCount()`; both run clean | unit test | `unittest/test_axi4_stream_packet_calls.py` |

Each control's fault-free twin is the `g1` row of the same topology, which passes.

No row covers a reset in the middle of an `api_list_size` packet. `axi4_stream_src_bfm` drops the beats it has collected when reset asserts (`reset_assert()`, which calls `dropCycleBeats()`), but `unittest/test_axi4_stream_reset_probe.py` runs channels without `multiCycleMode`, so that path is untested.

## UVM rows

These rows run the relay block `axi4StreamRelay` as the DUT of its generated UVM bench (`verif/bfmBench/uvm/`) on Xcelium or VCS. They need a commercial simulator, so neither `make bfm-bench` nor `make regr` runs them. Run `make regr_uvm_xcelium` or `make regr_uvm_vcs` from `verif/bfmBench/rundir`, on a host with the simulator licences. `rundir/mkregr_uvm.py` writes the row files and the control file from one table (`make regr-json-uvm`); do not edit the JSON by hand. The run arguments and the DUTs are as in the rdy_vld plan's "UVM rows": `--uvmDut model`, `rtl` or `both`, `+bench=<type> +no_rate` on every row and their `+systemc_args++` copies on Xcelium.

The lanes are A (40-bit TDATA, no TUSER), B (64-bit TDATA with TUSER) and N (64-bit TDATA, `backpressure: false`). Each lane has its own scoreboard. It checks every beat on `out<L>` against the oldest beat on `in<L>` not yet out, in every field the item compares (X2), and that no beat stays in. In `both` a second scoreboard checks the model lane the same way.

| Row | DUT | What it checks | Control | Why UVM |
| --- | --- | --- | --- | --- |
| `smoke` | model, rtl, both | X1, X2: 72 beats per lane, all zeros, all ones, a walking one across TDATA, then random, every sink always ready | `smoke_corrupt_ASR_SB`: `+asr_corrupt_at=5` inverts lane B's expected fifth TDATA, one `ASR_SB`, two in `both` | none; it is the base the generated `fail`, `rt_fire` and `model_mismatch` tests extend |
| `random` | model, rtl | X1, X2: 192 random beats per lane under a random source gap per lane (0 to 2 clocks, with an occasional 8 to 24 clock pause); lane A's sink is ready on 30 to 75 % of clocks; lane B's sink follows a fixed 12-clock pattern with 8 clocks refused; lane N is always ready. Three random seeds per run. The test fails lane A or B if the relay never refused an input beat on it | `random_alwaysready_ASR_RANDOM`: `+uvm_set_type_override` makes lane A's sink always ready, one `ASR_RANDOM`. Lane B keeps its pattern, installed by instance override | clock-level stall and gap patterns on the RTL's pins, and a large random space with a repeatable seed (`verify-test-plan` section 4) |
| `rt` | model, rtl, both | X4 (Q7 of the rdy_vld plan): 256 back-to-back beats per lane with every sink ready, judged in units of 8 beats: no idle clock inside a unit (`rt_gap_cycles` 1), no refused input beat (`rt_refusal_cycles` 1), each output unit ends within `rt_lag_cycles` 2 of its input unit. The test raises `ASR_RT` for a checker that did not judge or judged other than 32 units | Deadline: `smoke_lag1_A2C_RT_DEADLINE`, `+a2c_rt_lag_cycles=1`, 27 `A2C_RT_DEADLINE`, one per unit of the 72-beat smoke run on each lane. Gap and refusal on the RTL: `rt_relay_stall_A2C_RT_GAP_REFUSAL` in `rtl` and `both`, `+relay_stall=alt`: 10 `A2C_RT_GAP`, 10 `A2C_RT_REFUSAL` and 2 `A2C_RT` tallies, lanes A and B; lane N has `backpressure: false` and ignores the pattern. Gap and refusal on the model: `rt_delay10_A2C_RT_GAP_REFUSAL`, `--delay 10` on the model DUT: 6 `A2C_RT_GAP`, 8 `A2C_RT_REFUSAL`, 6 `A2C_RT_DEADLINE` and 2 `A2C_RT` tallies; lane N's channel ignores the delay. The guard: `rt_unjudged_ASR_RT`, the model DUT without `+a2c_rt_on_model=1`, three `ASR_RT` | throughput measured on the pins clock by clock, on the RTL and on the model behind its BFMs |
| `fail` | model, rtl, both | the generated counter test | `fail_nomissing_A2C_FAIL_TEST` | generated by the flow |
| `sb_fault` | model, rtl, both | the scoreboard's own check, declared through `a2c_expected_error` | `sb_fault_nofault_A2C_EXPECTED_ERROR`: `+asr_corrupt_at=0` | negative control of the scoreboard |
| `rt_fire` | model, rtl, both | the generated real-time wiring test | `rt_fire_ruleoff_A2C_RT_FIRE`: `+a2c_rt_lag_cycles=0` | generated by the flow |
| `model_mismatch` | both | the generated paired-mode test | `mismatch_beyond_A2C_MISMATCH_TEST`: `+a2c_model_mismatch_at=100000` | generated by the flow |
| `seed_repro` | model, rtl | the `random` test twice on one seed under `seedRepro.py` | `random_newseed_A2C_SEED_REPRO_rtl` | a seed must repeat a failing random run |

Each control pins the count of each error ID, the total `UVM_ERROR`, no `UVM_FATAL`, the summary count and `exit code : 1`, as in the rdy_vld plan. The controls are in `rundir/ctl_bfmBench_uvm_xcelium.json`. A checker prints its first failures as errors and counts the rest, which its `A2C_RT` line reports at `check_phase`.

Measured on Xcelium. The RTL relay and the model relay each move one beat per clock on every lane at full rate, with no idle clock inside a unit, no refused input, and a lag of 1 clock on lanes A, B and N.

Results: on Dec 8 the Xcelium row file passed all 24 of this block's runs, three random seeds per `random` row and the `seed_repro` group included (147 of 147 runs in all), and the control file passed 117 of 117 on Xcelium. The control file now holds 120 controls, 23 of them this block's. The VCS row file lists this block but has not run it. To repeat these, run `make regr_uvm_xcelium`, and `../../../regrLauncher.py --build ctl_bfmBench_uvm_xcelium.json` for the controls, from `verif/bfmBench/rundir`.

Rows not built:

- `random` in `both`; see Departures.
- Reset in the middle of a run. The model has no mid-run reset.

## BFM defects

- Fixed: the dst BFM waited for reset only at start-up, so a beat the model sent during a later reset went on the pins at once, with `tvalid` high in that reset. At its drive point the BFM now waits for the first rising edge out of reset (`bfmDriveOutOfReset` in `common/systemc/bfmContractCheck.h`, in `axi4_stream_bfm.h`). dstCall in `unittest/test_axi4_stream_reset_probe.py` failed before the fix, with `tvalid` high at 90 ns, and passes after it.
- Fixed: the dst BFM kept a beat already on the pins, `tvalid` high, across a later reset until the HDL took it. It now drives `tvalid` and the payload to 0 when reset asserts and drives the beat again after the reset (`bfmDrivenBeat` in `common/systemc/bfmContractCheck.h`). dstStalled in `unittest/test_axi4_stream_reset_probe.py` failed before the fix, with TVALID 1 and TDATA 3 one step after reset asserted and TVALID high on both edges in reset, and passes after it.

## Departures from the proposal

- AS1 and AS2 use generated beats instead of fixed packets of 1, 2 and 17 beats and named strobe patterns. The BFMs treat TLAST as one bit of each beat and build no packets, so a packet is only a run of beats that ends with TLAST high. The walking-one prefix gives one long packet at every seed: 51 beats on lane A and 81 on lanes B and N. The random beats set TLAST on about half of them, so the other packets are mostly short, and no row is sure to carry a 17-beat packet. Each beat is checked whole, TLAST included.
- AS4 runs one bench with a bound and an unbound lane instead of two bench instances. It covers both cases in every topology, T0 to T5, where the proposal asked for T1 and T2.
- AS5 names two rows. The lane N `backpressure: false` row took the ID while the proposal's multicycle item had no row, and the multicycle rows under "Multicycle lanes" now carry it as the proposal numbers it. The `as5_*` test names belong to the multicycle rows.
- The multicycle T5 rows run `+no_rate`, as in the rdy_vld plan's departures.
- No TLAST row in T1. It would prove the same src BFM check as the T5 rows; T4 proves the RTL receiver's.
- Lane SK takes lane number 8, after the AXI lanes, so the lanes before it keep the numbers, and so the payloads, that the other rows pin.
- G12 (a second clock) is not built for axi4_stream. `rdy_vld_clk2` covers the shared clock handling, and the axi4_stream BFMs use the same clock helpers.
- S4 (`+bad_r1`, `+bad_r2`, `+bad_r3`) is not built for axi4_stream. The rows would exercise the shared rdy_vld lane checks again with no new BFM behaviour.
- Departs from verify-uvm: no `random` row in `both` because the bench's model relay is shallower than its RTL relay, as in the rdy_vld plan: the RTL relay holds two beats per lane and the model relay one. In paired mode the agents raised `A2C_MODEL_THROTTLE` within the first clocks of a stall (65 ns, lanes A and B, on Xcelium on Dec 7). `smoke`, `rt` and the generated tests run in `both`.

## Seeds, run time and limits

As in the rdy_vld plan: n x 80 ns + 5 us per row, seeds 1, 2 and 3 for function rows, and a random sweep with `--attr run.seed=random --count 20 --labels function`.
