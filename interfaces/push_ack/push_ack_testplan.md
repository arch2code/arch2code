# push_ack BFM test plan

This plan lists what the `push_ack` BFMs (`push_ack_src_bfm`, `push_ack_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the model return-point check, the rules file, and the T0 to T5 topologies. This plan gives only what push_ack adds. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/push_ack/` and `/model_tests/push_ack/`. The reset cases run in `unittest/test_push_ack_reset_probe.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| P1 | A request transfers on each rising edge where `push` and `ack` are high. The source raises `push` without waiting for `ack` and holds `push` and `data` until the transfer. `push` still high in the next clock is a new request. | `rtl-interfaces` skill, section 4 |
| P2 | `ack` is high only while `push` is high, once per request. A registered `ack` gives one transfer per 2 clocks and is the reference; an `ack` in the request's first clock is legal and gives one per clock. | `rtl-interfaces` skill, section 4; rule R5, which `verif/bfmBench/rtl/ackLanes.sv` asserts; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| P3 | The src BFM takes each request at the offer point of its first clock, so a zero-time model acks it in that clock: one transfer per clock. It reports `HDL dropped or changed a request` when the HDL drops or changes a request inside the model's call, and the run fails. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| P4 | The dst BFM completes the model's `push()` at a sample point of the clock whose edge takes the request, against an RTL receiver in either ack mode. It holds `push` and `data` until that edge, and fails the run with `HDL lowered ready after the sample point` when `ack` falls after the sample point. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| P5 | No `ack` depends combinationally on another port's input (R13). | `rtl-interfaces` skill, section 5 |
| P6 | Under `--delay` the design still works. The channel's `ack()` waits out the delay after the dst BFM completes the push, so the model's `push()` returns later than the sample point. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 (`test_bfm_handshake_contract.py`) |
| P7 | In reset nothing transfers. `push` is low. The dst BFM drives `push` low in the timestep where a reset asserts, and drives the outstanding request again one step after the first edge out of it. A request the model makes in reset reaches the pins after the first edge out of it. The model side has no mid-run reset. A reset abandons the request the src BFM is serving, also a reset that asserts and releases between two edges (`unittest/test_bfm_short_reset.py`): the model's call completes, the HDL gets no ack for it, and the BFM takes the next request afresh; a reset that asserts while the answer is on the pins, before the edge, drops ack at once, so `ack` is never high without `push`, provided the HDL keeps R3 and holds `push` until its ack. | rule R8, which `verif/bfmBench/rtl/ackLanes.sv` asserts; `common/systemc/bfmContractCheck.h`, `bfmHeldRequest` |

## How the bench checks them

- `yaml/pushAck.yaml` declares three lanes on the shared payload structs: A carries 1 bit, B 37 bits and C 130 bits. Lane B carries the faults, and lane A the reset fault.
- `rtl/ackLanes.sv` holds the sender, relay and receiver lanes that push_ack, notify_ack, req_ack and pop_ack share. `model/ackLanes.h` holds the model side.
- `+ack_mode=same|registered` sets how the RTL relay and receiver ack; registered is the default. `+out_same` tells an RTL relay that the peer on its output acks in the request's clock, as the src BFM does in T3.
- Exact clocks. A request is due one clock after the previous transfer plus the sender's gap, and transfers on the first clock its receiver's pattern allows at or after that, one clock later against a registered ack. The RTL sender, relay input and receiver check it on every transfer.
- Pin rules. Each RTL lane checks the pins its peer drives. The relay and receiver check R1 (no change between the falling and the rising edge), R3 (`push` and `data` held until the ack) and R8 on the request side. The sender and the relay output check R1 and R5 (`ack` high only with `push`) on the ack. These checks live in `rtl/ackLanes.sv`, which only the ack types use, so the T4 controls below prove them.
- Under a stall pattern a request must meet a clock the pattern refuses at least once. This shows the pattern took effect.
- The model relay is cut-through: it pushes a request on before it acks it. So its input ack follows its output ack, and the RTL sender in T5 sees the timing of the RTL receiver behind the dst BFM. The model relay exists only in this bench. Its timing does not match the RTL relay, which is a two-entry stage.
- A model send into a dst BFM is checked against the Q6 return points of the rdy_vld plan, except under `--delay` (P6). Against a registered RTL ack it must also return after the first clock its request can be on the pins: the clock of the call, or the clock after the previous send returned, whichever is later.

## Topologies

| Topology | `--vlInst` | Topology arguments | Ack the RTL sees |
| --- | --- | --- | --- |
| T0 | none | none | models only |
| T1 | `bfmBench.uPushAck.uSnd` | `+ack_mode=same` | the src BFM's, in the request's clock |
| T2 | `bfmBench.uPushAck.uRcv` | none | the RTL receiver's own, per row |
| T3 | `bfmBench.uPushAck.uRelay` | `+out_same` | input: per row; output: the src BFM's |
| T4 | `bfmBench.uPushAck` | per row: `+rcv_first=3`, or `+ack_mode=same +rcv_first=2` | RTL throughout, per row |
| T5 | `bfmBench.uPushAck.uEnds` | none | the RTL receiver's own, per row |

In T1 the src BFM acks in the request's first clock, so T1 runs the bench in same-clock mode. Its RTL sender transfers on clocks 1 to 256, as the T4 sender does in `g1_same`. Against a registered ack, T2, T3 and T5 transfer on clocks 2 to 512, one per 2 clocks (PA9).

## Test list

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1. Rows named `_same` run with `+ack_mode=same`. Function rows pass. Oracle and misuse rows pass when the run prints their pinned lines and ends with the pinned exit status.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| G1 | Function | P1 | Every request once, in order and intact, and nothing after the n-th | T0 to T5 | `g1`, `g1_same` |
| G2, PA2, PA8 | Function | P2, P3 | One transfer per clock with a same-clock peer, every clock checked | T1; T2 to T5 in `g1_same` | `g1`, `g1_same` |
| PA3 | Function | P2, P4 | RTL receiver acks in the request's clock through the dst BFM | T2 | `g1_same`, `g3_stall_same_alt`, `g3_stall_same_rand` |
| PA9 | Function | P2, P4 | Registered-ack RTL at one transfer per 2 clocks | T2, T3, T5 | `g1` |
| G3, G4 | Function | P1, P2 | Same-clock ack under a random receiver stall and a random sender gap | T4 | `g3_stall_same_rand`, `g4_gap_same_rand` |
| G3, PA1 | Function | P1, P4 | Receiver withholds ack every other clock, for 16 clocks, and on a random half | T2, T4, T5 | `g3_stall_alt`, `g3_stall_long`, `g3_stall_rand` |
| G4 | Function | P1 | Sender idles one clock, 16 clocks, and 0 to 3 clocks | T1, T4, T5 | `g4_gap_alt`, `g4_gap_long`, `g4_gap_rand` |
| G13 | Function | P1 | Relay input withholds ack with the same three patterns | T3, T4 | `g13_relay_stall_alt`, `g13_relay_stall_long`, `g13_relay_stall_rand` |
| G5 | Function | P1 | 10,000 requests per lane, random gaps and stalls. The T0 row has no RTL to pace, so it runs the 10,000 requests alone | T0 to T5 | `g5_long` |
| G6, PA4 | Function | P6 | G1 under `--delay 10` and `--delay 7`, G5 under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G6L | Oracle | P6 | `--delay 25`, fixed and randFull. T1: the model's `ack()` holds `ack` low, 6 clocks a transfer at fixed. T2: the model's request waits idle clocks, 4 clocks a transfer at fixed, and each channel logs `setTimed(25ns) ignored: the RTL completes before this call` once for its `ack()`. The RATE lines are pinned at fixed; at randFull a delayed lane takes longer than without the delay | T1, T2 | `delay_legal`, `delay_legal_rand` |
| G7 | Function | P4 | Each model send into a dst BFM returns at a Q6 point, in a clock the RTL peer acks | T2, T3, T5 | every function row without `--delay` or `+no_rate` |
| G7 | Oracle | P4 | Lane B receiver acks in the request's first clock under a registered `+ack_mode` (`+bad_same`): the model relay's return check and the receiver's exact-clock check fire | T2 | `g7_early_return` |
| G11 | Function | P3 | Lane A receiver polls `isActive()` | T1, T3 | `g11_poll` |
| G18 | Function | P4 | Lanes B and C sent from one thread into a same-clock relay or receiver whose ack falls for a clock on a fresh request with data bit 0 clear | T3, T5 | `g18_pair` |
| PA5, G13 | Function | P1, P4 | The RTL receiver or relay asserts R3 and R8 on the dst BFM's pins | T2, T3, T5 | every function row |
| G3, G13 | Oracle | P1 | One request per lane (`+n=1`) meets no clock a 16-clock receiver or relay stall refuses: the stall check fires | T2; T4 | `g3_stall_unseen`; `g13_relay_stall_unseen` |
| S4 | Oracle | P1, P2 | One RTL hop breaks a pin rule on lane B and the next hop's check fires: the sender lowers `push` from a falling edge (`+bad_r1`, relay R1); the relay drops its input ack after the sample point (`+bad_relay_lower`, sender R1); the relay lowers its output `push` from a falling edge (`+bad_relay_r1`, receiver R1); the receiver drops its ack after the sample point (`+bad_lower`, relay R1 and its refused-output check); the relay and the receiver raise `ack` once with no `push` (`+bad_r5`, sender and relay R5); the sender lowers `push` (`+bad_drop`) or changes `data` (`+bad_change`) while it waits (relay R3); the relay lowers its output `push` while it waits (`+bad_relay_drop`, receiver R3) | T4 | `r1_req`, `r1_relay_ack`, `r1_relay_req`, `r4_lower`, `r5_ack`, `r3_drop`, `r3_change`, `r3_relay_drop` |
| PA6 | Misuse | P3 | RTL sender lowers (`+bad_drop`) or changes (`+bad_change`) lane B's request for one clock inside the model's call; the model receiver waits two clocks before that ack (`+sc_ack_wait`). Exactly one report, run fails | T1 | `r3_drop`, `r3_change` |
| PA7 | Misuse | P4 | Lane B receiver lowers ack after the sample point once (`+bad_lower`): one break, run fails | T2 | `r4_lower`, `r4_lower_same` |
| R13 | Misuse | P5 | Lane B ack interlocked with lane C push (`+bad_comb`, `+sc_pair`): the break names lane C's BFM | T3, T5 | `r13_comb` |
| G15 | Oracle | P7 | Lane A sender raises push in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | P1 | Lane B: a skipped request, an extra one, a duplicate, a corrupt one, a reorder, one idle clock, one idle clock too few (`+bad_early` with `+gap=alt`, the relay's early-transfer check), a withheld done report | skip and extra in T0, T1, T3, T4; the rest in T4; `g17_corrupt_model` in T1 | `g17_skip`, `g17_extra`, `g17_dup`, `g17_corrupt`, `g17_reorder`, `g17_idle`, `g17_early`, `g17_nodone`, `g17_corrupt_model` |
| G9 | Function | P7 | Reset with a request outstanding: stalled behind the dst BFM, made by the model in reset behind the dst BFM, and inside a model call on the src BFM with the receiver away or polling; after that reset the HDL raises the same request, no request, or a request with other data. With a request stalled behind the dst BFM, `push` is 0 one step after reset asserts and low on both edges in reset, and the request is acked once, in order, after it. A reset sweep (`unittest/test_bfm_reset_sweep.py`) asserts a reset at every 1 ns across three clocks of a transfer and one delta after each edge there, 1 ns and 5 ns wide, behind each BFM, and checks at each point the pins in reset, that no stale answer shows at an edge after it, the transfers each side sees, and the transfer after the reset | unit test | `unittest/test_push_ack_reset_probe.py`, `unittest/test_bfm_reset_sweep.py` |

In T4's `g17_extra` the extra request reaches each receiver two clocks after its done report. The RTL done report then sends a second report with pass 0, and the voter fails the run on it.

The RTL relay has no done port. Its lanes set a flag on a failed check, `benchRelay_package::failed` in `verif/bfmBenchCommon/rtl/bfmBenchShared.sv`, and the RTL receivers of the four ack types fold it into their done report. In T4 a failed relay check therefore fails the run's exit status, `g13_relay_stall_unseen` included. T3 is the exception: its receivers are models, so a failed relay check fails a row only through the rules file, on its `BENCH_ERROR` line, and the exit status stays 0.

## UVM rows

These rows run the relay block `pushAckRelay` as the DUT of its generated UVM bench (`verif/bfmBench/uvm/`) on Xcelium or VCS. They need a commercial simulator, so neither `make bfm-bench` nor `make regr` runs them. Run `make regr_uvm_xcelium` or `make regr_uvm_vcs` from `verif/bfmBench/rundir`, on a host with the simulator licences. `rundir/mkregr_uvm.py` writes the row files and the control file from one table (`make regr-json-uvm`); do not edit the JSON by hand. The run arguments and the DUTs are as in the rdy_vld plan's "UVM rows": `--uvmDut model`, `rtl` or `both`, `+bench=<type> +no_rate` on every row and their `+systemc_args++` copies on Xcelium.

Every source is an `in<L>` agent and every sink an `out<L>` agent. Each lane has its own scoreboard. It pairs the transfers on `in<L>` and `out<L>` in order and checks each pair's data, and fails a transfer left unpaired at the end. The two queues pair whichever fills first: the model relay forwards a transfer before it acks it, so its output can complete in the clock its input does, and on VCS the output monitor then writes first.

| Row | DUT | What it checks | Control | Why UVM |
| --- | --- | --- | --- | --- |
| `smoke` | model, rtl | P1: 136 transfers per lane, all zeros, all ones, a walking one, then random, back to back, every sink acking with the agent's default timing | `smoke_corrupt_PAR_SB`: `+par_corrupt_at=5` inverts lane B's expected fifth transfer, one `PAR_SB` | none; it is the base the generated `fail` and `rt_fire` tests extend |
| `random` | model, rtl | P1, P2: 192 random transfers per lane with a random input gap per lane (0 to 2 clocks, with an occasional 8 to 24 clock pause); the sinks of lanes A and B ack after a random delay, range drawn per lane, min 0 to 2 and max 6 to 16; lane C's sink holds every fourth ack 12 clocks through `a2c_pattern_ready_policy`. Three random seeds per run. The test fails a lane on which no request on `in<L>` waited 4 clocks for its ack | `random_alwaysready_PAR_RANDOM`: `+uvm_set_type_override` makes the drawn sinks always ready, two `PAR_RANDOM` for lanes A and B. Lane C keeps its pattern, installed by instance override | clock-level ack delays on the RTL's pins, and a large random space with a repeatable seed (`verify-test-plan` section 4) |
| `rt` | model, rtl | P2: 256 back-to-back transfers per lane with every sink acking in the request's clock, judged in units of 8 transfers. A rule fails once its count reaches its bound. The RTL relay registers its ack, the reference rate of one transfer per 2 clocks: refusal bound 9, gap bound 2, lag bound 2, the relay's latency of 1 plus 1. The test raises `PAR_RT` for a checker that did not judge or judged other than 32 units | Gap and refusal on the RTL: `rt_relay_stall_A2C_RT_GAP_REFUSAL`, `+relay_stall=long`: 3 `A2C_RT_GAP` and 3 `A2C_RT_REFUSAL`. On the model: `rt_delay10_A2C_RT_GAP_REFUSAL`, `--delay 10`: 12 `A2C_RT_GAP`, 9 `A2C_RT_REFUSAL`, 9 `A2C_RT_UNIT`, 3 `A2C_RT` tallies and 3 `PAR_RT`. The guard: `rt_unjudged_PAR_RT`, the model DUT without `+a2c_rt_on_model=1`, three `PAR_RT` | throughput measured on the pins clock by clock, on the RTL and on the model behind its BFMs |
| `fail` | model, rtl | the generated counter test | `fail_nomissing_A2C_FAIL_TEST` | generated by the flow |
| `sb_fault` | model, rtl | the scoreboard's own check, declared through `a2c_expected_error` | `sb_fault_nofault_A2C_EXPECTED_ERROR`: `+par_corrupt_at=0` | negative control of the scoreboard |
| `rt_fire` | rtl | the generated real-time wiring test | `rt_fire_ruleoff_A2C_RT_FIRE`: `+a2c_rt_lag_cycles=0` | generated by the flow |
| `seed_repro` | model, rtl | the `random` test twice on one seed under `seedRepro.py` | `random_newseed_A2C_SEED_REPRO_rtl` | a seed must repeat a failing random run |

Each control pins the count of each error ID, the total `UVM_ERROR`, no `UVM_FATAL`, the summary count and `exit code : 1`, as in the rdy_vld plan. The controls are in `rundir/ctl_bfmBench_uvm_xcelium.json`. A checker prints its first 10 failures as errors and counts the rest, which its `A2C_RT` line reports at `check_phase`.

Measured on Xcelium at full rate: the RTL relay moves one transfer per 2 clocks on every lane, with worst lag 1, worst gap 1 and worst refusal 8 per unit; the model relay moves one per clock with lag, gap and refusal 0. The one VCS session of these rows, on Dec 7, ran before the scoreboard paired its two queues: it failed 19 of 28 runs, every model and `both` row on `PAR_SB` and the `both` rows also on `A2C_MODEL_THROTTLE`, and passed 9 RTL runs. Its `rt` RTL run measured the same lag, gap and refusal. The two-queue scoreboard has not run on VCS.

Results: on Dec 8 the Xcelium row file passed all 17 of this block's runs, three random seeds per `random` row and the `seed_repro` group included (147 of 147 runs in all), and the control file passed 117 of 117 on Xcelium. The control file now holds 120 controls, 13 of them this block's. The VCS row file lists this block but has not run it. To repeat these, run `make regr_uvm_xcelium`, and `../../../regrLauncher.py --build ctl_bfmBench_uvm_xcelium.json` for the controls, from `verif/bfmBench/rundir`.

Rows not built:

- Every row in `both`; see Departures.
- `rt_fire` on the model DUT. The model relay's lag is 0, so the test's lag bound of 1 never fires and the test fails with `A2C_RT_FIRE` on every lane.
- Reset in the middle of a run. The model has no mid-run reset.

## BFM defects

- Fixed: the dst BFM waited for reset only at start-up, so a request the model made during a later reset went on the pins at once, with `push` high in that reset. At its drive point the BFM now waits for the first rising edge out of reset (`bfmDriveOutOfReset` in `common/systemc/bfmContractCheck.h`, used in `push_ack_bfm.h`). dstCall in `unittest/test_push_ack_reset_probe.py` failed before the fix, with `push` high at 90 ns, and passes after it.
- Fixed: the dst BFM kept a request already on the pins, `push` high, across a later reset until the HDL acked it. It now drives `push` low when reset asserts and drives the request again after the reset (`bfmDrivenBeat` in `common/systemc/bfmContractCheck.h`). dstStalled in `unittest/test_push_ack_reset_probe.py` failed before the fix, with `push` high one step after the reset asserted and on both edges in it, and passes after it.

## Departures from the proposal

- G17's dropped transfer is `+bad_skip` on the ack types, because `+bad_drop` is the R3 control, which drops the request pin and not a payload.
- PA1's ack delays of 0, 1 and 3 clocks come from the receiver patterns: every clock (`g1_same`), every other clock, 16 clocks and random. No row sets one fixed delay per transfer.
- G14 is n/a. The ack BFMs have no clock-paced notice.
- G12 (a second clock) is not built for push_ack. The rdy_vld_clk2 rows do not cover it: the src BFM's `waitOfferPoint` path exists only in the ack BFMs. A push_ack lane on `clk2` needs its own sender, relay and receiver blocks and topologies, as rdy_vld_clk2 has, and is not built. That path is untested on a second clock.
- S4 runs in T4 only, where every hop is RTL. The proposal's faults act on the RTL sender; the ack types add relay and receiver faults, because only the relay output drives the receiver's pins in T4.
- `+out_same` and the per-row `+rcv_first` are bench options the proposal did not name. A relay needs the first to know which ack its output sees, and T4 needs the second because a registered ack moves the receiver's first transfer a clock later.
- The model's return point is not checked under `--delay` (P6).
- Departs from verify-uvm: no UVM row runs in `both` because the bench's model relay acks its input only once its output's push has been acked, while the RTL relay acks from its own two-entry stage. In paired mode each `in<L>` master waits for the model lane, and `smoke` raises `A2C_MODEL_THROTTLE` on all three lanes at 65 ns (on Xcelium, Dec 7). A model relay that acks as the RTL does would change the Verilator rows that run the model relay.

## Seeds, run time and limits

As in the rdy_vld plan: n x 80 ns + 5 us per row, seeds 1, 2 and 3 for function rows, and a random sweep with `--attr run.seed=random --count 20 --labels function`.
