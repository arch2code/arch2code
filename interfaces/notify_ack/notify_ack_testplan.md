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
| NA1, NA2, G3, G4, G13 | Function | N1 | Receiver, sender and relay patterns: every other clock, 16 clocks, random; same-clock receiver patterns in T2; and a same-clock random stall and random gap in T4 | as push_ack | `g3_stall_*`, `g3_stall_same_*`, `g4_gap_*`, `g4_gap_same_rand`, `g13_relay_stall_*` |
| G5, NA1 | Function | N1 | 10,000 events per lane, random gaps and stalls. The T0 row has no RTL to pace, so it runs the 10,000 events alone | T0 to T5 | `g5_long` |
| G6 | Function | P6 | `--delay 10`, `--delay 7` and `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G6L | Oracle | P6 | `--delay 25`, fixed and randFull. T1: the model's `ack()` holds `ack` low, 6 clocks a transfer at fixed. T2: the model's request waits idle clocks, 4 clocks a transfer at fixed, and each channel logs `setTimed(25ns) ignored: the RTL completes before this call` once for its `ack()`. The RATE lines are pinned at fixed; at randFull a delayed lane takes longer than without the delay | T1, T2 | `delay_legal`, `delay_legal_rand` |
| G11 | Function | N2 | Lane A receiver polls `isActive()` | T1, T3 | `g11_poll` |
| G18 | Function | P1, N1 | Lanes B and C notified from one thread into a same-clock relay or receiver | T3, T5 | `g18_pair` |
| G7 | Oracle | P4 | Lane B receiver acks in the event's first clock under a registered `+ack_mode` (`+bad_same`): the model relay's return check and the receiver's exact-clock check fire | T2 | `g7_early_return` |
| G3, G13 | Oracle | N1 | One event per lane meets no clock a 16-clock receiver or relay stall refuses: the stall check fires | T2; T4 | `g3_stall_unseen`; `g13_relay_stall_unseen` |
| S4 | Oracle | P1, P2 | As push_ack's S4, without `+bad_change`: R1, R3 and R5 controls on each RTL hop | T4 | `r1_req`, `r1_relay_ack`, `r1_relay_req`, `r4_lower`, `r5_ack`, `r3_drop`, `r3_relay_drop` |
| NA4, PA6 | Misuse | P3 | RTL sender lowers lane B's notify for one clock inside the model's call (`+bad_drop`, `+sc_ack_wait`): exactly one report, run fails | T1 | `r3_drop` |
| NA4, PA7 | Misuse | P4 | Lane B receiver lowers ack after the sample point once (`+bad_lower`): one break, run fails | T2 | `r4_lower`, `r4_lower_same` |
| R13 | Misuse | P5 | Lane B ack interlocked with lane C notify (`+bad_comb`, `+sc_pair`): the break names lane C's BFM | T3, T5 | `r13_comb` |
| G15 | Oracle | P7 | Lane A sender raises notify in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | N1 | Lane B: a skipped event, an extra one, one idle clock, one idle clock too few, a withheld done report | skip and extra in T0, T1, T3, T4; idle, early and nodone in T4 | `g17_skip`, `g17_extra`, `g17_idle`, `g17_early`, `g17_nodone` |
| G9 | Function | P7 | Reset with an event outstanding: stalled behind the dst BFM, made by the model in reset behind the dst BFM, and inside a model call on the src BFM with the receiver away or polling; after that reset the HDL raises notify again or not at all. With an event stalled behind the dst BFM, `notify` is 0 one step after reset asserts and low on both edges in reset, and the event is acked once, in order, after it. A reset that asserts and releases between two edges abandons the event the src BFM took, with the model's call outstanding or with `ack` already on the pins, which drops at once. A reset sweep (`unittest/test_bfm_reset_sweep.py`) asserts a reset at every 1 ns across three clocks of a transfer and one delta after each edge there, 1 ns and 5 ns wide, behind each BFM, and checks at each point the pins in reset, that no stale answer shows at an edge after it, the transfers each side sees, and the transfer after the reset | unit test | `unittest/test_notify_ack_reset_probe.py`, which runs the probe in `unittest/test_push_ack_reset_probe.py`; `unittest/test_bfm_short_reset.py`, `unittest/test_bfm_reset_sweep.py` |

A skipped event cannot be told from a late one, so in `g17_skip` in T0, T1 and T3 the receivers wait for event 256 until the time limit. The row pins the two senders' done reports and the absence of the receivers' reports, which places the hang. The RTL receivers in T4 report the missing event by its clock.

## UVM rows

These rows run the relay block `notifyAckRelay` as the DUT of its generated UVM bench (`verif/bfmBench/uvm/`) on Xcelium or VCS. They need a commercial simulator, so neither `make bfm-bench` nor `make regr` runs them. Run `make regr_uvm_xcelium` or `make regr_uvm_vcs` from `verif/bfmBench/rundir`, on a host with the simulator licences. `rundir/mkregr_uvm.py` writes the row files and the control file from one table (`make regr-json-uvm`); do not edit the JSON by hand. The run arguments and the DUTs are as in the rdy_vld plan's "UVM rows": `--uvmDut model`, `rtl` or `both`, `+bench=<type> +no_rate` on every row and their `+systemc_args++` copies on Xcelium.

notify_ack carries no data, so each lane's scoreboard counts: at the end as many events must have come out of `out<L>` as went into `in<L>`. At each event out it also checks that no event came out before it went in. The RTL relay forwards an event a clock after it takes it, so on the RTL the count out never leads the count in. The model relay acks its input only once its output's ack has come back, so on the model the count out may lead by one. No control covers this order check: the relay has no fault that emits an event early, and the bench's `+bad_extra` and `+bad_early` act on the RTL sender, which the UVM bench does not hold.

| Row | DUT | What it checks | Control | Why UVM |
| --- | --- | --- | --- | --- |
| `smoke` | model, rtl | N1: 136 events per lane, back to back, every sink acking with the agent's default timing | `smoke_corrupt_NAR_SB`: `+nar_corrupt_at=1` makes lane B's scoreboard expect one event more than went in, one `NAR_SB` | none; it is the base the generated `fail` test extends |
| `random` | model, rtl | N1: 192 events per lane with a random input gap per lane (0 to 2 clocks, with an occasional 8 to 24 clock pause); the sinks of lanes A and B wait a random ack delay, range drawn per lane, min 0 to 2 and max 6 to 16; lane C's sink holds every fourth ack 12 clocks through `a2c_pattern_ready_policy`. Three random seeds per run. The test fails a lane on which no notify on `in<L>` waited 4 clocks for its ack | `random_alwaysready_NAR_RANDOM`: `+uvm_set_type_override` makes the drawn sinks always ready, two `NAR_RANDOM` for lanes A and B. Lane C keeps its pattern: the test installs it by instance override, which a type override does not replace | clock-level ack delays on the RTL's pins, and a large random space with a repeatable seed (`verify-test-plan` section 4) |
| `fail` | model, rtl | the generated counter test | `fail_nomissing_A2C_FAIL_TEST` | generated by the flow |
| `sb_fault` | model, rtl | the scoreboard's own check, declared through `a2c_expected_error` | `sb_fault_nofault_A2C_EXPECTED_ERROR`: `+nar_corrupt_at=0` | negative control of the scoreboard |
| `seed_repro` | model, rtl | the `random` test twice on one seed under `seedRepro.py` | `random_newseed_A2C_SEED_REPRO_rtl` | a seed must repeat a failing random run |

Each control pins the count of each error ID, the total `UVM_ERROR`, no `UVM_FATAL`, the summary count and `exit code : 1`, as in the rdy_vld plan. The controls are in `rundir/ctl_bfmBench_uvm_xcelium.json`.

The notify_ack monitor reports no flow counts, so `a2c_rt_checker` cannot judge it and there is no `rt` row. The generated `rt_fire` test needs a checker, so it has no row either.

Results: on Dec 8 the Xcelium row file passed all 14 of this block's runs, three random seeds per `random` row and the `seed_repro` group included (147 of 147 runs in all). The same day a targeted run of this block's and axiReadRelay's controls passed 25 of 25 on Xcelium, all 9 of this block's. The VCS row file lists this block but has not run it. To repeat these, run `make regr_uvm_xcelium`, and `../../../regrLauncher.py --build ctl_bfmBench_uvm_xcelium.json` for the controls, from `verif/bfmBench/rundir`.

Rows not built:

- Every row in `both`; see Departures.
- `rt` and `rt_fire`: no flow counts on the monitor.
- Reset in the middle of a run. The model has no mid-run reset.

## BFM defects

- Fixed: the dst BFM waited for reset only at start-up, so a notify the model raised during a later reset went on the pins at once, with `notify` high in that reset. At its drive point the BFM now waits for the first rising edge out of reset (`bfmDriveOutOfReset` in `common/systemc/bfmContractCheck.h`, used in `notify_ack_bfm.h`). dstCall in `unittest/test_notify_ack_reset_probe.py` failed before the fix, with `notify` high at 90 ns, and passes after it.
- Fixed: the dst BFM kept an event already on the pins, `notify` high, across a later reset until the HDL acked it. It now drives `notify` low when reset asserts and drives the event again after the reset (`bfmDrivenBeat` in `common/systemc/bfmContractCheck.h`). dstStalled in `unittest/test_notify_ack_reset_probe.py` failed before the fix, with `notify` high one step after the reset asserted and on both edges in it, and passes after it.

## Departures from the proposal

- NA1's 1,000 events with 10-clock random stalls and NA2's ack on every third clock come from the shared patterns: G5's 10,000 events with random gaps and stalls, and the alt, 16-clock and random receiver patterns.
- G17 has no duplicate, corrupt or reorder row. Events carry no data, so those faults change nothing.
- G18's ack that falls on a fresh request does not apply. A fresh notify can only raise a same-clock ack, never lower it. `g18_pair` still sends two lanes from one thread into a same-clock ack.
- G14, G12 and S4 as in the push_ack plan.
- Departs from verify-uvm: no UVM row runs in `both` because the bench's model relay acks its input only once its output's event has been acked, while the RTL relay acks from its own two-entry stage. In paired mode each `in<L>` master waits for the model lane, and `smoke` raises `A2C_MODEL_THROTTLE` on all three lanes at 65 ns (on Xcelium, Dec 7). A model relay that acks as the RTL does would change the Verilator rows that run the model relay.

## Seeds, run time and limits

As in the rdy_vld plan.
