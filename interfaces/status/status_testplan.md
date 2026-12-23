# status BFM test plan

This plan lists what the `status` BFMs (`status_src_bfm`, `status_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the rules file and the topologies. This plan gives only what status adds. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/status/` and `/model_tests/status/`. `interfaces/raw/raw_testplan.md` uses the same bench lanes.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| S1 | The pins carry the channel's initial value out of reset, 0 in this bench. The dst BFM drives it at time 0, before any write; `unittest/test_status_dst_bfm.py` checks a nonzero initial value. | `status_if.yaml` (`set_initial_value`); `status_bfm.h`, `status_dst_bfm` |
| S2 | A value the RTL drives at an edge reaches a SystemC reader at the src BFM's sample point in the clock that starts at that edge, one step before the offer point once the high phase is measured, so before a beat first offered at the same edge; a value SystemC writes reaches the RTL at the next edge. | `status_bfm.h`; `bfmSameClockAnswer` in `bfmContractCheck.h`; `unittest/test_vl_cosim_gaps.py` (status set with a beat, read at the peek) |
| S3 | A SystemC reader wakes once per change. A value written again unchanged wakes no reader. Two writes in one delta wake readers once, with the last value. | `status_channel.h`, `write()` |
| S4 | The dst BFM puts the last value of a timestep on the pins at the drive point of a handshake dst BFM: at once while the clock is high, one step after the edge in a rising edge's timestep, and one step after the next rising edge while the clock is low. | `status_bfm.h`, `status_dst_bfm`; `bfmSameClockAnswer` in `bfmContractCheck.h` |
| S5 | One source may drive several readers. | `status_if.yaml` (`multiDst`) |
| S6 | status has fixed timing, so its channel ignores `--delay`. | `systemc-interfaces` skill, "Timed delays" |

## How the bench checks them

- `yaml/status.yaml` declares three lanes from a sender `uSnd` to a receiver `uRcv`. Lane A carries a 37-bit value, the faults and the options. Lane B carries a 1-bit value and lane C a 130-bit struct. There is no relay, so T3 and T5 are n/a.
- Value k is payload k+1, so value 0 is all ones and differs from the 0 the pins hold out of reset. Value k is held for 1 + levelGap(k+1) clocks. levelGap is the `+gap` pattern plus `+long_hold=<n>` clocks before value n/2.
- The RTL sender (`rtl/levelLanes.sv`, `levelSndLane`) loads value 0 at clock `+snd_first` (default 1) plus levelGap(0). Its R8 assertion checks its own output in reset.
- The RTL receiver (`levelRcvLane`) waits for the first value that is not 0. That value must come at clock `+rcv_first` plus levelGap(0) (S1). From then on it compares the pins with the expected value on every clock: value k from its due clock, held until value k+1 is due (S2). After the last value any change is an error. Its R8 assertion checks the pins in reset.
- The model sender (`model/levelLanes.h`, `levelSendLane`) writes value k at the edge where the RTL sender would load it, read from `benchClock`. With no BFM, as in T0, it holds each value for 10 ns per clock of hold.
- The model receiver (`levelRcvLane`) wakes on each change and checks the sequence with repeats collapsed, since equal neighbours make no change. It may wake once with the initial 0; any other wake with no change is an error (S3, ST6).

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uStatus.uSnd` | none |
| T2 | `bfmBench.uStatus.uRcv` | `+rcv_first=2` |
| T3 | n/a | no relay |
| T4 | `bfmBench.uStatus` | `+rcv_first=2` |
| T5 | n/a | no relay |

## Test list

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| ST1 | Function | S1 | The pins hold 0 out of reset until the first value, which comes on its exact clock | T2, T4 | every function row |
| ST1 | Oracle | S1 | The RTL sender loads a clock late (`+snd_first=2`): each lane's first-value check fires | T4 | `st1_late` |
| ST2 | Function | S2 | A new value every clock, and holds of 2, 0 to 3, 5 and 16 clocks | T2, T4; the 5-clock hold in T2 only | `g1`, `g4_gap_*`, `g4_hold5` (T2), `g5_long` |
| ST3 | Function | S3, S4 | The model writes each value inverted and then the value in one delta (`+sc_double`); the RTL receiver sees only the value, on its clock | T2 | `st3_double` |
| ST5 | Function | S4 | The model writes 7 ns after the edge, in the low phase (`+sc_mid`). The dst BFM drives the value one step after the next rising edge, where a handshake dst BFM drives an answer made at the same point, so the RTL receiver sees it at the edge after that, at clock `+rcv_first` plus 1 for the first value | T2 | `st5_mid` |
| ST6 | Function | S3 | A 1000-clock hold before value n/2 (`+long_hold=1000`) wakes no model reader | T1 | `st6_hold` |
| G6 | Oracle | S6 | `--delay 25`, fixed and randFull: each channel logs `setTimed(25ns) ignored: fixed timing` once, and every lane keeps the clocks of the run without the delay on its RATE line | T1, T2 | `delay_legal`, `delay_legal_rand` |
| G15 | Oracle | S1 | The lane A sender drives all ones in reset; the receiver's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | S2 | Lane A: a value skipped, a corrupt value, one idle clock, one idle clock too few (`+bad_early` with `+gap=alt`), an extra value, a withheld done report | extra in T0, T1, T2, T4; skip and corrupt in T1, T4; the rest in T4 | `g17_extra`, `g17_skip`, `g17_corrupt`, `g17_idle`, `g17_early`, `g17_nodone` |

## Reset probe

None applies. A status BFM holds no transfer across an edge. The src BFM writes the pins' value to the channel at its sample point in every clock, in reset too, and the dst BFM drives the channel's value whenever it changes. A reset in the middle of a run has nothing in flight to lose or repeat, and the pins and the channel agree again at the src BFM's next sample point and the dst BFM's next drive.

## Throughput

The target is one new value per clock. With the default pattern every lane changes on every clock. The RTL receiver's per-clock checks prove it in T2 and T4, where its RATE line shows 256 values on clocks 2 to 257. In T1 the model receiver sees every change.

## BFM defects

None found.

## Departures from the proposal

- ST4 does not run. A `connections:` row joins one src and one dst. Two rows that share a channel name become two channels, `name_0` and `name_1`, not one channel with three ends. Only a `rw` register that `regMapBlock` hands to several readers builds a channel with more than two ends today, so the bench cannot fan one status source out to an RTL and a SystemC reader. ST4 needs that generator support first.
- ST1 runs in T2 and T4 as part of every function row, not as a row of its own.
- ST1 and ST2 claim no timing in T1. The model receiver there wakes on changes, not clocks, so it checks only the values and their order. The RTL receiver checks each value's clock in T2 and T4.
- ST3 and ST5 apply `+sc_double` and `+sc_mid` to lane A only. They need a BFM, so they do nothing in T0.
- The delay rows check only that the channel ignores `--delay`.
- Two checks have only a one-off mutation as their control, not a regression row. A command-line control would need a fault hook, in `status_channel.h` for the first and in the RTL sender's assertion for the second. Each mutation was run once and then reverted and checked byte for byte:
  - The model receiver's repeat-wake check (ST6, `model/levelLanes.h`) fires when `status_channel::write()` notifies on every write.
  - The RTL sender's own R8 assertion (`rtl/levelLanes.sv`) fires on `+bad_reset_vld` with its `disable iff` removed.
