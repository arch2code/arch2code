# notify_ack BFM test plan

This plan lists what the `notify_ack` BFMs (`notify_ack_src_bfm`, `notify_ack_dst_bfm`) must do and the regression test that proves each item. notify_ack is push_ack with no data, and its bench shares push_ack's lane modules, ack modes, exact-clock checks and topologies. `interfaces/push_ack/push_ack_testplan.md` describes those, and `interfaces/rdy_vld/rdy_vld_testplan.md` the parts every type shares. This plan gives only what differs. The regression is `verif/bfmBench/rundir/regr_bfmBench.json` under `/hdl_tests/notify_ack/` and `/model_tests/notify_ack/`. The reset cases run in `unittest/test_notify_ack_reset_probe.py`.

## Requirements

P1 to P7 of the push_ack plan, with `notify` for `push` and no data. An event carries nothing, so G1 checks the count of events per lane and their clocks, not values.

| ID | Requirement | Source |
| --- | --- | --- |
| N1 | Every notify becomes exactly one event, and `notify` held into the clock after a transfer is a new event. | `rtl-interfaces` skill, section 4 |
| N2 | A model that waits on a shared event for `isActive()` on a notify_ack port wakes when an event arrives. | `systemc-synchronization` skill; `notify_ack_channel.h` |

## How the bench checks them

- `yaml/notifyAck.yaml` declares one interface, `naEventIf`, on three lanes A, B and C. Lane B carries the faults, and lane A the reset fault.
- The RTL lanes of `rtl/ackLanes.sv` run with `HAS_DATA` 0 and print `0` as the data. The model lanes carry a `bool` that is always false and print `event`.
- Topologies and their arguments are push_ack's, with `bfmBench.uNotifyAck` in place of `bfmBench.uPushAck`.

## Test list

Function rows run on seeds 1, 2 and 3; misuse, oracle and defect rows on seed 1. Every row passes.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| G1, NA3 | Function | N1 | n events per lane, each on its checked clock, and none after the n-th | T0 to T5 | `g1`, `g1_same` |
| G2, NA5 | Function | P2, P3 | One event per clock with a same-clock peer (PA8); one per 2 clocks against a registered RTL ack (PA9) | T1; T2 to T5 | `g1`, `g1_same` |
| NA1, NA2, G3, G4, G13 | Function | N1 | Receiver, sender and relay patterns: every other clock, 16 clocks, random; and same-clock receiver patterns in T2 | as push_ack | `g3_stall_*`, `g3_stall_same_*`, `g4_gap_*`, `g13_relay_stall_*` |
| G5, NA1 | Function | N1 | 10,000 events per lane, random gaps and stalls | T0 to T5 | `g5_long` |
| G6 | Function | P6 | `--delay 10`, `--delay 7` and `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G11 | Defect | N2 | Lane A receiver polls `isActive()`; pinned on the hang the defect below causes | T1, T3 | `g11_poll` |
| NA4, PA6 | Misuse | P3 | RTL sender lowers lane B's notify for one clock inside the model's call (`+bad_drop`, `+sc_ack_wait`): exactly one report, run passes | T1 | `r3_drop` |
| NA4, PA7 | Misuse | P4 | Lane B receiver lowers ack after the sample point once (`+bad_lower`): one break, run fails | T2 | `r4_lower`, `r4_lower_same` |
| R13 | Misuse | P5 | Lane B ack interlocked with lane C notify (`+bad_comb`, `+sc_pair`): the break names lane C's BFM | T3, T5 | `r13_comb` |
| G15 | Oracle | P7 | Lane A sender raises notify in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | N1 | Lane B: a skipped event, an extra one, one idle clock, a withheld done report | skip and extra in T0, T1, T3, T4; idle and nodone in T4 | `g17_skip`, `g17_extra`, `g17_idle`, `g17_nodone` |
| G9 | Function | P7 | Reset with an event outstanding behind the dst BFM, and inside a model call on the src BFM | unit test | `unittest/test_notify_ack_reset_probe.py` |

A skipped event cannot be told from a late one, so `g17_skip` in T0, T1 and T3 shows only the receivers waiting for event 256 until the time limit. The RTL receivers in T4 report the missing event by its clock.

## BFM defects

- `notify_ack_channel::setExternalEvent()` stores the shared event in `m_channel_notify_event_ptr`, but `notify()` and `waitNotify()` use only the channel's own `m_channel_notify_event`. A model that waits on the shared event for `isActive()` never wakes (N2). Reproduce with `build/run bfmBench +bench=notify_ack --vlInst bfmBench.uNotifyAck.uSnd +ack_mode=same +sc_poll --scTimeLimit 25`: the run ends `Premature end of test detected`. In T3 the RTL relay first reports `uLaneA out: refused at clock 3 by a receiver that should not refuse`. Both `g11_poll` rows pin these lines, and the reset probe leaves out its `srcPoll` case.
- The src BFM's report after a mid-run reset, as in the push_ack plan. `test_notify_ack_reset_probe.py` pins it in `srcAway`.

## Departures from the proposal

- NA1's 1,000 events with 10-clock random stalls and NA2's ack on every third clock come from the shared patterns: G5's 10,000 events with random gaps and stalls, and the alt, 16-clock and random receiver patterns.
- G17 has no duplicate, corrupt or reorder row, and G18 is n/a. Events carry no data, so those faults change nothing, and an ack cannot follow data that is not there.
- G14, G12 and S4 as in the push_ack plan.

## Seeds, run time and limits

As in the rdy_vld plan.
