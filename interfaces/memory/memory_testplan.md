# memory BFM test plan

This plan lists what the `memory` BFMs (`memory_src_bfm`, `memory_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the rules file and the topologies. This plan gives only what memory adds. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/memory/` and `/model_tests/memory/`. The reset cases run in `unittest/test_memory_reset_probe.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| M1 | One access per rising edge with `enable` high; `wr_en` selects a write. Read data is registered: it is valid on the edge after the read and holds until the next read. | `rtl-interfaces` skill, section 8; `memory_bfm.h` |
| M2 | The src BFM samples each access at its edge, hands it to the model, and drives a read's word for the next edge. The model must answer in zero time. A read completed after the time step of its edge fails the run with `SystemC completed a read after the time step of the edge that sampled it`. An enabled edge that passes while the model waits is not served, and the BFM fails the run with `HDL made a memory access while SystemC was still serving the previous one`. | `memory_bfm.h`, `memory_src_bfm` |
| M3 | The dst BFM puts each model access on the pins for one edge, one access per clock, and completes a read at the offer point of the next clock with the word on `read_data`. It fails the run with `HDL changed read data after the offer point` when `read_data` changes between there and the next edge. | `memory_bfm.h`, `memory_dst_bfm`; `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| M4 | memory has fixed timing, so its channel ignores `--delay`. | `systemc-interfaces` skill, "Timed delays" |
| M5 | A memory has no reset: an access sampled in reset still happens, and the words survive a reset. | `common/systemVerilog/memory_sp.sv` |

## How the bench checks them

- `yaml/memory.yaml` declares two lanes, each a sender `uSnd` and a receiver `uRcv` that owns 16 words. Lane A carries 37-bit words and the faults, lane B 130-bit struct words. There is no relay, because a relay would add a clock the protocol does not allow, so T3 and T5 are n/a.
- Both ends play one seeded access sequence, `memAccess()` in `model/memoryLanes.h` and its twin in `rtl/memoryLanes.svh`. The first 16 accesses write every word. After that reads and writes come at random over the whole address range, and an odd access sometimes reads the word the access before it named, so a read straight after a write to its word occurs. A write's data is payload k.
- The sender keeps its own copy of the words and checks each read's word. The RTL sender checks it on the edge after the read, that read data holds while no read happens, and R6: read data must not change between the falling edge and the rising edge.
- The receiver checks each access against the sequence and serves it from its words. The RTL receiver checks that access k comes on its exact clock, R1 on the access pins and R8 (`enable` low in reset).
- Access k waits `benchGap(k)` idle clocks in the RTL sender. The models run in zero time, so every timing pattern comes from the RTL.

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uMemory.uSnd` | none |
| T2 | `bfmBench.uMemory.uRcv` | none |
| T3 | n/a | no relay |
| T4 | `bfmBench.uMemory` | none |
| T5 | n/a | no relay |

## Test list

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| ME1 | Function | M1, M2, M3 | Every access once, in order, on its exact clock; reads, writes and idle clocks at random | T0, T1, T2, T4 | `g1` and `g5_long` everywhere; `g4_gap_alt`, `g4_gap_long` and `g4_gap_rand` in T1 and T4, where an RTL sender makes the gaps |
| ME2 | Function | M1 | A read on the clock after a write to its word returns the new word | T1, T2, T4 | every function row |
| ME3 | Function | M1 | Accesses every clock reach every word: the first 16 write words 0 to 15, then random addresses | T1, T2, T4 | every function row |
| ME4 | Function | M1 | Read data holds while no read happens: the RTL sender checks it on every clock | T1, T4 | every function row |
| ME4 | Oracle | M1 | The RTL receiver changes read data with no read (`+bad_hold`): the sender's hold check fires | T4 | `me4_hold` |
| ME6 | Misuse | M2 | The model receiver waits a clock before it completes read n/2 (`+sc_mem_wait`): the src BFM reports the late read at 1330 ns and the access it did not take at 1340 ns, one of each, and the run fails | T1 | `me6_wait` |
| ME11 | Misuse | M2 | The model receiver waits four falling edges before it takes the first of three writes in a row from access n/2 on (`+sc_mem_wwait`). The channel holds one posted write, so the src BFM does not take the access at 1540 ns and logs it once; no read is late. The receiver's sequence check reports the access it misses (access 149), and the run fails. A skipped access always leaves a gap in the sequence, so this row cannot isolate the skipped-access check; `unittest/test_memory_bfms.py` (`src_wslow`) does | T1 | `me11_wskip` |
| ME10 | Misuse | M2 | The model receiver waits one time-resolution step before it completes the first read from access n/2 on (`+sc_mem_late`): the src BFM reports the late read, 1 ps late, and the run fails on that report alone | T1 | `me10_late` |
| ME7 | Oracle | M1 | The RTL receiver returns read data a clock late (`+bad_latency`): the sender's read check fires | T2 (model sender), T4 | `me7_latency` |
| ME9 | Misuse | M3 | The RTL receiver flips read data from the falling edge (`+bad_rdata`): the dst BFM's break fires and the run fails | T2 | `me9_rdata` |
| ME9 | Oracle | M1 | The same fault in T4: the RTL sender's R6 and read checks fire | T4 | `me9_rdata` |
| G6 | Oracle | M4 | `--delay 25`, fixed and randFull: each channel logs `setTimed(25ns) ignored: fixed timing` once, and every lane keeps the clocks of the run without the delay on its RATE line | T1, T2 | `delay_legal`, `delay_legal_rand` |
| G15 | Oracle | M1 | Lane A sender raises `enable` in reset; the receiver's R8 assertion stops the run | T4 | `r8_reset_vld` |
| S4 | Oracle | M1 | The RTL sender lowers `enable` from the falling edge (`+bad_r1`): the receiver's R1 and exact-clock checks fire | T4 | `r1_access` |
| G17 | Oracle | M1 | Lane A: an extra access, a corrupt address, one idle clock, one idle clock too few (`+bad_early` with `+gap=alt`), a withheld done report | extra in T0, T1, T2, T4; corrupt in T1, T4; the rest in T4 | `g17_extra`, `g17_corrupt`, `g17_idle`, `g17_early`, `g17_nodone` |
| G9 | Function | M5 | A second reset in the middle of traffic, behind each BFM: every access reaches the memory once and every read returns its word, including an access sampled in reset and read data due in reset | unit test | `unittest/test_memory_reset_probe.py` |
| ME5 | Function | `bfmWriteOrder` | Two ports keep the model's program order under a write order | `--uvmDut model` (UVM) | not built |
| ME8 | Function | `uvmModelCredit` | Under model credit, the model lane's access n waits for the DUT lane's access n | `--uvmDut both` (UVM) | not built |

## Throughput

The target is one access per clock. The RTL lanes' exact-clock checks prove it: in T1 and T2 the RTL end makes or takes accesses on clocks 1 to 256.

## UVM rows

No UVM row is built yet, so ME5 and ME8 stay open. memory has fixed timing, so the bench has no relay. ME5 needs a DUT whose model makes accesses on two memory ports in a program order, such as `memorySnd`, and ME8 a DUT that serves accesses, such as `memoryRcv`. Each end block plays or checks the bench's seeded sequence and reports done on a push_ack port (`benchDoneIf`), so its test package must replay the sequence and answer the done report, or a new block without the sequence is needed. That work was not done in this pass.

## BFM defects

None found.

## Departures from the proposal

- ME5 and ME8 need a UVM bench (`setWriteOrder()` and `setModelCredit()` are called only from the UVM SystemC wrapper) and are not built in this phase. `unittest/test_memory_bfms.py` covers both features at the BFM level.
- The proposal's ME7 is the R9 control in T2. It runs in T2 and T4, and the T2 row's check is the model sender's read check, since the model has no clock.
- ME4's hold check is in the RTL sender only, so ME4 runs in T1 and T4, not T2.
- The delay rows check only that the channel ignores `--delay`.
