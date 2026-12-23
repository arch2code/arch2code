# raw BFM test plan

This plan lists what the `raw` BFMs (`raw_src_bfm`, `raw_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the rules file and the topologies. This plan gives only what raw adds. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/raw/` and `/model_tests/raw/`. The bench lanes are the status bench's; `interfaces/status/status_testplan.md` describes them.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| W1 | raw has no handshake. The src BFM samples the pins at every edge and writes the word to the channel, which blocks until the SystemC reader takes it. | `raw_bfm.h`, `raw_src_bfm` |
| W2 | A reader that keeps up takes one word per clock. An edge that passes while a word waits loses that edge's word. The BFM counts such edges in a warning, and a lost word never fails the run. | `raw_bfm.h`, `raw_src_bfm` |
| W3 | Edges before the reader's first read do not count as lost, because a reader may start late. | `raw_bfm.h`, `edge_monitor` |
| W4 | The dst BFM takes each word from the channel as SystemC writes it and drives it at the drive point of a handshake BFM's answer: at once while the clock is high, one step after the next rising edge while it is low. It holds the word on the pins until the next one, and takes the next word from the channel only after the rising edge that follows the drive, so it takes at most one word per clock. | `raw_bfm.h`, `raw_dst_bfm` |
| W5 | raw has fixed timing, so its channel ignores `--delay`. | `systemc-interfaces` skill, "Timed delays" |

## How the bench checks them

- `yaml/raw.yaml` declares three lanes from a sender `uSnd` to a receiver `uRcv`. They are the status bench's lanes on raw interfaces: the same values, holds, faults and RTL lanes (`rtl/levelLanes.sv`).
- The model sender (`model/levelLanes.h`, `levelSendLane`) writes value k at the edge where the RTL sender would load it. Each write blocks until the dst BFM takes it, so with a BFM the receiver sees it on the same clock as an RTL sender's value.
- The model receiver (`levelRcvLane`) reads every word. A word equal to the one before is a repeat of a held value, so it checks the sequence with repeats collapsed.

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uRaw.uSnd` | none |
| T2 | `bfmBench.uRaw.uRcv` | `+rcv_first=2` |
| T3 | n/a | no relay |
| T4 | `bfmBench.uRaw` | `+rcv_first=2` |
| T5 | n/a | no relay |

## Test list

Function rows run on seeds 1, 2 and 3, except `rw1_keeps_up` and `rw2_late`, which run once on seed 1; misuse and oracle rows run on seed 1.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| RW1 | Function | W1, W2 | The RTL sends a new word every clock, and the model reader keeps up: no lost-edge warning | T1 | `rw1_keeps_up`; the check also holds in `g1` |
| RW2 | Function | W3 | The reader waits 20 clocks before its first read (`+sc_late`) and the first value comes at clock 30 (`+snd_first=30`): no lost-edge warning | T1 | `rw2_late` |
| RW3 | Function | W4 | A model write reaches the RTL receiver on its clock and holds there, with gaps of 0, 1, 0 to 3, 5 and 16 clocks | T2 | `g1`, `g4_gap_alt`, `g4_gap_rand`, `g4_gap_long`, `g4_hold5`, `g5_long` |
| RW4 | Misuse | W2 | The reader sleeps across one edge after every tenth of its first 200 reads (`+sc_raw_sleep`, with `+gap=alt` so each value is held two clocks): the src BFM logs its first lost edge and 20 in total, and the run passes | T1 | `rw4_sleep` |
| RW5 | Function | W4 | The model writes lane A's values 7 ns after the edge, in the low phase (`+sc_mid`). The dst BFM takes each from the channel at once and drives it one step after the next rising edge, where a handshake dst BFM drives an answer made at the same point, so the RTL receiver samples the first value at clock `+rcv_first` plus 1 and every later value on its clock. The BFM takes the next word from the channel only after the edge that follows that drive, so a value written in the next low phase would wait a clock in the channel; the row holds each value two clocks (`+gap=alt`) | T2 | `rw5_mid` |
| G6 | Oracle | W5 | `--delay 25`, fixed and randFull: each channel logs `setTimed(25ns) ignored: fixed timing` once, and every lane keeps the clocks of the run without the delay on its RATE line | T1, T2 | `delay_legal`, `delay_legal_rand` |
| G15 | Oracle | W1 | The lane A sender drives all ones in reset; the receiver's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | W1, W4 | Lane A: a value skipped, a corrupt value, one idle clock, one idle clock too few, an extra value, a late first value, a withheld done report | extra in T0, T1, T2, T4; skip and corrupt in T1, T4; the rest in T4 | `g17_extra`, `g17_skip`, `g17_corrupt`, `g17_idle`, `g17_early`, `first_late`, `g17_nodone` |

RW1 and RW2 pin a count of 0 for the warning. Their negative controls:

- RW4 is RW1's control: a reader that falls behind makes the warning appear.
- RW2's control was a temporary edit that removed `m_readerStarted` from `edge_monitor`. `rw2_late` then logged 19 lost edges. The edit was reverted and checked byte for byte.

## Reset probe

None applies. Neither BFM holds a transfer across an edge on the RTL side. The src BFM samples every edge, in reset too, and the dst BFM drives each word as SystemC writes it. A reset in the middle of a run leaves nothing for the BFM to drop or repeat. A word SystemC has not taken when reset asserts is still delivered after the reset. The words lost are those of the edges that pass in the meantime, which W2 already allows.

## Throughput

The target is one word per clock. In T1 the model reader takes every edge's word with no lost-edge warning (RW1). In T2 and T4 the RTL receiver's RATE line shows 256 values on clocks 2 to 257.

## BFM defects

None found.

## Departures from the proposal

- RW4 sleeps across one edge after every tenth read, not "every tenth clock". A reader that sleeps for one posedge wakes at the next edge and takes that edge's word, so it loses nothing. It runs with `+gap=alt`, so each value is held two clocks and a lost edge loses no value, which keeps the run passing as RW4 requires. The sleeps stop after the first 200 reads, so the total is 20 on every simulator. A sleep at the last value made the total depend on whether the reader saw that value before its 470th read, which differed by one between VCS and the other simulators.
- RW3's gap of 5 clocks comes from `+long_hold=5` before value n/2. The `+gap` patterns give 0, 1, 0 to 3 and 16.
- The bench adds T4 and the oracle rows the other types have, which the proposal does not list for raw.
- The delay rows check only that the channel ignores `--delay`.
