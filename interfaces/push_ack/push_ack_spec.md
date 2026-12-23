# push_ack interface

`push_ack` carries one `data_t` value per transfer from a source to a destination, and the destination acknowledges each one. A transfer happens on a rising edge where `push` and `ack` are both high. The reference destination registers `ack`, which gives one transfer every two clocks. Choose it to send a command, event or item whose receipt the sender must know about. Choose `rdy_vld` when the link must move a beat every clock, `req_ack` when the source needs data back, and `notify_ack` when the event carries no payload.

## Signals

| Signal | Driven by | Type or width | Meaning |
| :--- | :--- | :--- | :--- |
| `push` | src | 1 bit | The source has a request on `data`. |
| `data` | src | `data_t`, the width of the bound structure | The payload. It is defined only while `push` is high. |
| `ack` | dst | 1 bit | The destination takes the request at the next rising edge. |

The modports, from [push_ack_if.sv](push_ack_if.sv). [push_ack_if.yaml](push_ack_if.yaml) lists the same directions under `modports:`.

```systemverilog
modport src (output push, data, input ack);
modport dst (input push, data, output ack);
```

## Block diagram

```mermaid
flowchart LR
    src[src block] -- push --> dst[dst block]
    src -- data --> dst
    dst -- ack --> src
```

## Protocol

1. A request transfers on each rising edge where `push` and `ack` are both high.
2. The source raises `push` without waiting for `ack`. It holds `push` and `data` unchanged until the transfer.
3. `push` still high in the cycle after a transfer is a new request.
4. `ack` is high only while `push` is high, once per request. An `ack` the destination holds into the cycle after a transfer completes the new request.
5. The reference destination registers `ack`. Its `ack` rises in the cycle after `push` and drops for a cycle after each transfer, so the port moves one transfer every two clocks.
6. An `ack` in the request's first cycle is legal and gives one transfer per clock. It needs a combinational path from `push` to `ack`.
7. The source never derives `push` combinationally from `ack`. With a same-cycle `ack` that would close a loop.
8. `ack` never depends combinationally on an input of another port.
9. In reset `push` is low.

Each diagram shows one value per clock. A registered signal changes just after the rising edge that starts its cycle. `^` marks each edge that transfers a request.

A single transfer into a destination with a registered `ack`. The request moves on edge 3.

```text
edge      0     1     2     3     4     5     6
clk     __/--\__/--\__/--\__/--\__/--\__/--\__
push    ________/-----------\_________________
data    xxxxxxxx|D0         |xxxxxxxxxxxxxxxxx
ack     ______________/-----\_________________
transfer                    ^
```

Back-to-back transfers at full rate. The destination acks in the request's own cycle, so one request moves per clock.

```text
edge      0     1     2     3     4     5     6
clk     __/--\__/--\__/--\__/--\__/--\__/--\__
push    ________/-----------------\___________
data    xxxxxxxx|D0   |D1   |D2   |xxxxxxxxxxx
ack     ________/-----------------\___________
transfer              ^     ^     ^
```

Back-to-back transfers at the reference rate. The source holds `push` high, and the registered `ack` drops for a cycle after each transfer.

```text
edge      0     1     2     3     4     5     6     7
clk     __/--\__/--\__/--\__/--\__/--\__/--\__/--\__
push    ________/-----------------------\___________
data    xxxxxxxx|D0         |D1         |xxxxxxxxxxx
ack     ______________/-----\_____/-----\___________
transfer                    ^           ^
```

Backpressure. The destination cannot take the request until its fourth cycle, so `push` and `D0` hold until edge 5.

```text
edge      0     1     2     3     4     5     6     7
clk     __/--\__/--\__/--\__/--\__/--\__/--\__/--\__
push    ________/-----------------------\___________
data    xxxxxxxx|D0                     |xxxxxxxxxxx
ack     __________________________/-----\___________
transfer                                ^
```

## Declaring it in YAML

[push_ack_if.yaml](push_ack_if.yaml) declares one parameter, `data_t`, of `datatype: struct`. The `interfaces:` entry binds it. From `examples/simple/arch/yaml/simple.yaml`:

```yaml
interfaces:
  tag:
    desc: tag interface
    interfaceType: push_ack
    structures:
      - {structure: tag_st, structureType: data_t}
```

Two connections of the same interface from one instance, each with its own `name`, from the same file:

```yaml
connections:
  - {interface: tag,   src: u_producer,   dst: u_consumer,   name: tag0   }
  - {interface: tag,   src: u_producer,   dst: u_consumer,   name: tag1   }
```

push_ack has no type-specific keys. Backpressure is always on and not overridable, so `make db` rejects `backpressure:` on a `push_ack` entry or port. The type lists no `multicycle_types`.

## SystemC model API

The generated base class declares each port: `push_ack_out< data_t >` on the source and `push_ack_in< data_t >` on the destination. Call a port through `->`, as in `tag0->push(t)`. The channel is [push_ack_channel.h](push_ack_channel.h).

Source side, `push_ack_out`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `push(v)` | the destination calls `ack()` | Against RTL through a dst BFM it returns at a sample point of the clock whose closing edge has `push` and `ack` high. Under `--delay` it waits out the delay before it raises the request. |
| `pushNonBlocking(v)` | does not block | Raises the request and returns. For the Tandem tee only. Models do not call it. |
| `waitAck()` | the `ack()` of the request `pushNonBlocking()` raised | Pairs with `pushNonBlocking()`. |

Destination side, `push_ack_in`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `pushReceive(v)`, `pushReceive()` | a push is pending | Copies the value. The source stays blocked until `ack()`. |
| `ack()` | only a `--delay`, if one is set | Completes the push. Under `--delay` it waits out the delay first, except when a dst BFM calls it for the RTL, which has already acked. |
| `isActive()`, `isNotActive()` | does not block | Whether a push waits for its `ack()`. |
| `setExternalEvent(&ev)` | does not block | Replaces the channel's own event with `ev`, so one thread can service several ports. Each push notifies `ev`, and `pushReceive()` waits until this port has a push. |

A source and a destination, from `examples/simple/model/producer.cppm` and `consumer.cppm`:

```cpp
        tag_st t;
        t.tagId = loop % NUM_TAGS;
        tag0->push(t);
```

```cpp
        tag_st t;
        tag0->pushReceive(t);
        tag0->ack();
```

A model source facing RTL. The dst BFM shows the request on the pins and completes `push()` once the transfer is certain:

```mermaid
sequenceDiagram
    participant M as Model source thread
    participant C as push_ack_channel
    participant B as push_ack_dst_bfm
    participant P as RTL pins
    M->>C: push v
    B->>C: pushReceive
    C-->>B: v
    B->>P: push high and data v at the drive point
    P->>B: ack high at a sample point
    B->>C: ack
    C-->>M: push returns
    Note over P: the next rising edge transfers v
```

A model destination facing RTL. The src BFM passes the request into the model at the offer point and raises `ack` once the model acks:

```mermaid
sequenceDiagram
    participant P as RTL pins
    participant B as push_ack_src_bfm
    participant C as push_ack_channel
    participant M as Model destination thread
    P->>B: push high and data v
    Note over B: offer point of the first clock
    B->>C: push v
    C-->>M: pushReceive returns v
    M->>C: ack
    C-->>B: push returns
    B->>P: ack high
    Note over P: the next rising edge transfers v
```

Timing class and delays:

- `timing: elastic`. A handshake paces each transfer.
- Backpressure is always on (`backpressure: { default: true, overridable: false }`). The channel takes no backpressure argument.
- `--delay` delays `push()`, before the request, and `ack()`, before the acknowledge, each with a delay of its own. Behind a dst BFM the RTL acks before the BFM calls `ack()`, so that call ignores the delay and the run logs `setTimed(...) ignored: the RTL completes before this call` once for the channel. The model's `push()` still returns at the sample point.
- A model that acks in zero time against a src BFM completes one transfer per clock. The ack BFMs log no clock-paced notice.

One thread pushes at a time. A second concurrent `push()` fails `multiple threads driving interface, did you set multiwrite?`. `setMultiDriver()` on the port gives the channel a mutex lock that serialises several pushing threads.

## RTL usage

A source port is `push_ack_if.src` and a destination port is `push_ack_if.dst`. The generator declares both inside the generated region, so hand-written logic goes after `// GENERATED_CODE_END`.

A source, from `examples/simple/rtl/producer.sv`. `push` comes from state and reset only, and the source advances on a transfer:

```systemverilog
    assign tag0_active = rst_n && (32'(tag0_sent) < TAG_BURST);
    assign tag0.push = tag0_active;
    assign tag0.data.tagId = tag0_tagId;

    always_comb begin
        n_tag0_sent = tag0_sent;
        n_tag0_tagId = tag0_tagId;
        if (tag0_active && tag0.ack) begin
            n_tag0_sent = tag0_sent + 1'b1;
            n_tag0_tagId = tag0_tagId + 1'b1;
        end
    end
```

A destination with the reference registered `ack`, from `examples/ip_test/ip/rtl/ip.sv`:

```systemverilog
    `DFF_INST(logic, ipDataAck)
    `DFF_INST(ipDataSt, lastData)

    always_comb begin
        n_ipDataAck = ipDataIf.push && !ipDataAck;
        n_lastData = lastData;
        if (ipDataIf.push && ipDataAck) begin
            n_lastData = ipDataIf.data;
        end
    end

    assign ipDataIf.ack = ipDataAck;
```

A destination that acks in the request's cycle, from `examples/simple/rtl/consumer.sv`. That file is the reference for the legal same-cycle case:

```systemverilog
    assign tag0.ack = tag0.push;
```

Rules the RTL follows:

- The source holds `push` and `data` until the transfer, and never derives `push` combinationally from `ack`.
- Register `ack`, as `ip.sv` does: `n_ack = push && !ack && canTake`. The block decides `canTake` a clock before the take, so it must still hold at the take edge.
- `ack` never follows another port's input in the same clock: no arbiter grant, interlock or other port's data. With several `_ack` ports, the `ack` flops are the grant. The dst BFM fails a run whose `ack` falls after its sample point with `HDL lowered ready after the sample point where the model's call completed`.
- `ack` is high only while `push` is high.
- `data` may be anything while `push` is low. The X/Z checker tests it only while `push` is high.
- No pin changes between the falling edge and the next rising edge. Drive outputs from flops on the rising edge, or combinationally from inputs that themselves meet this rule.
- Hold `push` low in reset.

## Reset

- In reset `push` is low.
- `push_ack_src_bfm` takes no request while `rst_n` is low. A reset during the model's call abandons the request: the call completes, the BFM drives no `ack` for it, and it takes the HDL's next request afresh. So `ack` is never high without `push`, provided the HDL holds `push` until its ack.
- `push_ack_dst_bfm` drives nothing until the first rising edge out of reset. When a later reset asserts, the BFM drives `push` and `data` to 0 in the same timestep. It keeps the outstanding request and drives it again one step after the first rising edge out of reset, the same way it drives a `push()` the model makes in reset. The HDL acks that request once, in order. A `push()` that completed at the sample point just before the reset asserted has already returned, so the HDL acks its request only after the reset. This holds with and without `--delay`, because the completion takes no delay once the HDL has acked. `unittest/test_bfm_handover.py` keeps the case as an expected failure of its dst return rule at both of its delays.
- The model and its channels have no mid-run reset. The model sees the abandoned request and then each request the HDL raises after the reset.
- The UVM `A2C_SRC` driver drops `push` until reset release.
- `unittest/test_push_ack_reset_probe.py` covers a request stalled behind the dst BFM, a request the model makes in reset, and a reset inside a model call on the src BFM with the receiver away or polling. After that reset the HDL raises the same request, no request, or a request with other data. See P7 and G9 in the [test plan](push_ack_testplan.md).

## Multicycle transfers

Not applicable: [push_ack_if.yaml](push_ack_if.yaml) lists `multicycle_types: []`. Each transfer moves one `data_t`. `make db` warns on a `multiCycleMode` on a `push_ack` interface and ignores it, because the type lists no modes and generation passes none to its channel.

## Verification support

- UVM agent: yes, [push_ack_uvm_pkg.sv](push_ack_uvm_pkg.sv). The `A2C_SRC` role pushes sequence items into a DUT `dst` port. Each item has `data` and `gap`, the idle clocks before the push. The `A2C_DST` role only acks a DUT `src` port and has no sequencer. Its knobs `ack_delay_min` and `ack_delay_max` default to 0. The default ready policy draws each delay from `ack_delay_min + 1` to `ack_delay_max + 1` clocks, so with the defaults a transfer takes two clocks. `a2c_always_ready_policy` acks in the request's clock. The monitor reports `A2C_HOLD` when a request drops or its data changes before `ack`, and `A2C_PROTO` for `ack` with no request. In paired mode `model_cmp` on the `A2C_DST` role compares the pushed data of the two lanes in order. `ack` timing is not compared.
- X/Z checker: [push_ack_xcheck.sv](push_ack_xcheck.sv), module `push_ack_xcheck`. It checks `push` and `ack` on every clock and `data` while `push` is high.
- BFM bench: `verif/bfmBench`, `+bench=push_ack`, with lanes of 1, 37 and 130 bits. The requirements P1 to P7 and the rows that prove them are in the [test plan](push_ack_testplan.md). `+ack_mode=same|registered` sets how the RTL relay and receiver ack.
- Topologies: T0 runs models only. T1 puts the RTL sender behind src BFMs, T2 the RTL receiver behind dst BFMs, and T3 the RTL relay between both. T4 is RTL throughout and is the reference. T5 puts both BFMs face to face around a model relay.
- UVM rows: the relay block `pushAckRelay` is the DUT on Xcelium or VCS, in `model` and `rtl` DUT modes. The [test plan](push_ack_testplan.md), section "UVM rows", lists them.
- [SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md) sections 9.10 to 9.12 describe the agent, the BFM contract under UVM and paired mode.

## Limits and known issues

- An HDL that drops or changes a request inside the model's call fails the run, with `HDL dropped or changed a request between the edge the BFM took it and the edge it completed` at the first such break. Under UVM it is an `A2C_BFM_CONTRACT` `UVM_ERROR` instead, and UVM decides the run (`common/systemc/bfmContractCheck.h`, `bfmHeldRequest`). See P3 in the [test plan](push_ack_testplan.md).
- The src BFM's offer-point path is untested on a second clock. G12 is not built for push_ack. See "Departures from the proposal" in the [test plan](push_ack_testplan.md).
- No UVM row runs in `both`. The bench's model relay acks its input only after its output is acked, so paired mode raises `A2C_MODEL_THROTTLE`. See "Departures from the proposal" in the [test plan](push_ack_testplan.md).
- `rt_fire` does not run on the model DUT, whose lag of 0 never meets the test's lag bound. See "Rows not built" in the [test plan](push_ack_testplan.md).
- The model has no mid-run reset. See P7 in the [test plan](push_ack_testplan.md).
- The ack BFMs have no clock-paced notice, so a model that waits on the clock between calls runs slower with no report. G14 is not applicable. See "Departures from the proposal" in the [test plan](push_ack_testplan.md).
