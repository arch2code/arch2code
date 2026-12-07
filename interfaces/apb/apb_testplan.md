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
| P6 | In reset `psel` is low and nothing transfers. A reset abandons the transfer the src BFM is serving: the model's call completes, the HDL gets no `pready` for it, and the BFM takes the next transfer afresh. | BFM testbench proposal, rule R8; `common/systemc/bfmContractCheck.h`, `bfmHeldRequest` |

## How the bench checks them

- `yaml/apb.yaml` declares two lanes. Lane A has an 8-bit address and 32-bit data. Lane B has a 12-bit address and 37-bit data, and carries the faults. Lane A carries the reset fault.
- Transfer k of a lane is pair k/2. An even k writes the pair's payload to its address, and the odd k after it reads the address back. Every eighth pair, from pair 5, has the address's top bit set. That is the PSLVERR range: the completer answers both transfers with PSLVERR, stores nothing and returns 0.
- Every sender checks PSLVERR on each completion and the read data on each read. Every completer checks each transfer's direction, address and write data against the generator, keeps the written words, and answers reads from them.
- The RTL sender checks R1 and R6 on the completer's pins: `pready`, `prdata` and `pslverr` do not change between the falling edge and the rising edge. The RTL completer and the RTL relay's input check R3 and R8 on the requester's pins: an access phase follows each setup, and the address, direction and write data hold until `pready` (AP8).
- The RTL relays are bridges: a completer port in and a requester port out. Each adds a wait state to every transfer. `+snd_wait=1` tells an RTL sender behind a bridge, and `+rcv_dead=1` tells an RTL completer behind one that a clock passes between a completion and the next setup.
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
| AP2 | Function | P1 | Wait states from the completer's stall patterns: every other clock, 16 clocks and random; from the relay's patterns in T3 and T4; from the model completer's 0, 1 and 3 clocks in T1 | T1 to T5 | `g3_stall_*`, `g13_relay_stall_*`, `ap6_slow` |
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
| G5 | Function | P1 | 10,000 transfers under random gaps and stalls | T0 to T5 | `g5_long` |
| G6 | Function | P5 | G1 under `--delay 10` and `--delay 7`, G5 under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G7 | Function | P4 | The model sender's call returns at a Q6 return point of the rdy_vld plan | T2, T3, T5 | every function row without `--delay` |
| G13 | Oracle | P1 | One transfer per lane meets no clock a 16-clock relay stall refuses; the relays' check folds into the receivers' done reports | T4 | `g13_relay_stall_unseen` |
| G15 | Oracle | P6 | Lane A's RTL sender raises `psel` in reset; an RTL completer's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | P1, P2 | Lane B: an extra transfer, a corrupt write, a wrong read answer from the model completer, one idle clock, one idle clock too few, a withheld done report | extra in T0, T1, T2, T4; answer in T0, T1; the rest in T1, T2 or T4 | `g17_extra`, `g17_answer`, `g17_corrupt`, `g17_idle`, `g17_early`, `g17_nodone` |
| G9 | Function | P6 | Reset with a transfer outstanding in the src BFM, in a clock's low phase, inside a high phase, and from a thread woken by the rising edge | unit test | `unittest/test_apb_reset_probe.py` |
| AP3 | Function | P3 | An answer given while the clock is high goes on `pready` at once, one given while it is low at the next rising edge | unit test | `unittest/test_apb_src_bfm_answer_point.py` |

## Reset probe

`unittest/test_apb_reset_probe.py` drives the src BFM's pins from a stand-in requester and asserts a second reset while the model completer is inside its call. srcEdgeReset covers the case where a thread woken by the rising edge asserts reset and the completer answers in zero time. The BFM takes the transfer at that edge with `rst_n` still high, and the call returns in the edge's timestep. Only the BFM's `!rst_n` test after the call abandons the transfer there. With that test removed, srcEdgeReset and srcMidReset fail with `pready` high in reset. The dst BFM holds no transfer of its own across a reset, so it has no scenario.

## Throughput

The target is one transfer per 2 clocks: a setup clock and an access clock with no wait state, the next setup straight after. The exact-clock checks prove it. In T1 and T2 the RTL endpoints complete 256 transfers on clocks 2 to 512. In T4 and T5 the bridges add a wait state, and the endpoints complete them on clocks 3 to 768, one per 3 clocks. T5 matches T4.

## BFM defects

- Fixed: the src BFM put an answer the model gave while the clock was high on `pready` one clock late, at the next rising edge. A zero-time model relay in T5 then cost a clock per transfer. The BFM now drives at once while the clock is high (`apb_bfm.h`, `waitDrivePoint`). `unittest/test_apb_src_bfm_answer_point.py` failed before the fix and passes after it. `specs/SIMULATOR_INTEGRATION.md` states the drive point.

## Departures from the proposal

- The bridge relays add a wait state to every transfer, which the proposal allows. T4 and T5 run at one transfer per 3 clocks, and their RTL endpoints take `+snd_wait=1 +rcv_dead=1`.
- AP2's wait states of 0, 1 and 3 come from the model completer in T1 (`+sc_slow`) and from the stall patterns elsewhere.
- In T1 the model that faces the src BFM is the relay, so the relay, not the completer, runs `+sc_slow` and `+sc_ack_wait` there.
- AP10's drop resumes in the access phase. A restart with a new setup phase hangs the run: the `pready` the BFM gives for the held call lands on the setup clock, where APB ignores it. Resuming in the access phase lets the held call complete, so the control logs one report and passes, as PA6 does.
- `+bad_reset_vld` runs in T4 only. R8 has no BFM check, so only an RTL completer's assertion sees it.
- G12 and G14 have no apb rows: G12 runs on the second-clock rdy_vld bench only, and G14 applies to rdy_vld and axi4_stream only.
- G11, G16, G18 and the R13 control are not built for apb in this phase. rdy_vld and the ack types cover R13.
