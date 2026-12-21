# pop_ack BFM test plan

This plan lists what the `pop_ack` BFMs (`pop_ack_src_bfm`, `pop_ack_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the model return-point check, the rules file, and the T0 to T5 topologies. The pop_ack lanes are the push_ack lanes with the payload moved into the answer: `rtl/ackLanes.sv` and `model/ackLanes.h` hold both, so `interfaces/push_ack/push_ack_testplan.md` describes the lane checks, the ack modes and `+out_same`. This plan gives only what pop_ack adds. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/pop_ack/` and `/model_tests/pop_ack/`. The reset cases run in `unittest/test_pop_ack_reset_probe.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| O1 | A pop transfers on each rising edge where `pop` and `ack` are high. The source holds `pop` until the transfer. `rdata` is valid while `ack` is high. | `rtl-interfaces` skill, section 4 |
| O2 | `ack` is high only while `pop` is high, once per pop. A registered `ack` gives one transfer per 2 clocks and is the reference; an `ack` in the pop's first clock is legal and gives one per clock. A completer with nothing to give holds `ack` low. | `rtl-interfaces` skill, section 4; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| O3 | The src BFM takes each pop at the offer point of its first clock and acks with the model's answer, so a zero-time model gives one transfer per clock. It reports `HDL dropped or changed a request` when the HDL drops `pop` inside the model's call, and the run fails. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| O4 | The dst BFM completes the model's `pop()` with the `rdata` of the edge that takes the pop, at a sample point of that clock, against an RTL completer in either ack mode. It fails the run with `HDL lowered ready after the sample point` when `ack` falls after the sample point, and with `HDL changed read data after the sample point` when `rdata` changes there. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| O5 | No `ack` or `rdata` depends combinationally on another port's input (R13). | `rtl-interfaces` skill, section 5 |
| O6 | Under `--delay` the design still works. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| O7 | In reset nothing transfers. `pop` is low. The dst BFM drives `pop` low in the timestep where a reset asserts, and drives the outstanding pop again one step after the first edge out of it. A pop the model makes in reset reaches the pins after the first edge out of it. A reset abandons the pop the src BFM is serving, also a reset that asserts and releases between two edges (`unittest/test_bfm_short_reset.py`): the model's call completes, the HDL gets no ack for it, and the BFM takes the next pop afresh; a reset that asserts while the answer is on the pins, before the edge, drops ack and `rdata` at once. | rule R8, which `verif/bfmBench/rtl/ackLanes.sv` asserts; `common/systemc/bfmContractCheck.h`, `bfmHeldRequest` |

## How the bench checks them

- `yaml/popAck.yaml` declares three lanes. Lane A answers 1 bit, B 37 bits and C 130 bits. Lane B carries the faults, and lane A the reset fault.
- The receiver answers pop k with payload k. Every sender checks each answer against payload k, so the payload faults (skip, duplicate, corrupt, reorder) sit in the receiver and the sender reports them.
- The RTL relay is a two-entry prefetch stage: it pops its output while it has room and answers its input from what it holds. Its input check watches the presence of `pop`: a pop raised before it is due is early, and no pop at or after the due clock is missing. A pop beyond the n-th is an error even if the relay never acks it.
- A prefetching relay moves the RTL sender's first transfer in T4: those rows run with `+snd_first=2`.
- The RTL sender and the relay's output check R6 on `rdata`. The model relay passes the answer back from its output to its input.
- Everything else is the push_ack bench: the exact-clock checks, the pin rules R1, R3, R5 and R8, the stall check, and the model return-point check.

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uPopAck.uSnd` | `+ack_mode=same` |
| T2 | `bfmBench.uPopAck.uRcv` | none |
| T3 | `bfmBench.uPopAck.uRelay` | `+out_same` |
| T4 | `bfmBench.uPopAck` | per row: `+snd_first=2`, or `+ack_mode=same +snd_first=2` |
| T5 | `bfmBench.uPopAck.uEnds` | none |

## Test list

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1. Rows named `_same` run with `+ack_mode=same`.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| PO1 | Function | O1, O2 | Every pop once and in order, each answered with its own payload; receiver stalls every other clock, for 16 clocks and at random; sender gaps of the same three patterns | T0 to T5 | `g1`, `g1_same`, `g3_stall_*`, `g4_gap_*`, `g13_relay_stall_*`, `g5_long` |
| PO1 | Oracle | O1 | The model receiver answers lane B's pop n/2 with payload n/2 + 1 (`+bad_answer`); the RTL receiver flips bit 0 of it (`+bad_corrupt`): the sender's answer check fires | T0, T1; T2 | `po1_answer`; `g17_corrupt` |
| PO2 | Function | O2 | An empty completer: the model receiver waits 0, 1 and 5 clocks in turn before it answers; the RTL receiver's stall patterns | T1, T3; T2 | `po2_empty`; `g3_stall_*` |
| PO3 | Function | O3 | A zero-time model completer acks in the pop's first clock, one per clock, every clock checked | T1 | `g1`, `g4_gap_*` |
| PO4 | Function | O1, O4 | The RTL receiver or relay asserts R3 and R8 on the dst BFM's pins | T2, T3, T5 | every function row |
| PO5 | Misuse | O3, O4 | The RTL sender lowers lane B's pop inside the model's call (`+bad_drop`, `+sc_ack_wait`): one report, run fails. The receiver lowers ack after the sample point (`+bad_lower`), or flips its answer from the falling edge (`+bad_rdata`): one break, run fails | T1; T2 | `r3_drop`; `r4_lower`, `r4_lower_same`, `r6_rdata` |
| PO6 | Function | O2 | Same-clock ack in the RTL receiver or relay, and registered ack at one transfer per 2 clocks | `g1_same` in T2 to T5, `g3_stall_same_*` in T2 and T4, `g4_gap_same_rand` in T4; `g1` in T2, T3, T5 | `g1_same`, `g3_stall_same_*`, `g4_gap_same_rand`; `g1` |
| G6 | Function | O6 | G1 under `--delay 10` and `--delay 7`, G5 under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G6L | Oracle | O6 | `--delay 25`, fixed and randFull. T1: the model's `ack()` holds `ack` low, 6 clocks a transfer at fixed. T2: the model's request waits idle clocks, 4 clocks a transfer at fixed, and each channel logs `setTimed(25ns) ignored: the RTL completes before this call` once for its `ack()`. The RATE lines are pinned at fixed; at randFull a delayed lane takes longer than without the delay | T1, T2 | `delay_legal`, `delay_legal_rand` |
| G7 | Function, Oracle | O4 | The model sender's call returns at a Q6 return point; the lane B receiver acks in the first clock under a registered `+ack_mode` (`+bad_same`) | T2, T3, T5; T2 | every function row without `--delay` or `+no_rate`; `g7_early_return` |
| G11 | Function | O3 | Lane A receiver polls `isActive()` | T1, T3 | `g11_poll` |
| G18 | Function | O4 | Lanes B and C popped from one thread into a same-clock relay or receiver | T3, T5 | `g18_pair` |
| G18 | Oracle | O4 | Both senders that run the pair check each answer. The model receiver answers lane B's transfer 128 with payload 129 (`+bad_answer`): the RTL relay's output check and the pair checks of `uSnd` and `uEnds.uEndSnd` fire | T3 | `g18_pair_answer` |
| R13 | Misuse | O5 | Lane B ack interlocked with lane C's pop (`+bad_comb`, `+sc_pair`) | T3, T5 | `r13_comb` |
| S4 | Oracle | O1, O2 | One RTL hop breaks a pin rule on lane B and the next hop's check fires: `+bad_r1`, `+bad_relay_lower`, `+bad_relay_r1`, `+bad_lower`, `+bad_r5`, `+bad_drop`, `+bad_relay_drop`, and `+bad_rdata` (sender and relay R6) | T4 | `r1_req`, `r1_relay_ack`, `r1_relay_req`, `r4_lower`, `r5_ack`, `r3_drop`, `r3_relay_drop`, `r6_rdata` |
| G3, G13 | Oracle | O1 | One pop per lane meets no clock a 16-clock stall refuses | T2; T4 | `g3_stall_unseen`; `g13_relay_stall_unseen` |
| G15 | Oracle | O7 | Lane A sender raises `pop` in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | O1 | Lane B: an extra pop, which the relay or model receiver reports; a skipped, duplicate, corrupt or reordered answer from the RTL receiver, which the relay output and the sender report; one idle clock and one too few, which the relay input reports; a withheld done report | extra in T0, T1, T3, T4; the rest in T4 | `g17_extra`, `g17_skip`, `g17_dup`, `g17_corrupt`, `g17_reorder`, `g17_idle`, `g17_early`, `g17_nodone` |
| G9 | Function | O7 | Reset with a pop outstanding, behind each BFM, and a pop the model makes in reset behind the dst BFM; each requester gets the answer to its own pop, never one a reset abandoned. With a pop stalled behind the dst BFM, `pop` is 0 one step after reset asserts and low on both edges in reset, and the pop is acked once, in order, after it. A reset sweep (`unittest/test_bfm_reset_sweep.py`) asserts a reset at every 1 ns across three clocks of a transfer and one delta after each edge there, 1 ns and 5 ns wide, behind each BFM, and checks at each point the pins in reset, that no stale answer shows at an edge after it, the transfers each side sees, and the transfer after the reset | unit test | `unittest/test_pop_ack_reset_probe.py`, `unittest/test_bfm_reset_sweep.py` |

The RTL relay asks for n pops only, so after `+bad_extra` in T3 and T4 the receiver behind it never sees the extra pop and the run ends on the time limit with "Premature end of test detected", which the rows pin.

The RTL relay checks the presence of each pop, so every lane B fault in T4 also trips one of its checks. The RTL receivers fold the relay's failed checks into their done report (push_ack plan), so those rows pin the receivers' failed reports as well. In T3, where the receivers are models, a failed relay check fails a row only through the rules file.

## Throughput

The target is one pop and its answer per clock against a same-clock peer, and one per 2 clocks against a registered one. The exact-clock checks of the RTL lanes prove it. In T1 the RTL sender transfers on clocks 1 to 256. In T4 the RTL receiver transfers on clocks 2 to 512 and the sender on clocks 3 to 513.

## UVM rows

These rows run the relay block `popAckRelay` as the DUT of its generated UVM bench (`verif/bfmBench/uvm/`) on Xcelium or VCS. They need a commercial simulator, so neither `make bfm-bench` nor `make regr` runs them. Run `make regr_uvm_xcelium` or `make regr_uvm_vcs` from `verif/bfmBench/rundir`, on a host with the simulator licences. `rundir/mkregr_uvm.py` writes the row files and the control file from one table (`make regr-json-uvm`); do not edit the JSON by hand. The run arguments and the DUTs are as in the rdy_vld plan's "UVM rows": `--uvmDut model`, `rtl` or `both`, `+bench=<type> +no_rate` on every row and their `+systemc_args++` copies on Xcelium.

Every `in<L>` agent pops the relay, and the relay pops its `out<L>` agent, whose responder answers pop k with the bench's payload k for the lane, as the bench's receiver does. The RTL relay pops ahead and checks each answer against that payload. Every test pops 256 times per lane, the RTL relay's `+n` default, so both relays pop their output as often. Each lane has its own scoreboard. It checks that answer k on `in<L>` is answer k the relay got on `out<L>`, and that no answer is left over. In `both` a second scoreboard checks the model lane the same way.

| Row | DUT | What it checks | Control | Why UVM |
| --- | --- | --- | --- | --- |
| `smoke` | model, rtl, both | O1: 256 pops per lane, back to back, every responder answering at once | `smoke_corrupt_POR_SB`: `+por_corrupt_at=5` inverts lane B's expected fifth answer, one `POR_SB`, two in `both` | none; it is the base the generated `fail` and `model_mismatch` tests extend |
| `random` | model, rtl | O1, O2: 256 pops per lane with a random input gap per lane (0 to 2 clocks, with an occasional 8 to 24 clock pause); lanes A and B answer after a random delay, range drawn per lane, min 0 to 2 and max 6 to 16; lane C answers at once except every fourth answer, held 12 clocks. Three random seeds per run. The test fails a lane on which no pop on `in<L>` waited 4 clocks for its ack | `random_answerfast_POR_RANDOM`: `+por_answer_fast` makes every responder answer at once, three `POR_RANDOM` | clock-level answer delays on the RTL's pins, and a large random space with a repeatable seed (`verify-test-plan` section 4) |
| `fail` | model, rtl, both | the generated counter test | `fail_nomissing_A2C_FAIL_TEST` | generated by the flow |
| `sb_fault` | model, rtl, both | the scoreboard's own check, declared through `a2c_expected_error` | `sb_fault_nofault_A2C_EXPECTED_ERROR`: `+por_corrupt_at=0` | negative control of the scoreboard |
| `model_mismatch` | both | the generated paired-mode test | `mismatch_beyond_A2C_MISMATCH_TEST`: `+a2c_model_mismatch_at=100000` | generated by the flow |
| `seed_repro` | model, rtl | the `random` test twice on one seed under `seedRepro.py` | `random_newseed_A2C_SEED_REPRO_rtl` | a seed must repeat a failing random run |

Each control pins the count of each error ID, the total `UVM_ERROR`, no `UVM_FATAL`, the summary count and `exit code : 1`, as in the rdy_vld plan. The controls are in `rundir/ctl_bfmBench_uvm_xcelium.json`.

pop_ack has no real-time rule (`specs/SIMULATOR_INTEGRATION.md` section 9.6), so there is no `rt` row.

Results: on Dec 8 the Xcelium row file passed all 18 of this block's runs, three random seeds per `random` row and the `seed_repro` group included (147 of 147 runs in all), and the control file passed 117 of 117 on Xcelium. The control file now holds 120 controls, 13 of them this block's. The VCS row file lists this block but has not run it. To repeat these, run `make regr_uvm_xcelium`, and `../../../regrLauncher.py --build ctl_bfmBench_uvm_xcelium.json` for the controls, from `verif/bfmBench/rundir`.

Rows not built:

- `random` in `both`; see Departures.
- `rt` and `rt_fire`: no real-time rule.
- Reset in the middle of a run. The model has no mid-run reset.

## BFM defects

- Fixed: a reset during the model's call left the src BFM acking the abandoned pop on the first edge out of reset. The BFM now gives the HDL no ack for it (`pop_ack_bfm.h`, after `waitDrivePoint`), and `unittest/test_pop_ack_reset_probe.py` checks it.
- Fixed: the dst BFM waited for reset only at start-up, so a pop the model made during a later reset went on the pins at once, with `pop` high in that reset. At its drive point the BFM now waits for the first rising edge out of reset (`bfmDriveOutOfReset` in `common/systemc/bfmContractCheck.h`, used in `pop_ack_bfm.h`). dstCall in `unittest/test_pop_ack_reset_probe.py` failed before the fix, with `pop` high at 90 ns, and passes after it.
- Fixed: the dst BFM kept a pop already on the pins, `pop` high, across a later reset until the HDL acked it. It now drives `pop` low when reset asserts and drives the pop again after the reset (`bfmDrivenBeat` in `common/systemc/bfmContractCheck.h`). dstStalled in `unittest/test_pop_ack_reset_probe.py` failed before the fix, with `pop` high one step after the reset asserted and on both edges in it, and passes after it.

## Departures from the proposal

- PO2 runs with `+no_rate`: the model receiver's waits move the clocks the RTL checks, so the rows check payloads and order only.
- `g18_pair` runs with `+no_rate`: the pair's model sender holds its pop until the answer, which the RTL relay's presence check in T3 calls late.
- G17's skipped, duplicate, corrupt and reordered transfers are faults on the receiver's answer, since a pop carries no data. The model sender has no `+bad_skip`, and there is no `r3_change`.
- PO5's R6 control runs in T2 as a misuse row, and in T4 as an oracle row on the RTL sender and relay.
- Departs from verify-uvm: no `random` row in `both` because the RTL relay pops ahead, up to two answers, and the model relay pops its output once per pop it takes. Under the random answer delays each `in<L>` master then waits for the model lane, and the run raises `A2C_MODEL_THROTTLE` on all three lanes (first at 685 ns, on Xcelium, Dec 7). `smoke`, `fail`, `sb_fault` and `model_mismatch` run in `both`.
