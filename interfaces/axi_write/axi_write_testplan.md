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
| W7 | Nothing transfers on an edge in reset. `awvalid`, `wvalid` and `bvalid` are low on every edge in reset. The dst BFM drives `awvalid` and `wvalid` low, and the src BFM `bvalid`, in the timestep where reset asserts, and the dst BFM drives its outstanding AW and W beats again one step after the first edge out of reset. A model call made before or during a reset, the boot reset or a later one, reaches the pins one step after the first edge out of it. `axi_write_src_bfm` drops a B response the model sends while reset is low, or one on the pins when reset asserts. `axi_write_dst_bfm` keeps no burst state, so a B the RTL sends after the reset reaches the model once. | AMBA AXI4, ARM IHI 0022 section A3.1.2; rule R8, which `verif/bfmBench/rtl/axiLanes.sv` asserts |
| W8 | Every `multiCycleMode` that `axi_write_if.yaml` lists moves W bursts through both BFMs: `fixed_size` and `api_list_size`. `maxTransferSize` counts beats. A model sender sends a burst with `getSendDataPtr()` and `sendData(first, count)`, or `sendData(first)` on `fixed_size`. When the sender is a BFM and the completer a model, the channel's `sendAddr()` queues each burst's beat count from `awlen + 1`, so a model never pushes one. A model completer reads a burst with `getReceiveDataPtr()` and `getReceiveBeatCount()`. `make db` rejects `api_list_tracker`, which the type no longer lists. | `interfaces/axi_write/axi_write_if.yaml`; `interfaces/axi_write/axi_write_channel.h`; owner ruling for #218 |

## How the bench checks them

- `yaml/axiWrite.yaml` declares the two lanes of the axi_read bench, with WSTRB. Lane B binds a 2-bit ID, AWUSER, WUSER and BUSER, and carries the faults. Lane A carries the reset fault.
- The sender drives WID equal to AWID on every beat and interleaves no bursts. A write beat's strobes are random within the burst's size. On lane B AWUSER and BUSER are k, and WUSER is k + j.
- `+w_order` sets the order of a burst's W beats against its AW: `with` (default) runs them apart, `after` holds the first W beat until the AW handshake, and `before` holds the AW until the last W beat has transferred.
- Every completer checks each AW against `axiBurstOf` and each W beat's WID, data, strobes, `wlast` and WUSER, and the count of bursts. It sends burst k's B once both its AW and its last W beat have come, in burst order.
- Every sender checks each B against the oldest outstanding burst of its BID: `bresp`, BUSER, and that the burst's AW and last W have gone. The RTL sender counts the handshakes; the model sender counts the calls that have returned.
- The RTL sender checks R3 and R8 on the B pins and R1 on `awready`, `wready` and the B pins. The RTL completer checks R3 and R8 on the AW and W pins and R1 on them and `bready`. The RTL relay is a register slice with a two-entry stage per channel. It checks R3 and R8 on the pins it takes, and R1 on both sides: the AW and W pins and `bready` on its input, `awready`, `wready` and the B pins on its output.
- With no pattern the receiving end of W takes a beat on every clock from its first to its last under `+w_order=with`. With `+axi_single` every burst is one beat, and AW, W and B each move one per clock. The RTL completer then also checks that the first AW comes on clock `+rcv_first`: 1 in T2, 2 in T4 and T5, one hop later.
- Under `+delayed` the R1 checks let a ready rise in the low phase, but not fall there (`verif/bfmBenchCommon/rtl/bfmBenchShared.svh`).

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uAxiWrite.uSnd` | none |
| T2 | `bfmBench.uAxiWrite.uRcv` | none |
| T3 | `bfmBench.uAxiWrite.uRelay` | none |
| T4 | `bfmBench.uAxiWrite` | `+rcv_first=2` |
| T5 | `bfmBench.uAxiWrite.uEnds` | `+rcv_first=2` |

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
| G5 | Function | W1 | 10,000 bursts under random gaps and stalls. The T0 row has no RTL to pace, so it runs the 10,000 bursts alone | T0 to T5 | `g5_long` |
| G6 | Function | W6 | G1 under `--delay 10` and `--delay 7`, 1,000 bursts under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G6L | Oracle | W6 | `--delay 25`, fixed and randFull. The model's receive calls hold ready low and its sends hold valid low, in both roles. The RATE lines are pinned at fixed; at randFull a delayed lane takes longer than without the delay | T1, T2 | `delay_legal`, `delay_legal_rand` |
| G7 | Function | W5 | The model sender's AW call returns at a Q6 return point of the rdy_vld plan | T2, T3, T5 | every function row without `--delay` |
| G13 | Function | W1 | Relay input stalls: every other clock, 16 clocks and random | T3, T4 | `g13_relay_stall_*` |
| G13 | Oracle | W1 | One burst per lane meets no clock a 16-clock relay stall refuses; the relays' check folds into the receivers' done reports | T4 | `g13_relay_stall_unseen` |
| G15 | Oracle | W7 | Lane A's RTL sender raises `awvalid` in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | W2 | Lane B: an extra burst, a corrupt first W beat, a withheld done report | extra in T0, T1, T2, T4; corrupt in T1, T4; done in T2, T4 | `g17_extra`, `g17_corrupt`, `g17_nodone` |
| G11 | Function | W5 | Lane A's model relay and completer read AW only while `isActive()` is true (`+sc_poll`), and the exact-clock checks still pass | T1, T3 | `g11_poll` |
| G16 | Function | W5 | The first AW out of reset transfers on the clock T4 shows, one hop earlier in T2 | T2, T4, T5 | `g2_single` |
| G16 | Oracle | W5 | The T2 completer is told to expect its first AW a clock later (`+rcv_first=2`) | T2 | `g16_first` |
| G18 | Function | W1, W5 | One model thread sends each burst's AW and then its W beats (`+sc_pair`); the model relay forwards them from one thread the same way. In T5 one thread serving two channels moves fewer than one beat per clock, so the row runs with `+no_rate` and checks data | T3, T5 | `g18_pair` |
| R13 | Misuse | W5 | The RTL relay lowers lane B's `awready` while its `wvalid` is high (`+bad_comb`, `+sc_pair`): the break names the dst BFMs that drove a pin in the window | T3 | `r13_comb` |
| R1 | Oracle | W1 | The RTL relay lowers `awready` or `wready` to the sender, from the falling edge to the next, each also under `--delay 10 +delayed`; it lowers `bready` to the completer: the far end's R1 check fires | T4 | `r1_relay_lower_aw`, `r1_relay_lower_aw_delay`, `r1_relay_lower_w`, `r1_relay_lower_w_delay`, `r1_relay_lower_b` |
| R1 | Oracle | W1 | The RTL relay lowers `awvalid` or `wvalid` to the completer, or `bvalid` to the sender, the same way, in a clock the beat did not wait in: the far end's R1 check fires | T4 | `r1_relay_valid_aw`, `r1_relay_valid_w`, `r1_relay_valid_b` |
| R1 | Oracle | W1 | The RTL sender lowers `awvalid` the same way (`+bad_r1`); the RTL completer lowers `awready` (`+bad_lower`) or `wready` (`+bad_wlower`): the relays' `in:` and `out:` R1 checks fire | T4 | `r1_relay_in`, `r1_relay_out_aw`, `r1_relay_out_w` |
| R3 | Oracle | W1 | The RTL sender lowers a waiting `awvalid` or `wvalid` for a clock, or the completer a waiting `bvalid` (`+bad_drop=aw`, `+bad_drop=w`, `+bad_drop=b`, under a relay stall pattern): the relay's R3 assertion stops the run | T4 | `r3_drop_aw`, `r3_drop_w`, `r3_drop_b` |
| R3 | Oracle | W1 | The RTL relay does the same to its output's `awvalid`, `wvalid` or `bvalid` (`+bad_relay_drop=aw`, `+bad_relay_drop=w`, `+bad_relay_drop=b`): the completer's or sender's R3 assertion stops the run | T4 | `r3_relay_drop_aw`, `r3_relay_drop_w`, `r3_relay_drop_b` |
| R3 | Misuse | W1 | The RTL sender lowers a waiting `wvalid` for a clock (`+bad_drop=w`, T1), or the RTL completer a waiting `bvalid` (`+bad_drop=b`, T2), while `--delay 10` makes the model refuse beats: the BFM's hold check reports `HDL lowered WVALID or changed the W beat ...` or its B form once, and the run fails. The model relay reads AW in a thread of its own, so `--delay` never makes it refuse an AW; for AW the relay does not read lane B's AW n/2 until the BFM offers it, which it does only after an edge refused it (`+sc_aw_stall`), while the RTL sender lowers the waiting `awvalid` (`+bad_drop=aw`, T1), and the AW form of the report alone fails the run | T1; T2; T1 | `r3_drop_w`; `r3_drop_b`; `r3_drop_aw` |
| R8 | Oracle | W7 | The RTL relay raises its output's `awvalid`, `wvalid` or `bvalid` in reset (`+bad_relay_reset_vld=aw`, `+bad_relay_reset_vld=w`, `+bad_relay_reset_vld=b`): the completer's or sender's R8 assertion stops the run | T4 | `r8_relay_aw`, `r8_relay_w`, `r8_relay_b` |
| G17 | Oracle | W2, W3, W4 | The RTL completer sends burst n/2's B with a BID no AW used (`+bad_xid=1`), flips its BRESP and BUSER bit 0 (`+bad_resp`), or holds it back a clock under `+axi_single` (`+bad_idle=b`); the RTL sender adds an idle clock before AW n/2 under `+axi_single` (`+bad_idle=aw`) or flips AWADDR bit 12 of AW n/2 (`+bad_addr`): the RTL senders' BID, BRESP, BUSER and bubble checks and the completers' AW checks fire. `g17_early_b` covers the B that comes before its AW or last W | T4 | `g17_xid`, `g17_resp`, `g17_idle_b`, `g17_idle_aw`, `g17_addr` |
| G17 | Oracle | W2 | The RTL sender's `+bad_addr` against the model completer, whose AW check fires | T1 | `g17_addr` |
| G3 | Oracle | W1 | One burst per lane meets no clock a 16-clock completer stall refuses: the RTL completer's stall check fires | T2 | `g3_stall_unseen` |
| G8 | Function | W7 | A model AW and W sent in the boot reset, or during a later reset, reach the pins one step after the first edge out of it. An AW and W stalled on the pins when a later reset asserts go to 0 one step later, stay off every edge in reset, and transfer once, in order, after it (wrStall) | unit test | `unittest/test_axi_dst_bfm_reset_hold.py` |
| G9 | Function | W7 | Reset with B in flight, behind each BFM | unit test | `unittest/test_axi_write_reset_probe.py` |

## Reset probe

`unittest/test_axi_write_reset_probe.py` asserts a second reset while a write response waits on the pins.

- srcB: a stand-in master writes a one-beat burst and holds `bready` low across the reset, so the B waits on the src BFM's pins when reset asserts. The BFM takes the model's B and drives it no more, both model sends return, and after the reset the master gets only the response of its next burst. `bvalid` and `bid` are 0 one step after reset asserts, and `bvalid` is low on both edges in reset, as in the axi_read probe.
- dstB: a model requester writes a burst and is away until 120 ns. The stand-in completer drops `bvalid` in reset and raises it again after. The model gets the response once, and it transfers on no edge in reset.

## Throughput

The target is one beat per clock on W within and across bursts, and one address and one response per clock on AW and B with one-beat bursts. The exact-clock checks prove it. In T2 the RTL completer takes all 6,950 W beats of 256 bursts, one per clock. In T4 and T5 the RTL completers take them one per clock to clock 6,951, and the RTL senders take 256 Bs on clocks 4 to 6,953. With `+axi_single` the T1 sender takes 256 Bs on clocks 2 to 257 and the T2 completer 256 W beats by clock 256.

## Multicycle lanes

The multicycle bench (`+bench=multicycle`) and its topologies are described under "Multicycle lanes" in the rdy_vld plan. It has two axi_write lanes, each with 32-bit address and data, WSTRB, and ID and USER unbound:

- WF, `fixed_size`: every burst an INCR of 4 beats (`MC_AX_BEATS`).
- WL, `api_list_size`: the 12 burst shapes of `axiBurstOf()`, 1 to 256 beats, with a burst buffer of 256 beats. Burst 128 has 8 beats at every seed.

The model sender sends AWs from one thread and W bursts from another, at most 16 bursts ahead of the Bs, so AWs run ahead of a stalled W burst as an RTL manager's do. The RTL lanes are this bench's `axiWrSndLane`, `axiWrRelayLane` and `axiWrRcvLane` with `FIXED_BEATS` set to 4 on lane WF and 0 on lane WL. A model completer checks each AW, then each burst's beat count and every beat's WID, WDATA, WSTRB and WLAST. The RTL completer checks every beat, WLAST included.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| W8, MC | Function | W2, W8 | Lanes WF and WL: every W burst whole and in order, under each gap, stall and relay pattern | T0 to T5 | `g1`, `g3_stall_*`, `g4_gap_*`, `g13_relay_stall_*`, `g5_long` |
| W8, MC5 | Oracle | W2, W8 | uSnd's model sender sends burst 128 of lane WL with 7 beats of its 8 (`+bad_wsize=uSnd`). In T0 the model completer reports `burst 128 has 7 beats, expected 8`. In T2 the RTL completer reports burst 129's first beat as burst 128's beat 7, and the run ends premature. In T3 the W channel after the RTL relay stops the run with `W burst id does not match the id of its AW`; `+no_sc_check` keeps the model completer's checks off, which the T0 row proves | T0, T2, T3 | `mc5_wsize` |

Each control's fault-free twin is the `g1` row of the same topology, which passes.

## UVM rows

These rows run the relay block `axiWriteRelay` as the DUT of its generated UVM bench (`verif/bfmBench/uvm/`) on Xcelium. They need a commercial simulator, so neither `make bfm-bench` nor `make regr` runs them. Run `make regr_uvm_xcelium` or `make regr_uvm_vcs` from `verif/bfmBench/rundir`, on a host with the simulator licences. `rundir/mkregr_uvm.py` writes the row files and the control file from one table (`make regr-json-uvm`); do not edit the JSON by hand. The run arguments and the DUTs are as in the rdy_vld plan's "UVM rows": `--uvmDut model`, `rtl` or `both`, `+bench=<type> +no_rate` on every row and their `+systemc_args++` copies on Xcelium.

The lanes are A (32-bit address and data, no ID or USER) and B (40-bit address, 128-bit data, 2-bit ID, USER bound). Each `in<L>` agent is a master and each `out<L>` agent a slave that serves the lane from its own memory, in AW order. Each lane has its own scoreboard. It checks every burst that completes on `in<L>` against the oldest burst completed on `out<L>` and not yet paired: its AW fields, every W beat's data, strobes and `wuser`, and its `bresp` and `buser`. No burst may stay unpaired. In `both` a second scoreboard checks the model lane the same way. On lane A the USER bits are 0, since the port carries none.

Every burst is FIXED, INCR or WRAP in turn, of a legal size and length the item's constraints draw. The agents' monitors check each burst against the AXI4 rules (`A2C_PROTO`): `wlast` on the last W beat of each burst, `wstrb` within each beat's lanes, and no B before the last W, no INCR burst across a 4 KB boundary, a FIXED burst of at most 16 beats, a WRAP burst of 2, 4, 8 or 16 beats from an address aligned to its size, and every response matched in order to an outstanding burst of its ID. The rows drive bursts that start within 64 bytes of a 4 KB boundary, on either side, and INCR bursts that end exactly on one.

| Row | DUT | What it checks | Control | Why UVM |
| --- | --- | --- | --- | --- |
| `smoke` | model, rtl, both | W1, W2, W3: 48 bursts per lane, every one near a 4 KB boundary, one outstanding, every slave always ready and answering at once | `smoke_corrupt_AXW_SB`: `+axw_corrupt_at=5` flips address bit 0 of lane B's expected fifth burst, one `AXW_SB`, two in `both` | none; it is the base the generated `fail` and `model_mismatch` tests extend |
| `random` | model, rtl | W1, W2, W3: 96 bursts per lane, a quarter near a 4 KB boundary, under seeded timing per lane: the master keeps 4 to 8 bursts outstanding, holds BREADY high on 30 to 75 % of clocks and idles 0 to 2 clocks before each AW; the slave holds AWREADY on 10 to 40 % of clocks and WREADY on 30 to 75 %, and delays each B 0 to `resp_delay_max` clocks, `resp_delay_max` 2 to 8. Three random seeds per run. The test fails a lane on which the relay never refused an offered AW | `random_alwaysready_AXW_RANDOM`: `+axw_always_ready` keeps the slaves' AWREADY high, two `AXW_RANDOM` | clock-level stalls on the RTL's pins, and a large random space with a repeatable seed (`verify-test-plan` section 4) |
| `fail` | model, rtl, both | the generated counter test | `fail_nomissing_A2C_FAIL_TEST` | generated by the flow |
| `sb_fault` | model, rtl, both | the scoreboard's own check, declared through `a2c_expected_error` | `sb_fault_nofault_A2C_EXPECTED_ERROR`: `+axw_corrupt_at=0` | negative control of the scoreboard |
| `model_mismatch` | both | the generated paired-mode test | `mismatch_beyond_A2C_MISMATCH_TEST`: `+a2c_model_mismatch_at=100000` | generated by the flow |
| `seed_repro` | model, rtl | the `random` test twice on one seed under `seedRepro.py` | `random_newseed_A2C_SEED_REPRO_rtl` | a seed must repeat a failing random run |

Each control pins the count of each error ID, the total `UVM_ERROR`, no `UVM_FATAL`, the summary count and `exit code : 1`, as in the rdy_vld plan. The controls are in `rundir/ctl_bfmBench_uvm_xcelium.json`.

The burst rules have no negative control. The masters draw only legal bursts, and the relay passes each burst through unchanged, so no legal stimulus can make a monitor raise `A2C_PROTO`.

axi_write has no real-time rule (`specs/SIMULATOR_INTEGRATION.md` section 9.6), so there is no `rt` row.

Results: on Dec 8 the Xcelium row file passed all 18 of this block's runs, three random seeds per `random` row and the `seed_repro` group included (147 of 147 runs in all), and the control file passed 117 of 117 on Xcelium. The control file now holds 120 controls, 13 of them this block's. This block is not in the VCS row file. To repeat these, run `make regr_uvm_xcelium`, and `../../../regrLauncher.py --build ctl_bfmBench_uvm_xcelium.json` for the controls, from `verif/bfmBench/rundir`.

Rows not built:

- VCS. The VCS build never reached this block: it stopped in `axiReadRelay`'s model snapshot (see the axi_read plan), and this test package is written the same way. `mkregr_uvm.py` writes this block into the Xcelium files only.
- `random` in `both`; see Departures.
- `rt` and `rt_fire`: no real-time rule.
- Reset in the middle of a run. The model has no mid-run reset.

## BFM defects

- Fixed: `axi_write_dst_bfm`'s AW and W threads drove a model call made in reset onto the pins on the first edges, before reset was released (R8). Both now wait for the first edge out of reset, as `rdy_vld_dst_bfm` does (`axi_write_bfm.h`, `bfm_driver_aw_thread` and `bfm_driver_w_thread`). `unittest/test_axi_dst_bfm_reset_hold.py` failed before the fix and passes after it.
- Fixed: the AW and W threads waited for reset only at start-up, so an AW or W beat the model sent during a later reset went on the pins at once, with its valid high in that reset. At its drive point each thread now waits for the first rising edge out of reset (`bfmDriveOutOfReset` in `common/systemc/bfmContractCheck.h`). The second reset of `unittest/test_axi_dst_bfm_reset_hold.py` failed before the fix, with the AW and W driven at 90 ns, and passes after it.
- Fixed: the AW and W threads kept a beat already on the pins, its valid high, across a later reset until the HDL took it, and `axi_write_src_bfm` cleared a waiting B only after the first edge in reset. They now drive the pins to 0 in the timestep where reset asserts (`bfmDrivenBeat` in `common/systemc/bfmContractCheck.h`), and the AW and W threads drive the beat again after the reset. wrStall in `unittest/test_axi_dst_bfm_reset_hold.py` and srcB in `unittest/test_axi_write_reset_probe.py` failed before the fix and pass after it.
- W8: no defect. The W path already worked with a BFM at either end: `sendAddr()` queues the beat count. The bench had no multicycle rows, and they found no axi_write defect.

## Departures from the proposal

- The multicycle T3 `g13_relay_stall_long` row first failed with `uLaneWL no AW met a clock the relay pattern refuses`. The model sender then sent each AW only after the previous W burst, so no AW was waiting while the 16-clock stall held W back. That was a bench limit, not a BFM defect. The sender now runs AWs from their own thread.
- The multicycle T5 rows run `+no_rate`, as in the rdy_vld plan's departures.
- AW4 checks each beat's strobes and data, not byte-lane storage: the completer keeps no memory.
- The bench sends W before AW into the src BFM (`aw2_w_before` in T1) and checks every beat arrives, but no RTL check watches `wready` there. The `wready` part of AW2 runs in `unittest/test_axi_write_src_bfm_w_first.py`.
- AW3 runs up to 16 bursts outstanding over two IDs, where the proposal names four.
- Wait states come from the patterns.
- G6's `delay_rand` row runs 1,000 bursts, not 10,000 transfers.
- The R1 checks of the AXI lanes let a ready rise in the low phase under `+delayed`. In T2 that ready is `bready` from the dst BFM's read side.
- `+bad_reset_vld` runs in T4 only. R8 has no BFM check.
- The RTL sender's own R8 assertion is off under `+bad_reset_vld`, so no row fires it. It was checked once by mutation: with its `disable iff (badResetVld)` removed, `+bad_reset_vld` in T1 stopped the run with `uSnd...uLaneA R8: AWVALID or WVALID high in reset` from the `R8: AWVALID or WVALID high in reset` assertion in module `axiWrSndLane` of `axiLanes.sv`. The file was then restored byte for byte.
- `r3_drop_aw` and `r3_drop_b` run under `+relay_stall=rand`. Under `+relay_stall=alt` an AW and a B always reach the relay on a clock its pattern takes, so they never wait and the drop never fires.
- W7 and the dst BFM: a W beat that a reset takes off the pins goes back on them after the reset even when the subordinate lost the burst's AW in the reset. No row covers it, because the BFM keeps no burst state to act on.
- G16 covers the first AW out of reset only. The AXI exact-clock checks turn off under a gap pattern, so the AW after a 16-clock idle has no clock check.
- R13 runs in T3 only. In T5 the model relay sits between two BFM pairs, and the RTL endpoints have no interlock to break.
- G12 and G14 have no axi_write rows: G12 runs on the second-clock rdy_vld bench only, and G14 applies to rdy_vld and axi4_stream only.
- Departs from verify-uvm: no `random` row in `both` because the bench's model relay takes the next AW only after it has forwarded the last one, while the RTL relay holds two in its two-entry stage (`axiStage` in `rtl/axiLanes.sv`). With several bursts outstanding the masters wait for the model lane, and the run raises `A2C_MODEL_THROTTLE` on lanes A and B at 65 ns (on Xcelium, Dec 7). `smoke`, `fail`, `sb_fault` and `model_mismatch` run in `both`.
