# ahb BFM test plan

This plan lists what the `ahb` BFMs (`ahb_src_bfm`, `ahb_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the model return-point check, the rules file, and the T0 to T5 topologies. This plan gives only what ahb adds. The lanes are `rtl/ahbLanes.sv` and `model/ahbLanes.h`. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/ahb/` and `/model_tests/ahb/`. The reset cases run in `unittest/test_ahb_reset_probe.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| H1 | At zero wait states the bus moves one transfer per clock: the address phase of the next transfer goes out during the data phase of the one before. | AMBA AHB-Lite, ARM IHI 0033 |
| H2 | A subordinate adds wait states by holding `hreadyout` low. The pending address phase and the write data hold through them, and `hreadyout`, `hrdata` and `hresp` do not change between the falling edge and the rising edge. | AMBA AHB-Lite, ARM IHI 0033; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| H3 | An ERROR takes two cycles, the first with `hreadyout` low. The manager may cancel the rest of the burst by driving IDLE in the second cycle. | AMBA AHB-Lite, ARM IHI 0033 |
| H4 | Bursts: SINGLE, INCR, INCR4 to INCR16 and WRAP4 to WRAP16. A burst starts with NONSEQ, its other beats are SEQ, and BUSY may come between beats of a burst other than a SINGLE. No burst crosses a 1 KB boundary. `hsize` is no wider than the bus, and `haddr` is aligned to it. | AMBA AHB-Lite, ARM IHI 0033 |
| H5 | `hmastlock` holds through a locked sequence. Between two locked sequences the dst BFM drives one IDLE with `hmastlock` low. IHI 0033 only recommends an IDLE after a locked sequence, so the IDLE is a2c's rule. | AMBA AHB-Lite, ARM IHI 0033; `interfaces/ahb/ahb_bfm.h` |
| H6 | The src BFM takes each address phase at the edge that samples it, hands it to the model, and drives `hreadyout` once the model has answered. A zero-time model adds no wait state. A model that waits adds a wait state per clock it waits. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| H7 | The dst BFM drives a legal manager and completes the model's `receiveResp()` at the sample point of the clock whose edge ends the data phase. It fails the run with `HDL lowered ready after the sample point` when `hreadyout` falls after that point, with `HDL changed read data after the sample point` when `hrdata` or `hresp` changes there, and with `SystemC was not waiting for a response` when the model reaches `receiveResp()` too late. It asserts on a SEQ with no burst in progress and on a lock change between the beats of a burst. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| H8 | Under `--delay 10`, `--delay 7` and `--delay 10 --delayMode randFull` the design still works. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| H9 | In reset nothing transfers. A reset abandons the transfer a BFM is serving. The dst BFM drives IDLE with `hsel` and `hmastlock` low from the timestep where reset asserts, ends the model's call with an ERROR response and takes the next request afresh. The src BFM releases the held request, holds `hreadyout` high and `hresp` OKAY, and takes the next address phase afresh. An IDLE gets a zero-wait OKAY, so `hreadyout` stays high in every IDLE data phase after the reset until the HDL raises a transfer. | rule R8, which `verif/bfmBench/rtl/ahbLanes.sv` asserts; `common/systemc/bfmContractCheck.h`, `bfmHeldRequest`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |

## How the bench checks them

- `yaml/ahb.yaml` declares two lanes. Lane A has a 12-bit address and 32-bit data. Lane B has a 16-bit address and 64-bit data, and carries the faults. Lane A carries the reset fault.
- Burst b of a lane belongs to pair b/2. An even b writes the pair's burst, and the odd b after it reads the burst back. The pair's shape cycles on the pair number modulo 10: SINGLE, INCR of 3, INCR4, INCR8, INCR16, WRAP4, WRAP8, WRAP16, an INCR of 4 that starts two beats below 1 KB and so splits into two INCR bursts there, and a SINGLE in the ERROR range, the addresses with their top bit set. Shapes 2 and 3 are locked, each burst a lock sequence of its own. At n = 256 bursts a lane moves 1680 transfers.
- The subordinate answers every transfer in the ERROR range with a two-cycle ERROR, stores nothing there and returns 0.
- Every manager checks `hresp` on each completion and the read data on each read. Only the RTL managers and the RTL relays see the clocks of an ERROR. Every subordinate checks each beat's direction, address, `htrans`, `hburst`, `hmastlock` and, on a write, the data against the script, keeps the written words and answers reads from them.
- The RTL manager checks R1 and R6 on the subordinate's pins, and that each ERROR takes two cycles. With `+snd_wait=<n>` it checks that every OKAY transfer has exactly n wait states.
- `ahbSubCheck` in the RTL subordinate (`uCheck`) and at the RTL relay's input (`uIn`) checks the manager's pins: no transfer in reset, `hsize` no wider than the bus, `haddr` aligned, no SEQ across 1 KB and no BUSY in a SINGLE. Each failure stops the run. `+no_sub_check` turns off the subordinates' checks and leaves the relays' on, so a row that faults an RTL manager in T4 stops at a relay's input only.
- With `+rcv_dense` the RTL subordinate checks the clock of every take: the first on `+rcv_first`, default 1, then the clock after the one before, one later after an ERROR or between two locked bursts. Any stall the BFM adds fails it.
- Under a stall pattern the RTL subordinate checks that at least one transfer met a clock the pattern refuses, and under a relay pattern the RTL relay does the same. A pattern that never takes effect fails the run.
- The RTL relays are bridges: a subordinate port in and a manager port out. The address phase passes straight through when the relay is free. In reset the output drives IDLE with `hsel` low, as `apbRelayLane` does, so a manager's transfer in reset reaches only the relay's input check. The response is registered, so each transfer gets one wait state. The relay checks that its output takes exactly the transfers its input takes, that an ERROR on its output takes two cycles, and R1 and R6 on its output.
- The model relay releases its output's lock as soon as its input's manager calls `hmastUnlock()` (`ahbLockMirror` in `model/ahbLanes.h`). Without that the inserted IDLE comes a clock late, and T2's dense check fails between two locked bursts.

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uAhb.uSnd` | `+snd_wait=0` |
| T2 | `bfmBench.uAhb.uRcv` | `+rcv_dense` |
| T3 | `bfmBench.uAhb.uRelay` | none |
| T4 | `bfmBench.uAhb` | `+snd_wait=1` |
| T5 | `bfmBench.uAhb.uEnds` | none |

## Test list

Function rows run on seeds 1, 2 and 3. Misuse and oracle rows run on seed 1.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| AH1 | Function | H1 | The RTL subordinate takes each beat on the clock after the one before, with every take clock checked; the RTL manager sees no wait state from the zero-time model behind the src BFM | T1, T2 | `g1` |
| AH2 | Function | H2 | Wait states from the RTL subordinate's stall patterns (every other clock, 16 clocks, random) in T2, T4 and T5, and from the RTL relay's patterns in T3 and T4. The RTL subordinate and relay each check that some transfer met a clock their pattern refuses. The bridges' one wait state a transfer in T4 is counted by the RTL managers' `+snd_wait=1` check | T2 to T5 | `g3_stall_*`, `g13_relay_stall_*`, `g1` in T4 |
| AH3 | Function | H3 | A two-cycle ERROR on every pair of shape 9. Every manager checks the ERROR response. The RTL managers (T1, T4) and the RTL relays' outputs (T3, T4) check its two cycles | T0 to T5 | every function row |
| AH4 | Function | H3 | The RTL manager drives IDLE in the second cycle of every ERROR and sends the cancelled transfer again (`+err_cancel`) | T1, T4 | `h3_cancel` |
| AH5 | Function | H4 | Every burst type, BUSY between beats from the manager's gap pattern, and the INCR split at 1 KB | T0 to T5 | every function row, `g4_gap_*` |
| AH6 | Function | H5 | Locked bursts of shapes 2 and 3, the lock and the inserted IDLE checked by the subordinates' script and by T2's take clocks | T0 to T5 | every function row |
| AH7 | Function | H6 | The model behind the src BFM waits 0, 1 and 3 clocks in turn before each response (`+sc_slow`); the RTL manager or relay gets each answer intact | T1, T3, T5 | `h6_slow` |
| AH8 | Function | H8 | G1 under `--delay 10` and `--delay 7`, G5 under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G4 | Function | H4 | Manager gaps: IDLE before a burst and BUSY inside one, every other transfer, 16 clocks and random | T1, T4, T5 | `g4_gap_*` |
| G11 | Function | H6 | Lane A's model relay (T1) and model subordinate (T3) receive only while `isActive()` is true (`+sc_poll`), and the exact-clock checks still pass | T1, T3 | `g11_poll` |
| G16 | Oracle | H1 | The T2 subordinate is told to expect its first take a clock later (`+rcv_first=2`): the first-take clock check fires on both lanes | T2 | `g16_first` |
| G3 | Oracle | H2 | One burst a lane (`+n=1`) under the 16-clock stall pattern meets no refused clock: the RTL subordinate's stall-seen check fires on both lanes | T2 | `g3_stall_unseen` |
| G13 | Oracle | H2 | One burst a lane under the 16-clock relay pattern meets no refused clock: each RTL relay's stall-seen check fires on both lanes | T4 | `g13_relay_stall_unseen` |
| G5 | Function | H1 to H5 | 1536 bursts a lane, about 10,000 transfers, under random gaps and stalls. The T0 row has no RTL to pace, so it runs the bursts alone | T0 to T5 | `g5_long` |
| H7 | Misuse | H7 | The RTL subordinate lowers lane B's `hreadyout` after the sample point (`+bad_lower`): one break, run fails | T2 | `h7_lower` |
| H7 | Misuse | H7 | The RTL subordinate flips lane B's `hrdata` bit 0 after the sample point on a read (`+bad_rdata`): one break, run fails | T2 | `h7_rdata` |
| H7 | Misuse | H7 | The model relay calls `receiveResp()` six clocks late for transfer n/2 (`+bad_late`): one break, run fails | T2 | `h7_late` |
| H4 | Misuse | H7 | The model manager sends burst n/2's first beat as SEQ (`+bad_seq`): the dst BFM asserts | T2 | `h4_seq` |
| H5 | Misuse | H7 | The model manager calls `hmastLock()` between burst n/2's first and second beats (`+bad_lock`): the dst BFM asserts | T2 | `h5_lock` |
| H2 | Oracle | H2 | The same `+bad_lower` in T4: the relays' R1 checks and the managers' wait-state checks fire | T4 | `h2_lower` |
| H2 | Oracle | H2 | The same `+bad_rdata` in T4: the relays' R6 checks and the managers' read checks fire | T4 | `h2_rdata` |
| H3 | Oracle | H3 | The RTL subordinate answers every ERROR in one cycle (`+bad_err1`): the relays' ERROR checks fire | T4 | `h3_err1` |
| H4 | Oracle | H4 | The model manager sends burst n/2's first beat one size wider than the bus or with `haddr` bit 0 set (`+bad_hsize`, `+bad_align`): the RTL relay's input check (`uRelay...uLaneB.uIn`) stops the run | T3 | `h4_hsize`, `h4_align` |
| H4 | Oracle | H4 | The RTL manager drives `hsize` wider than the bus, sets `haddr` bit 0, sends the split INCR as one burst across 1 KB, or drives BUSY in a SINGLE (`+bad_hsize`, `+bad_align`, `+bad_1k`, `+bad_busy`), with `+no_sub_check`: a relay's input check (`uRelay2?.uLaneB.uIn`) stops the run | T4 | `h4_hsize`, `h4_align`, `h4_1k`, `h4_busy` |
| H4 | Oracle | H4 | From output transfer n/2 the RTL relay drives its output's `hsize` one step wider, sets `haddr` bit 0, shows the NONSEQ at 1 KB as SEQ, or shows a pending SINGLE as BUSY, once (`+bad_relay_hsize`, `+bad_relay_align`, `+bad_relay_1k`, `+bad_relay_busy`): a subordinate's check (`u(Ends.uEnd)?Rcv.uLaneB.uCheck`) stops the run | T4 | `h4_relay_hsize`, `h4_relay_align`, `h4_relay_1k`, `h4_relay_busy` |
| G15 | Oracle | H9 | Lane A's RTL manager raises a NONSEQ in reset (`+bad_reset_vld`): the relays drive IDLE in reset, so only a relay's input reset check (`uRelay2?.uLaneA.uIn`) stops the run | T4 | `r8_reset_vld` |
| G15 | Oracle | H9 | Lane B's RTL relay raises a NONSEQ on its output in reset (`+bad_relay_reset_vld`): a subordinate's reset check (`u(Ends.uEnd)?Rcv.uLaneB.uCheck`) stops the run | T4 | `r8_relay_reset_vld` |
| G17 | Oracle | H1 to H4 | Lane B: an extra burst, a corrupt write, a wrong read answer from the model subordinate, a withheld done report | extra in T0, T1, T2, T4; answer in T0, T1; corrupt in T1, T4; nodone in T2, T4 | `g17_extra`, `g17_answer`, `g17_corrupt`, `g17_nodone` |
| G9 | Function | H5, H9 | Reset with a transfer in flight in the dst BFM (a stalled SINGLE, a stalled INCR4, the same INCR4 locked, a call made in reset, a write completed OKAY at the last sample point before a falling-edge reset, and a SEQ after BUSY and a NONSEQ after a locked IDLE, each offered at 76 ns while the clock is low, just before a reset that asserts at 77 ns), and in the src BFM (a model away for the whole reset, no transfer, an ERROR answered at 72 ns so the reset lands in its two cycles, an ERROR answered at 76 ns while the clock is low, just before a reset that asserts at 77 ns, and HMASTLOCK held through the reset) | unit test | `unittest/test_ahb_reset_probe.py` |
| H6, H7 | Function | H6, H7 | The BFMs' held request, same-clock answer, response deadline and lock handling | unit test | `unittest/test_ahb_bfm.py` |

## Reset probe

`unittest/test_ahb_reset_probe.py` builds a probe from `ahb_bfm.h` and runs each scenario as its own process. Reset runs from 75 to 95 ns, or from 77 ns in srcErrLow, so the rising edges at 80 and 90 ns are in reset, and the checks read the pins on the second of them.

- dst scenarios: dstStall (a single read stalled in wait states until the reset), dstBurst (an INCR4 stalled at 0x44), dstLock, dstCall (reads the model makes from 77 ns, inside the reset) and dstSample (eight writes with no stall). Each checks that `hsel`, `hmastlock` and `hwdata` are low and HTRANS is IDLE one step after reset asserts and on both edges in reset, that no transfer is taken on an edge in reset, that the model gets ERROR for each abandoned transfer and OKAY for the rest, and that the first transfer after the reset is a fresh NONSEQ. dstLock (dstBurst with the INCR4 and a later single locked) checks that the lock drops in reset and that each transfer after it carries its own lock. dstSample pins the sample-point exception: the write at 0x0c has `hreadyout` high at the last sample point, 74999 ps, so the model gets OKAY for it, and the reset that asserts at 75 ns drops its data phase on the 80 ns edge, so the subordinate never gets its data. The write at 0x10, whose `sendAddr()` completed at that sample point, gets ERROR.
- src scenarios: srcAway (the model is away on a read until 120 ns), srcNone (srcAway with no read after the reset), srcErrHigh (an ERROR answered at 72 ns, so the reset lands in its two cycles), srcErrLow (an ERROR answered at 76 ns, before a reset that asserts at 77 ns) and srcLock (srcAway with HMASTLOCK held through the reset). Each checks that `hreadyout` is high and `hresp` low on the second edge in reset, that `hreadyout` is high at every edge out of reset whose data phase is an IDLE, that the HDL gets its own reads' data and no ERROR, and that the model receives every read the HDL makes after the reset. srcLock checks that `hmastUnlockEvent()` fires in the reset, before the first transfer after it reaches the model, and that every transfer reaches the model locked.

Before the reset change the dst scenarios each stopped with `[Q_ASSERT] ahb reset during a transfer is not supported (ahb_bfm.h:469)`. The src scenarios failed with `hreadyout` low or `hresp` high in reset, and srcAway and srcNone also printed held-request reports: 27 of the then 59 checks failed. The probe now has 93 checks, and all pass. Against the src BFM before the IDLE fix described under BFM changes, 4 fail: srcAway, srcNone and srcLock have `hreadyout` low at 110 and 120 ns, after the reset, in IDLE data phases, and srcLock gets no `hmastUnlockEvent()`.

## Throughput

The target is one transfer per clock at zero wait states. The exact-clock checks prove it. In T1 the RTL manager completes 1680 transfers a lane on clocks 2 to 1744, with no wait state on an OKAY transfer. The clocks over 1680 are the ERRORs' second cycles and the IDLEs between locked bursts. In T2 the RTL subordinate takes each beat on the clock `+rcv_dense` predicts. In T4 the bridges add a wait state, and the RTL managers complete the same transfers on clocks 3 to 3448. T5 took clocks 3 to 3526 when measured. T5 runs without `+snd_wait`, so no check guards that range.

## UVM rows

No UVM row is built. The ahb UVM agent (`interfaces/ahb/ahb_uvm_pkg.sv`) has no known limit that rules the bench out: both lanes carry whole bytes, and the agent covers bursts, BUSY and HMASTLOCK. Proving it against `ahbRelay` needs `hasUvm` on the block, a UVM build per top, and Xcelium runs of each row. This change was allowed one narrow Xcelium run, of the Verilator rows' Xcelium twins. Every case the UVM rows would add already has a SystemC row above.

## BFM changes

- The dst BFM stopped the run with `[Q_ASSERT] ahb reset during a transfer is not supported` whenever a reset cut a transfer. It now abandons the transfer: it drives IDLE, ends the model's pending call with an ERROR response, and takes the next request afresh (`resetAbandon` in `interfaces/ahb/ahb_bfm.h`). A response for an abandoned transfer has no `SystemC was not waiting` deadline.
- The src BFM kept its held request and its outputs through a reset. It now calls `bfmHeldRequest::reset()`, holds `hreadyout` high with `hresp` OKAY and `hrdata` zero in reset, releases a held lock with `hmastUnlockEvent()`, and takes the next address phase afresh. An answer the model gives after the reset has landed no longer reaches the pins (`leaveAbandoned` and `serve()` in `interfaces/ahb/ahb_bfm.h`). The model's call for the abandoned transfer can still be running after the reset. `hreadyout` stays high, the zero-wait OKAY of an IDLE, until the HDL raises a transfer. The BFM takes that transfer at its edge and holds its data phase in wait states until the abandoned call returns, then hands it to the model (`waitAbandoned`).
- The dst BFM drove IDLE only from the first rising edge in reset, so a transfer on the pins when reset asserted kept `hsel` and HTRANS up until that edge. It now drives IDLE in the timestep where reset asserts (`driveIdle` and `bfmDrivenBeat` in `interfaces/ahb/ahb_bfm.h`). Every dst scenario of `unittest/test_ahb_reset_probe.py` failed before the change, with `hsel` high one step after the reset and on its first edge, and passes after it.
- `unittest/test_bfm_handover.py` marks the reset cases of both ahb BFMs as expected failures. Behind the dst BFM, the transfer taken at 70 ns has `hreadyout` high at the last sample point, so the model is told OKAY, and a reset that asserts at the falling edge drops it: this is `AHB_DST_SAMPLE`, the limit of a BFM that reads the response at the last sample point. In front of the src BFM the BFM takes each transfer at its edge and the model serves it, and a reset that lands before the response is driven abandons it, as `ACK_SRC_RESET` describes. The rows are split by `--delay`: at delay 0 the read taken at 70 ns is served and the 80 ns edge is in reset; at delay 15 the write taken at 40 ns returns at 74999 ps and is abandoned at the 80 ns edge. Neither model can tell an abandoned call from a real one, or take it back.

## Departures from the proposal

- The bridge relays add a wait state to every transfer. T4 runs at one transfer per 2 clocks, and its RTL managers take `+snd_wait=1`.
- `+bad_late` waits six clocks. Two clocks fell inside the subordinate's own wait states at that transfer, so the model was back in `receiveResp()` before the data phase ended and nothing broke.
- `+bad_err1` runs in T4 only. In T2 only the subordinate's own dense check sees it, which proves nothing about ERROR handling.
- `+bad_corrupt` has no T2 row. The fault sits in the RTL manager, which T2 does not run.
- Neither BFM checks the H4 rules, so only an RTL relay's or subordinate's assertion sees an H4 fault. The model manager's `+bad_hsize` and `+bad_align` run in T3, against the RTL relay's input. `+bad_1k` has no model fault: the dst BFM ends an INCR at 1 KB and asserts `ahb SEQ with no burst in progress` on the SEQ after it, so a model manager cannot put a SEQ across 1 KB on the pins. The RTL manager's `+bad_1k`, with its other H4 faults, runs in T4 with `+no_sub_check`. `+no_sub_check` is a row argument, read only by the subordinates' `ahbSubCheck`.
- The held-request check of H2 has no bench row. `heldData` and `heldAddr` in `unittest/test_ahb_bfm.py` drive a manager that changes `hwdata` or a pending address phase during a wait state, and the src BFM reports `HDL dropped or changed a request` once for each.
- G12 and G14 have no ahb rows. They apply to the second-clock rdy_vld bench and to rdy_vld and axi4_stream only.
- G18 has no ahb row, by the owner's timing ruling: ahb timing stays at the last sample point. A pair row checks a second send made in the timestep the first returns, which needs an earlier return point than that ruling allows.
