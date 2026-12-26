# axi_read interface

`axi_read` carries the read half of AMBA AXI4 from a manager, the `src` end, to a subordinate, the `dst` end. It has two channels, each a valid and ready handshake: AR carries a burst's address and shape, and R carries the burst's data beats back. A burst is 1 to 256 beats of FIXED, INCR or WRAP addressing. With an ID bound, bursts of different IDs may be outstanding together and may complete out of order. Choose it to read memory or a peripheral in bursts, to connect AXI4 IP, or where many reads must be outstanding. Pair it with `axi_write` for a full AXI4 port. Choose `apb` or `ahb` for a register bus, `memory` for a block's own RAM with fixed one-clock read latency, and `axi4_stream` for data with no address.

## Signals

| Signal | Driven by | Type or width | Meaning |
| :--- | :--- | :--- | :--- |
| `arid` | src | `id_t`, 4 bits when unbound | Burst ID. R beats of a burst carry the same ID |
| `araddr` | src | `addr_t` | Byte address of the burst's first beat |
| `arlen` | src | `_axiLenT`, 8 bits | Beats in the burst, minus 1 |
| `arsize` | src | `_axiSizeT`, 3 bits | Bytes per beat as log2: 0 is 1 byte, 2 is 4 bytes |
| `arburst` | src | `_axiBurstT`, 2 bits | `AXIBURST_FIXED` 0, `AXIBURST_INCR` 1, `AXIBURST_WRAP` 2 |
| `aruser` | src | `aruser_t`, 1 bit when unbound | Optional AR sideband |
| `arqos` | src | `arqos_t`, 4 bits, absent when unbound | QoS identifier (AMBA AXI IHI 0022 Issue L A4.8.1, Table A4.17). On a port's boundary only when the port binds `arqos_t` (QOS_Present, Table A4.18) |
| `arvalid` | src | 1 | An AR beat is on the bus |
| `arready` | dst | 1 | The subordinate takes the AR beat |
| `rid` | dst | `id_t` | ID of the burst the beat belongs to |
| `rdata` | dst | `data_t` | Read data |
| `rresp` | dst | `_axiResponseT`, 2 bits | `AXIRESP_OKAY` 0, `AXIRESP_EXOKAY` 1, `AXIRESP_SLVERR` 2, `AXIRESP_DECERR` 3 |
| `rlast` | dst | 1 | The beat is the burst's last |
| `ruser` | dst | `ruser_t`, 1 bit when unbound | Optional R sideband |
| `rvalid` | dst | 1 | An R beat is on the bus |
| `rready` | src | 1 | The manager takes the R beat |

`axi_types.yaml` in this folder declares the `_axi*` types. `axi_write` uses the same file.

`axi_read_if.sv` declares two modports:

- `src`: outputs `arid`, `araddr`, `arlen`, `arsize`, `arburst`, `aruser`, `arqos`, `arvalid`, `rready`; inputs `arready`, `rid`, `rdata`, `rresp`, `rlast`, `ruser`, `rvalid`.
- `dst`: the same signals with the directions reversed.

## Block diagram

```mermaid
flowchart LR
    src[Manager src] -->|AR arid araddr arlen arsize arburst aruser arvalid| dst[Subordinate dst]
    dst -->|arready| src
    dst -->|R rid rdata rresp rlast ruser rvalid| src
    src -->|rready| dst
```

## Protocol

1. AR and R are each a valid and ready channel. A beat transfers on each rising edge where its valid and ready are both high.
2. The source of a channel raises valid without waiting for ready, and holds valid and the payload until the beat transfers. Ready may wait for valid.
3. A burst of `arlen`+1 beats returns that many R beats, each with the burst's `rid`, and `rlast` on the last beat only.
4. R beats of one ID come back in AR order. Beats of different IDs may come in any order, and may interleave.
5. `rresp` is per beat. SLVERR and DECERR do not end the burst early: every beat still comes.
6. An INCR burst does not cross a 4 KB boundary. A FIXED burst has at most 16 beats. A WRAP burst has 2, 4, 8 or 16 beats and starts at an address aligned to `arsize`.
7. No output of a port depends combinationally on an input of the same port (AMBA AXI4, ARM IHI 0022 section A3.2).

[`axi_read_testplan.md`](axi_read_testplan.md) requirements A1 to A4 give the AMBA source of each rule. In the diagrams `AR` marks the edge that transfers an AR beat and `R` the edge that transfers an R beat.

A single-beat read:

```text
cycle    0     1     2     3     4     5
clk      /--\__/--\__/--\__/--\__/--\__/--\__/
arvalid  ______/-----\_______________________
arready  ------------------------------------
araddr   ......XA0===X.......................
arlen    ......X0====X.......................
rvalid   __________________/-----\___________
rready   ------------------------------------
rdata    ..................XR0===X...........
rlast    __________________/-----\___________
rresp    ..................XOKAY=X...........
AR                   ^
R                                ^
```

Back-to-back single-beat reads, one per clock on each channel:

```text
cycle    0     1     2     3     4     5     6
clk      /--\__/--\__/--\__/--\__/--\__/--\__/--\__/
arvalid  ______/-----------------\_________________
arready  ------------------------------------------
araddr   ......XA0===XA1===XA2===X.................
arlen    ......X0================X.................
rvalid   ____________/-----------------\___________
rready   ------------------------------------------
rdata    ............XR0===XR1===XR2===X...........
rlast    ____________/-----------------\___________
AR                   ^     ^     ^
R                          ^     ^     ^
```

Stalls. `arready` is low for a clock, then `rready` is low for a clock. Each source holds its beat:

```text
cycle    0     1     2     3     4     5     6
clk      /--\__/--\__/--\__/--\__/--\__/--\__/--\__/
arvalid  ______/-----------\_______________________
arready  ____________/-----------------------------
araddr   ......XA0=========X.......................
arlen    ......X0==========X.......................
rvalid   ________________________/-----------\_____
rready   ------------------------\_____/-----------
rdata    ........................XR0=========X.....
rlast    ________________________/-----------\_____
AR                         ^
R                                            ^
```

An INCR burst of 4 beats:

```text
cycle    0     1     2     3     4     5     6     7
clk      /--\__/--\__/--\__/--\__/--\__/--\__/--\__/--\__/
arvalid  ______/-----\___________________________________
arready  ------------------------------------------------
araddr   ......XA0===X...................................
arlen    ......X3====X...................................
arburst  ......XINCR=X...................................
rvalid   __________________/-----------------------\_____
rready   ------------------------------------------------
rdata    ..................XR0===XR1===XR2===XR3===X.....
rlast    ____________________________________/-----\_____
AR                   ^
R                                ^     ^     ^     ^
```

SLVERR on a 2-beat burst. Both beats still come:

```text
cycle    0     1     2     3     4     5
clk      /--\__/--\__/--\__/--\__/--\__/--\__/
arvalid  ______/-----\_______________________
arready  ------------------------------------
arlen    ......X1====X.......................
rvalid   __________________/-----------\_____
rready   ------------------------------------
rresp    ..................XSLV========X.....
rlast    ________________________/-----\_____
AR                   ^
R                                ^     ^
```

## Declaring it in YAML

`axi_read_if.yaml` declares six parameters:

- `addr_t`, required, `datatype: struct`, types `araddr`.
- `data_t`, required, `datatype: struct`, types `rdata`.
- `aruser_t` and `ruser_t`, optional structs for the sidebands. Unbound, each signal is one undriven bit.
- `id_t`, optional, `datatype: type`. Unbound, `arid` and `rid` are 4 bits and the C++ side uses `_axiIdT`, which `defaultType` names for the generator.
- `arqos_t`, optional, `datatype: struct`, `presentWhenBound: true`. Bound, it is a 4-bit structure: `axiReadAddressSt` stops compilation with a `static_assert` otherwise, and the X/Z checker stops elaboration. Unbound, the port has no `arqos` pin, no Verilated bridge argument and no X/Z check, and every C++ and SystemVerilog spelling is the one the port had before `arqos_t` existed. Bound, the payload `ARQ` and its bridge type follow every other template argument. A subordinate whose manager binds no `arqos_t` is connected by an interface that binds none, so it sees no `arqos`; AXI's default for an absent ARQOS is 0x0 (Table A4.17).

A real `interfaces:` entry with every parameter bound, from `verif/bfmBench/yaml/axiRead.yaml`:

```yaml
interfaces:
    axiRdBIf:
        interfaceType: axi_read
        desc: "Lane B, 2-bit ID, ARUSER and RUSER bound"
        structures:
            - { structure: axiAddrBSt, structureType: addr_t }
            - { structure: axiDataBSt, structureType: data_t }
            - { structure: axiUser5St, structureType: aruser_t }
            - { structure: axiUser3St, structureType: ruser_t }
            - { structure: axiIdB2T, structureType: id_t }
```

A multicycle entry and its connections, from `examples/axiDemo/arch/yaml/axiDemo.yaml`:

```yaml
interfaces:
  axiRdIf:
    desc: "AXI Read channels; Address and Data"
    interfaceType: axi_read
    multiCycleMode: api_list_size
    maxTransferSize: 256
    structures:
      - {structure: axiAddrSt, structureType: addr_t}
      - {structure: axiDataSt, structureType: data_t}

connections:
  - {interface: axiRdIf, src: uProducer, dst: uConsumer, name: axiRd0}
  - {interface: axiRdIf, src: uProducer, dst: uConsumer, name: axiRd1}
```

Per-type options:

- Backpressure. `backpressure: { default: true, overridable: false }`. `make db` rejects a `backpressure:` key on an `axi_read` interface or port.
- Multicycle. `multiCycleMode` takes `fixed_size` or `api_list_size`, with `maxTransferSize` in beats. See [Multicycle transfers](#multicycle-transfers).
- UVM. The definition sets `uvmAgent: true`, `uvmMaxTransferBytes: true` and `uvmIdParam: id_t`.

## SystemC model API

The src port is `axi_read_out<A, D, ARU, RU, ID, IDW, ARQ>` and the dst port `axi_read_in<A, D, ARU, RU, ID, IDW, ARQ>`. The generator fills in the template arguments from the bound parameters. `axiReadAddressSt` carries `arid`, `araddr`, `arlen`, `arsize`, `arburst`, `user` and, with `arqos_t` bound, `qos`, which a default-constructed `axiReadAddressSt` sets to 0 (the AXI default, Table A4.17), so a requester that never sets it sends 0; `prt()` then adds `arqos:`. `axiReadRespSt` carries `rid`, `rdata`, `rresp`, `rlast` and `user`. AR and R each run on a `rdy_vld` sub-channel. The channel matches each R burst to an AR by ID and stops the run with `transaction id not valid` when an R carries an ID with no AR outstanding.

Manager side, `axi_read_out`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `sendAddr(addr)` | the subordinate takes the AR beat | Takes an optional log string |
| `receiveData(r)` | the next R arrives | On a channel without `multiCycleMode` one call is one beat, and the channel treats it as a whole burst. That works model to model. Facing a BFM on such a channel the call stops the run, so use `receiveDataCycle()`. On a multicycle channel one call is one burst, and `r` is its first beat |
| `getReadPtr()` | | After `receiveData()` on a multicycle channel, the burst's beats |
| `getReceiveBeatCount()` | | After `receiveData()` on a multicycle channel, the beats in the burst |
| `push_burst(beats)` | does not block | A model never needs it: the channel queues each burst's count where it needs one ([Multicycle transfers](#multicycle-transfers)). Kept for models written before |
| `setCycleTransaction(PORTTYPE_OUT)`, `receiveDataCycle(r)` | the next R beat | Per-beat reads, with or without `multiCycleMode`. On a channel without `multiCycleMode` a BFM on the other side declares both sides per beat, so the model needs no `setCycleTransaction()` there. The channel checks each beat's `rlast` against `arlen` and stops the run with `last set incorrectly` |

Subordinate side, `axi_read_in`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `receiveAddr(addr)` | an AR is pending | |
| `sendData(r)` | the manager's side takes it | One beat on a channel without `multiCycleMode`, model to model. Facing a BFM on such a channel the call stops the run, so use `sendDataCycle()`. One burst of the fixed size on `fixed_size` |
| `getWritePtr()`, `sendData(first, beats)` | the manager's side takes the burst | `api_list_size`: fill `beats` beats in the buffer, then send. `first` is the buffer's first element |
| `getSendBufferCapacity()` | | Beats the burst buffer holds |
| `setCycleTransaction(PORTTYPE_IN)`, `sendDataCycle(r)` | the beat is taken | Per-beat sends, with or without `multiCycleMode`. On a channel without `multiCycleMode` a BFM on the other side declares both sides per beat, so the model needs no `setCycleTransaction()` there |
| `isActive()`, `isNotActive()`, `setExternalEvent(ev)` | | Reflect the AR sub-channel |

Set `rid` and `rlast` on every beat a subordinate sends. A channel without `multiCycleMode` counts each `sendData()` or `receiveData()` as one whole burst, so a multi-beat burst on such a channel uses the per-beat calls at both ends, as `verif/bfmBench/model/axiLanes.h` does.

A multicycle manager, from `examples/axiDemo/model/producer.cppm` without its `push_burst(256)` line. That call predates the channel queueing the count, and a new model leaves it out:

```cpp
axiReadRespSt<axiDataSt> data;
axiRd0->sendAddr(addr);
axiRd0->receiveData(data);
axiReadRespSt<axiDataSt> *buff = reinterpret_cast<axiReadRespSt<axiDataSt> *>(axiRd0->getReadPtr());
```

The subordinate it talks to, from `examples/axiDemo/model/consumer.cppm`:

```cpp
resp = reinterpret_cast<axiReadRespSt<axiDataSt> *>(axiRd0->getWritePtr());
axiRd0->receiveAddr(addr);
int num_bursts = addr.arlen + 1;
for (int i = 0; i < num_bursts; i++)
{
    resp[i].rresp = AXIRESP_OKAY;
    resp[i].rid = addr.arid;
    resp[i].rdata.data = i * 0x01010101;
}
axiRd0->sendData(*resp, num_bursts);
```

```mermaid
sequenceDiagram
    participant M as Model manager
    participant C as axi_read channel
    participant B as axi_read_dst_bfm
    participant P as Pins
    M->>C: sendAddr
    C->>B: offered AR
    B->>P: arvalid high
    P->>B: arready high at sample point
    B->>C: takes AR
    C->>M: sendAddr returns
    P->>B: R beats up to rlast
    B->>C: each R beat
    Note over C: on the first beat, queues arlen + 1 of that ID's AR as the burst's beat count
    C->>M: receiveData returns
```

Timing class: `elastic`. Backpressure: on and not overridable. `--delay` applies to both sub-channels. A delayed `sendAddr()` leaves `arvalid` low on the pins, and a delayed `receiveData()` holds `rready` low.

The BFMs time each beat as the `rdy_vld` BFMs do ([SIMULATOR_INTEGRATION section 9.11](../../specs/SIMULATOR_INTEGRATION.md)):

- Where the model sends, the BFM shows the beat on the pins while the clock is high and completes the model's call at the first sample point where ready is high: one time-resolution step after the BFM drove the pins, or the offer point halfway through the high phase if that is later; otherwise at the last sample point, one step before the falling edge, of the clock whose closing edge takes the beat. The model's next call is on the pins before that edge. A multicycle R burst into `axi_read_src_bfm` is read a burst at a time, before its first beat goes on the pins.
- Where the HDL sends, the BFM drives ready one step after each rising edge from whether the model waits to receive. The BFM holds no beat of its own.
- RTL that lowers a ready after the sample point fails the run with `HDL lowered ready after the sample point where the model's call completed`.

## RTL usage

Modports: `axi_read_if.src` on the manager, `axi_read_if.dst` on the subordinate. The relay `axiReadRelay` in `verif/bfmBench/rtl/axiReadRelay.sv` takes two lanes in and passes them out:

```systemverilog
module axiReadRelay
    ...
    axi_read_if.dst inA,
    axi_read_if.dst inB,
    axi_read_if.src outA,
    axi_read_if.src outB,
```

Each channel of each lane goes through `axiStage` in `verif/bfmBench/rtl/axiLanes.sv`, a two-entry register slice. Its `inReady` and `outValid` come from flops, so no ready depends on another port:

```systemverilog
always_comb begin
    inReady  = count != 2'd2 && gate;
    outValid = count != '0;
    outData  = entries[rdPtr];
    push = rst_n && inValid && inReady;
    pop  = rst_n && outValid && outReady;
    ...
end
```

A manager drives `arvalid` and `rready`, from `axiRdSndLane` in `verif/bfmBench/rtl/axiLanes.sv`:

```systemverilog
always_comb begin
    arB = axiBurstOf(arIdx, AW, DW, single);
    arvalid = (started && gapLeft == '0 && arIdx < nSend && arIdx - rDone < benchCountT'(AXI_BENCH_MAX_OUT) && !arOff)
              || (badResetVld && !rst_n);
    ...
    rready  = benchReady(rStall, cfg.seed, STREAM + 16, cyc) && !lowerNow;
    ...
end

assign arXfer = rst_n && arvalid && arready;
assign rXfer  = rst_n && rvalid && rready;
```

A subordinate drives `arready`, `rvalid` and `rlast`, from `axiRdRcvLane` in the same file:

```systemverilog
always_comb begin
    rB = axiBurstOf(rK, AW, DW, single);
    arready = arReadyQ && !lowerNow;
    rvalid  = rActive && !rOff;
    rid     = IW'(rB.id);
    ...
    rlast   = rActive && rBeat == {1'b0, rB.len};
    ...
end
```

Rules:

- Register `arready`, `rvalid` and the R payload on a subordinate, and `arvalid` and the AR payload on a manager ([`rtl-interfaces`](../../rules/skills/rtl-interfaces.md) section 10).
- No output depends combinationally on any input, of this port or another ([`rtl-interfaces`](../../rules/skills/rtl-interfaces.md) sections 5 and 10). A dst BFM completes the model's call at a sample point, so a ready that falls after it disagrees with the model on which beat moved.
- Drive `rlast` on each burst's last beat and on no other.
- No SV package ships the `AXIBURST_*` and `AXIRESP_*` names. Compare the encodings, or restate them in project YAML, as `examples/axiDemo/arch/yaml/axiStd.yaml` does.

## Reset

- Nothing transfers on an edge in reset. `arvalid` and `rvalid` are low on every edge in reset, as AMBA AXI4 (ARM IHI 0022) section A3.1.2 requires.
- `axi_read_src_bfm` takes each R beat the model sends in reset at once and drives none of them. When reset asserts it drives `rvalid` and the R payload to 0 in the same timestep and drops the beat that was waiting on its pins.
- `axi_read_dst_bfm` drives `arvalid` and the AR payload to 0 in the timestep where a later reset asserts. It keeps the outstanding AR and drives it again one step after the first rising edge out of reset, the same way it drives a model AR made in reset. The HDL takes that AR once, in order.
- `axi_read_src_bfm` drops only the R beats of a burst in flight that the model sends while reset is low, or that are on the pins when reset asserts. Beats of that burst sent after the reset releases go on the pins. `axi_read_dst_bfm` keeps no burst state, so beats the RTL sends after the reset reach the model in order.

`axi_read_testplan.md` requirement A7 and its "Reset probe" section cover these cases, run by `unittest/test_axi_read_reset_probe.py` and `unittest/test_axi_dst_bfm_reset_hold.py`.

## Multicycle transfers

`axi_read_if.yaml` lists `multicycle_types: ['fixed_size', 'api_list_size']`. `make db` rejects any other `multiCycleMode` on an `axi_read` interface, `api_list_tracker` included. Multicycle applies to R. AR always moves one address per call.

- `maxTransferSize` counts beats. The channel sizes its burst buffer as `maxTransferSize` times the size of one `axiReadRespSt`.
- `fixed_size`: every burst has `maxTransferSize` beats. The subordinate fills `getWritePtr()` and calls `sendData(first)`.
- `api_list_size`: bursts vary in length. The subordinate fills `getWritePtr()` and calls `sendData(first, beats)`. The manager calls `receiveData(first)`, then reads `getReadPtr()` and `getReceiveBeatCount()`.
- The R pins carry no beat count. When the R sender is per beat and the manager is transactional, the channel queues the burst's count on its first R beat, `arlen + 1` from the AR of that beat's `rid`, so a manager does the same thing whatever faces it. A per-beat sender is `axi_read_dst_bfm` or a model with `setCycleTransaction(PORTTYPE_IN)`. R bursts of different IDs may come back in any order, but must not interleave: a burst that starts while another ID's burst is open stops the run. `push_burst()` then queues nothing. Where the subordinate is a transactional model, the channel takes the size from `sendData(first, beats)` and no count is used. The bench's AXI lanes in `verif/bfmBench/model/mcLanes.h` call only `sendAddr()`.
- `axi_read_src_bfm` reads a burst from the channel when its first beat goes on the pins, then drives its beats. `rlast` on the pins is the model's, and the channel stops the run with `last set incorrectly` when it does not close the burst.
- The channel keeps its burst buffer while one end is transactional. A model end that calls `setCycleTransaction(PORTTYPE_IN)` or `setCycleTransaction(PORTTYPE_OUT)` declares its own side per beat, and each BFM declares its own side. A call with no argument declares both sides, so the channel has no burst buffer and both ends move single beats. Call it before the run starts, in the module's `end_of_elaboration()` (the axi4_stream_spec.md rule): the call can create or drop the channel's burst buffer, which a thread blocked on the channel may be using, so a call once the run has started stops it with a `Q_ASSERT` that names the channel.

The multicycle bench lanes AF and AL in [the test plan's Multicycle lanes](axi_read_testplan.md#multicycle-lanes) run both modes in every topology.

## Verification support

- UVM agent: yes, `axi_read_uvm_pkg.sv`. One item is one burst. The `A2C_SRC` role is `axi_read_master_driver`, the AMBA 5 Manager. It keeps up to `cfg.max_outstanding` bursts in flight and returns each through `put_response()`, so a sequence extends `axi_read_base_seq` and waits in `wait_for_reads()`. The `A2C_DST` role is `axi_read_slave_driver`, the Subordinate, served from `cfg.mem` in AR order, or reordered across IDs with `cfg.reorder`. It never interleaves beats. `max_transfer_bytes` caps an item's bytes, and `id_unbound` makes the master send ID 0 on a port that leaves `id_t` unbound. In paired mode `axi_read_comparator` compares each burst's AR fields and every beat's `rdata`, `rresp` and `ruser`, in order per ID.
- X/Z checker: `axi_read_xcheck`. It always checks `arvalid`, `arready`, `rvalid` and `rready`, the AR signals while `arvalid` is high and the R signals while `rvalid` is high. It checks `arid`, `aruser`, `arqos`, `rid` and `ruser` only under their `CHECK_` parameters, which the wrapper sets for a port that binds the payload; a port that leaves `arqos_t` unbound gets no `CHECK_ARQOS` at all.
- bfmBench: [test plan](axi_read_testplan.md). Lane A has 32-bit address and data with ID and USER unbound. Lane B has a 40-bit address, 128-bit data, a 2-bit ID, ARUSER and RUSER, and carries the faults. Rows are under `/hdl_tests/axi_read/` and `/model_tests/axi_read/` in `verif/bfmBench/rundir/regr_bfmBench.json`.
- Topologies: T0 to T5, as the test plan's topology table lists.
- UVM rows: `axiReadRelay` is the DUT of a generated UVM bench, with `smoke`, `random`, `fail`, `sb_fault`, `model_mismatch` and `seed_repro` rows on Xcelium ([test plan, UVM rows](axi_read_testplan.md#uvm-rows)).
- UVM loopback: `common/systemVerilog/uvm/loopback/axi_read_lb_tests.svh` and `axi_paired_lb_tests.svh`.

## Limits and known issues

- The UVM agent carries no `arqos`, so `make db` rejects a `hasUvm` block whose port binds `arqos_t`. The socket transport carries none either, and a socket port that binds it stops compilation with a `static_assert`. A cross-interface bind copies `qos` only when both ends bind it, as it does `user`.

- On a multicycle port of a `hasUvm` block the one `maxTransferSize` value is read in two units. The channel counts beats, and the generated UVM env sets it as `max_transfer_bytes` in bytes (`templates/systemVerilog/uvmPkg.py`, `max_transfer_bytes`).
- `IDW`, the ID width, is at most 16. The channel keeps vectors of 2^`IDW` entries and stops compilation with a `static_assert` above that (`axi_read_channel.h`).
- The channel queues at most 2,048 burst counts ahead of the bursts that use them, from the R channel or `push_burst()`, and stops the run past that (`common/systemc/multiCycleBase.h`, `push_context`).
- Neither BFM checks the burst rules of protocol rule 6, or valid in reset. The UVM monitor checks the burst rules ([test plan, Departures from the proposal](axi_read_testplan.md#departures-from-the-proposal), "R8 has no BFM check").
- The UVM rows run on Xcelium only. VCS failed in the common elaboration of `axiReadRelay`'s model snapshot, with the cause not found ([test plan, UVM rows](axi_read_testplan.md#uvm-rows)).
- The bench has no `random` UVM row in `both`, because its model relay is shallower than its RTL relay and the run raises `A2C_MODEL_THROTTLE` ([test plan, Departures from the proposal](axi_read_testplan.md#departures-from-the-proposal)).
