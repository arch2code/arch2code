# pop_ack interface

`pop_ack` lets a source pull the next item from a destination. The source raises `pop`, and the destination answers with `ack` and one `rdata_t` item on `rdata`. The transfer happens on a rising edge where `pop` and `ack` are both high, and each pop takes exactly one item. The reference destination registers `ack`, which gives one item every two clocks. Choose it when the block that needs an item asks for it, such as a consumer taking the next entry from a queue another block holds. Choose `req_ack` when the source sends request data with its pop, and `rdy_vld` or `push_ack` when the producer should drive the transfer instead. Never send the item on a `status` link with a valid flag or count beside it.

## Signals

| Signal | Driven by | Type or width | Meaning |
| :--- | :--- | :--- | :--- |
| `pop` | src | 1 bit | The source asks for the next item. |
| `ack` | dst | 1 bit | The destination gives an item. The pop and the item transfer at the next rising edge. |
| `rdata` | dst | `rdata_t`, the width of the bound structure | The item. It is defined only while `ack` is high. |

The modports, from [pop_ack_if.sv](pop_ack_if.sv). [pop_ack_if.yaml](pop_ack_if.yaml) lists the same directions under `modports:`.

```systemverilog
modport src (output pop, input ack, rdata);
modport dst (input pop, output ack, rdata);
```

## Block diagram

```mermaid
flowchart LR
    src[src block] -- pop --> dst[dst block]
    dst -- ack --> src
    dst -- rdata --> src
```

## Protocol

1. A pop and its item transfer on each rising edge where `pop` and `ack` are both high.
2. The source raises `pop` without waiting for `ack`, and holds it until the transfer.
3. `rdata` is valid while `ack` is high, and it is the item for the pop on the pins in that cycle.
4. `pop` still high in the cycle after a transfer is a new pop.
5. `ack` is high only while `pop` is high, once per pop. An `ack` the destination holds into the cycle after a transfer completes the new pop, and its `rdata` must be the next item.
6. A destination with nothing to give holds `ack` low.
7. The reference destination registers `ack`. Its `ack` rises in the cycle after `pop` and drops for a cycle after each transfer, so the port moves one item every two clocks.
8. An `ack` in the pop's first cycle is legal and gives one item per clock. It needs a combinational path from `pop` to `ack` and to `rdata`.
9. The source never derives `pop` combinationally from `ack`.
10. `ack` and `rdata` never depend combinationally on an input of another port.
11. In reset `pop` is low.

Each diagram shows one value per clock. A registered signal changes just after the rising edge that starts its cycle. `^` marks each edge that transfers an item.

A single pop from a destination with a registered `ack`. `R0` moves on edge 3.

```text
edge      0     1     2     3     4     5     6
clk     __/--\__/--\__/--\__/--\__/--\__/--\__
pop     ________/-----------\_________________
ack     ______________/-----\_________________
rdata   xxxxxxxxxxxxxx|R0   |xxxxxxxxxxxxxxxxx
transfer                    ^
```

Back-to-back pops at full rate. The destination answers in the pop's own cycle.

```text
edge      0     1     2     3     4     5     6
clk     __/--\__/--\__/--\__/--\__/--\__/--\__
pop     ________/-----------------\___________
ack     ________/-----------------\___________
rdata   xxxxxxxx|R0   |R1   |R2   |xxxxxxxxxxx
transfer              ^     ^     ^
```

Back-to-back pops at the reference rate. The source holds `pop` high, and the registered `ack` drops for a cycle after each transfer.

```text
edge      0     1     2     3     4     5     6     7
clk     __/--\__/--\__/--\__/--\__/--\__/--\__/--\__
pop     ________/-----------------------\___________
ack     ______________/-----\_____/-----\___________
rdata   xxxxxxxxxxxxxx|R0   |xxxxx|R1   |xxxxxxxxxxx
transfer                    ^           ^
```

A destination with no item until its fourth cycle holds `ack` low. `pop` holds until edge 5.

```text
edge      0     1     2     3     4     5     6     7
clk     __/--\__/--\__/--\__/--\__/--\__/--\__/--\__
pop     ________/-----------------------\___________
ack     __________________________/-----\___________
rdata   xxxxxxxxxxxxxxxxxxxxxxxxxx|R0   |xxxxxxxxxxx
transfer                                ^
```

## Declaring it in YAML

[pop_ack_if.yaml](pop_ack_if.yaml) declares one parameter, `rdata_t`, of `datatype: struct`. The `interfaces:` entry binds it. From `examples/helloWorld/arch/yaml/helloWorld_tb.yaml`:

```yaml
  test_pop_ack:
    interfaceType: pop_ack
    desc: "Ready Ack Test interface"
    structures:
      - {structure: data_st, structureType: rdata_t}
```

The connection, from the same file. `src` is the block that pops:

```yaml
  - {interface: test_pop_ack,  src: uProducer, dst: uConsumer }
```

pop_ack has no type-specific keys. Backpressure is always on and not overridable, so `make db` rejects `backpressure:` on a `pop_ack` entry or port. The type lists no `multicycle_types`.

## SystemC model API

The generated base class declares each port: `pop_ack_out< rdata_t >` on the source and `pop_ack_in< rdata_t >` on the destination. Call a port through `->`. The channel is [pop_ack_channel.h](pop_ack_channel.h).

Source side, `pop_ack_out`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `pop(a)` | the destination calls `ack(a)` | `a` receives the item. Against RTL through a dst BFM it returns at a sample point of the clock whose closing edge has `pop` and `ack` high, with that clock's `rdata`. Under `--delay` it waits out the delay before it raises the pop. |
| `popNonBlocking()` | does not block | Raises the pop and returns. For the Tandem tee only. Models do not call it. |
| `waitAck(a)` | the `ack()` of the pop `popNonBlocking()` raised | Pairs with `popNonBlocking()`. |

Destination side, `pop_ack_in`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `popReceive()` | a pop is pending | Returns no value. The source stays blocked until `ack()`. |
| `ack(a)` | only a `--delay`, if one is set | Gives the item and completes the pop. Under `--delay` it waits out the delay first, except when a dst BFM calls it for the RTL, which has already acked. |
| `isActive()`, `isNotActive()` | does not block | Whether a pop waits for its `ack()`. |
| `setExternalEvent(&ev)` | does not block | Replaces the channel's own event with `ev`, so one thread can service several ports. Each pop notifies `ev`. |

A source and a destination, from `examples/helloWorld/model/producer.cppm` and `consumer.cppm`:

```cpp
    test_pop_ack->pop(ackData);
```

```cpp
    test_pop_ack->popReceive();
    ackData.b = 0;
    test_pop_ack->ack(ackData);
```

A model source facing RTL. The dst BFM shows the pop on the pins and completes `pop()` with the RTL's item once the transfer is certain:

```mermaid
sequenceDiagram
    participant M as Model source thread
    participant C as pop_ack_channel
    participant B as pop_ack_dst_bfm
    participant P as RTL pins
    M->>C: pop
    B->>C: popReceive
    B->>P: pop high at the drive point
    P->>B: ack high and rdata r at a sample point
    B->>C: ack r
    C-->>M: pop returns r
    Note over P: the next rising edge transfers r
```

A model destination facing RTL. The src BFM passes the pop into the model at the offer point and drives the model's item:

```mermaid
sequenceDiagram
    participant P as RTL pins
    participant B as pop_ack_src_bfm
    participant C as pop_ack_channel
    participant M as Model destination thread
    P->>B: pop high
    Note over B: offer point of the first clock
    B->>C: pop
    C-->>M: popReceive returns
    M->>C: ack r
    C-->>B: pop returns r
    B->>P: ack high and rdata r
    Note over P: the next rising edge transfers r
```

Timing class and delays:

- `timing: elastic`. A handshake paces each pop.
- Backpressure is always on (`backpressure: { default: true, overridable: false }`). The channel takes no backpressure argument.
- `--delay` delays `pop()`, before the pop, and `ack()`, before the item, each with a delay of its own. Behind a dst BFM the RTL acks before the BFM calls `ack()`, so that call ignores the delay and the run logs `setTimed(...) ignored: the RTL completes before this call` once for the channel. The model's `pop()` still returns at the sample point.
- A model that answers in zero time against a src BFM gives one item per clock. `pop_ack_dst_bfm` drives the model's next pop in the clock after the previous handshake edge, so it also moves one item per clock against a same-cycle `ack`. The ack BFMs log no clock-paced notice.

One thread pops a port. A second concurrent `pop()` fails `multiple threads driving interface, did you set multiwrite?`, and `setMultiDriver()` fails `multiple drivers on <name> pop_ack interface is invalid`.

## RTL usage

A source port is `pop_ack_if.src` and a destination port is `pop_ack_if.dst`. The generator declares both inside the generated region, so hand-written logic goes after `// GENERATED_CODE_END`.

No base example has a `pop_ack` block that drives its pins. The registered-ack destination from [rtl-interfaces](../../rules/skills/rtl-interfaces.md) section 4, with the item added, is the pattern to follow. `haveItem` is high when the block holds an item, and `head` is that item:

```systemverilog
`DFF_INST(logic, itemAck)
always_comb begin
    n_itemAck = next.pop && !itemAck && haveItem;
end
assign next.ack   = itemAck;
assign next.rdata = head;
// the item leaves in a cycle where next.pop && next.ack
```

A source in the same pattern holds `pop` from state, and takes the item on a transfer:

```systemverilog
assign next.pop = wantItem;
always_comb begin
    n_item = item;
    if (next.pop && next.ack) begin
        n_item = next.rdata;
    end
end
```

Rules the RTL follows:

- The source holds `pop` until the transfer, and never derives `pop` combinationally from `ack`.
- Register `ack`. The block decides `haveItem` a clock before the take, so it must still hold at the take edge.
- `rdata` is the item for the pop on the pins in the cycle `ack` is high. An `ack` held into the next cycle gives the next item, so its `rdata` must change with it.
- `ack` and `rdata` never follow another port's input in the same clock. The dst BFM fails a run whose `ack` falls after its sample point with `HDL lowered ready after the sample point where the model's call completed`, and a run whose `rdata` changes there with `HDL changed read data after the sample point where the model received it`.
- `ack` is high only while `pop` is high.
- `rdata` may be anything while `ack` is low. The X/Z checker tests it only while `ack` is high.
- No pin changes between the falling edge and the next rising edge. Drive outputs from flops on the rising edge, or combinationally from inputs that themselves meet this rule.
- Hold `pop` low in reset.

## Reset

- In reset `pop` is low.
- `pop_ack_src_bfm` takes no pop while `rst_n` is low. A reset during the model's call abandons the pop: the call completes, the BFM drives no `ack` or `rdata` for it, and it takes the HDL's next pop afresh.
- `pop_ack_dst_bfm` drives nothing until the first rising edge out of reset. When a later reset asserts, the BFM drives `pop` to 0 in the same timestep. It keeps the outstanding pop and drives it again one step after the first rising edge out of reset, the same way it drives a `pop()` the model makes in reset. The HDL acks that pop once, in order. A call that completed at the sample point just before the reset has already returned to the model with its `rdata`. The HDL acks the pop again after the reset, and the BFM ignores that second `rdata`.
- The model and its channels have no mid-run reset.
- The UVM `A2C_SRC` driver drops `pop` until reset release.
- `unittest/test_pop_ack_reset_probe.py` covers these cases. See O7 and the "BFM defects" section of the [test plan](pop_ack_testplan.md).

## Multicycle transfers

Not applicable: [pop_ack_if.yaml](pop_ack_if.yaml) lists `multicycle_types: []`. Each pop moves one `rdata_t`. `make db` warns on a `multiCycleMode` on a `pop_ack` interface and ignores it, because the type lists no modes and generation passes none to its channel.

## Verification support

- UVM agent: yes, [pop_ack_uvm_pkg.sv](pop_ack_uvm_pkg.sv). The `A2C_SRC` role pops once per sequence item into a DUT `dst` port and writes the `rdata` it gets back into the item before `item_done()`. The `A2C_DST` role is a data responder for a DUT `src` port. For each pop it samples, it takes one item from `sqr`, running `pop_ack_responder_seq` by default, and drives `ack` and the item's `rdata` after the item's `delay`. The monitor reports `A2C_HOLD` when `pop` drops before `ack`, and `A2C_PROTO` for `ack` with no pop. In paired mode `model_cmp` compares `rdata` on the `A2C_SRC` role and the count of pops on the `A2C_DST` role.
- X/Z checker: [pop_ack_xcheck.sv](pop_ack_xcheck.sv), module `pop_ack_xcheck`. It checks `pop` and `ack` on every clock and `rdata` while `ack` is high.
- BFM bench: `verif/bfmBench`, `+bench=pop_ack`, with items of 1, 37 and 130 bits. The receiver answers pop k with payload k, and every sender checks each answer. The RTL relay is a two-entry prefetch stage. The requirements O1 to O7 and the rows that prove them are in the [test plan](pop_ack_testplan.md).
- Topologies: T0 runs models only. T1 puts the RTL sender behind src BFMs, T2 the RTL receiver behind dst BFMs, and T3 the RTL relay between both. T4 is RTL throughout and is the reference. T5 puts both BFMs face to face around a model relay.
- UVM rows: the relay block `popAckRelay` is the DUT on Xcelium or VCS. `smoke`, `fail`, `sb_fault` and `model_mismatch` run in `both` as well as `model` and `rtl`. The [test plan](pop_ack_testplan.md), section "UVM rows", lists them.
- [SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md) sections 9.10 to 9.12 describe the agent, the BFM contract under UVM and paired mode.

## Limits and known issues

- No UVM agent gives a DUT source a same-cycle `ack`. The responder's answer comes from the sequence once the monitor has sampled the pop, so the earliest `ack` is the clock after the pop. See [SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md) section 9.10, "The kinds of `A2C_DST` driver".
- An HDL that drops `pop` inside the model's call fails the run, with `HDL dropped or changed a request between the edge the BFM took it and the edge it completed` at the first such break. Under UVM it is an `A2C_BFM_CONTRACT` `UVM_ERROR` instead, and UVM decides the run (`common/systemc/bfmContractCheck.h`, `bfmHeldRequest`). See O3 in the [test plan](pop_ack_testplan.md).
- The UVM `random` row does not run in `both`. The RTL relay pops ahead and the model relay does not, so paired mode raises `A2C_MODEL_THROTTLE`. See "Departures from the proposal" in the [test plan](pop_ack_testplan.md).
- There are no `rt` or `rt_fire` UVM rows. See "Rows not built" in the [test plan](pop_ack_testplan.md).
- PO2 and `g18_pair` run with `+no_rate`, so they check payloads and order but not clocks. See "Departures from the proposal" in the [test plan](pop_ack_testplan.md).
- The model has no mid-run reset. See O7 in the [test plan](pop_ack_testplan.md).
