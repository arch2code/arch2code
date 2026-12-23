# apb BFM test plan

This plan lists what the `apb` BFMs (`apb_src_bfm`, `apb_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the model return-point check, the rules file, and the T0 to T5 topologies. This plan gives only what apb adds. The lanes are `rtl/apbLanes.sv` and `model/apbLanes.h`. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/apb/` and `/model_tests/apb/`. The reset cases run in `unittest/test_apb_reset_probe.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| P1 | A transfer is a setup clock with `psel` high and `penable` low, then access clocks with both high until an edge with `pready` high completes it. `paddr`, `pwrite` and `pwdata` hold from setup to that edge. The next setup may follow the completing edge at once. | AMBA APB, ARM IHI 0024 |
| P2 | `pslverr` and, on a read, `prdata` are valid with `pready` and answer that transfer. | AMBA APB, ARM IHI 0024 |
| P3 | The src BFM takes each transfer at the edge that samples its setup phase and drives `pready` once the model has completed it. An answer the model gives while the clock is high goes on the pins at once, so a zero-time model completes in the first access clock. It logs `HDL dropped or changed a request` when the HDL ends or changes the access phase inside the model's call, and the run passes. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| P4 | The dst BFM drives a legal requester and completes the model's `requestWithResponse()` at a sample point of the clock whose edge completes the transfer. It fails the run with `HDL lowered ready after the sample point` when `pready` falls after that point, and with `HDL changed read data or PSLVERR after the sample point` when `prdata` or `pslverr` changes there. A posted `request()` holds the model's next call until that sample point. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| P5 | Under `--delay` the design still works. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| P6 | In reset nothing transfers. `psel` is low. The dst BFM drives `psel` and `penable` low in the timestep where a reset asserts, and starts a transfer that the reset cut off again from its setup phase after the first edge out of it. A transfer the model makes in reset reaches the pins after the first edge out of it. A reset abandons the transfer the src BFM is serving: the model's call completes, the HDL gets no `pready` for it, and the BFM takes the next transfer afresh. | rule R8, which `verif/bfmBench/rtl/apbLanes.sv` asserts; `common/systemc/bfmContractCheck.h`, `bfmHeldRequest` |
| P7 | `waitTransferEnd()` returns once the requester's transfers have left the pins: behind the dst BFM one step after the edge that takes the last one, with `psel` low; between two models at `complete()`, or when the completer takes a posted write; through `apb_port_thunker` when the bridged transfer ends. A requester that resets its completer after it gets no BFM report; one that resets it as soon as a read returns gets `HDL changed read data or PSLVERR after the sample point`, or `HDL lowered ready after the sample point` when the reset drops `pready`. | `interfaces/apb/apb_spec.md`, SystemC model API |

## How the bench checks them

- `yaml/apb.yaml` declares two lanes. Lane A has an 8-bit address and 32-bit data. Lane B has a 12-bit address and 37-bit data, and carries the faults. Lane A carries the reset fault.
- Transfer k of a lane is pair k/2. An even k writes the pair's payload to its address, and the odd k after it reads the address back. Every eighth pair, from pair 5, has the address's top bit set. That is the PSLVERR range: the completer answers both transfers with PSLVERR, stores nothing and returns 0.
- Every sender checks PSLVERR on each completion and the read data on each read. Every completer checks each transfer's direction, address and write data against the generator, keeps the written words, and answers reads from them.
- The RTL sender checks R1 and R6 on the completer's pins: `pready`, `prdata` and `pslverr` do not change between the falling edge and the rising edge. The RTL completer and the RTL relay's input check R3 and R8 on the requester's pins: an access phase follows each setup, and the address, direction and write data hold until `pready` (AP8). The RTL completer and the relay's input also check R1 on those pins, and the relay's output checks R1 and R6 on its completer's pins, as the sender does.
- The RTL relays are bridges: a completer port in and a requester port out. Each adds a wait state to every transfer. `+snd_wait=1` tells an RTL sender behind a bridge that its completer adds a wait state to every transfer. `+rcv_dead=1` tells an RTL completer behind one that a clock passes between a completion and the next setup.
- With no pattern every RTL endpoint checks the clock of every completion, so the BFM moves a transfer on every clock the RTL allows.

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uApb.uSnd` | none |
| T2 | `bfmBench.uApb.uRcv` | none |
| T3 | `bfmBench.uApb.uRelay` | none |
| T4 | `bfmBench.uApb` | `+snd_wait=1 +rcv_dead=1` |
| T5 | `bfmBench.uApb.uEnds` | `+snd_wait=1 +rcv_dead=1 +rcv_first=2` |

## Test list

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| AP1 | Function | P1 | Back-to-back transfers, the next setup straight after each completion, every clock checked | T0 to T5 | `g1` |
| AP2 | Function | P1 | Wait states from the completer's stall patterns: every other clock, 16 clocks and random; from the relay's patterns in T3 and T4; from the model relay's 0, 1 and 3 clocks in T1, where the relay faces the src BFM | T1 to T5 | `g3_stall_*`, `g13_relay_stall_*`, `ap6_slow` |
| AP3 | Function | P3 | A zero-time model completer finishes each transfer in its first access clock, one per 2 clocks | T1 | `g1`, `g4_gap_*` |
| AP4 | Function | P2 | PSLVERR on reads and writes in the error range | T0 to T5 | every function row |
| AP5 | Function | P2 | Each read returns the pair's write | T0 to T5 | every function row |
| AP6 | Function | P3 | The model behind the src BFM waits 0, 1 and 3 clocks before it completes (`+sc_slow`); the RTL sender gets each answer intact | T1 | `ap6_slow` |
| AP7 | Function | P4 | The model sender posts its writes (`+sc_posted`); each request still lands on the clock the RTL completer expects | T2 | `ap7_posted` |
| AP8 | Function | P4 | The RTL completer or relay asserts R3 and R8 on the dst BFM's pins | T2, T3, T5 | every function row |
| AP9 | Misuse | P4 | The RTL completer flips lane B's `prdata` from the falling edge before the read's completion (`+bad_rdata`): one break, run fails | T2 | `ap9_rdata` |
| AP9 | Oracle | P2 | The same fault in T4: the relays' R6 checks and the senders' read checks fire | T4 | `r6_rdata` |
| AP10 | Misuse | P3 | The RTL sender drops lane B's access phase for a clock inside the model's call (`+bad_drop`, `+sc_ack_wait`): one report, run passes | T1 | `ap10_drop` |
| AP10 | Oracle | P1 | The same drop in T4: the relay's R3 assertion stops the run | T4 | `r3_drop` |
| R4 | Misuse | P4 | The RTL completer lowers `pready` after the sample point (`+bad_lower`): one break, run fails | T2 | `r4_lower` |
| R4 | Oracle | P1 | The same fault in T4: the relays' R1 and wait-state checks and the senders' clock checks fire | T4 | `r4_lower` |
| G2 | Function | P1, P3, P4 | One transfer per 2 clocks in T1 and T2, one per 3 behind a bridge in T4 and T5 | T1 to T5 | `g1` |
| G4 | Function | P1 | Sender gaps: every other transfer, 16 clocks and random | T1, T4, T5 | `g4_gap_*` |
| G5 | Function | P1 | 10,000 transfers under random gaps and stalls. The T0 row has no RTL to pace, so it runs the 10,000 transfers alone | T0 to T5 | `g5_long` |
| G6 | Function | P5 | G1 under `--delay 10` and `--delay 7`, G5 under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G7 | Function | P4 | The model sender's call returns at a Q6 return point of the rdy_vld plan | T2, T3, T5 | every function row without `--delay` |
| G13 | Oracle | P1 | One transfer per lane meets no clock a 16-clock relay stall refuses; the relays' check folds into the receivers' done reports | T4 | `g13_relay_stall_unseen` |
| G15 | Oracle | P6 | Lane A's RTL sender raises `psel` in reset; the relays' R8 assertion stops the run. The relay holds its output's `psel` low in reset, so the completers do not see it | T4 | `r8_reset_vld` |
| G15 | Oracle | P6 | Lane B's RTL relay raises its output's `psel` in reset (`+bad_relay_reset_vld`); the completers' R8 assertion stops the run | T4 | `r8_relay_reset_vld` |
| G17 | Oracle | P1, P2 | Lane B: an extra transfer, a corrupt write, a wrong read answer from the model completer, one idle clock, one idle clock too few, a withheld done report | extra in T0, T1, T2, T4; answer in T0, T1; the rest in T1, T2 or T4 | `g17_extra`, `g17_answer`, `g17_corrupt`, `g17_idle`, `g17_early`, `g17_nodone` |
| AP4 | Oracle | P2 | The RTL completer flips PSLVERR on transfer n/2 (`+bad_slverr`): the senders' PSLVERR checks fire, the model sender's in T2 and the RTL senders' in T4 | T2, T4 | `g17_slverr` |
| R1 | Oracle | P1 | The RTL relay lowers `pready` to the sender from the falling edge to the next, with and without `--delay 10 +delayed` (`+bad_relay_lower`): the senders' R1 checks fire | T4 | `r1_relay_lower`, `r1_relay_lower_delay` |
| R6 | Oracle | P2 | The RTL relay flips `prdata` bit 0 to the sender the same way on a read (`+bad_relay_rdata`): the senders' R6 and read checks fire | T4 | `r6_relay_rdata` |
| R1 | Oracle | P1 | The RTL relay flips its output's `pwdata` bit 0 from the falling edge in a read's setup phase to the edge that completes it (`+bad_relay_r1`): the completers' R1 checks fire | T4 | `r1_relay_valid` |
| R1 | Oracle | P1 | The RTL sender does the same on its own output (`+bad_r1`): the relays' `in:` R1 checks fire, and the completers' behind them | T4 | `r1_relay_in` |
| R3 | Oracle | P1 | The RTL relay holds its output's `penable` low for a clock after a setup phase (`+bad_relay_setup`): the completer's R3 setup assertion stops the run | T4 | `r3_relay_setup` |
| G3 | Oracle | P1 | One transfer per lane meets no clock a 16-clock completer stall refuses: the RTL completer's stall check fires | T2 | `g3_stall_unseen` |
| G11 | Function | P3, P4 | Lane A's model relay and completer read only while `isActive()` is true (`+sc_poll`), and the exact-clock checks still pass | T1, T3 | `g11_poll` |
| G16 | Function | P1 | The first transfer out of reset, and the first after a 16-clock idle, complete on the clocks T4 shows | `g1` in T1, T2, T4, T5; `g4_gap_long` in T1, T4 | `g1`, `g4_gap_long` |
| G16 | Oracle | P1 | The T2 completer is told to expect its first setup phase a clock later (`+rcv_first=2`) | T2 | `g16_first` |
| G18 | Function | P1, P4 | One model thread runs lane B's and then lane A's transfer k (`+sc_pair`): the sender in T3, the model relay in T5. In T5 one thread serving two lanes moves fewer than one transfer per 3 clocks, so the row runs with `+no_rate` and checks data | T3, T5 | `g18_pair` |
| R13 | Misuse | P4 | The RTL relay lowers lane B's `pready` while lane A's `psel` is high (`+bad_comb`, `+sc_pair`): the break names lane A's dst BFM | T3 | `r13_comb` |
| G9 | Function | P6 | Reset with a transfer outstanding in the src BFM, in a clock's low phase, inside a high phase, and from a thread woken by the rising edge; a transfer the model makes in reset behind the dst BFM; a dst transfer held in wait states when reset asserts, with `psel` 0 one step later and on both edges in reset and the transfer restarted from setup and completed once after it | unit test | `unittest/test_apb_reset_probe.py` |
| AP3 | Function | P3 | An answer given while the clock is high goes on `pready` at once, one given while it is low at the next rising edge | unit test | `unittest/test_apb_src_bfm_answer_point.py` |
| AP11 | Function | P7 | The transfer-end probe below: wait, posted write, thunker, model to model, and two negative controls | unit test | `unittest/test_apb_transfer_end.py` |

## Reset probe

`unittest/test_apb_reset_probe.py` drives the src BFM's pins from a stand-in requester and asserts a second reset while the model completer is inside its call. srcEdgeReset covers the case where a thread woken by the rising edge asserts reset and the completer answers in zero time. The BFM takes the transfer at that edge with `rst_n` still high, and the call returns in the edge's timestep. Only the BFM's `!rst_n` test after the call abandons the transfer there. With that test removed, srcEdgeReset and srcMidReset fail with `pready` high in reset. dstCallMid puts a model requester behind the dst BFM and makes its second read at 77 ns, inside the reset. The probe checks that `psel` is low on both edges in reset and that every read completes after it. dstStalledMid has the completer hold read 2 in wait states until the first edge out of reset. `psel` is 0 one step after reset asserts and on both edges in reset, read 2 starts again from its setup phase after the reset, and every read completes once, in order, with its data.

## Transfer-end probe

`unittest/test_apb_transfer_end.py` puts a model requester behind the dst BFM and an HDL completer whose own reset, driven by the requester, clears `prdata`, `pslverr` and `pready` at once; the BFM's `rst_n` stays released. dstWait reads, calls `waitTransferEnd()` and resets the completer: no BFM report, the wait returns after the taking edge and before the next with `psel` low, and the read after the reset gets its answer. dstThunk does the same through `apb_port_thunker`, dstWrite with a posted write. dstNoWait resets the completer, `pready` left as it is, as soon as the read returns, and gets `HDL changed read data or PSLVERR after the sample point`; dstNoWaitReady resets `pready` too and gets `HDL lowered ready after the sample point`. m2mRead and m2mWrite have no BFM: the wait ends at `complete()` and at the take of the posted write. Faults the probe catches: the BFM reporting the end at the taking edge with the pins still up (dstWait `psel` check), the BFM not holding the end (dstWait BFM report), and the thunker not holding it (dstThunk BFM report).

## Throughput

The target is one transfer per 2 clocks: a setup clock and an access clock with no wait state, the next setup straight after. The exact-clock checks prove it. In T1 and T2 the RTL endpoints complete 256 transfers on clocks 2 to 512. In T4 and T5 the bridges add a wait state, and the RTL senders complete them on clocks 3 to 768, one per 3 clocks. T5 matches T4.

## UVM rows

No UVM row is built. The bench's apb relay `apbRelay` carries a 37-bit word on lane B, and the apb agent's slave serves whole bytes only: with `data_t` 37 bits it stops in `build_phase` with `A2C_CFG` ("the apb slave serves whole bytes, and data_t is 37 bits", `interfaces/apb/apb_uvm_pkg.sv`). Every row stopped there on Xcelium (`apbRelay_smoke_test`, Dec 7). The rows need a slave that serves a word that is not a whole number of bytes, or a lane B of whole bytes, which would change the Verilator rows.

## BFM defects

- Fixed: the src BFM put an answer the model gave while the clock was high on `pready` one clock late, at the next rising edge. A zero-time model relay in T5 then cost a clock per transfer. The BFM now drives at once while the clock is high (`bfmSameClockAnswer::waitDrivePoint` in `common/systemc/bfmContractCheck.h`). `unittest/test_apb_src_bfm_answer_point.py` failed before the fix and passes after it. `specs/SIMULATOR_INTEGRATION.md` states the drive point.
- Fixed: the dst BFM waited for reset only at start-up, so a transfer the model made during a later reset went on the pins at once, with `psel` high in that reset. At its drive point the BFM now waits for the first rising edge out of reset (`bfmDriveOutOfReset` in `common/systemc/bfmContractCheck.h`, used in `apb_bfm.h`). dstCallMid in `unittest/test_apb_reset_probe.py` failed before the fix, with `psel` high at 90 ns, and passes after it.
- Fixed: the dst BFM kept a transfer already on the pins, `psel` high, across a later reset until the HDL completed it. It now drives the pins to 0 when reset asserts and starts the transfer again from setup after the reset (`bfmDrivenBeat` in `common/systemc/bfmContractCheck.h`). dstStalledMid in `unittest/test_apb_reset_probe.py` failed before the fix, with `psel` high one step after the reset and on both edges in it and `penable` high on the first edge after it, and passes after it.
- Fixed: the src BFM kept its own copy of the drive-point logic and never registered with `bfmClocks`, so when another BFM's HDL lowered a ready because of a pin this BFM drove, the break did not name it. It now uses `bfmSameClockAnswer` and registers through `bfmClocks::add`. The `apbAnswer` scenario of `unittest/test_bfm_pin_timing.py` failed before the fix, with no apb port in the break, and passes after it.

## Departures from the proposal

- The bridge relays add a wait state to every transfer, which the proposal allows. T4 and T5 run at one transfer per 3 clocks, and their RTL endpoints take `+snd_wait=1 +rcv_dead=1`.
- AP2's wait states of 0, 1 and 3 come from the model relay in T1 (`+sc_slow`) and from the stall patterns elsewhere.
- In T1 the model that faces the src BFM is the relay, so the relay, not the completer, runs `+sc_slow` and `+sc_ack_wait` there.
- AP10's drop resumes in the access phase. A restart with a new setup phase hangs the run: the `pready` the BFM gives for the held call lands on the setup clock, where APB ignores it. Resuming in the access phase lets the held call complete, so the control logs one report and passes, as PA6 does.
- `+bad_reset_vld` and `+bad_relay_reset_vld` run in T4 only. R8 has no BFM check, so only an RTL relay's or completer's assertion sees them.
- Three checks have no row and were proved once by mutation, with `apbLanes.sv` restored byte for byte after each run. The RTL sender's own R8 is off under `+bad_reset_vld`. Out of reset the relay passes `psel` and `penable` to its output in the same clock, so a requester that breaks the relay's input checks breaks the completer behind it at the same edge. The simulator picks which of the two assertions runs first, and only that one prints.
  - The RTL sender's own R8: with its `disable iff (badResetVld)` removed, `+bad_reset_vld` in T1 stopped the run with `uSnd...uLaneA R8: PSEL high in reset` at `apbLanes.sv` line 191.
  - The relay's R3 setup check, in T4: with the completers' R3 setup assertion made vacuous, `+bad_setup` stopped the run with `uRelay2.uLaneB R3: no access phase with the setup phase's address, direction and data` at line 602.
  - The relay's `in:` count check, in T4: with its `out:` count check off, `+bad_extra` printed `in: transfer 256 beyond the 256 expected, at clock 771` for both relays.
- `+bad_setup` has no row. In T4 the relay's and the completer's R3 setup assertions fail at the same edge, and the simulator picks which runs first, so no row can pin one of them.
- R13 runs in T3 only. In T5 the model relay sits between two BFM pairs, and the RTL endpoints have no interlock to break.
- G12 and G14 have no apb rows: G12 runs on the second-clock rdy_vld bench only, and G14 applies to rdy_vld and axi4_stream only.
