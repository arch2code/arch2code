# axi_write BFM test plan

This plan lists what the `axi_write` BFMs (`axi_write_src_bfm`, `axi_write_dst_bfm`) must do and the regression test that proves each item. The bench is `verif/bfmBench`, shared with the other types. `interfaces/rdy_vld/rdy_vld_testplan.md` describes the shared parts, and `interfaces/axi_read/axi_read_testplan.md` the burst shapes, IDs, responses and USER values both AXI benches share. This plan gives only what axi_write adds. The lanes are `rtl/axiLanes.sv` and `model/axiLanes.h`. The regression is `verif/bfmBench/rundir/regr_bfmBench.json`, written by `rundir/mkregr.py` (`make regr-json`), under `/hdl_tests/axi_write/` and `/model_tests/axi_write/`. The reset cases run in `unittest/test_axi_write_reset_probe.py` and `unittest/test_axi_dst_bfm_reset_hold.py`.

## Requirements

| ID | Requirement | Source |
| --- | --- | --- |
| W1 | AW, W and B are each a valid and ready channel: a beat transfers on each rising edge where both are high, and the source holds valid and its payload until then. | AMBA AXI4, ARM IHI 0022 section A3.2 |
| W2 | A burst of `awlen`+1 beats carries that many W beats, `wlast` on the last only, each with strobes within the transfer size. W may come before, with or after its AW. | AMBA AXI4, ARM IHI 0022 sections A3.3 and A3.4 |
| W3 | B comes only after the burst's AW and its last W beat, with the burst's `bid`. Responses keep order within an ID. | AMBA AXI4, ARM IHI 0022 sections A3.3.1 and A5.3 |
| W4 | `bresp` carries OKAY, SLVERR and DECERR. | AMBA AXI4, ARM IHI 0022 section A3.4.4 |
| W5 | Each BFM moves a beat on every clock the RTL allows on each channel, and completes each model send at the sample point before the edge that takes it. A ready lowered after that sample point fails the run with `HDL lowered ready after the sample point`. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| W6 | Under `--delay` the design still works. | `specs/SIMULATOR_INTEGRATION.md` section 9.11 |
| W7 | In reset `awvalid`, `wvalid` and `bvalid` are low and nothing transfers. A model call made in reset reaches the pins only after the first edge out of reset. A transaction in flight at reset is dropped, and traffic starts again after it. | AMBA AXI4, ARM IHI 0022 section A3.1.2; BFM testbench proposal, rule R8 |

## How the bench checks them

- `yaml/axiWrite.yaml` declares the two lanes of the axi_read bench, with WSTRB. Lane B binds a 2-bit ID, AWUSER, WUSER and BUSER, and carries the faults. Lane A carries the reset fault.
- The sender drives WID equal to AWID on every beat and interleaves no bursts. A write beat's strobes are random within the burst's size. On lane B AWUSER and BUSER are k, and WUSER is k + j.
- `+w_order` sets the order of a burst's W beats against its AW: `with` (default) runs them apart, `after` holds the first W beat until the AW handshake, and `before` holds the AW until the last W beat has transferred.
- Every completer checks each AW against `axiBurstOf` and each W beat's WID, data, strobes, `wlast` and WUSER, and the count of bursts. It sends burst k's B once both its AW and its last W beat have come, in burst order.
- Every sender checks each B against the oldest outstanding burst of its BID: `bresp`, BUSER, and that the burst's AW and last W have gone. The RTL sender counts the handshakes; the model sender counts the calls that have returned.
- The RTL sender checks R3 and R8 on the B pins and R1 on `awready`, `wready` and the B pins. The RTL completer checks R3 and R8 on the AW and W pins and R1 on them and `bready`. The RTL relay is a register slice with a two-entry stage per channel.
- With no pattern the receiving end of W takes a beat on every clock from its first to its last under `+w_order=with`. With `+axi_single` every burst is one beat, and AW, W and B each move one per clock.
- Under `+delayed` the R1 checks let a ready rise in the low phase, but not fall there (`rtl/bfmBenchShared.svh`).

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uAxiWrite.uSnd` | none |
| T2 | `bfmBench.uAxiWrite.uRcv` | none |
| T3 | `bfmBench.uAxiWrite.uRelay` | none |
| T4 | `bfmBench.uAxiWrite` | none |
| T5 | `bfmBench.uAxiWrite.uEnds` | none |

## Test list

Function rows run on seeds 1, 2 and 3; misuse and oracle rows on seed 1.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| AW1 | Function | W2 | The 12 burst shapes of the axi_read plan, with strobes, every beat checked | T0 to T5 | every function row |
| AW2 | Function | W2 | W with, after and before its AW | T1 to T4 | every function row, `aw2_w_before`, `aw2_w_after` |
| AW2 | Function | W2 | The src BFM holds `wready` low for a W beat that comes before its AW, and delivers it once the AW has come | unit test | `unittest/test_axi_write_src_bfm_w_first.py` |
| AW3 | Function | W3 | B after the burst's AW and last W, in order per ID, up to 16 bursts outstanding over two IDs | T0 to T5 | every function row |
| AW3 | Oracle | W3 | The RTL completer sends burst n/2's B once its AW has come, before its last W (`+bad_early_b`): the model sender's check fires in T2, the RTL senders' in T4 | T2, T4 | `g17_early_b` |
| AW4 | Function | W2 | Random strobes within the transfer size, narrow and unaligned bursts included | T0 to T5 | every function row |
| AW5 | Function | W1, W5 | AW stalls from `+stall`, W stalls from `+w_stall` and B stalls from `+b_stall`, drawn apart | T1, T2, T4, T5 | `g3_stall_*`, `aw5_w_stall_*`, `aw5_b_stall_*` |
| AW6 | Function | W4 | OKAY, SLVERR and DECERR from the address range | T0 to T5 | every function row |
| AW7 | Function | W2 | `wlast` on the last beat only, every burst | T0 to T5 | every function row |
| AW8 | Function | W1, W5 | The RTL completer or relay asserts R3 and R8 on the dst BFM's AW and W pins | T2, T3, T5 | every function row |
| AW9 | Misuse | W5 | The RTL sender lowers `bready` after the sample point (`+bad_lower`); the RTL completer lowers `awready` (`+bad_lower`) or `wready` (`+bad_wlower`) there: one break each, run fails | T1; T2 | `aw9_b_lower`; `aw9_aw_lower`, `aw9_w_lower` |
| G2 | Function | W5 | One-beat bursts, AW, W and B one per clock | T1 to T5 | `g2_single` |
| G4 | Function | W1 | Sender gaps before each AW: every other burst, 16 clocks and random | T1, T4, T5 | `g4_gap_*` |
| G5 | Function | W1 | 10,000 bursts under random gaps and stalls | T0 to T5 | `g5_long` |
| G6 | Function | W6 | G1 under `--delay 10` and `--delay 7`, 1,000 bursts under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G7 | Function | W5 | The model sender's AW call returns at a Q6 return point of the rdy_vld plan | T2, T3, T5 | every function row without `--delay` |
| G13 | Function | W1 | Relay input stalls: every other clock, 16 clocks and random | T3, T4 | `g13_relay_stall_*` |
| G13 | Oracle | W1 | One burst per lane meets no clock a 16-clock relay stall refuses; the relays' check folds into the receivers' done reports | T4 | `g13_relay_stall_unseen` |
| G15 | Oracle | W7 | Lane A's RTL sender raises `awvalid` in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | W2 | Lane B: an extra burst, a corrupt first W beat, a withheld done report | extra in T0, T1, T2, T4; corrupt in T1, T4; done in T2, T4 | `g17_extra`, `g17_corrupt`, `g17_nodone` |
| G8 | Function | W7 | A model AW and W sent in reset reach the pins only after the first edge out of reset | unit test | `unittest/test_axi_dst_bfm_reset_hold.py` |
| G9 | Function | W7 | Reset with B in flight, behind each BFM | unit test | `unittest/test_axi_write_reset_probe.py` |

## Reset probe

`unittest/test_axi_write_reset_probe.py` asserts a second reset while a write response waits on the pins.

- srcB: a stand-in master writes a one-beat burst and holds `bready` low across the reset, so the B waits on the src BFM's pins when reset asserts. The BFM takes the model's B and drives it no more, both model sends return, and after the reset the master gets only the response of its next burst. `bvalid` is low from the second edge in reset, as in the axi_read probe.
- dstB: a model requester writes a burst and is away until 120 ns. The stand-in completer drops `bvalid` in reset and raises it again after. The model gets the response once, and it transfers on no edge in reset.

## Throughput

The target is one beat per clock on W within and across bursts, and one address and one response per clock on AW and B with one-beat bursts. The exact-clock checks prove it. In T2 the RTL completer takes all 6,950 W beats of 256 bursts, one per clock. In T4 and T5 the RTL completers take them one per clock to clock 6,951, and the RTL senders take 256 Bs on clocks 4 to 6,953. With `+axi_single` the T1 sender takes 256 Bs on clocks 2 to 257 and the T2 completer 256 W beats by clock 256.

## BFM defects

- Fixed: `axi_write_dst_bfm`'s AW and W threads drove a model call made in reset onto the pins on the first edges, before reset was released (R8). Both now wait for the first edge out of reset, as `rdy_vld_dst_bfm` does (`axi_write_bfm.h`, `bfm_driver_aw_thread` and `bfm_driver_w_thread`). `unittest/test_axi_dst_bfm_reset_hold.py` failed before the fix and passes after it.

## Departures from the proposal

- AW4 checks each beat's strobes and data, not byte-lane storage: the completer keeps no memory.
- The bench sends W before AW into the src BFM (`aw2_w_before` in T1) and checks every beat arrives, but no RTL check watches `wready` there. The `wready` part of AW2 runs in `unittest/test_axi_write_src_bfm_w_first.py`.
- AW3 runs up to 16 bursts outstanding over two IDs, where the proposal names four.
- Wait states come from the patterns.
- G6's `delay_rand` row runs 1,000 bursts, not 10,000 transfers.
- The R1 checks of the AXI lanes let a ready rise in the low phase under `+delayed`. In T2 that ready is `bready` from the dst BFM's read side.
- `+bad_reset_vld` runs in T4 only. R8 has no BFM check.
- G11, G12, G14, G16, G18 and the R13 control have no axi_write rows. G12 runs on the second-clock rdy_vld bench only and G14 applies to rdy_vld and axi4_stream only. The rest are not built in this phase.
