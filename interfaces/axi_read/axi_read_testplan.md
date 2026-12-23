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
| A7 | Nothing transfers on an edge in reset. `arvalid` and `rvalid` are low on every edge in reset. The dst BFM drives `arvalid` low, and the src BFM `rvalid`, in the timestep where reset asserts, and the dst BFM drives its outstanding AR again one step after the first edge out of reset. A model call made before or during a reset, the boot reset or a later one, reaches the pins one step after the first edge out of it. `axi_read_src_bfm` drops the R beats of a burst in flight that the model sends while reset is low, or that are on the pins when reset asserts. `axi_read_dst_bfm` keeps no burst state, so beats the RTL sends after the reset reach the model in order. | AMBA AXI4, ARM IHI 0022 section A3.1.2; rule R8, which `verif/bfmBench/rtl/axiLanes.sv` asserts |
| A8 | Every `multiCycleMode` that `axi_read_if.yaml` lists moves R bursts through both BFMs: `fixed_size` and `api_list_size`. `maxTransferSize` counts beats. A model completer sends a burst with `sendData(first, count)`, or `sendData(first)` on `fixed_size`. When the completer is a BFM, whose R pins carry no count, the channel queues each burst's beat count on its first R beat, `arlen + 1` from the AR of that `rid`, so a model manager pushes none and does not ask what faces it. Bursts of different IDs may come back out of order, but a burst that starts while another ID's burst is open stops the run. `push_burst()` queues nothing in that case, so a model that still calls it works. A model manager reads a burst with `receiveData()`, `getReadPtr()` and `getReceiveBeatCount()`. `make db` rejects `api_list_tracker`, which the type no longer lists. | `interfaces/axi_read/axi_read_if.yaml`; `interfaces/axi_read/axi_read_channel.h`; owner ruling for #218 |
| A9 | With `arqos_t` bound, ARQOS is a 4-bit pin that both BFMs move with the AR beat and drive to 0 in reset, and that is 0 on a beat whose requester never set it; unbound, the port has no arqos pin and is spelled as before the parameter existed. | AMBA AXI IHI 0022 Issue L A4.8.1, Tables A4.17 and A4.18 |

## How the bench checks them

- `yaml/axiRead.yaml` declares two lanes. Lane A has 32-bit address and data and leaves ID and USER unbound. Lane B has a 40-bit address and 128-bit data, binds a 2-bit ID, ARUSER and RUSER, and carries the faults. Lane A carries the reset fault.
- Burst k of a lane follows `axiBurstOf(k)`, a cycle of 12 shapes: INCR of 1, 2, 16 and 256 beats, FIXED of 1, 4 and 16, WRAP of 2, 4, 8 and 16, and a narrow INCR of 4 that starts one byte past alignment. IDs alternate 0 and 1. The two top address bits give the response: SLVERR on every seventh burst from burst 3, DECERR on every seventh from burst 5. Beat j of burst k carries payload `(k << 9) | j`. On lane B ARUSER is k and RUSER is k + j.
- Every sender keeps its outstanding bursts per ID and checks each R beat against the oldest one of its RID: data, `rresp`, `rlast` and RUSER. At most 16 bursts are outstanding. Every completer checks each AR against `axiBurstOf` and the count of bursts.
- A completer queues four bursts. With `+reorder` it answers the newest queued burst whose ID has no older burst queued, so bursts of different IDs come back out of order and bursts of one ID never do.
- The RTL sender checks R3 and R8 on the R pins and R1 on `arready` and the R pins. The RTL completer checks R3 and R8 on the AR pins and R1 on the AR pins and `rready`. The RTL relay is a register slice with a two-entry stage per channel. It checks R3 and R8 on the pins it takes, and R1 on both sides: `arvalid`, the AR pins and `rready` on its input, `arready`, `rvalid` and the R pins on its output. Every AXI output of the bench RTL comes from a flop.
- With no pattern the receiving end of R takes a beat on every clock from its first to its last. With `+axi_single` every burst is one beat, and AR and R each move one per clock. The RTL completer then also checks that the first AR comes on clock `+rcv_first`: 1 in T2, 2 in T4 and T5, one hop later.
- Under `+delayed` the R1 checks let a ready rise in the low phase, but not fall there (`verif/bfmBenchCommon/rtl/bfmBenchShared.svh`).

## Topologies

| Topology | `--vlInst` | Topology arguments |
| --- | --- | --- |
| T0 | none | none |
| T1 | `bfmBench.uAxiRead.uSnd` | none |
| T2 | `bfmBench.uAxiRead.uRcv` | none |
| T3 | `bfmBench.uAxiRead.uRelay` | none |
| T4 | `bfmBench.uAxiRead` | `+rcv_first=2` |
| T5 | `bfmBench.uAxiRead.uEnds` | `+rcv_first=2` |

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
| G5 | Function | A1 | 10,000 bursts under random gaps and stalls. The T0 row has no RTL to pace, so it runs the 10,000 bursts alone | T0 to T5 | `g5_long` |
| G6 | Function | A6 | G1 under `--delay 10` and `--delay 7`, 1,000 bursts under `--delay 10 --delayMode randFull` | T1, T2, T3, T5 | `delay10`, `delay7`, `delay_rand` |
| G7 | Function | A5 | The model sender's AR call returns at a Q6 return point of the rdy_vld plan | T2, T3, T5 | every function row without `--delay` |
| G13 | Function | A1 | Relay input stalls: every other clock, 16 clocks and random | T3, T4 | `g13_relay_stall_*` |
| G13 | Oracle | A1 | One burst per lane meets no clock a 16-clock relay stall refuses; the relays' check folds into the receivers' done reports | T4 | `g13_relay_stall_unseen` |
| G15 | Oracle | A7 | Lane A's RTL sender raises `arvalid` in reset; the relay's R8 assertion stops the run | T4 | `r8_reset_vld` |
| G17 | Oracle | A2 | Lane B: an extra burst, a corrupt first beat, a withheld done report | extra in T0, T1, T2, T4; corrupt in T2, T4; done in T2, T4 | `g17_extra`, `g17_corrupt`, `g17_nodone` |
| G11 | Function | A5 | Lane A's model relay and completer read AR only while `isActive()` is true (`+sc_poll`), and the exact-clock checks still pass | T1, T3 | `g11_poll` |
| G16 | Function | A5 | The first AR out of reset transfers on the clock T4 shows, one hop earlier in T2 | T2, T4, T5 | `g2_single` |
| G16 | Oracle | A5 | The T2 completer is told to expect its first AR a clock later (`+rcv_first=2`) | T2 | `g16_first` |
| G18 | Function | A1, A5 | One model thread sends lane B's AR k and then lane A's (`+sc_pair`); the model relay forwards the two lanes' ARs from one thread the same way. In T5 one thread serving two lanes moves fewer than one AR per clock, so the row runs with `+no_rate` and checks data | T3, T5 | `g18_pair` |
| R13 | Misuse | A5 | The RTL relay lowers lane B's `arready` while lane A's `arvalid` is high (`+bad_comb`, `+sc_pair`): the break names lane A's dst BFM | T3 | `r13_comb` |
| R1 | Oracle | A1 | The RTL relay lowers `arready` to the sender, from the falling edge to the next, with and without `--delay 10 +delayed`; it lowers `rready` to the completer: the far end's R1 check fires | T4 | `r1_relay_lower_ar`, `r1_relay_lower_ar_delay`, `r1_relay_lower_r` |
| R1 | Oracle | A1 | The RTL relay lowers `arvalid` to the completer or `rvalid` to the sender the same way, in a clock the beat did not wait in: the far end's R1 check fires | T4 | `r1_relay_valid_ar`, `r1_relay_valid_r` |
| R1 | Oracle | A1 | The RTL sender lowers `arvalid` the same way (`+bad_r1`); the RTL completer lowers `arready` (`+bad_lower`): the relays' `in:` and `out:` R1 checks fire | T4 | `r1_relay_in`, `r1_relay_out` |
| R3 | Oracle | A1 | The RTL sender lowers a waiting `arvalid` for a clock, or the completer a waiting `rvalid` (`+bad_drop=ar`, `+bad_drop=r`, under `+relay_stall=alt`): the relay's R3 assertion stops the run | T4 | `r3_drop_ar`, `r3_drop_r` |
| R3 | Oracle | A1 | The RTL relay does the same to its output's `arvalid` or `rvalid` (`+bad_relay_drop=ar`, `+bad_relay_drop=r`): the completer's or sender's R3 assertion stops the run | T4 | `r3_relay_drop_ar`, `r3_relay_drop_r` |
| R8 | Oracle | A7 | The RTL relay raises its output's `arvalid` or `rvalid` in reset (`+bad_relay_reset_vld=ar`, `+bad_relay_reset_vld=r`): the completer's or sender's R8 assertion stops the run | T4 | `r8_relay_ar`, `r8_relay_r` |
| G17 | Oracle | A2, A3, A4 | The RTL completer sends burst n/2 - 1 with an RID no AR used (`+bad_xid=1`), or under `+axi_single +gap=long` with the RID of burst n/2, whose AR has not come (`+bad_xid=0`); it flips RRESP of burst n/2 (`+bad_resp`); it holds RVALID low for a clock inside burst n/2 (`+bad_idle=r`); the RTL sender adds an idle clock before AR n/2 under `+axi_single` (`+bad_idle=ar`) or flips ARADDR bit 12 of AR n/2 (`+bad_addr`): the RTL senders' RID, unissued, RRESP and bubble checks and the completers' AR checks fire | T4 | `g17_xid`, `g17_unissued`, `g17_resp`, `g17_idle_r`, `g17_idle_ar`, `g17_addr` |
| G17 | Oracle | A2 | The RTL sender's `+bad_addr` against the model completer, whose AR check fires | T1 | `g17_addr` |
| G3 | Oracle | A1 | One burst per lane meets no clock a 16-clock completer stall refuses: the RTL completer's stall check fires | T2 | `g3_stall_unseen` |
| G8 | Function | A7 | A model AR sent in the boot reset, or during a later reset, reaches the pins one step after the first edge out of it. An AR stalled on the pins when a later reset asserts goes to 0 one step later, stays off every edge in reset, and transfers once, in order, after it (rdStall) | unit test | `unittest/test_axi_dst_bfm_reset_hold.py` |
| G9 | Function | A7 | Reset with R in flight, behind each BFM | unit test | `unittest/test_axi_read_reset_probe.py` |

## Reset probe

`unittest/test_axi_read_reset_probe.py` asserts a second reset while a four-beat burst is part sent.

- srcR: a stand-in master takes two beats and holds `rready` low, so beat 2 waits on the src BFM's pins when reset asserts. The BFM takes the model's last two beats and drives none of them, every model send returns, and after the reset a new burst reads back intact. `rvalid` and `rdata` are 0 one step after reset asserts, and `rvalid` is low on both edges in reset.
- dstR: a stand-in completer sends two beats to the dst BFM, idles across the reset and sends the last two after it. The model gets all four beats once and in order, and no beat transfers on an edge in reset.

## QoS probe

`unittest/test_axi_qos_probe.py` binds `arqos_t` (A9). A stand-in master drives AR beats with QoS 0xA then 0x3 into the src BFM, and the model receives both values; a model master sends the same two beats and a third that leaves the QoS unset through the dst BFM, and the stand-in completer sees 0xA, 0x3 and 0 on the pins at the handshakes and 0 on every edge in reset. The probe's QoS structure's constructor sets 0x5, as a generated structure leaves its members unset. `unittest/test_optional_intf_params.py` checks the unbound spelling and boundary.

## Throughput

The target is one beat per clock on R within and across bursts, and one address per clock on AR with one-beat bursts. The exact-clock checks prove it. In T1 the RTL sender takes 6,950 R beats on clocks 2 to 6,951. In T4 and T5 the RTL senders take them on clocks 5 to 6,954, and the RTL completers take 256 ARs on clocks 2 to 6,678. With `+axi_single` the T2 completer takes 256 ARs on clocks 1 to 256 and the T1 sender 256 R beats on clocks 2 to 257.

## Multicycle lanes

The multicycle bench (`+bench=multicycle`) and its topologies are described under "Multicycle lanes" in the rdy_vld plan. It has two axi_read lanes, each with 32-bit address and data, and ID and USER unbound:

- AF, `fixed_size`: every burst an INCR of 4 beats (`MC_AX_BEATS`).
- AL, `api_list_size`: the 12 burst shapes of `axiBurstOf()`, 1 to 256 beats, with a burst buffer of 256 beats. Burst 128 has 8 beats at every seed.

The RTL lanes are this bench's `axiRdSndLane`, `axiRdRelayLane` and `axiRdRcvLane` with `FIXED_BEATS` set to 4 on lane AF and 0 on lane AL. A model manager checks each burst's beat count, then every beat's RDATA, RRESP and RLAST. A model completer checks each AR. The RTL manager checks every beat, RLAST included, and the clock it comes on.

| ID | Kind | Requirement | Case | Topologies | Tests |
| --- | --- | --- | --- | --- | --- |
| A8, MC | Function | A2, A8 | Lanes AF and AL: every R burst whole and in order, under each gap, stall and relay pattern | T0 to T5 | `g1`, `g3_stall_*`, `g4_gap_*`, `g13_relay_stall_*`, `g5_long` |
| A8, MC4 | Oracle | A2, A8 | uRcv's model completer sends burst 128 of lane AL with 7 beats of its 8 (`+bad_rsize=uRcv`). In T0 the model manager reports `burst 128 has 7 beats, expected 8`. In T1 the model relay forwards the short burst and the R channel at the RTL manager's BFM stops the run with `last set incorrectly`; `+no_rate` keeps the RTL manager's missing-beat clock check off. In T3 the short burst crosses the RTL relay with RLAST clear, so the next burst, of ID 1, starts while it is open, and the R channel to uSnd stops the run with `R burst of id 1 starts while the burst of id 0 is open`; this row proves the interleave check. `+no_sc_check` keeps the model manager's checks off, which the T0 row proves | T0, T1, T3 | `mc4_rsize` |

Each control's fault-free twin is the `g1` row of the same topology, which passes.

## UVM rows

These rows run the relay block `axiReadRelay` as the DUT of its generated UVM bench (`verif/bfmBench/uvm/`) on Xcelium. They need a commercial simulator, so neither `make bfm-bench` nor `make regr` runs them. Run `make regr_uvm_xcelium` or `make regr_uvm_vcs` from `verif/bfmBench/rundir`, on a host with the simulator licences. `rundir/mkregr_uvm.py` writes the row files and the control file from one table (`make regr-json-uvm`); do not edit the JSON by hand. The run arguments and the DUTs are as in the rdy_vld plan's "UVM rows": `--uvmDut model`, `rtl` or `both`, `+bench=<type> +no_rate` on every row and their `+systemc_args++` copies on Xcelium.

The lanes are A (32-bit address and data, no ID or USER) and B (40-bit address, 128-bit data, 2-bit ID, USER bound). Each `in<L>` agent is a master and each `out<L>` agent a slave that serves the lane from its own memory, in AR order. The memory returns a hash of each unwritten byte's address (`A2C_MEM_FILL_RANDOM`), so beats at different addresses carry different data. In `both` the DUT lane and the model lane read the one memory. Each lane has its own scoreboard. It checks every burst that completes on `in<L>` against the oldest burst completed on `out<L>` and not yet paired: its AR fields and every beat's `rdata`, `rresp` and `ruser`. No burst may stay unpaired. In `both` a second scoreboard checks the model lane the same way. On lane A the USER bits are 0, since the port carries none.

Every burst is FIXED, INCR or WRAP in turn, of a legal size and length the item's constraints draw. The agents' monitors check each burst against the AXI4 rules (`A2C_PROTO`): `rlast` on the last beat of each burst, no INCR burst across a 4 KB boundary, a FIXED burst of at most 16 beats, a WRAP burst of 2, 4, 8 or 16 beats from an address aligned to its size, and every response matched in order to an outstanding burst of its ID. The rows drive bursts that start within 64 bytes of a 4 KB boundary, on either side, and INCR bursts that end exactly on one.

| Row | DUT | What it checks | Control | Why UVM |
| --- | --- | --- | --- | --- |
| `smoke` | model, rtl, both | A1, A2, A3: 48 bursts per lane, every one near a 4 KB boundary, one outstanding, every slave always ready and answering at once | `smoke_corrupt_AXR_SB`: `+axr_corrupt_at=5` flips address bit 0 of lane B's expected fifth burst, one `AXR_SB`, two in `both`. `smoke_corruptdata_AXR_SB`: `+axr_corrupt_at=5 +axr_corrupt_data` flips bit 0 of the last data beat of lane B's expected fifth burst, one `AXR_SB`, two in `both` | none; it is the base the generated `fail` and `model_mismatch` tests extend |
| `random` | model, rtl | A1, A2, A3: 96 bursts per lane, a quarter near a 4 KB boundary, under seeded timing per lane: the master keeps 4 to 8 bursts outstanding, holds RREADY high on 30 to 75 % of clocks and idles 0 to 2 clocks before each AR; the slave holds ARREADY on 10 to 40 % of clocks, and delays each burst's first beat 0 to `resp_delay_max` clocks, `resp_delay_max` 2 to 8. Three random seeds per run. The test fails a lane on which the relay never refused an offered AR | `random_alwaysready_AXR_RANDOM`: `+axr_always_ready` keeps the slaves' ARREADY high, two `AXR_RANDOM` | clock-level stalls on the RTL's pins, and a large random space with a repeatable seed (`verify-test-plan` section 4) |
| `fail` | model, rtl, both | the generated counter test | `fail_nomissing_A2C_FAIL_TEST` | generated by the flow |
| `sb_fault` | model, rtl, both | the scoreboard's own check, declared through `a2c_expected_error` | `sb_fault_nofault_A2C_EXPECTED_ERROR`: `+axr_corrupt_at=0` | negative control of the scoreboard |
| `model_mismatch` | both | the generated paired-mode test | `mismatch_beyond_A2C_MISMATCH_TEST`: `+a2c_model_mismatch_at=100000` | generated by the flow |
| `seed_repro` | model, rtl | the `random` test twice on one seed under `seedRepro.py` | `random_newseed_A2C_SEED_REPRO_rtl` | a seed must repeat a failing random run |

Each control pins the count of each error ID, the total `UVM_ERROR`, no `UVM_FATAL`, the summary count and `exit code : 1`, as in the rdy_vld plan. The controls are in `rundir/ctl_bfmBench_uvm_xcelium.json`.

The burst rules have no negative control. The masters draw only legal bursts, and the relay passes each burst through unchanged, so no legal stimulus can make a monitor raise `A2C_PROTO`.

axi_read has no real-time rule (`specs/SIMULATOR_INTEGRATION.md` section 9.6), so there is no `rt` row.

Results: on Dec 8 the Xcelium row file passed all 18 of this block's runs, three random seeds per `random` row and the `seed_repro` group included (147 of 147 runs in all). The same day a targeted run of this block's and notifyAckRelay's controls passed 25 of 25 on Xcelium, all 16 of this block's, `smoke_corruptdata_AXR_SB` included. This block is not in the VCS row file. To repeat these, run `make regr_uvm_xcelium`, and `../../../regrLauncher.py --build ctl_bfmBench_uvm_xcelium.json` for the controls, from `verif/bfmBench/rundir`.

Rows not built:

- VCS. VCS spent 39,143 CPU seconds in the common elaboration of `axiReadRelay`'s model snapshot and then failed (`common elaboration failed`, in the build log of a Dec 7 `make regr_uvm_vcs` run). The cause is not found, so `mkregr_uvm.py` writes this block into the Xcelium files only.
- `random` in `both`; see Departures.
- `rt` and `rt_fire`: no real-time rule.
- Reset in the middle of a run. The model has no mid-run reset.

## BFM defects

- Fixed: `axi_read_dst_bfm`'s AR thread drove a model call made in reset onto the pins on the first edges, before reset was released, so T2 and T3 failed with `R8: ARVALID high in reset`. The thread now waits for the first edge out of reset, as `rdy_vld_dst_bfm` does (`axi_read_bfm.h`, `bfm_driver_ar_thread`). `unittest/test_axi_dst_bfm_reset_hold.py` failed before the fix and passes after it.
- Fixed: the AR thread waited for reset only at start-up, so an AR the model sent during a later reset went on the pins at once, with `arvalid` high in that reset. At its drive point the thread now waits for the first rising edge out of reset (`bfmDriveOutOfReset` in `common/systemc/bfmContractCheck.h`). The second reset of `unittest/test_axi_dst_bfm_reset_hold.py` failed before the fix, with the AR driven at 90 ns, and passes after it.
- Fixed: the AR thread kept an AR already on the pins, `arvalid` high, across a later reset until the HDL took it, and `axi_read_src_bfm` cleared a waiting R beat only after the first edge in reset. Both now drive the pins to 0 in the timestep where reset asserts (`bfmDrivenBeat` in `common/systemc/bfmContractCheck.h`), and the AR thread drives the AR again after the reset. rdStall in `unittest/test_axi_dst_bfm_reset_hold.py` and srcR in `unittest/test_axi_read_reset_probe.py` failed before the fix and pass after it.
- Fixed, A8: `axi_read_channel.h` used to put both ends of R on the cycle API when either end declared it, so a multicycle R channel facing one BFM lost its burst buffer, and a model's `sendData` or `receiveData` asserted. Each end now declares its own side, and the channel keeps the burst buffer while one end is transactional. `axi_read_src_bfm` called `offered()` on the R channel, which asserts on a multicycle channel. It now reads a burst when the burst's first beat goes on the pins. The manager side had no way to read a burst's beat count, so `getReceiveBeatCount()` was added, as on axi_write.

## Departures from the proposal

- Lane AL's burst buffer holds 256 beats, the largest shape, so every `api_list_size` burst fits. AF sends INCR bursts only, because `fixed_size` gives every burst one length.
- The multicycle T5 rows run `+no_rate`, as in the rdy_vld plan's departures.
- AR10 checks the fields and payload of each beat, not byte-lane storage: the completer keeps no memory.
- AR2 runs up to 16 bursts outstanding over two IDs, with a completer queue of four, where the proposal names four outstanding.
- AR7 runs as two lanes of one bench, not two bench instances.
- Wait states come from the patterns.
- G6's `delay_rand` row runs 1,000 bursts, about 27,000 beats, not 10,000 transfers.
- The R1 checks of the AXI lanes let a ready rise in the low phase under `+delayed`, as the rdy_vld lanes do. In T2 that ready is `rready` from the dst BFM's read side.
- `+bad_reset_vld` runs in T4 only. R8 has no BFM check.
- The RTL sender's own R8 assertion is off under `+bad_reset_vld`, so no row fires it. It was checked once by mutation: with its `disable iff (badResetVld)` removed, `+bad_reset_vld` in T1 stopped the run with `uSnd...uLaneA R8: ARVALID high in reset` at `axiLanes.sv` line 307. The file was then restored byte for byte.
- G16 covers the first AR out of reset only. The AXI exact-clock checks turn off under a gap pattern, so the AR after a 16-clock idle has no clock check.
- R13 runs in T3 only. In T5 the model relay sits between two BFM pairs, and the RTL endpoints have no interlock to break.
- G12 and G14 have no axi_read rows: G12 runs on the second-clock rdy_vld bench only, and G14 applies to rdy_vld and axi4_stream only.
- Departs from verify-uvm: no `random` row in `both` because the bench's model relay takes the next AR only after it has forwarded the last one, while the RTL relay holds two in its two-entry stage (`axiStage` in `rtl/axiLanes.sv`). With several bursts outstanding the masters wait for the model lane, and the run raises `A2C_MODEL_THROTTLE` on lanes A and B at 65 ns and 95 ns (on Xcelium, Dec 7). `smoke`, `fail`, `sb_fault` and `model_mismatch` run in `both`.
