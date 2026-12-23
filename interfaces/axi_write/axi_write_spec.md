# axi_write interface

`axi_write` carries the write half of AMBA AXI4 from a manager, the `src` end, to a subordinate, the `dst` end. It has three channels, each a valid and ready handshake: AW carries a burst's address and shape, W carries its data beats with byte strobes, and B carries one response per burst back. A burst is 1 to 256 beats of FIXED, INCR or WRAP addressing. With an ID bound, bursts of different IDs may be outstanding together and their responses may come out of order. Choose it to write memory or a peripheral in bursts, to connect AXI4 IP, or where many writes must be outstanding. Pair it with `axi_read` for a full AXI4 port. Choose `apb` or `ahb` for a register bus, `memory` for a block's own RAM, and `axi4_stream` for data with no address.

## Signals

| Signal | Driven by | Type or width | Meaning |
| :--- | :--- | :--- | :--- |
| `awid` | src | `id_t`, 4 bits when unbound | Burst ID. The burst's W beats and B carry the same ID |
| `awaddr` | src | `addr_t` | Byte address of the burst's first beat |
| `awlen` | src | `_axiLenT`, 8 bits | Beats in the burst, minus 1 |
| `awsize` | src | `_axiSizeT`, 3 bits | Bytes per beat as log2 |
| `awburst` | src | `_axiBurstT`, 2 bits | `AXIBURST_FIXED` 0, `AXIBURST_INCR` 1, `AXIBURST_WRAP` 2 |
| `awuser` | src | `awuser_t`, 1 bit when unbound | Optional AW sideband |
| `awqos` | src | `awqos_t`, 4 bits, absent when unbound | QoS identifier (AMBA AXI IHI 0022 Issue L A4.8.1, Table A4.17). On a port's boundary only when the port binds `awqos_t` (QOS_Present, Table A4.18) |
| `awvalid` | src | 1 | An AW beat is on the bus |
| `awready` | dst | 1 | The subordinate takes the AW beat |
| `wid` | src | `id_t` | ID of the burst the beat belongs to, an AXI3 signal that AXI4 removed. With `id_t` bound, `axi_write_src_bfm` reads `wid` from the pins, so an RTL manager drives it with the burst's `awid` on every W beat. When the burst's AW reaches the channel before its first W, the channel stops the run with `W burst id does not match the id of its AW` if they differ |
| `wdata` | src | `data_t` | Write data |
| `wstrb` | src | `strb_t` | Byte strobes, one bit per byte lane of `wdata` |
| `wlast` | src | 1 | The beat is the burst's last |
| `wuser` | src | `wuser_t`, 1 bit when unbound | Optional W sideband |
| `wvalid` | src | 1 | A W beat is on the bus |
| `wready` | dst | 1 | The subordinate takes the W beat |
| `bid` | dst | `id_t` | ID of the burst the response is for |
| `bresp` | dst | `_axiResponseT`, 2 bits | `AXIRESP_OKAY` 0, `AXIRESP_EXOKAY` 1, `AXIRESP_SLVERR` 2, `AXIRESP_DECERR` 3 |
| `buser` | dst | `buser_t`, 1 bit when unbound | Optional B sideband |
| `bvalid` | dst | 1 | A B response is on the bus |
| `bready` | src | 1 | The manager takes the response |

`../axi_read/axi_types.yaml` declares the `_axi*` types for both AXI interfaces.

`axi_write_if.sv` declares two modports:

- `src`: outputs `awid`, `awaddr`, `awlen`, `awsize`, `awburst`, `awuser`, `awqos`, `awvalid`, `wid`, `wdata`, `wstrb`, `wlast`, `wuser`, `wvalid`, `bready`; inputs `awready`, `wready`, `bresp`, `bid`, `buser`, `bvalid`.
- `dst`: the same signals with the directions reversed.

## Block diagram

```mermaid
flowchart LR
    src[Manager src] -->|AW awid awaddr awlen awsize awburst awuser awvalid| dst[Subordinate dst]
    src -->|W wid wdata wstrb wlast wuser wvalid| dst
    dst -->|awready wready| src
    dst -->|B bid bresp buser bvalid| src
    src -->|bready| dst
```

## Protocol

1. AW, W and B are each a valid and ready channel. A beat transfers on each rising edge where its valid and ready are both high.
2. The source of a channel raises valid without waiting for ready, and holds valid and the payload until the beat transfers. Ready may wait for valid.
3. A burst of `awlen`+1 beats carries that many W beats, with `wlast` on the last only. Each beat's `wstrb` sets only lanes within the transfer size.
4. W beats may come before, with or after their AW. W bursts follow AW order.
5. B comes only after the burst's AW and its last W beat, with the burst's `bid`. Responses of one ID keep AW order.
6. An INCR burst does not cross a 4 KB boundary. A FIXED burst has at most 16 beats. A WRAP burst has 2, 4, 8 or 16 beats and starts at an address aligned to `awsize`.
7. No output of a port depends combinationally on an input of the same port (AMBA AXI4, ARM IHI 0022 section A3.2).

[`axi_write_testplan.md`](axi_write_testplan.md) requirements W1 to W4 give the AMBA source of each rule. In the diagrams `AW`, `W` and `B` mark the edges that transfer a beat on each channel.

A single-beat write, AW and W in the same clock:

```text
cycle    0     1     2     3     4     5
clk      /--\__/--\__/--\__/--\__/--\__/--\__/
awvalid  ______/-----\_______________________
awready  ------------------------------------
awaddr   ......XA0===X.......................
awlen    ......X0====X.......................
wvalid   ______/-----\_______________________
wready   ------------------------------------
wdata    ......XD0===X.......................
wlast    ______/-----\_______________________
bvalid   __________________/-----\___________
bready   ------------------------------------
bresp    ..................XOKAY=X...........
AW                   ^
W                    ^
B                                ^
```

Back-to-back single-beat writes, one per clock on each channel:

```text
cycle    0     1     2     3     4     5     6
clk      /--\__/--\__/--\__/--\__/--\__/--\__/--\__/
awvalid  ______/-----------------\_________________
awready  ------------------------------------------
awaddr   ......XA0===XA1===XA2===X.................
wvalid   ______/-----------------\_________________
wready   ------------------------------------------
wdata    ......XD0===XD1===XD2===X.................
wlast    ______/-----------------\_________________
bvalid   ____________/-----------------\___________
bready   ------------------------------------------
AW                   ^     ^     ^
W                    ^     ^     ^
B                          ^     ^     ^
```

An INCR burst of 4 beats with a `wready` stall and a `bready` stall:

```text
cycle    0     1     2     3     4     5     6     7     8     9
clk      /--\__/--\__/--\__/--\__/--\__/--\__/--\__/--\__/--\__/--\__/
awvalid  ______/-----\_______________________________________________
awready  ------------------------------------------------------------
awaddr   ......XA0===X...............................................
awlen    ......X3====X...............................................
wvalid   ______/-----------------------------\_______________________
wready   ------------\_____/-----------------------------------------
wdata    ......XD0===XD1=========XD2===XD3===X.......................
wlast    ______________________________/-----\_______________________
bvalid   __________________________________________/-----------\_____
bready   ------------------------------------------\_____/-----------
bresp    ..........................................XOKAY=======X.....
AW                   ^
W                    ^           ^     ^     ^
B                                                              ^
```

SLVERR response:

```text
cycle    0     1     2     3     4     5
clk      /--\__/--\__/--\__/--\__/--\__/--\__/
awvalid  ______/-----\_______________________
awready  ------------------------------------
wvalid   ______/-----\_______________________
wready   ------------------------------------
wlast    ______/-----\_______________________
bvalid   __________________/-----\___________
bready   ------------------------------------
bresp    ..................XSLV==X...........
AW                   ^
W                    ^
B                                ^
```

## Declaring it in YAML

`axi_write_if.yaml` declares eight parameters:

- `addr_t`, required, `datatype: struct`, types `awaddr`.
- `data_t`, required, `datatype: struct`, types `wdata`.
- `strb_t`, required, `datatype: struct`, types `wstrb`. Give it one bit per byte of `data_t`. The UVM agent requires that.
- `awuser_t`, `wuser_t` and `buser_t`, optional structs for the sidebands. Unbound, each signal is one undriven bit.
- `id_t`, optional, `datatype: type`. Unbound, `awid`, `wid` and `bid` are 4 bits and the C++ side uses `_axiIdT`, which `defaultType` names for the generator.
- `awqos_t`, optional, `datatype: struct`, `presentWhenBound: true`. Bound, it is a 4-bit structure: `axiWriteAddressSt` stops compilation with a `static_assert` otherwise, and the X/Z checker stops elaboration. Unbound, the port has no `awqos` pin, no Verilated bridge argument and no X/Z check, and every C++ and SystemVerilog spelling is the one the port had before `awqos_t` existed. Bound, the payload `AWQ` and its bridge type follow every other template argument. AXI's default for an absent AWQOS is 0x0 (Table A4.17).

A real `interfaces:` entry with every parameter bound, from `verif/bfmBench/yaml/axiWrite.yaml`:

```yaml
interfaces:
    axiWrBIf:
        interfaceType: axi_write
        desc: "Lane B, 2-bit ID, AWUSER, WUSER and BUSER bound"
        structures:
            - { structure: axiAddrBSt, structureType: addr_t }
            - { structure: axiDataBSt, structureType: data_t }
            - { structure: axiStrbBSt, structureType: strb_t }
            - { structure: axiUser5St, structureType: awuser_t }
            - { structure: axiUser3St, structureType: wuser_t }
            - { structure: axiUser3St, structureType: buser_t }
            - { structure: axiIdB2T, structureType: id_t }
```

A multicycle entry and a connection, from `examples/axiDemo/arch/yaml/axiDemo.yaml`:

```yaml
interfaces:
  axiWrIf:
    desc: "AXI Write channels; Address, Data, and Response"
    interfaceType: axi_write
    multiCycleMode: api_list_size
    maxTransferSize: 256
    structures:
      - {structure: axiAddrSt, structureType: addr_t}
      - {structure: axiDataSt, structureType: data_t}
      - {structure: axiStrobeSt, structureType: strb_t }

connections:
  - {interface: axiWrIf, src: uProducer, dst: uConsumer, name: axiWr0}
```

Per-type options:

- Backpressure. `backpressure: { default: true, overridable: false }`. `make db` rejects a `backpressure:` key on an `axi_write` interface or port.
- Multicycle. `multiCycleMode` takes `fixed_size` or `api_list_size`, with `maxTransferSize` in beats. See [Multicycle transfers](#multicycle-transfers).
- UVM. The definition sets `uvmAgent: true`, `uvmMaxTransferBytes: true` and `uvmIdParam: id_t`.

## SystemC model API

The src port is `axi_write_out<...>` and the dst port `axi_write_in<...>`, with template arguments the generator fills in from the bound parameters. `axiWriteAddressSt` carries `awid`, `awaddr`, `awlen`, `awsize`, `awburst`, `user` and, with `awqos_t` bound, `qos`, which a default-constructed `axiWriteAddressSt` sets to 0 (the AXI default, Table A4.17), so a requester that never sets it sends 0; `prt()` then adds `awqos:`. `axiWriteDataSt` carries `wid`, `wdata`, `wstrb`, `wlast` and `user`. `axiWriteRespSt` carries `bid`, `bresp` and `user`. AW, W and B each run on a `rdy_vld` sub-channel. The channel pairs each W burst with an AW in either order, and each B with its burst by ID. It stops the run with `W burst id does not match the id of its AW` when a W burst's ID is not its AW's, and with `B id matches no write burst waiting for a response` when a B's ID matches no burst.

Manager side, `axi_write_out`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `sendAddr(addr)` | the subordinate takes the AW beat | Takes an optional log string |
| `sendData(d)` | the subordinate's side takes it | One beat on a channel without `multiCycleMode`, counted as a whole burst, whether a model or a BFM receives it. A burst of more than one beat there needs `sendDataCycle()`. One burst of the fixed size on `fixed_size` |
| `getSendDataPtr()`, `sendData(first, beats)` | the subordinate's side takes the burst | `api_list_size`: fill `beats` beats, then send. `first` is the buffer's first element |
| `getSendBufferCapacity()` | | Beats the burst buffer holds |
| `receiveResp(b)` | a response arrives | Often in a thread of its own |
| `setCycleTransaction(PORTTYPE_OUT)`, `sendDataCycle(d)`, `receiveRespCycle(b)` | the beat or response moves | Per-beat calls, with or without `multiCycleMode` |

Subordinate side, `axi_write_in`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `receiveAddr(addr)` | an AW is pending | |
| `receiveData(d)` | the next W arrives | One beat on a channel without `multiCycleMode`, whether a model or a BFM sends it. On a multicycle channel one burst, with `d` its first beat |
| `getReceiveDataPtr()`, `getReceiveBeatCount()` | | After `receiveData()` on a multicycle channel, the burst's beats and their count |
| `sendResp(b)` | the manager's side takes it | |
| `setCycleTransaction(PORTTYPE_IN)`, `receiveDataCycle(d)`, `sendRespCycle(b)` | the beat or response moves | Per-beat calls, with or without `multiCycleMode` |
| `push_burst(beats)` | does not block | A model never needs it: the channel queues the counts itself ([Multicycle transfers](#multicycle-transfers)). Against a per-beat sender a call queues nothing, so a model that still calls it works |
| `isActive()`, `isNotActive()`, `setExternalEvent(ev)` | | Reflect the AW sub-channel |

Set `wid` and `wlast` on every beat a manager sends. A channel without `multiCycleMode` counts each `sendData()` as one whole burst, so a manager sends a multi-beat burst on such a channel with `sendDataCycle()`, to a model or a BFM. `verif/bfmBench/model/axiLanes.h` uses the per-beat calls at both ends. Unlike `axi_read`, the channel does not stop the run on a plain call that faces a BFM.

A multicycle manager, from `examples/axiDemo/model/producer.cppm`. The response comes back in another thread:

```cpp
axiWr0->sendAddr(addr);
axiWriteDataSt<axiDataSt, axiStrobeSt> *buff = reinterpret_cast<axiWriteDataSt<axiDataSt, axiStrobeSt> *>(axiWr0->getSendDataPtr());
for (int i = 0; i < 256; i++)
{
    buff[i].wid = addr.awid;
    // ... wdata and wstrb
    buff[i].wlast = (i == 255);
}
axiWr0->sendData(*buff, 256);
```

```cpp
axiWriteRespSt<> resp;
axiWr0->receiveResp(resp);
```

The subordinate, from `examples/axiDemo/model/consumer.cppm`:

```cpp
axiWr0->receiveAddr(addr);
int num_bursts = addr.awlen + 1;
axiWr0->receiveData(dummy);
data = reinterpret_cast<axiWriteDataSt<axiDataSt, axiStrobeSt> *>(axiWr0->getReceiveDataPtr());
// ... check data[0] to data[num_bursts - 1]
resp.bid = addr.awid;
axiWr0->sendResp(resp);
```

```mermaid
sequenceDiagram
    participant M as Model manager
    participant C as axi_write channel
    participant B as axi_write_dst_bfm
    participant P as Pins
    M->>C: sendAddr
    C->>B: offered AW
    B->>P: awvalid high
    P->>B: awready high at sample point
    C->>M: sendAddr returns
    M->>C: sendData burst
    B->>C: takes the burst
    C->>M: sendData returns
    B->>P: W beats up to wlast
    P->>B: wready on each beat
    P->>B: bvalid high
    B->>C: response
    C->>M: receiveResp returns
```

Timing class: `elastic`. Backpressure: on and not overridable. `--delay` applies to all three sub-channels. A delayed send leaves its valid low on the pins, and a delayed `receiveResp()` holds `bready` low.

The BFMs time each beat as the `rdy_vld` BFMs do ([SIMULATOR_INTEGRATION section 9.11](../../specs/SIMULATOR_INTEGRATION.md)):

- Where the model sends, the BFM shows the beat on the pins while the clock is high and completes the model's call at the first sample point where ready is high: one time-resolution step after the BFM drove the pins, or the offer point halfway through the high phase if that is later; otherwise at the last sample point, one step before the falling edge, of the clock whose closing edge takes the beat. A multicycle W burst into `axi_write_dst_bfm` is read a burst at a time, when its first beat goes on the pins.
- Where the HDL sends, the BFM drives ready one step after each rising edge from whether the model waits to receive. The BFM holds no beat of its own.
- `axi_write_src_bfm` holds `wready` low while its channel would wait for an address, so an HDL manager that sends W before AW holds the beat instead of losing it.
- RTL that lowers a ready after the sample point fails the run with `HDL lowered ready after the sample point where the model's call completed`.

## RTL usage

Modports: `axi_write_if.src` on the manager, `axi_write_if.dst` on the subordinate. The relay `axiWriteRelay` in `verif/bfmBench/rtl/axiWriteRelay.sv` takes two lanes in and passes them out:

```systemverilog
module axiWriteRelay
    ...
    axi_write_if.dst inA,
    axi_write_if.dst inB,
    axi_write_if.src outA,
    axi_write_if.src outB,
```

Each channel of each lane goes through `axiStage` in `verif/bfmBench/rtl/axiLanes.sv`, a two-entry register slice whose ready and valid come from flops. [`axi_read_spec.md`](../axi_read/axi_read_spec.md#rtl-usage) shows its body.

A manager drives `awvalid`, `wvalid`, `wlast` and `bready`, from `axiWrSndLane` in `verif/bfmBench/rtl/axiLanes.sv`:

```systemverilog
awvalid = (started && gapLeft == '0 && awIdx < nSend && awIdx - bDone < benchCountT'(AXI_BENCH_MAX_OUT) && awOrder
           && !awOff)
          || (badResetVld && !rst_n);
...
wvalid  = started && wIdx < nSend && wIdx - bDone < benchCountT'(AXI_BENCH_MAX_OUT) && wOrderOk && !wOff;
wid     = IW'(wB.id);
...
wlast   = wBeat == {1'b0, wB.len};
...
bready  = benchReady(bStall, cfg.seed, STREAM + 16, cyc) && !lowerNow;
```

A subordinate drives `awready`, `wready` and the B channel, from `axiWrRcvLane` in the same file:

```systemverilog
always_comb begin
    bB = axiBurstOf(bK, AW, DW, single);
    awready = awReadyQ && !lowerNow;
    wready  = wReadyQ && !wLowerNow;
    bvalid  = bvalidQ && !bDrop;
    bid     = IW'(bB.id);
    bresp   = bB.resp;
    ...
end
```

Rules:

- Register `awready`, `wready`, `bvalid` and the B payload on a subordinate, and the valids and payloads on a manager ([`rtl-interfaces`](../../rules/skills/rtl-interfaces.md) section 10).
- No output depends combinationally on any input, of this port or another ([`rtl-interfaces`](../../rules/skills/rtl-interfaces.md) sections 5 and 10). `unittest/test_bfm_pin_timing.py` shows the failure: an `awready` that falls when the same port's `wvalid` rises fails the run with `HDL lowered ready`.
- A subordinate that takes W before its AW holds the beats until the AW arrives.
- Drive `wlast` on each burst's last beat and on no other.

## Reset

- Nothing transfers on an edge in reset. `awvalid`, `wvalid` and `bvalid` are low on every edge in reset, as AMBA AXI4 (ARM IHI 0022) section A3.1.2 requires.
- `axi_write_src_bfm` takes each response the model sends in reset at once and drives none of them. When reset asserts it drives `bvalid` and the B payload to 0 in the same timestep and drops the response that was waiting on its pins.
- `axi_write_dst_bfm` drives `awvalid`, `wvalid` and their payloads to 0 in the timestep where a later reset asserts. It keeps each outstanding AW and W beat and drives it again one step after the first rising edge out of reset, the same way it drives a model AW or W beat made in reset. The HDL takes each once, in order. A W beat driven again after a reset can belong to a burst whose AW the subordinate took before the reset and lost in it. The BFM keeps no burst state and drives the beat anyway.
- `axi_write_src_bfm` drops a B response only when the model sends it while reset is low, or it is on the pins when reset asserts. A B the model sends after the reset releases goes on the pins. `axi_write_dst_bfm` keeps no burst state, so a B the RTL sends after the reset reaches the model once.
- When reset asserts while the HDL has sent part of a W burst whose AW the src BFM took, or none of its beats, `axi_write_src_bfm` ends the burst to the model with zero beats: `wdata` and `wstrb` 0, the burst's `wid`, and `wlast` on the last.

`axi_write_testplan.md` requirement W7 and its "Reset probe" section cover these cases, run by `unittest/test_axi_write_reset_probe.py` and `unittest/test_axi_dst_bfm_reset_hold.py`.

## Multicycle transfers

`axi_write_if.yaml` lists `multicycle_types: ['fixed_size', 'api_list_size']`. `make db` rejects any other `multiCycleMode` on an `axi_write` interface, `api_list_tracker` included. Multicycle applies to W. AW and B always move one beat per call.

- `maxTransferSize` counts beats. The channel sizes its burst buffer as `maxTransferSize` times the size of one `axiWriteDataSt`.
- `fixed_size`: every burst has `maxTransferSize` beats. The manager fills `getSendDataPtr()` and calls `sendData(first)`.
- `api_list_size`: bursts vary in length. The manager fills `getSendDataPtr()` and calls `sendData(first, beats)`. The subordinate calls `receiveData(first)`, then reads `getReceiveDataPtr()` and `getReceiveBeatCount()`.
- A per-beat sender is a BFM or a model with `setCycleTransaction(PORTTYPE_OUT)`. Call it before the run starts, in the module's `end_of_elaboration()` (the axi4_stream_spec.md rule): the call can create or drop the channel's burst buffer, which a thread blocked on the channel may be using, so a call once the run has started stops it with a `Q_ASSERT` that names the channel. When the sender is per beat and the receiver is transactional, the channel's `sendAddr()` queues each burst's count from `awlen + 1`. No model calls `push_burst()`.
- `axi_write_dst_bfm` reads a burst from the channel when its first beat goes on the pins, then drives its beats. `wlast` on the pins is the model's.

The multicycle bench lanes WF and WL in [the test plan's Multicycle lanes](axi_write_testplan.md#multicycle-lanes) run both modes in every topology.

## Verification support

- UVM agent: yes, `axi_write_uvm_pkg.sv`. One item is one burst with its data beats. The `A2C_SRC` role is `axi_write_master_driver`, the AMBA 5 Manager. It sends a burst's first W beat no earlier than its AW, keeps up to `cfg.max_outstanding` bursts in flight and returns each through `put_response()` when its B arrives, so a sequence extends `axi_write_base_seq` and waits in `wait_for_writes()`. The `A2C_DST` role is `axi_write_slave_driver`, the Subordinate. It writes `cfg.mem` under `wstrb`, takes W before its AW, and answers in AW order, or reordered across IDs with `cfg.reorder`. `max_transfer_bytes` caps an item's bytes, and `id_unbound` makes the master send ID 0. In paired mode `axi_write_comparator` compares each burst's AW fields, every beat's `wdata`, `wstrb` and `wuser`, and `bresp` and `buser`, in order per ID.
- X/Z checker: `axi_write_xcheck`. It always checks the six valids and readies, the AW signals while `awvalid` is high, the W signals while `wvalid` is high and the B signals while `bvalid` is high. It checks `awid`, `awuser`, `awqos`, `wid`, `wuser`, `bid` and `buser` only under their `CHECK_` parameters; a port that leaves `awqos_t` unbound gets no `CHECK_AWQOS` at all.
- bfmBench: [test plan](axi_write_testplan.md). The lanes are those of the `axi_read` bench with WSTRB added. Lane B binds a 2-bit ID and the three USER sidebands, and carries the faults. Rows are under `/hdl_tests/axi_write/` and `/model_tests/axi_write/` in `verif/bfmBench/rundir/regr_bfmBench.json`.
- Topologies: T0 to T5, as the test plan's topology table lists.
- UVM rows: `axiWriteRelay` is the DUT of a generated UVM bench, with `smoke`, `random`, `fail`, `sb_fault`, `model_mismatch` and `seed_repro` rows on Xcelium ([test plan, UVM rows](axi_write_testplan.md#uvm-rows)).
- Unit tests: `unittest/test_axi_write_src_bfm_w_first.py` covers W before AW into the src BFM, and `unittest/test_axi_write_src_bfm_delayed_send.py` a delayed send.
- UVM loopback: `common/systemVerilog/uvm/loopback/axi_write_lb_tests.svh` and `axi_paired_lb_tests.svh`.

## Limits and known issues

- The UVM agent carries no `awqos`, so `make db` rejects a `hasUvm` block whose port binds `awqos_t`. The socket transport carries none either, and a socket port that binds it stops compilation with a `static_assert`. A cross-interface bind copies `qos` only when both ends bind it, as it does `user`.

- On a multicycle port of a `hasUvm` block the one `maxTransferSize` value is read in two units. The channel counts beats, and the generated UVM env sets it as `max_transfer_bytes` in bytes (`templates/systemVerilog/uvmPkg.py`, `max_transfer_bytes`).
- The UVM agent stops at build with `A2C_CFG` unless `$bits(data_t)` is 8 times `$bits(strb_t)` (`axi_write_uvm_pkg.sv`).
- `IDW`, the ID width, is at most 16, as on `axi_read` (`axi_write_channel.h`).
- Neither the channel nor the BFMs check `wlast` or a burst's beat count against `awlen`. A short burst shows up later as a misplaced beat or `W burst id does not match the id of its AW` ([test plan, Multicycle lanes](axi_write_testplan.md#multicycle-lanes), MC5).
- Neither BFM checks the burst rules of protocol rule 6, or valid in reset. The UVM monitor checks the burst rules ([test plan, Departures from the proposal](axi_write_testplan.md#departures-from-the-proposal), "R8 has no BFM check").
- The UVM rows run on Xcelium only. The VCS build stopped at `axiReadRelay`'s model snapshot before it reached this block ([test plan, UVM rows](axi_write_testplan.md#uvm-rows)).
- The bench has no `random` UVM row in `both`, because its model relay is shallower than its RTL relay and the run raises `A2C_MODEL_THROTTLE` ([test plan, Departures from the proposal](axi_write_testplan.md#departures-from-the-proposal)).
