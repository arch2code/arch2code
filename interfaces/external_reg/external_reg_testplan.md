# external_reg BFM test plan

This plan lists what the `external_reg` BFMs (`external_reg_src_bfm`, `external_reg_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the rules file and the topologies. This plan gives only what external_reg adds. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/external_reg/` and `/model_tests/external_reg/`. The reset cases run in `unittest/test_external_reg_reset_probe.py` (src BFM) and `unittest/test_external_reg_dst_bfm.py` (dst BFM, cases `reset` and `inReset`).

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| E1 | `write` is non-zero for one clock per write, and any set bit is a write. `wdata` is valid only while `write` is non-zero. Strobes may come back to back. | `rtl-interfaces` skill, section 7 |
| E2 | The owner drives `rdata`: 0 out of reset, each write's value from the clock after its strobe, and any value the owner sets without a write from the next edge. | `rtl-registers` skill; `external_reg_bfm.h` |
| E3 | The src BFM forwards each strobe at an edge out of reset to the model owner with `reg_write_cmd()`, and drives `rdata` from the owner's mirror. The owner must complete the write in the strobe's time step; the BFM asserts `external_reg has fixed timing` when it does not. | `external_reg_bfm.h`, `external_reg_src_bfm`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| E4 | The dst BFM turns each `reg_write_cmd()` into one strobe of code 2'b01, one per clock back to back, and completes the command after it has published the `rdata` the strobe produced. A command issued in reset is strobed once reset releases. | `external_reg_bfm.h`, `external_reg_dst_bfm`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| E5 | external_reg has fixed timing, so its channel ignores `--delay`. | `systemc-interfaces` skill, "Timed delays" |

## How the bench checks them

- `yaml/externalReg.yaml` declares two lanes, each a sender `uSnd` that plays the register handler and an owner `uRcv`. Lane A carries a 37-bit register and the faults, lane B a 130-bit struct register. There is no relay, so T3 and T5 are n/a.
- Write k carries payload k, and the owner shows the written value inverted. One clock after the last write the owner shows a marker, payload n of ID 1, with no write (ER6). A model owner shows it only on a port a src BFM serves, since a model sender has no clock to order the marker after its last read-back.
- The RTL sender (`rtl/externalRegLanes.sv`) cycles the strobe code through 2'b01, 2'b10 and 2'b11, and drives other values on `wdata` between strobes. It checks `rdata` at every edge: 0 out of reset, each write's value from the clock after its strobe, and the marker two clocks after the last write. Write k waits `benchGap(k)` idle clocks, with no gap after the last write.
- The RTL owner checks each write against the sequence and on its exact clock, R1 on the strobe and `wdata`, and R8 (no strobe in reset). It checks the first write against its clock on its own, `+rcv_first` plus the first gap, and logs `first write at clock N, expected clock M` when it differs. In T2 the model issues its first command in reset, and the dst BFM drives it one step after the first edge out of reset, clock 0, so the owner takes it at clock 1 and T2 runs with `+rcv_first=1`.
- The model sender (`model/externalRegLanes.h`) checks the value it reads back after each write and, on a port a dst BFM serves, waits for the marker. The model owner checks each write and publishes its inverse before it returns to `read()`.

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uExternalReg.uSnd` | none |
| T2 | `bfmBench.uExternalReg.uRcv` | `+rcv_first=1` |
| T3 | n/a | no relay |
| T4 | `bfmBench.uExternalReg` | none |
| T5 | n/a | no relay |

## Test list

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| ER1 | Function | E1, E3 | Strobe codes 2'b01, 2'b10 and 2'b11 from the RTL sender; the dst BFM drives only 2'b01 | T1, T4; T2 | `g1`, `g5_long`; `g4_gap_*` in T1 and T4 |
| ER2 | Function | E1 | `wdata` changes between strobes | T1, T4 | every function row |
| ER3 | Function | E2 | `rdata` is 0 out of reset | T1, T4 | every function row |
| ER4 | Function | E2 | `rdata` follows a write one clock later. The RTL sender samples it on the next edge in T1 and T4; the model sender reads it back after the write returns in T2 | T1, T2, T4 | every function row |
| ER4 | Oracle | E2 | The RTL owner drives `rdata` combinationally from `wdata` (`+bad_level`): the sender's `rdata` check fires on clock 1 | T4 | `er4_level` |
| ER4 | Oracle | E2, E4 | The RTL owner shows each value a clock late (`+bad_rdlate`): the model sender's read-back check fires on write 0 through the dst BFM | T2 | `er4_rdlate` |
| ER5 | Function | E1, E4 | Strobes every clock, and with gaps of one clock, 16 clocks and 0 to 3 clocks. In T2 the model sender has no clock and writes back to back, so T2 has no gap rows; `unittest/test_external_reg_dst_bfm.py` covers commands with a read between them in its `readBack` case; its cases `1` to `3` run back to back | T1, T4; T2 back to back | `g1`, `g5_long`; `g4_gap_alt`, `g4_gap_long`, `g4_gap_rand` in T1 and T4 |
| ER6 | Function | E2 | The owner shows the marker with no write. The RTL sender reads it at the next edge in T1 and T4; the model sender waits until it reads it in T2 | T1, T2, T4 | every function row |
| ER6 | Oracle | E2 | The RTL owner shows no marker (`+bad_marker`). In T4 the RTL sender's `rdata` check fires. In T2 the model sender does no clock check: it waits for the marker to the time limit and, at the end of simulation, logs that it still waits for it and what `rdata` shows | T4; T2 | `er6_marker` |
| ER7 | Function | E4 | Each `reg_write_cmd()` becomes exactly one strobe, on its exact clock, back to back | T2 | `g1`, `g5_long` |
| ER8 | Misuse | E3 | The model owner waits a clock inside write n/2 (`+sc_reg_wait`): the src BFM asserts with the fixed-timing message and the RTL sender reads a stale value | T1 | `er8_wait` |
| G6 | Oracle | E5 | `--delay 25`, fixed and randFull: each channel logs `setTimed(25ns) ignored: fixed timing` once, and every lane keeps the clocks of the run without the delay on its RATE line | T1, T2 | `delay_legal`, `delay_legal_rand` |
| G15 | Oracle | E1 | Lane A sender strobes in reset; the owner's R8 assertion stops the run | T4 | `r8_reset_vld` |
| S4 | Oracle | E1 | The RTL sender lowers the strobe from the falling edge (`+bad_r1`): the owner's R1 and exact-clock checks fire | T4 | `r1_write` |
| G17 | Oracle | E1 | Lane A: an extra write, a corrupt one, one idle clock, one idle clock too few (`+bad_early` with `+gap=alt`), a withheld done report | extra in T0, T1, T2, T4; corrupt in T1, T4; the rest in T4 | `g17_extra`, `g17_corrupt`, `g17_idle`, `g17_early`, `g17_nodone` |
| G9 | Function | E3, E4 | A second reset in the middle of the RTL handler's strobes: the src BFM takes no strobe at an edge in reset, drives `rdata` 0 there and the owner's value again after it. A command issued in reset, and a reset between back-to-back commands, behind the dst BFM | unit test | `unittest/test_external_reg_reset_probe.py`; `unittest/test_external_reg_dst_bfm.py` |

The model sender has no clock, so in T0 the model owner shows no marker and ER6 does not run there.

## Throughput

The target is one strobe per clock. The RTL lanes' exact-clock checks prove it. In T2 the RTL owner takes writes on clocks 0 to 255, one per clock from the dst BFM; in T1 the RTL sender strobes on clocks 1 to 256.

## UVM rows

No UVM row is built yet. The bench has no external_reg relay, so a UVM bench would take an end block as its DUT: `externalRegRcv`, the owner, behind an `external_reg` src agent. That block checks each command against the bench's seeded sequence and reports done on a push_ack port (`benchDoneIf`), so its test package must replay the sequence and answer the done report. That work was not done in this pass.

## BFM defects

- Fixed: the dst BFM dropped a command issued while `rst_n` was low. It now holds the command and strobes it once reset releases (`external_reg_bfm.h`, `write_driver_thread`). `unittest/test_external_reg_dst_bfm.py` case `inReset` checks it.
- Fixed: the dst BFM waited a second clock after each strobe before it took the next command, one strobe per 2 clocks. It now publishes the `rdata` the strobe produced within the strobe edge's clock and takes the next command in time for the following edge, one strobe per clock. `unittest/test_external_reg_dst_bfm.py` case `rate` and the T2 rows check it.
- Fixed: the dst BFM read `rdata` one step after the strobe's edge, before an owner that drives it later in the clock, such as the UVM responder 100 ps after the edge, had driven it. A read-back right after `reg_write_cmd()` then returned the old value. It now reads `rdata` at the offer point of that clock. `unittest/test_external_reg_dst_bfm.py` case `skew` checks it, and fails on the earlier BFM.
- Fixed: the src BFM did not sample a strobe on the first edge out of reset, because its reset wait took that edge. The main loop now handles every edge and takes no strobe at an edge in reset. `unittest/test_external_reg_src_bfm.py` case `resetEdge` checks it.

## Departures from the proposal

- ER1 does not run in T0, where no strobe exists.
- ER2, ER3 and ER6 run in T4 as well as T1, since the RTL sender's checks hold there too. ER2 and ER3 do not run in T2: the model sender cannot see `wdata` between strobes or `rdata` before its first write.
- `+bad_level` runs in T4 only. In T2 the model sender reads back after the strobe's edge, where a combinational `rdata` already shows the value, so the fault is not visible.
- The dst BFM reset fixes are checked in `unittest/test_external_reg_dst_bfm.py`, not in a new probe; `test_external_reg_reset_probe.py` covers the src BFM.
- The delay rows check only that the channel ignores `--delay`.
