# push_ack BFM test plan

This plan lists what the `push_ack` BFMs (`push_ack_src_bfm`, `push_ack_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the model return-point check, the rules file, and the T0 to T5 topologies. This plan gives only what push_ack adds. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/push_ack/` and `/model_tests/push_ack/`. The reset cases run in `unittest/test_push_ack_reset_probe.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| P1 | A request transfers on each rising edge where `push` and `ack` are high. The source raises `push` without waiting for `ack` and holds `push` and `data` until the transfer. `push` still high in the next clock is a new request. | `rtl-interfaces` skill, section 4 |
| P2 | `ack` is high only while `push` is high, once per request. A registered `ack` gives one transfer per 2 clocks and is the reference; an `ack` in the request's first clock is legal and gives one per clock. | `rtl-interfaces` skill, section 4; BFM testbench proposal, Timing contracts and rule R5 |
| P3 | The src BFM takes each request at the offer point of its first clock, so a zero-time model acks it in that clock: one transfer per clock. It logs `HDL dropped or changed a request` when the HDL drops or changes a request inside the model's call, and the run passes. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| P4 | The dst BFM completes the model's `push()` at a sample point of the clock whose edge takes the request, against an RTL receiver in either ack mode. It holds `push` and `data` until that edge, and fails the run with `HDL lowered ready after the sample point` when `ack` falls after the sample point. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| P5 | No `ack` depends combinationally on another port's input (R13). | `rtl-interfaces` skill, section 5 |
| P6 | Under `--delay` the design still works. The channel's `ack()` waits out the delay after the dst BFM completes the push, so the model's `push()` returns later than the sample point. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 (`test_bfm_handshake_contract.py`) |
| P7 | In reset `push` is low and nothing transfers. The model side has no mid-run reset. | BFM testbench proposal, rule R8 |

## How the bench checks them

- `yaml/pushAck.yaml` declares three lanes on the shared payload structs: A carries 1 bit, B 37 bits and C 130 bits. Lane B carries the faults, and lane A the reset fault.
- `rtl/ackLanes.sv` holds the sender, relay and receiver lanes that push_ack and notify_ack share. `model/ackLanes.h` holds the model side.
- `+ack_mode=same|registered` sets how the RTL relay and receiver ack; registered is the default. `+out_same` tells an RTL relay that the peer on its output acks in the request's clock, as the src BFM does in T3.
- Exact clocks. A request is due one clock after the previous transfer plus the sender's gap, and transfers on the first clock its receiver's pattern allows at or after that, one clock later against a registered ack. The RTL sender, relay input and receiver check it on every transfer. The RTL sender also checks that `ack` is never high without `push` (R5).
- The model relay is cut-through: it pushes a request on before it acks it. So its input ack follows its output ack, and the RTL sender in T5 sees the timing of the RTL receiver behind the dst BFM.
- A model send into a dst BFM is checked against the Q6 return points of the rdy_vld plan, except under `--delay` (P6).

## Topologies

| Topology | `--vlInst` | Topology arguments | Ack the RTL sees |
| --- | --- | --- | --- |
| T0 | none | none | models only |
| T1 | `bfmBench.uPushAck.uSnd` | `+ack_mode=same` | the src BFM's, in the request's clock |
| T2 | `bfmBench.uPushAck.uRcv` | none | the RTL receiver's own, per row |
| T3 | `bfmBench.uPushAck.uRelay` | `+out_same` | input: per row; output: the src BFM's |
| T4 | `bfmBench.uPushAck` | per row: `+rcv_first=3`, or `+ack_mode=same +rcv_first=2` | RTL throughout, per row |
| T5 | `bfmBench.uPushAck.uEnds` | none | the RTL receiver's own, per row |

Pass criterion 2. In T1 the src BFM acks in the request's first clock, so T1 runs the bench in same-clock mode. Its RTL sender transfers on clocks 1 to 256, as the T4 sender does in `g1_same`. Against a registered ack, T2, T3 and T5 transfer on clocks 2 to 512, one per 2 clocks (PA9).

## Test list

Function rows run on seeds 1, 2 and 3; misuse, oracle and defect rows on seed 1. Rows named `_same` run with `+ack_mode=same`. Every row passes.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| G1 | Function | P1 | Every request once, in order and intact, and nothing after the n-th | T0 to T5 | `g1`, `g1_same` |
| G2, PA2, PA8 | Function | P2, P3 | One transfer per clock with a same-clock peer, every clock checked | T1; T2 to T5 in `g1_same` | `g1`, `g1_same` |
| PA3 | Function | P2, P4 | RTL receiver acks in the request's clock through the dst BFM | T2 | `g1_same`, `g3_stall_same_alt`, `g3_stall_same_rand` |
| PA9 | Function | P2, P4 | Registered-ack RTL at one transfer per 2 clocks | T2, T3, T5 | `g1` |
| G3, PA1 | Function | P1, P4 | Receiver withholds ack every other clock, for 16 clocks, and on a random half | T2, T4, T5 | `g3_stall_alt`, `g3_stall_long`, `g3_stall_rand` |
| G4 | Function | P1 | Sender idles one clock, 16 clocks, and 0 to 3 clocks | T1, T4, T5 | `g4_gap_alt`, `g4_gap_long`, `g4_gap_rand` |
| G13 | Function | P1 | Relay input withholds ack with the same three patterns | T3, T4 | `g13_relay_stall_alt`, `g13_relay_stall_long`, `g13_relay_stall_rand` |
| G5 | Function | P1 | 10,000 requests per lane, random gaps and stalls | T0 to T5 | `g5_long` |
| G6, PA4 | Function | P6 | G1 under `--delay 10` and `--delay 7`, G5 under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G7 | Function | P4 | Each model send into a dst BFM returns at a Q6 point, in a clock the RTL peer acks | T2, T3, T5 | every function row without `--delay` or `+no_rate` |
| G11 | Function | P3 | Lane A receiver polls `isActive()` | T1, T3 | `g11_poll` |
| G18 | Function | P4 | Lanes B and C sent from one thread into a same-clock relay or receiver whose ack falls for a clock on a fresh request with data bit 0 clear | T3, T5 | `g18_pair` |
| PA5, G13 | Function | P1, P4 | The RTL receiver or relay asserts R3 and R8 on the dst BFM's pins | T2, T3, T5 | every function row |
| PA6 | Misuse | P3 | RTL sender lowers (`+bad_drop`) or changes (`+bad_change`) lane B's request for one clock inside the model's call; the model receiver waits two clocks before that ack (`+sc_ack_wait`). Exactly one report, run passes | T1 | `r3_drop`, `r3_change` |
| PA7 | Misuse | P4 | Lane B receiver lowers ack after the sample point once (`+bad_lower`): one break, run fails | T2 | `r4_lower`, `r4_lower_same` |
| R13 | Misuse | P5 | Lane B ack interlocked with lane C push (`+bad_comb`, `+sc_pair`): the break names lane C's BFM | T3, T5 | `r13_comb` |
| G15 | Oracle | P7 | Lane A sender raises push in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | P1 | Lane B: a skipped request, an extra one, a duplicate, a corrupt one, a reorder, one idle clock, a withheld done report | skip and extra in T0, T1, T3, T4; the rest in T4; `g17_corrupt_model` in T1 | `g17_skip`, `g17_extra`, `g17_dup`, `g17_corrupt`, `g17_reorder`, `g17_idle`, `g17_nodone`, `g17_corrupt_model` |
| G9 | Function | P7 | Reset with a request outstanding: stalled behind the dst BFM, and inside a model call on the src BFM with the receiver away or polling | unit test | `unittest/test_push_ack_reset_probe.py` |

T4's `g17_extra` exits 0. The extra request reaches each receiver two clocks after its done report, so the voter has already passed it. The row pins the four `BENCH_ERROR` lines, which the rules file turns into a failure in any function row.

## BFM defect

`push_ack_src_bfm` and `notify_ack_src_bfm` report `HDL dropped or changed a request` after a mid-run reset that lands inside a model call. The held-request check skips the edges in reset, but at the first edge after release the HDL has not raised the request again yet, as RTL leaving reset cannot. The check only logs, and every request still moves once. `test_push_ack_reset_probe.py` pins the two lines in `srcAway` and `srcPoll`.

## Departures from the proposal

- G17's dropped transfer is `+bad_skip` on the ack types, because `+bad_drop` is the R3 control, which drops the request pin and not a payload.
- PA1's ack delays of 0, 1 and 3 clocks come from the receiver patterns: every clock (`g1_same`), every other clock, 16 clocks and random. No row sets one fixed delay per transfer.
- G14 is n/a. The ack BFMs have no clock-paced notice.
- G12 and S4 are not built for push_ack. They test shared code that the rdy_vld rows already cover.
- `+out_same` and the per-row `+rcv_first` are bench options the proposal did not name. A relay needs the first to know which ack its output sees, and T4 needs the second because a registered ack moves the receiver's first transfer a clock later.
- The model's return point is not checked under `--delay` (P6).

## Seeds, run time and limits

As in the rdy_vld plan: n x 80 ns + 5 us per row, seeds 1, 2 and 3 for function rows, and a random sweep with `--attr run.seed=random --count 20 --labels function`.
