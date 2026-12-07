# axi_read BFM test plan

This plan lists what the `axi_read` BFMs (`axi_read_src_bfm`, `axi_read_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts: the generator, the voter, the exact-clock checks, the model return-point check, the rules file, and the T0 to T5 topologies. This plan gives only what axi_read adds. The lanes are `rtl/axiLanes.sv` and `model/axiLanes.h`, shared with axi_write. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/axi_read/` and `/model_tests/axi_read/`. The reset cases run in `unittest/test_axi_read_reset_probe.py` and `unittest/test_axi_dst_bfm_reset_hold.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| A1 | AR and R are each a valid and ready channel: a beat transfers on each rising edge where both are high, and the source holds valid and its payload until then. | AMBA AXI4, ARM IHI 0022 section A3.2 |
| A2 | A burst of `arlen`+1 beats returns that many R beats, `rlast` on the last only, each with the burst's `rid`. FIXED, INCR and WRAP bursts address their beats as AXI4 defines. | AMBA AXI4, ARM IHI 0022 sections A3.4 and A5 |
| A3 | Responses keep order within an ID and may reorder across IDs. | AMBA AXI4, ARM IHI 0022 section A5.3 |
| A4 | `rresp` carries OKAY, SLVERR and DECERR. | AMBA AXI4, ARM IHI 0022 section A3.4.4 |
| A5 | Each BFM moves a beat on every clock the RTL allows on each channel. A src BFM takes AR at the sample point of the clock whose edge transfers it; a dst BFM completes the model's send at the sample point before the edge that takes it. A ready lowered after that sample point fails the run with `HDL lowered ready after the sample point`. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| A6 | Under `--delay` the design still works. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| A7 | In reset `arvalid` and `rvalid` are low and nothing transfers. A model call made in reset reaches the pins only after the first edge out of reset. A transaction in flight at reset is dropped, and traffic starts again after it. | AMBA AXI4, ARM IHI 0022 section A3.1.2; BFM testbench proposal, rule R8 |

## How the bench checks them

- `yaml/axiRead.yaml` declares two lanes. Lane A has 32-bit address and data and leaves ID and USER unbound. Lane B has a 40-bit address and 128-bit data, binds a 2-bit ID, ARUSER and RUSER, and carries the faults. Lane A carries the reset fault.
- Burst k of a lane follows `axiBurstOf(k)`, a cycle of 12 shapes: INCR of 1, 2, 16 and 256 beats, FIXED of 1, 4 and 16, WRAP of 2, 4, 8 and 16, and a narrow INCR of 4 that starts one byte past alignment. IDs alternate 0 and 1. The two top address bits give the response: SLVERR on every seventh burst from burst 3, DECERR on every seventh from burst 5. Beat j of burst k carries payload `(k << 9) | j`. On lane B ARUSER is k and RUSER is k + j.
- Every sender keeps its outstanding bursts per ID and checks each R beat against the oldest one of its RID: data, `rresp`, `rlast` and RUSER. At most 16 bursts are outstanding. Every completer checks each AR against `axiBurstOf` and the count of bursts.
- A completer queues four bursts. With `+reorder` it answers the newest queued burst whose ID has no older burst queued, so bursts of different IDs come back out of order and bursts of one ID never do.
- The RTL sender checks R3 and R8 on the R pins and R1 on `arready` and the R pins. The RTL completer checks R3 and R8 on the AR pins and R1 on the AR pins and `rready`. The RTL relay is a register slice with a two-entry stage per channel, and checks R3 and R8 on the pins it takes. Every AXI output of the bench RTL comes from a flop.
- With no pattern the receiving end of R takes a beat on every clock from its first to its last. With `+axi_single` every burst is one beat, and AR and R each move one per clock.
- Under `+delayed` the R1 checks let a ready rise in the low phase, but not fall there (`rtl/bfmBenchShared.svh`).

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uAxiRead.uSnd` | none |
| T2 | `bfmBench.uAxiRead.uRcv` | none |
| T3 | `bfmBench.uAxiRead.uRelay` | none |
| T4 | `bfmBench.uAxiRead` | none |
| T5 | `bfmBench.uAxiRead.uEnds` | none |

## Test list

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| AR1 | Function | A2 | The 12 burst shapes, every beat checked | T0 to T5 | every function row |
| AR2 | Function | A3 | The completer reorders across IDs (`+reorder`); every sender checks order per ID | T0, T1, T2, T4 | `ar2_reorder` |
| AR2 | Oracle | A3 | The RTL completer answers the newest queued burst whatever its ID (`+bad_order`) | T2, T4 | `g17_order` |
| AR3 | Function | A2 | `rlast` on the last beat only, every burst | T0 to T5 | every function row |
| AR3 | Oracle | A2 | The RTL completer moves `rlast` from burst n/2's last beat to its first (`+bad_last`): the channel's own check fires in T2, the senders' checks in T4 | T2, T4 | `g17_last` |
| AR4 | Function | A4 | OKAY, SLVERR and DECERR from the address range | T0 to T5 | every function row |
| AR5 | Function | A1, A5 | AR stalls from the completer's `+stall` patterns and R stalls from the sender's `+r_stall` patterns, drawn apart | T1, T2, T4, T5 | `g3_stall_*`, `ar5_r_stall_*` |
| AR6 | Function | A5 | Back to back with ideal peers, every beat on the clock the RTL expects | T1, T2 | `g1`, `g2_single` |
| AR7 | Function | A2 | ID and USER unbound on lane A, bound on lane B | T0 to T5 | every function row |
| AR8 | Function | A1, A5 | The RTL completer or relay asserts R3 and R8 on the dst BFM's AR pins | T2, T3, T5 | every function row |
| AR9 | Misuse | A5 | The RTL sender lowers `rready` after the sample point (`+bad_lower`), and the RTL completer lowers `arready` there: one break each, run fails | T1; T2 | `ar9_r_lower`; `ar9_ar_lower` |
| AR10 | Function | A2 | A narrow INCR of 4 that starts one byte past alignment | T0 to T5 | every function row |
| G2 | Function | A5 | One-beat bursts, AR and R one per clock | T1 to T5 | `g2_single` |
| G4 | Function | A1 | Sender gaps before each AR: every other burst, 16 clocks and random | T1, T4, T5 | `g4_gap_*` |
| G5 | Function | A1 | 10,000 bursts under random gaps and stalls | T0 to T5 | `g5_long` |
| G6 | Function | A6 | G1 under `--delay 10` and `--delay 7`, 1,000 bursts under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G7 | Function | A5 | The model sender's AR call returns at a Q6 return point of the rdy_vld plan | T2, T3, T5 | every function row without `--delay` |
| G13 | Function | A1 | Relay input stalls: every other clock, 16 clocks and random | T3, T4 | `g13_relay_stall_*` |
| G13 | Oracle | A1 | One burst per lane meets no clock a 16-clock relay stall refuses; the relays' check folds into the receivers' done reports | T4 | `g13_relay_stall_unseen` |
| G15 | Oracle | A7 | Lane A's RTL sender raises `arvalid` in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | A2 | Lane B: an extra burst, a corrupt first beat, a withheld done report | extra in T0, T1, T2, T4; corrupt in T2, T4; done in T2, T4 | `g17_extra`, `g17_corrupt`, `g17_nodone` |
| G8 | Function | A7 | A model AR sent in reset reaches the pins only after the first edge out of reset | unit test | `unittest/test_axi_dst_bfm_reset_hold.py` |
| G9 | Function | A7 | Reset with R in flight, behind each BFM | unit test | `unittest/test_axi_read_reset_probe.py` |

## Reset probe

`unittest/test_axi_read_reset_probe.py` asserts a second reset while a four-beat burst is part sent.

- srcR: a stand-in master takes two beats and holds `rready` low, so beat 2 waits on the src BFM's pins when reset asserts. The BFM takes the model's last two beats and drives none of them, every model send returns, and after the reset a new burst reads back intact. `rvalid` is low from the second edge in reset. At the first edge in reset it may still be high: the BFM sees the reset at that edge and clears the pins after it, as a synchronous-reset slave does, and the bench's R8 checks also start at the second edge.
- dstR: a stand-in completer sends two beats to the dst BFM, idles across the reset and sends the last two after it. The model gets all four beats once and in order, and no beat transfers on an edge in reset.

## Throughput

The target is one beat per clock on R within and across bursts, and one address per clock on AR with one-beat bursts. The exact-clock checks prove it. In T1 the RTL sender takes 6,950 R beats on clocks 2 to 6,951. In T4 and T5 the RTL senders take them on clocks 5 to 6,954, and the RTL completers take 256 ARs on clocks 2 to 6,678. With `+axi_single` the T2 completer takes 256 ARs on clocks 1 to 256 and the T1 sender 256 R beats on clocks 2 to 257.

## BFM defects

- Fixed: `axi_read_dst_bfm`'s AR thread drove a model call made in reset onto the pins on the first edges, before reset was released, so T2 and T3 failed with `R8: ARVALID high in reset`. The thread now waits for the first edge out of reset, as `rdy_vld_dst_bfm` does (`axi_read_bfm.h`, `bfm_driver_ar_thread`). `unittest/test_axi_dst_bfm_reset_hold.py` failed before the fix and passes after it.

## Departures from the proposal

- AR10 checks the fields and payload of each beat, not byte-lane storage: the completer keeps no memory.
- AR2 runs up to 16 bursts outstanding over two IDs, with a completer queue of four, where the proposal names four outstanding.
- AR7 runs as two lanes of one bench, not two bench instances.
- Wait states come from the patterns.
- G6's `delay_rand` row runs 1,000 bursts, about 27,000 beats, not 10,000 transfers.
- The R1 checks of the AXI lanes let a ready rise in the low phase under `+delayed`, as the rdy_vld lanes do. In T2 that ready is `rready` from the dst BFM's read side.
- `+bad_reset_vld` runs in T4 only. R8 has no BFM check.
- G11, G12, G14, G16, G18 and the R13 control have no axi_read rows. G12 runs on the second-clock rdy_vld bench only and G14 applies to rdy_vld and axi4_stream only. The rest are not built in this phase.
