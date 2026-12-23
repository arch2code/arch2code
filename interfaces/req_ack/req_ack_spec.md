# req_ack interface

`req_ack` carries a request of type `data_t` from a source to a destination and an answer of type `rdata_t` back. The destination raises `ack` with `rdata`, and the transfer happens on a rising edge where `req` and `ack` are both high. One request is in flight at a time. The reference destination registers `ack`, which gives one request and answer every two clocks. Choose it for a command whose result the source needs, such as a lookup, a read or a completion code. Choose `push_ack` when nothing comes back, `pop_ack` when the source sends no request data and only pulls the next item, and `axi_read` when the source needs several reads outstanding.

## Signals

| Signal | Driven by | Type or width | Meaning |
| :--- | :--- | :--- | :--- |
| `req` | src | 1 bit | The source has a request on `data`. |
| `data` | src | `data_t`, the width of the bound structure | The request payload. It is defined only while `req` is high. |
| `ack` | dst | 1 bit | The destination answers the request. The request and answer transfer at the next rising edge. |
| `rdata` | dst | `rdata_t`, the width of the bound structure | The answer. It is defined only while `ack` is high. |

The modports, from [req_ack_if.sv](req_ack_if.sv). [req_ack_if.yaml](req_ack_if.yaml) lists the same directions under `modports:`.

```systemverilog
modport src  (output req, data, input ack, rdata);
modport dst  (input req, data, output ack, rdata);
```

## Block diagram

```mermaid
flowchart LR
    src[src block] -- req --> dst[dst block]
    src -- data --> dst
    dst -- ack --> src
    dst -- rdata --> src
```

## Protocol

1. A request and its answer transfer on each rising edge where `req` and `ack` are both high.
2. The source raises `req` without waiting for `ack`. It holds `req` and `data` unchanged until the transfer.
3. `rdata` is valid while `ack` is high, and it answers the request on the pins in that cycle.
4. `req` still high in the cycle after a transfer is a new request.
5. `ack` is high only while `req` is high, once per request. An `ack` the destination holds into the cycle after a transfer completes the new request, and its `rdata` must answer that new request.
6. The reference destination registers `ack`. Its `ack` rises in the cycle after `req` and drops for a cycle after each transfer, so the port moves one request every two clocks.
7. An `ack` in the request's first cycle is legal and gives one request per clock. It needs a combinational path from `req` to `ack` and to `rdata`.
8. The source never derives `req` combinationally from `ack`.
9. `ack` and `rdata` never depend combinationally on an input of another port.
10. In reset `req` is low.

Each diagram shows one value per clock. A registered signal changes just after the rising edge that starts its cycle. `^` marks each edge that transfers a request and its answer.

A single request into a destination with a registered `ack`. `R0` answers `Q0` on edge 3.

```text
edge      0     1     2     3     4     5     6
clk     __/--\__/--\__/--\__/--\__/--\__/--\__
req     ________/-----------\_________________
data    xxxxxxxx|Q0         |xxxxxxxxxxxxxxxxx
ack     ______________/-----\_________________
rdata   xxxxxxxxxxxxxx|R0   |xxxxxxxxxxxxxxxxx
transfer                    ^
```

Back-to-back requests at full rate. The destination answers in the request's own cycle.

```text
edge      0     1     2     3     4     5     6
clk     __/--\__/--\__/--\__/--\__/--\__/--\__
req     ________/-----------------\___________
data    xxxxxxxx|Q0   |Q1   |Q2   |xxxxxxxxxxx
ack     ________/-----------------\___________
rdata   xxxxxxxx|R0   |R1   |R2   |xxxxxxxxxxx
transfer              ^     ^     ^
```

Back-to-back requests at the reference rate. The source holds `req` high, and the registered `ack` drops for a cycle after each transfer.

```text
edge      0     1     2     3     4     5     6     7
clk     __/--\__/--\__/--\__/--\__/--\__/--\__/--\__
req     ________/-----------------------\___________
data    xxxxxxxx|Q0         |Q1         |xxxxxxxxxxx
ack     ______________/-----\_____/-----\___________
rdata   xxxxxxxxxxxxxx|R0   |xxxxx|R1   |xxxxxxxxxxx
transfer                    ^           ^
```

A destination that needs three clocks to compute the answer. `req` and `Q0` hold until edge 5.

```text
edge      0     1     2     3     4     5     6     7
clk     __/--\__/--\__/--\__/--\__/--\__/--\__/--\__
req     ________/-----------------------\___________
data    xxxxxxxx|Q0                     |xxxxxxxxxxx
ack     __________________________/-----\___________
rdata   xxxxxxxxxxxxxxxxxxxxxxxxxx|R0   |xxxxxxxxxxx
transfer                                ^
```

## Declaring it in YAML

[req_ack_if.yaml](req_ack_if.yaml) declares two parameters, `data_t` and `rdata_t`, both of `datatype: struct`. The `interfaces:` entry binds both. From `examples/helloWorld/arch/yaml/helloWorld_tb.yaml`:

```yaml
  test_req_ack:
    interfaceType: req_ack
    desc: "Req Ack Test interface"
    structures:
      - {structure: data_st, structureType: data_t}
      - {structure: data_st, structureType: rdata_t}
```

The connection, from the same file:

```yaml
  - {interface: test_req_ack,  src: uProducer, dst: uConsumer }
```

req_ack has no type-specific keys. Backpressure is always on and not overridable, so `make db` rejects `backpressure:` on a `req_ack` entry or port. The type lists no `multicycle_types`.

## SystemC model API

The generated base class declares each port: `req_ack_out< data_t, rdata_t >` on the source and `req_ack_in< data_t, rdata_t >` on the destination. Call a port through `->`. The channel is [req_ack_channel.h](req_ack_channel.h).

Source side, `req_ack_out`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `req(r, a)` | the destination calls `ack(a)` | `a` receives the answer. Against RTL through a dst BFM it returns at a sample point of the clock whose closing edge has `req` and `ack` high, with that clock's `rdata`. Under `--delay` it waits out the delay before it raises the request. |
| `reqNonBlocking(r)` | does not block | Raises the request and returns. For the Tandem tee only. Models do not call it. |
| `waitAck(a)` | the `ack()` of the request `reqNonBlocking()` raised | Pairs with `reqNonBlocking()`. |

Destination side, `req_ack_in`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `reqReceive(r)` | a request is pending | Copies the request. The source stays blocked until `ack()`. |
| `ack(a)` | only a `--delay`, if one is set | Sends the answer and completes the request. Under `--delay` it waits out the delay first, except when a dst BFM calls it for the RTL, which has already acked. |
| `isActive()`, `isNotActive()` | does not block | Whether a request waits for its `ack()`. |
| `setExternalEvent(&ev)` | does not block | Replaces the channel's own event with `ev`, so one thread can service several ports. Each request notifies `ev`. |

A source and a destination, from `examples/helloWorld/model/producer.cppm` and `consumer.cppm`:

```cpp
    test_req_ack->req(reqData, ackData);
```

```cpp
    test_req_ack->reqReceive(reqData);
    ackData = reqData;
    test_req_ack->ack(ackData);
```

A model source facing RTL. The dst BFM shows the request on the pins and completes `req()` with the RTL's answer once the transfer is certain:

```mermaid
sequenceDiagram
    participant M as Model source thread
    participant C as req_ack_channel
    participant B as req_ack_dst_bfm
    participant P as RTL pins
    M->>C: req q
    B->>C: reqReceive
    C-->>B: q
    B->>P: req high and data q at the drive point
    P->>B: ack high and rdata r at a sample point
    B->>C: ack r
    C-->>M: req returns r
    Note over P: the next rising edge transfers q and r
```

A model destination facing RTL. The src BFM passes the request into the model at the offer point and drives the model's answer:

```mermaid
sequenceDiagram
    participant P as RTL pins
    participant B as req_ack_src_bfm
    participant C as req_ack_channel
    participant M as Model destination thread
    P->>B: req high and data q
    Note over B: offer point of the first clock
    B->>C: req q
    C-->>M: reqReceive returns q
    M->>C: ack r
    C-->>B: req returns r
    B->>P: ack high and rdata r
    Note over P: the next rising edge transfers q and r
```

Timing class and delays:

- `timing: elastic`. A handshake paces each request.
- Backpressure is always on (`backpressure: { default: true, overridable: false }`). The channel takes no backpressure argument.
- `--delay` delays `req()`, before the request, and `ack()`, before the answer, each with a delay of its own. Behind a dst BFM the RTL acks before the BFM calls `ack()`, so that call ignores the delay and the run logs `setTimed(...) ignored: the RTL completes before this call` once for the channel. The model's `req()` still returns at the sample point.
- A model that answers in zero time against a src BFM completes one request per clock. `req_ack_dst_bfm` drives the model's next request in the clock after the previous handshake edge, so it also moves one request per clock against a same-cycle `ack`. The ack BFMs log no clock-paced notice.

One thread sends requests at a time. A second concurrent `req()` fails `multiple threads driving interface`. `setMultiDriver()` on the port gives the channel a mutex lock that serialises several requesting threads.

## RTL usage

A source port is `req_ack_if.src` and a destination port is `req_ack_if.dst`. The generator declares both inside the generated region, so hand-written logic goes after `// GENERATED_CODE_END`.

No base example has a `req_ack` block that follows every rule below. The registered-ack destination from [rtl-interfaces](../../rules/skills/rtl-interfaces.md) section 4, with an answer added, is the pattern to follow. `canTake` is high when the block can answer, and `answer()` stands for the block's own logic:

```systemverilog
`DFF_INST(logic, cmdAck)
always_comb begin
    n_cmdAck = cmd.req && !cmdAck && canTake;
end
assign cmd.ack   = cmdAck;
assign cmd.rdata = answer(cmd.data);
// the request and its answer transfer in a cycle where cmd.req && cmd.ack
```

A source in the same pattern holds `req` and `data` from state, and advances only on a transfer:

```systemverilog
assign cmd.req  = pending;
assign cmd.data = request;
always_comb begin
    n_pending = pending;
    if (cmd.req && cmd.ack) begin
        n_pending = 1'b0;   // cmd.rdata answers this request here
    end
end
```

Rules the RTL follows:

- The source holds `req` and `data` until the transfer, and never derives `req` combinationally from `ack`.
- Register `ack`. The block decides `canTake` a clock before the take, so it must still hold at the take edge.
- `rdata` answers the request on the pins in the cycle `ack` is high. An `ack` held into the next cycle answers the next request, so its `rdata` must change with it.
- `ack` and `rdata` never follow another port's input in the same clock. The dst BFM fails a run whose `ack` falls after its sample point with `HDL lowered ready after the sample point where the model's call completed`, and a run whose `rdata` changes there with `HDL changed read data after the sample point where the model received it`.
- `ack` is high only while `req` is high.
- `data` may be anything while `req` is low, and `rdata` while `ack` is low. The X/Z checker tests each only while it is qualified.
- No pin changes between the falling edge and the next rising edge. Drive outputs from flops on the rising edge, or combinationally from inputs that themselves meet this rule.
- Hold `req` low in reset.

## Reset

- In reset `req` is low.
- `req_ack_src_bfm` takes no request while `rst_n` is low. A reset during the model's call abandons the request: the call completes, the BFM drives no `ack` or `rdata` for it, and it takes the HDL's next request afresh.
- `req_ack_dst_bfm` drives nothing until the first rising edge out of reset. When a later reset asserts, the BFM drives `req` to 0 in the same timestep and leaves `data` as it is, as its idle state does. It keeps the outstanding request and drives it again one step after the first rising edge out of reset, the same way it drives a `req()` the model makes in reset. The HDL acks that request once, in order. A call that completed at the sample point just before the reset has already returned to the model with its `rdata`. The HDL acks the request again after the reset, and the BFM ignores that second `rdata`.
- The model and its channels have no mid-run reset. The model sees the abandoned request and then each request the HDL raises after the reset.
- The UVM `A2C_SRC` driver drops `req` until reset release.
- `unittest/test_req_ack_reset_probe.py` covers these cases. See Q7 and the "BFM defects" section of the [test plan](req_ack_testplan.md).

## Multicycle transfers

Not applicable: [req_ack_if.yaml](req_ack_if.yaml) lists `multicycle_types: []`. Each transfer moves one `data_t` and one `rdata_t`. `make db` warns on a `multiCycleMode` on a `req_ack` interface and ignores it, because the type lists no modes and generation passes none to its channel.

## Verification support

- UVM agent: yes, [req_ack_uvm_pkg.sv](req_ack_uvm_pkg.sv). The `A2C_SRC` role sends one sequence item at a time into a DUT `dst` port and writes the `rdata` it gets back into the item before `item_done()`. The `A2C_DST` role is a data responder for a DUT `src` port. For each request it samples, it takes one item from `sqr`, running `req_ack_responder_seq` by default, and drives `ack` and the item's `rdata` after the item's `delay`. `req_ack_sequencer` feeds each request to the responder through `request_fifo`, so a responder can compute `rdata` from the request. Items have `data`, `rdata`, `gap` and `delay`. The monitor reports `A2C_HOLD` when a request drops or its data changes before `ack`, and `A2C_PROTO` for `ack` with no request. In paired mode `model_cmp` compares `rdata` on the `A2C_SRC` role and the request data on the `A2C_DST` role.
- X/Z checker: [req_ack_xcheck.sv](req_ack_xcheck.sv), module `req_ack_xcheck`. It checks `req` and `ack` on every clock, `data` while `req` is high and `rdata` while `ack` is high.
- BFM bench: `verif/bfmBench`, `+bench=req_ack`, with lanes of 1, 37 and 130 bits. The requirements Q1 to Q7 and the rows that prove them are in the [test plan](req_ack_testplan.md).
- Topologies: T0 runs models only. T1 puts the RTL sender behind src BFMs, T2 the RTL receiver behind dst BFMs, and T3 the RTL relay between both. T4 is RTL throughout and is the reference. T5 puts both BFMs face to face around a model relay.
- UVM rows: the relay block `reqAckRelay` is the DUT on Xcelium or VCS, in `model` and `rtl` DUT modes. The [test plan](req_ack_testplan.md), section "UVM rows", lists them.
- [SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md) sections 9.10 to 9.12 describe the agent, the BFM contract under UVM and paired mode.

## Limits and known issues

- No UVM agent gives a DUT requester a same-cycle `ack`. The responder's answer comes from the sequence once the monitor has sampled the request, so the earliest `ack` is the clock after the request. See [SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md) section 9.10, "The kinds of `A2C_DST` driver".
- An HDL that drops or changes a request inside the model's call fails the run, with `HDL dropped or changed a request between the edge the BFM took it and the edge it completed` at the first such break. Under UVM it is an `A2C_BFM_CONTRACT` `UVM_ERROR` instead, and UVM decides the run (`common/systemc/bfmContractCheck.h`, `bfmHeldRequest`). See Q3 in the [test plan](req_ack_testplan.md).
- No UVM row runs in `both`. The bench's model relay answers its input only once its output's answer has come back, so paired mode raises `A2C_MODEL_THROTTLE`. See "Departures from the proposal" in the [test plan](req_ack_testplan.md).
- There are no `rt` or `rt_fire` UVM rows, because the bench has no real-time rule for this type. See "Rows not built" in the [test plan](req_ack_testplan.md).
- The model has no mid-run reset. See Q7 in the [test plan](req_ack_testplan.md).
