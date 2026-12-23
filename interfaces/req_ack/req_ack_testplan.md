# req_ack BFM test plan

This plan lists what the `req_ack` BFMs (`req_ack_src_bfm`, `req_ack_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the model return-point check, the rules file, and the T0 to T5 topologies. The req_ack lanes are the push_ack lanes with an answer added: `rtl/ackLanes.sv` and `model/ackLanes.h` hold both, so `interfaces/push_ack/push_ack_testplan.md` describes the lane checks, the ack modes and `+out_same`. This plan gives only what req_ack adds. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/req_ack/` and `/model_tests/req_ack/`. The reset cases run in `unittest/test_req_ack_reset_probe.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| Q1 | A request transfers on each rising edge where `req` and `ack` are high. The source holds `req` and `data` until the transfer. `rdata` is valid while `ack` is high and answers that request. One request is in flight. | `rtl-interfaces` skill, section 4 |
| Q2 | `ack` is high only while `req` is high, once per request. A registered `ack` gives one transfer per 2 clocks and is the reference; an `ack` in the request's first clock is legal and gives one per clock. | `rtl-interfaces` skill, section 4; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q3 | The src BFM takes each request at the offer point of its first clock and acks with the model's answer, so a zero-time model gives one transfer per clock. It reports `HDL dropped or changed a request` when the HDL drops or changes a request inside the model's call, and the run fails. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q4 | The dst BFM completes the model's `req()` with the `rdata` of the edge that takes the request, at a sample point of that clock, against an RTL completer in either ack mode. It fails the run with `HDL lowered ready after the sample point` when `ack` falls after the sample point, and with `HDL changed read data after the sample point` when `rdata` changes there. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q5 | No `ack` or `rdata` depends combinationally on another port's input (R13). | `rtl-interfaces` skill, section 5 |
| Q6 | Under `--delay` the design still works. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| Q7 | In reset nothing transfers. `req` is low. The dst BFM drives `req` low in the timestep where a reset asserts, and drives the outstanding request again one step after the first edge out of it. A request the model makes in reset reaches the pins after the first edge out of it. A reset abandons the request the src BFM is serving, also a reset that asserts and releases between two edges (`unittest/test_bfm_short_reset.py`): the model's call completes, the HDL gets no ack for it, and the BFM takes the next request afresh; a reset that asserts while the answer is on the pins, before the edge, drops ack and `rdata` at once. | rule R8, which `verif/bfmBench/rtl/ackLanes.sv` asserts; `common/systemc/bfmContractCheck.h`, `bfmHeldRequest` |

## How the bench checks them

- `yaml/reqAck.yaml` declares three lanes. Lane A carries 1 bit, B 37 bits and C 130 bits, in both directions. Lane B carries the faults, and lane A the reset fault.
- Every completer answers a request with its data inverted. The RTL sender, the RTL relay's output and the model sender check each answer against the inverse of the request they sent (RA2). The RTL relay answers its input itself, with the inverse of the request, so a bad answer from the receiver stops at the relay's output check.
- The RTL sender and the relay's output also check R6: `rdata` must not change between the falling edge and the rising edge while `ack` is high.
- The model relay passes the answer back from its output to its input, so in T5 the RTL sender sees the RTL receiver's answer.
- Everything else is the push_ack bench: the exact-clock checks, the pin rules R1, R3, R5 and R8, the stall check, and the model return-point check.

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uReqAck.uSnd` | `+ack_mode=same` |
| T2 | `bfmBench.uReqAck.uRcv` | none |
| T3 | `bfmBench.uReqAck.uRelay` | `+out_same` |
| T4 | `bfmBench.uReqAck` | per row: `+rcv_first=3`, or `+ack_mode=same +rcv_first=2` |
| T5 | `bfmBench.uReqAck.uEnds` | none |

## Test list

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1. Rows named `_same` run with `+ack_mode=same`.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| RA1 | Function | Q1, Q2 | Every request once, in order and intact, with its answer; receiver stalls every other clock, for 16 clocks and at random; sender gaps of the same three patterns | T0 to T5 | `g1`, `g1_same`, `g3_stall_*`, `g4_gap_*`, `g13_relay_stall_*`, `g5_long` |
| RA2 | Function | Q1 | Each answer pairs with its own request: every sender checks the inverse of the data it sent | T0 to T5 | every function row |
| RA2 | Oracle | Q1 | The receiver answers lane B's request n/2 wrongly (`+bad_answer`): a model receiver with the request itself, an RTL receiver with bit 0 of the answer flipped. The sender's answer check fires in T1 and T2. In T4 the RTL relay answers the sender itself, so the relay's output check fires | T1 (model receiver), T2 (RTL receiver), T4 | `ra2_answer` |
| RA3 | Function | Q3 | A zero-time model completer acks in the request's first clock, one per clock, every clock checked | T1 | `g1`, `g4_gap_*` |
| RA4 | Function | Q4 | The model sender's call returns with the answer of the edge that takes the request, at a Q6 return point of the rdy_vld plan | T2, T3, T5 | every function row without `--delay` or `+no_rate` |
| RA5 | Function | Q1, Q4 | The RTL receiver or relay asserts R3 and R8 on the dst BFM's pins | T2, T3, T5 | every function row |
| RA6 | Misuse | Q4 | The RTL receiver flips bit 0 of lane B's answer from the falling edge after the sample point, while its ack is high, to the next falling edge (`+bad_rdata`): one break, run fails | T2 | `r6_rdata` |
| RA6 | Oracle | Q1 | The same fault in T4: the sender's and the relay output's R6 and answer checks fire | T4 | `r6_rdata` |
| RA7 | Misuse | Q3, Q4 | RTL sender lowers (`+bad_drop`) or changes (`+bad_change`) lane B's request inside the model's call (`+sc_ack_wait`): one report, run fails. The receiver lowers ack after the sample point (`+bad_lower`): one break, run fails | T1; T2 | `r3_drop`, `r3_change`; `r4_lower`, `r4_lower_same` |
| RA8 | Function | Q2, Q3 | Same-clock ack: the RTL receiver acks in the request's first clock with its answer; the RTL sender holds `req` into the src BFM | T1, T2, T4 | `g1` (T1), `g1_same`, `g3_stall_same_*`, `g4_gap_same_rand` |
| RA9 | Function | Q2 | Registered ack at one transfer per 2 clocks | T2, T3, T5 | `g1` |
| G6 | Function | Q6 | G1 under `--delay 10` and `--delay 7`, G5 under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G6L | Oracle | Q6 | `--delay 25`, fixed and randFull. T1: the model's `ack()` holds `ack` low, 6 clocks a transfer at fixed. T2: the model's request waits idle clocks, 4 clocks a transfer at fixed, and each channel logs `setTimed(25ns) ignored: the RTL completes before this call` once for its `ack()`. The RATE lines are pinned at fixed; at randFull a delayed lane takes longer than without the delay | T1, T2 | `delay_legal`, `delay_legal_rand` |
| G7 | Oracle | Q4 | Lane B receiver acks in the first clock under a registered `+ack_mode` (`+bad_same`) | T2 | `g7_early_return` |
| G11 | Function | Q3 | Lane A receiver polls `isActive()` | T1, T3 | `g11_poll` |
| G18 | Function | Q4 | Lanes B and C sent from one thread into a same-clock relay or receiver | T3, T5 | `g18_pair` |
| G18 | Oracle | Q4 | Both senders that run the pair check each answer. The model receiver answers lane B's transfer 128 with its request (`+bad_answer`): the RTL relay's output check and `uEnds.uEndSnd`'s pair check fire. The relay answers `uSnd` itself, so `uSnd` sees no bad answer | T3 | `g18_pair_answer` |
| R13 | Misuse | Q5 | Lane B ack interlocked with lane C's request (`+bad_comb`, `+sc_pair`) | T3, T5 | `r13_comb` |
| S4 | Oracle | Q1, Q2 | The push_ack S4 faults on each RTL hop | T4 | `r1_req`, `r1_relay_ack`, `r1_relay_req`, `r4_lower`, `r5_ack`, `r3_drop`, `r3_change`, `r3_relay_drop` |
| G3, G13 | Oracle | Q1 | One request per lane meets no clock a 16-clock stall refuses | T2; T4 | `g3_stall_unseen`; `g13_relay_stall_unseen` |
| G15 | Oracle | Q7 | Lane A sender raises `req` in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | Q1 | Lane B: a skipped request, an extra one, a duplicate, a corrupt one, a reorder, one idle clock, one idle clock too few, a withheld done report | skip and extra in T0, T1, T3, T4; the rest in T4; `g17_corrupt_model` in T1 | `g17_skip`, `g17_extra`, `g17_dup`, `g17_corrupt`, `g17_reorder`, `g17_idle`, `g17_early`, `g17_nodone`, `g17_corrupt_model` |
| G9 | Function | Q7 | Reset with a request outstanding, behind each BFM, and a request the model makes in reset behind the dst BFM; each requester gets the answer to its own request, never one a reset abandoned. With a request stalled behind the dst BFM, `req` is 0 one step after reset asserts and low on both edges in reset, and the request is acked once, in order, after it. A reset sweep (`unittest/test_bfm_reset_sweep.py`) asserts a reset at every 1 ns across three clocks of a transfer and one delta after each edge there, 1 ns and 5 ns wide, behind each BFM (in reset it checks `req` only: `data` keeps its value while `req` is low), and checks at each point the pins in reset, that no stale answer shows at an edge after it, the transfers each side sees, and the transfer after the reset | unit test | `unittest/test_req_ack_reset_probe.py`, `unittest/test_bfm_reset_sweep.py` |

The RTL relay answers its input itself, so in T4 a bad answer from the receiver reaches only the relay's output check. The RTL receivers fold the relay's failed checks into their done report (push_ack plan), so `ra2_answer` in T4 fails on its exit status. In T3, where the receivers are models, a failed relay check fails a row only through the rules file.

## Throughput

The target is one request and its answer per clock against a same-clock peer, and one per 2 clocks against a registered one. The exact-clock checks of the RTL lanes prove it: in T1 the RTL sender transfers on clocks 1 to 256, and against a registered ack on clocks 2 to 512.

## UVM rows

These rows run the relay block `reqAckRelay` as the DUT of its generated UVM bench (`verif/bfmBench/uvm/`) on Xcelium or VCS. They need a commercial simulator, so neither `make bfm-bench` nor `make regr` runs them. Run `make regr_uvm_xcelium` or `make regr_uvm_vcs` from `verif/bfmBench/rundir`, on a host with the simulator licences. `rundir/mkregr_uvm.py` writes the row files and the control file from one table (`make regr-json-uvm`); do not edit the JSON by hand. The run arguments and the DUTs are as in the rdy_vld plan's "UVM rows": `--uvmDut model`, `rtl` or `both`, `+bench=<type> +no_rate` on every row and their `+systemc_args++` copies on Xcelium.

Every requester is an `in<L>` agent and every completer an `out<L>` agent whose responder answers each request with its data inverted. Each lane has its own scoreboard. It checks that every answer on `in<L>` is its request inverted, and that the requests on `out<L>` are the requests on `in<L>`, once each and in order. The RTL relay answers its input itself and checks its output's answers; the model relay answers its input with the answer its output got.

| Row | DUT | What it checks | Control | Why UVM |
| --- | --- | --- | --- | --- |
| `smoke` | model, rtl | Q1: 136 requests per lane, all zeros, all ones, a walking one, then random, with every responder answering at once | `smoke_corrupt_RAR_SB`: `+rar_corrupt_at=5` inverts lane B's expected fifth request, one `RAR_SB`. `smoke_badanswer_RAR_SB` (model only): `+rar_bad_answer=5` makes every responder answer its fifth request uninverted, and the model relay passes it on, three `RAR_SB`. On the RTL the relay answers its input itself, so that fault reaches only the relay's own output check | none; it is the base the generated `fail` test extends |
| `random` | model, rtl | Q1, Q2: 192 random requests per lane with a random input gap per lane (0 to 2 clocks, with an occasional 8 to 24 clock pause); lanes A and B answer after a random delay, range drawn per lane, min 0 to 2 and max 6 to 16; lane C answers at once except every fourth answer, held 12 clocks. Three random seeds per run. The test fails a lane on which no input request waited 4 clocks for its ack, so a stall reached the relay's input | `random_answerfast_RAR_RANDOM`: `+rar_answer_fast` makes every responder answer at once, three `RAR_RANDOM` | clock-level answer delays on the RTL's pins, and a large random space with a repeatable seed (`verify-test-plan` section 4) |
| `fail` | model, rtl | the generated counter test | `fail_nomissing_A2C_FAIL_TEST` | generated by the flow |
| `sb_fault` | model, rtl | the scoreboard's own check: lane B's fifth request expected inverted, declared through `a2c_expected_error` | `sb_fault_nofault_A2C_EXPECTED_ERROR`: `+rar_corrupt_at=0` | negative control of the scoreboard |
| `seed_repro` | model, rtl | the `random` test twice on one seed under `seedRepro.py` | `random_newseed_A2C_SEED_REPRO_rtl` | a seed must repeat a failing random run |

Each control pins the count of each error ID, the total `UVM_ERROR`, no `UVM_FATAL`, the summary count and `exit code : 1`, as in the rdy_vld plan. The controls are in `rundir/ctl_bfmBench_uvm_xcelium.json`.

req_ack has no real-time rule (`specs/SIMULATOR_INTEGRATION.md` section 9.6), so there is no `rt` row.

Results: on Dec 8 the Xcelium row file passed all 14 of this block's runs, three random seeds per `random` row and the `seed_repro` group included (147 of 147 runs in all), and the control file passed 117 of 117 on Xcelium. The control file now holds 120 controls, 10 of them this block's. The VCS row file lists this block but has not run it. To repeat these, run `make regr_uvm_xcelium`, and `../../../regrLauncher.py --build ctl_bfmBench_uvm_xcelium.json` for the controls, from `verif/bfmBench/rundir`.

Rows not built:

- Every row in `both`; see Departures.
- `rt` and `rt_fire`: no real-time rule.
- Reset in the middle of a run. The model has no mid-run reset.

## BFM defects

- Fixed: a reset during the model's call left the src BFM acking the abandoned request on the first edge out of reset. The BFM now gives the HDL no ack for it (`req_ack_bfm.h`, after `waitDrivePoint`), and `unittest/test_req_ack_reset_probe.py` checks it.
- Fixed: the dst BFM waited for reset only at start-up, so a request the model made during a later reset went on the pins at once, with `req` high in that reset. At its drive point the BFM now waits for the first rising edge out of reset (`bfmDriveOutOfReset` in `common/systemc/bfmContractCheck.h`, used in `req_ack_bfm.h`). dstCall in `unittest/test_req_ack_reset_probe.py` failed before the fix, with `req` high at 90 ns, and passes after it.
- Fixed: the dst BFM kept a request already on the pins, `req` high, across a later reset until the HDL acked it. It now drives `req` low when reset asserts and drives the request again after the reset (`bfmDrivenBeat` in `common/systemc/bfmContractCheck.h`). dstStalled in `unittest/test_req_ack_reset_probe.py` failed before the fix, with `req` high one step after the reset asserted and on both edges in it, and passes after it.

## Departures from the proposal

- RA1's ack delays of 0, 1 and 3 clocks come from the receiver patterns, as on push_ack.
- RA7's R3 control waits two clocks in the model receiver (`+sc_ack_wait`), as the proposal says, and fails the run with one report, as PA6 does.
- `ra2_answer` in T4 expects a nonzero exit, because the RTL receivers fold the relay's failed check into their done report; see the note under the test list.
- Departs from verify-uvm: no UVM row runs in `both` because the bench's model relay answers its input only once its output's answer has come back, while the RTL relay answers its input from its own two-entry stage. In paired mode each `in<L>` master waits for the model lane, and `smoke` raises `A2C_MODEL_THROTTLE` on all three lanes at 65 ns, on the first request (on Xcelium, Dec 7). A model relay that answers as the RTL does would change the Verilator rows that run the model relay.
