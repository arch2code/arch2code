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

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1. Function rows pass. Oracle and misuse rows pass when the run prints their pinned lines and ends with the pinned exit status.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| G1, NA3 | Function | N1 | n events per lane, each on its checked clock, and none after the n-th | T0 to T5 | `g1`, `g1_same` |
| G2, NA5 | Function | P2, P3 | One event per clock with a same-clock peer (PA8); one per 2 clocks against a registered RTL ack (PA9) | T1; T2 to T5 | `g1`, `g1_same` |
| NA1, NA2, G3, G4, G13 | Function | N1 | Receiver, sender and relay patterns: every other clock, 16 clocks, random; and same-clock receiver patterns in T2 | as push_ack | `g3_stall_*`, `g3_stall_same_*`, `g4_gap_*`, `g13_relay_stall_*` |
| G5, NA1 | Function | N1 | 10,000 events per lane, random gaps and stalls | T0 to T5 | `g5_long` |
| G6 | Function | P6 | `--delay 10`, `--delay 7` and `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G11 | Function | N2 | Lane A receiver polls `isActive()` | T1, T3 | `g11_poll` |
| G18 | Function | P1, N1 | Lanes B and C notified from one thread into a same-clock relay or receiver | T3, T5 | `g18_pair` |
| G7 | Oracle | P4 | Lane B receiver acks in the event's first clock under a registered `+ack_mode` (`+bad_same`): the model relay's return check and the receiver's exact-clock check fire | T2 | `g7_early_return` |
| G3, G13 | Oracle | N1 | One event per lane meets no clock a 16-clock receiver or relay stall refuses: the stall check fires | T2; T4 | `g3_stall_unseen`; `g13_relay_stall_unseen` |
| S4 | Oracle | P1, P2 | As push_ack's S4, without `+bad_change`: R1, R3 and R5 controls on each RTL hop | T4 | `r1_req`, `r1_relay_ack`, `r1_relay_req`, `r4_lower`, `r5_ack`, `r3_drop`, `r3_relay_drop` |
| NA4, PA6 | Misuse | P3 | RTL sender lowers lane B's notify for one clock inside the model's call (`+bad_drop`, `+sc_ack_wait`): exactly one report, run passes | T1 | `r3_drop` |
| NA4, PA7 | Misuse | P4 | Lane B receiver lowers ack after the sample point once (`+bad_lower`): one break, run fails | T2 | `r4_lower`, `r4_lower_same` |
| R13 | Misuse | P5 | Lane B ack interlocked with lane C notify (`+bad_comb`, `+sc_pair`): the break names lane C's BFM | T3, T5 | `r13_comb` |
| G15 | Oracle | P7 | Lane A sender raises notify in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | N1 | Lane B: a skipped event, an extra one, one idle clock, one idle clock too few, a withheld done report | skip and extra in T0, T1, T3, T4; idle, early and nodone in T4 | `g17_skip`, `g17_extra`, `g17_idle`, `g17_early`, `g17_nodone` |
| G9 | Function | P7 | Reset with an event outstanding: stalled behind the dst BFM, made by the model in reset behind the dst BFM, and inside a model call on the src BFM with the receiver away or polling; after that reset the HDL raises notify again or not at all | unit test | `unittest/test_notify_ack_reset_probe.py`, which runs the probe in `unittest/test_push_ack_reset_probe.py` |

A skipped event cannot be told from a late one, so in `g17_skip` in T0, T1 and T3 the receivers wait for event 256 until the time limit. The row pins the two senders' done reports and the absence of the receivers' reports, which places the hang. The RTL receivers in T4 report the missing event by its clock.

## BFM defects

- Fixed: the dst BFM waited for reset only at start-up, so a notify the model raised during a later reset went on the pins at once, with `notify` high in that reset. At its drive point the BFM now waits for the first rising edge out of reset (`bfmDriveOutOfReset` in `common/systemc/bfmContractCheck.h`, used in `notify_ack_bfm.h`). dstCall in `unittest/test_notify_ack_reset_probe.py` failed before the fix, with `notify` high at 90 ns, and passes after it.

As P7 of the push_ack plan states, an event already on the pins when a reset asserts keeps `notify` high until the HDL takes it.

## Departures from the proposal

- NA1's 1,000 events with 10-clock random stalls and NA2's ack on every third clock come from the shared patterns: G5's 10,000 events with random gaps and stalls, and the alt, 16-clock and random receiver patterns.
- G17 has no duplicate, corrupt or reorder row. Events carry no data, so those faults change nothing.
- G18's ack that falls on a fresh request does not apply. A fresh notify can only raise a same-clock ack, never lower it. `g18_pair` still sends two lanes from one thread into a same-clock ack.
- G14, G12 and S4 as in the push_ack plan.

## Seeds, run time and limits

As in the rdy_vld plan.
