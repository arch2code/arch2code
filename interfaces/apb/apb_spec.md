# apb interface

`apb` carries one AMBA APB3 transfer at a time from a requester, the `src` end, to a completer, the `dst` end: an address, a direction, write data, and a response of `prdata` and `pslverr`. Each transfer takes a setup clock and at least one access clock, so the bus moves at most one transfer every 2 clocks. It is an address bus, so a generated `apbDecode` router can decode it and it can be a block's register bus. Choose it for register and control access. Choose `ahb` when the bus must move one transfer per clock or carry bursts, `axi_read` and `axi_write` when several transfers must be outstanding, and `req_ack` for a command and response between two blocks that needs no address decode.

## Signals

| Signal | Driven by | Type or width | Meaning |
| :--- | :--- | :--- | :--- |
| `paddr` | src | `addr_t` | Byte address of the transfer |
| `psel` | src | 1 | Selects the completer, high from the setup clock to the edge that completes the transfer |
| `penable` | src | 1 | High in the access clocks, low in the setup clock |
| `pwrite` | src | 1 | 1 for a write, 0 for a read |
| `pwdata` | src | `data_t` | Write data, meaningful while `psel && pwrite` |
| `pready` | dst | 1 | Completes the access phase at a rising edge where it is high |
| `prdata` | dst | `data_t` | Read data, valid with `pready` on a read |
| `pslverr` | dst | 1 | Error response, valid with `pready` on a read or a write |

`apb_if.sv` declares two modports:

- `src`: outputs `paddr`, `psel`, `penable`, `pwrite`, `pwdata`; inputs `pready`, `prdata`, `pslverr`.
- `dst`: the same signals with the directions reversed.

## Block diagram

```mermaid
flowchart LR
    src[Requester src] -->|paddr psel penable pwrite pwdata| dst[Completer dst]
    dst -->|pready prdata pslverr| src
```

## Protocol

1. A transfer starts with a setup clock: `psel` high, `penable` low, with `paddr`, `pwrite` and, on a write, `pwdata` set.
2. The next clock starts the access phase: `penable` rises and `psel` stays high.
3. The completer holds `pready` low for each wait state. The transfer completes at the first rising edge of the access phase where `pready` is high.
4. `paddr`, `pwrite` and `pwdata` hold from the setup clock to that edge.
5. `prdata` on a read, and `pslverr` on either direction, are valid at that edge and answer that transfer.
6. The next setup clock may follow the completing edge at once, so the bus moves one transfer every 2 clocks with no wait states.

`apb_testplan.md` requirements P1 and P2 give the source of each rule, ARM IHI 0024.

```text
cycle    0     1     2     3     4
clk      /--\__/--\__/--\__/--\__/--\__/
psel     ______/-----------\___________
penable  ____________/-----\___________
pwrite   ______/-----------\___________
paddr    ......XA0=========X...........
pwdata   ......XD0=========X...........
pready   ____________/-----\___________
pslverr  ______________________________
xfer                       ^
```

Back-to-back reads at full rate, one transfer every 2 clocks:

```text
cycle    0     1     2     3     4     5     6     7
clk      /--\__/--\__/--\__/--\__/--\__/--\__/--\__/--\__/
psel     ______/-----------------------------------\_____
penable  ____________/-----\_____/-----\_____/-----\_____
pwrite   ________________________________________________
paddr    ......XA0=========XA1=========XA2=========X.....
pready   ____________/-----\_____/-----\_____/-----\_____
prdata   ............XR0===X.....XR1===X.....XR2===X.....
xfer                       ^           ^           ^
```

A read with two wait states:

```text
cycle    0     1     2     3     4     5
clk      /--\__/--\__/--\__/--\__/--\__/--\__/
psel     ______/-----------------------\_____
penable  ____________/-----------------\_____
pwrite   ____________________________________
paddr    ......XA0=====================X.....
pready   ________________________/-----\_____
prdata   ........................XR0===X.....
xfer                                   ^
```

An error response on a write:

```text
cycle    0     1     2     3     4
clk      /--\__/--\__/--\__/--\__/--\__/
psel     ______/-----------\___________
penable  ____________/-----\___________
pwrite   ______/-----------\___________
paddr    ......XA0=========X...........
pwdata   ......XD0=========X...........
pready   ____________/-----\___________
pslverr  ____________/-----\___________
xfer                       ^
```

APB has no bursts. Not applicable: a burst diagram.

## Declaring it in YAML

`apb_if.yaml` declares two required parameters, both `datatype: struct`:

- `addr_t`, the structure that types `paddr`.
- `data_t`, the structure that types `pwdata` and `prdata`.

A real `interfaces:` entry, from `examples/apbDecode/arch/yaml/apbDecode.yaml`:

```yaml
interfaces:
  apbReg:
    desc: "CPU access to SoC registers in the design"
    interfaceType: apb
    structures:
      - {structure: apbAddrSt, structureType: addr_t}
      - {structure: apbDataSt, structureType: data_t}
```

Its `connections:` row and the connection map that carries the bus into the router:

```yaml
connections:
  - {interface: apbReg,    src: uCPU,                             dst: uSomeRapper}

connectionMaps:
  - {interface: apbReg,  block: someRapper,                     direction: dst, instance: uAPBDecode,  instancePort: apbReg}
```

Per-type options:

- Register bus. The definition sets `addressBus: true` and `svRegBusFrontEnd: apb`, so an `apb` port can be an `addressBlock:` router's `upstreamPort` and `registerDecoderPort`, as `uAPBDecode` is in `apbDecode`, and a leaf's `registerPorts:` row. [`design-register-decode`](../../rules/skills/design-register-decode.md) covers the decode hierarchy.
- Backpressure. `backpressure: { default: true, overridable: false }`. `make db` rejects a `backpressure:` key on an `apb` interface or port (`_validateBackpressureOverride` in `pysrc/processYaml.py`).
- Multicycle. The type lists no `multicycle_types`, so `make db` warns on a `multiCycleMode` on an `apb` interface and ignores it, because generation passes none to its channel.

## SystemC model API

The src port is `apb_out<R, D>` and the dst port `apb_in<R, D>`, where `R` and `D` are the bound `addr_t` and `data_t` structures. The channel is `apb_channel`, built on `regBusChannel` in `common/systemc/regBusChannel.h`, and holds one transfer at a time.

Requester side, `apb_out`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `request(isWrite, addr, data)` on a read | the completer calls `complete()` | `data` returns the read data |
| `request(true, addr, data)` on a write | the previous request is taken | The write is posted. It returns at once, and the next `request()` blocks until the completer's `reqReceive()` takes this one. Any `complete()` the completer issues for it is ignored |
| `requestWithResponse(isWrite, addr, data)` | the completer calls `complete()`, for a read or a write | Returns `pslverr`; `data` returns the read data |
| `requestNonBlocking`, `waitComplete`, `requestNonBlockingWithResponse`, `waitCompleteWithResponse` | | For the tandem tee only |
| `waitTransferEnd()` | every request issued so far has ended its transfer; returns at once if none is open | Behind `apb_dst_bfm` a transfer ends once it has left the pins, one step after the edge that takes it, which is after the call returned at its sample point. Between two models it ends at `complete()`, or when the completer takes a posted write. A requester that resets or powers down its completer as soon as a call returns waits here first |
| `transferEndEvent()`, `transfersEnded()` | | The event is notified one delta after each transfer end; the count is the ends so far |

Completer side, `apb_in`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `reqReceive(isWrite, addr, data)` | a request is pending | `data` carries the write data |
| `complete(data, slverr)` | returns at once, except that under `--delay` a read's completion takes the delay | `data` is the read data. Required for a read and for a write from `requestWithResponse()`. Harmless for a posted write |
| `receivedWantsResponse()` | | True when the last request came from `requestWithResponse()` |
| `isActive()`, `isNotActive()`, `setExternalEvent(ev)` | | Whether a request is pending, and a shared event for a thread that serves several ports |
| `holdTransferEnd()`, `transferEnd()` | | For a completer that keeps a transfer on pins after `complete()`, such as `apb_dst_bfm` or `apb_port_thunker`: it holds the end once, then reports each end in the order it took the transfers. A model completer calls neither |

Behind `apb_src_bfm` the BFM calls `requestWithResponse()` for reads and writes, so a model completer calls `complete()` on every request. The completer in `verif/bfmBench/model/apbLanes.h` does:

```cpp
in->reqReceive(isWrite, a, d);
// ...
in->complete(r, err);
```

A requester that needs the response on a write calls `requestWithResponse()`, as the bench sender does:

```cpp
const bool slverr = out_->requestWithResponse(isWrite, a, d);
```

On a register bus port the generator writes the handler thread. Never add a thread on that port.

```mermaid
sequenceDiagram
    participant M as Model requester
    participant C as apb channel
    participant B as apb_dst_bfm
    participant P as Pins
    M->>C: requestWithResponse
    C->>B: offered request
    B->>P: setup clock psel high
    B->>P: access clock penable high
    P->>B: pready high at sample point
    B->>C: reqReceive then complete
    C->>M: returns pslverr and read data
    P->>P: closing edge completes the transfer
```

Timing class: `elastic`. Backpressure: on by default and not overridable, so the completer can always stall the requester. `--delay` applies to every `apb` channel. Behind `apb_src_bfm` the delay falls on the model's answer, which the pins show as wait states. Behind `apb_dst_bfm` the delay runs in a thread of the BFM's own, so the request still leaves the pins at the completing edge ([SIMULATOR_INTEGRATION section 9.11](../../specs/SIMULATOR_INTEGRATION.md)).

The BFMs time each transfer this way:

- `apb_src_bfm` takes the transfer at the rising edge that samples its setup clock and calls the model completer there. An answer given while the clock is high goes on `pready` at once, so a model that answers in zero time completes the transfer in its first access clock.
- `apb_dst_bfm` shows the model's request on the pins and completes the model's call at a sample point of the clock whose closing edge completes the transfer. A posted write holds the model's next `request()` until that sample point. One step after that edge the BFM takes the transfer off the pins and reports its end, which `waitTransferEnd()` waits for. `apb_port_thunker` passes the end through to the requester on its other side; `regBusDecode` does not, so a requester behind a decoder sees the end at the decoder's `complete()`.

## RTL usage

Modports: `apb_if.src` on the requester, `apb_if.dst` on the completer. The generated `apbDecode` router and register handler are the usual completers, built from `templates/systemVerilog/regBus/apb.py`. A hand-written completer, trimmed from `apbRcvLane` in `verif/bfmBench/rtl/apbLanes.sv`, where `allowedNow` is the lane's stall pattern:

```systemverilog
always_comb begin
    access  = psel && penable;
    pready  = access && allowedNow;
    pslverr = access && isErr;
    prdata  = (access && !pwrite && !isErr) ? mem[word] : '0;
end
assign xfer = rst_n && access && pready;
```

A requester, trimmed from `apbSndLane` in the same file. `offered` is high while the lane has a transfer to send, and `inAccess` is a flop set after the setup clock:

```systemverilog
always_comb begin
    psel    = offered;
    penable = offered && inAccess;
    pwrite  = offered && !idx[0];
    paddr   = offered ? AW'(apbAddrOf(STREAM, pair, AW)) : '0;
    pwdata  = (offered && !idx[0]) ? wdata : '0;
end
assign xfer = rst_n && psel && penable && pready;
```

The bench lanes take flat signals. Their top modules declare the ports as `apb_if.dst inA` and `apb_if.src outA` and connect `inA.psel`, `inA.pready` and the rest.

Rules:

- The requester holds `psel`, `paddr`, `pwrite` and `pwdata` from the setup clock to the completing edge, and raises `penable` only in the clock after a setup clock.
- `pready`, `prdata` and `pslverr` may follow the same port's `psel` and `penable` combinationally, as the completer above does.
- `pready`, `prdata` and `pslverr` must not depend combinationally on any input of another port. A BFM completes the model's call at a sample point before the edge, and a ready or read data that changes after that point fails the run ([`rtl-interfaces`](../../rules/skills/rtl-interfaces.md) section 5).
- Change outputs only between a rising edge and the next falling edge. The UVM monitors and the BFMs sample before the rising edge.

## Reset

- Requester RTL holds `psel` low in reset. The bench's R8 assertions check this.
- `apb_dst_bfm` puts a request the model makes in reset, the boot reset or a later one, on the pins one step after the first rising edge out of it. When a later reset asserts during a transfer, the BFM drives `psel`, `penable`, `paddr`, `pwrite` and `pwdata` to 0 in the same timestep. It keeps the transfer and starts it again from its setup phase one step after the first rising edge out of reset, and the HDL completes it once. A call that completed at the sample point just before the reset has already returned to the model, so the BFM runs that transfer again after the reset and ignores the HDL's second answer, its `prdata` included.
- `apb_src_bfm` takes a transfer only at an edge out of reset. A reset abandons the transfer the model is serving: the model's call completes, the HDL gets no `pready` for it, and the BFM takes the HDL's next transfer afresh, from its access phase if the setup clock passed during the call.

`apb_testplan.md` requirement P6 and `unittest/test_apb_reset_probe.py` cover these cases.

## Multicycle transfers

Not applicable: `apb_if.yaml` lists no `multicycle_types`, and APB has no bursts.

## Verification support

- UVM agent: yes, `apb_uvm_pkg.sv`. The `A2C_SRC` role is `apb_master_driver`, the AMBA 5 Requester, one transfer per item. The `A2C_DST` role is `apb_slave_driver`, the Completer, memory-backed with knobs `max_wait` and `error_ranges`, and no sequencer. `apb_reg_adapter` drives the register model. In paired mode `model_cmp` compares `write`, `addr`, `data` and `slverr` in order.
- X/Z checker: `apb_xcheck`. It always checks `psel`, `penable` and `pready`, checks `paddr` and `pwrite` while `psel`, `pwdata` while `psel && pwrite`, and `pslverr`, and `prdata` on a read, in the completing clock.
- bfmBench: [test plan](apb_testplan.md). Two lanes, one with an 8-bit address and 32-bit data and one with a 12-bit address and 37-bit data, under `/hdl_tests/apb/` and `/model_tests/apb/` in `verif/bfmBench/rundir/regr_bfmBench.json`.
- Topologies: T0 to T5, from all-model to every bench block as RTL, as the test plan's topology table lists.
- UVM loopback: `common/systemVerilog/uvm/loopback/apb_lb_tests.svh`.

## Limits and known issues

- An RTL requester that drops a transfer while `apb_src_bfm` waits for the model, and then starts a new setup clock, hangs the run. The BFM misses that setup clock, and the `pready` it drives for the held call lands on the setup clock, where APB ignores it. [SIMULATOR_INTEGRATION section 9.11](../../specs/SIMULATOR_INTEGRATION.md), the `apb` src row, and AP10 in the [test plan](apb_testplan.md).
- The UVM slave serves whole bytes only. With a `data_t` that is not a whole number of bytes it stops in `build_phase` with `A2C_CFG`. For that reason the bfmBench has no `apb` UVM row: its lane B carries 37-bit data. [Test plan, UVM rows](apb_testplan.md#uvm-rows).
- The UVM item's `addr` and `data` fields are 32 bits wide (`apb_item` in `apb_uvm_pkg.sv`).
- No BFM checks that the requester holds `psel` low in reset. Only RTL assertions see it. [Test plan, Departures from the proposal](apb_testplan.md#departures-from-the-proposal).
