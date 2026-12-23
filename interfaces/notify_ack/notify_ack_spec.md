# notify_ack interface

`notify_ack` carries an event with no payload from a source to a destination, and the destination acknowledges each one. An event happens on a rising edge where `notify` and `ack` are both high, and every event is delivered once and in order. The reference destination registers `ack`, which gives one event every two clocks. Choose it for an occurrence the destination must see every time, such as a start, a completion with no result, or an alert. Choose `push_ack` when the event carries a cause or other payload, and `req_ack` when the source needs a result back. Never signal an event on a `status` link: a level can merge or lose changes.

## Signals

| Signal | Driven by | Type or width | Meaning |
| :--- | :--- | :--- | :--- |
| `notify` | src | 1 bit | The source has an event. |
| `ack` | dst | 1 bit | The destination takes the event at the next rising edge. |

The interface has no parameters. The modports, from [notify_ack_if.sv](notify_ack_if.sv). [notify_ack_if.yaml](notify_ack_if.yaml) lists the same directions under `modports:`.

```systemverilog
modport src (output notify, input ack);
modport dst (input notify, output ack);
```

## Block diagram

```mermaid
flowchart LR
    src[src block] -- notify --> dst[dst block]
    dst -- ack --> src
```

## Protocol

1. An event completes on each rising edge where `notify` and `ack` are both high.
2. The source raises `notify` without waiting for `ack`, and holds it until the event completes.
3. `notify` still high in the cycle after a completion is a new event.
4. The destination raises `ack` for one cycle per event, in the first `notify` cycle or any later one. `ack` is high only while `notify` is high. An `ack` held into the cycle after a completion completes the new event.
5. The reference destination registers `ack`. Its `ack` rises in the cycle after `notify` and drops for a cycle after each event, so the port moves one event every two clocks.
6. An `ack` in the event's first cycle is legal and gives one event per clock. It needs a combinational path from `notify` to `ack`.
7. The source never derives `notify` combinationally from `ack`.
8. `ack` never depends combinationally on an input of another port.
9. In reset `notify` is low.

Each diagram shows one value per clock. A registered signal changes just after the rising edge that starts its cycle. `^` marks each edge that completes an event.

A single event into a destination with a registered `ack`. It completes on edge 3.

```text
edge      0     1     2     3     4     5     6
clk     __/--\__/--\__/--\__/--\__/--\__/--\__
notify  ________/-----------\_________________
ack     ______________/-----\_________________
transfer                    ^
```

Three events at full rate. The destination acks in the event's own cycle, so `notify` held high for three cycles is three events.

```text
edge      0     1     2     3     4     5     6
clk     __/--\__/--\__/--\__/--\__/--\__/--\__
notify  ________/-----------------\___________
ack     ________/-----------------\___________
transfer              ^     ^     ^
```

Two events at the reference rate. The source holds `notify` high, and the registered `ack` drops for a cycle after each event.

```text
edge      0     1     2     3     4     5     6     7
clk     __/--\__/--\__/--\__/--\__/--\__/--\__/--\__
notify  ________/-----------------------\___________
ack     ______________/-----\_____/-----\___________
transfer                    ^           ^
```

A destination that cannot take the event until its fourth cycle. `notify` holds until edge 5.

```text
edge      0     1     2     3     4     5     6     7
clk     __/--\__/--\__/--\__/--\__/--\__/--\__/--\__
notify  ________/-----------------------\___________
ack     __________________________/-----\___________
transfer                                ^
```

## Declaring it in YAML

[notify_ack_if.yaml](notify_ack_if.yaml) declares `parameters: {}`, so the `interfaces:` entry binds no structure. From `examples/mixed/arch/yaml/mixed.yaml`:

```yaml
  startDone:
    desc: "A start done interface"
    interfaceType: notify_ack
```

The connection, from the same file:

```yaml
  - {interface: startDone, src: uBlockA,                 dst: uBlockB}
```

notify_ack has no type-specific keys. Backpressure is always on and not overridable, so `make db` rejects `backpressure:` on a `notify_ack` entry or port. The type lists no `multicycle_types`.

## SystemC model API

The generated base class declares each port: `notify_ack_out< >` on the source and `notify_ack_in< >` on the destination. The template argument is a placeholder that defaults to `bool`. Call a port through `->`. The channel is [notify_ack_channel.h](notify_ack_channel.h).

Source side, `notify_ack_out`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `notify()` | the destination calls `ack()` | Against RTL through a dst BFM it returns at a sample point of the clock whose closing edge has `notify` and `ack` high. Under `--delay` it waits out the delay before it raises the event. |
| `notifyNonBlocking()` | does not block | Raises the event and returns. For the Tandem tee only. Models do not call it. |
| `waitAck()` | the `ack()` of the event `notifyNonBlocking()` raised | Pairs with `notifyNonBlocking()`. |

Destination side, `notify_ack_in`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `waitNotify()` | an event is pending | The source stays blocked until `ack()`. |
| `ack()` | only a `--delay`, if one is set | Completes the event. Under `--delay` it waits out the delay first, except when a dst BFM calls it for the RTL, which has already acked. |
| `isActive()`, `isNotActive()` | does not block | Whether an event waits for its `ack()`. |
| `setExternalEvent(&ev)` | does not block | Replaces the channel's own event with `ev`, so one thread can service several ports. Each event notifies `ev`, and `waitNotify()` waits until this port has an event. |

A source and a destination, from `examples/mixed/model/blockA.cppm` and `blockB.cppm`:

```cpp
void blockA::startTest(void)
{
    startDone->notify();
}
```

```cpp
    startDone->waitNotify();
    startDone->ack();
```

A model source facing RTL. The dst BFM raises `notify` and completes `notify()` once the event is certain:

```mermaid
sequenceDiagram
    participant M as Model source thread
    participant C as notify_ack_channel
    participant B as notify_ack_dst_bfm
    participant P as RTL pins
    M->>C: notify
    B->>C: waitNotify
    B->>P: notify high at the drive point
    P->>B: ack high at a sample point
    B->>C: ack
    C-->>M: notify returns
    Note over P: the next rising edge completes the event
```

A model destination facing RTL. The src BFM passes the event into the model at the offer point and raises `ack` once the model acks:

```mermaid
sequenceDiagram
    participant P as RTL pins
    participant B as notify_ack_src_bfm
    participant C as notify_ack_channel
    participant M as Model destination thread
    P->>B: notify high
    Note over B: offer point of the first clock
    B->>C: notify
    C-->>M: waitNotify returns
    M->>C: ack
    C-->>B: notify returns
    B->>P: ack high
    Note over P: the next rising edge completes the event
```

Timing class and delays:

- `timing: elastic`. A handshake paces each event.
- Backpressure is always on (`backpressure: { default: true, overridable: false }`). The channel takes no backpressure argument.
- `--delay` delays `notify()`, before the event, and `ack()`, before the acknowledge, each with a delay of its own. Behind a dst BFM the RTL acks before the BFM calls `ack()`, so that call ignores the delay and the run logs `setTimed(...) ignored: the RTL completes before this call` once for the channel. The model's `notify()` still returns at the sample point.
- A model that acks in zero time against a src BFM completes one event per clock. The ack BFMs log no clock-paced notice.

One thread notifies at a time. A second concurrent `notify()` fails `multiple threads driving <name> interface, did you set multiwrite?`. `setMultiDriver()` on the port gives the channel a mutex lock that serialises several notifying threads.

## RTL usage

A source port is `notify_ack_if.src` and a destination port is `notify_ack_if.dst`. The generator declares both inside the generated region, so hand-written logic goes after `// GENERATED_CODE_END`.

No base example has a `notify_ack` block that drives its pins. The registered-ack destination from [rtl-interfaces](../../rules/skills/rtl-interfaces.md) section 4 is the pattern to follow. `canTake` is high when the block can take the event:

```systemverilog
`DFF_INST(logic, evAck)
always_comb begin
    n_evAck = ev.notify && !evAck && canTake;
end
assign ev.ack = evAck;
// the event completes in a cycle where ev.notify && ev.ack
```

A source in the same pattern holds `notify` from a count of events not yet sent, and counts one down on each completion:

```systemverilog
assign ev.notify = (pending != '0);
always_comb begin
    n_pending = pending + (newEvent ? 1'b1 : 1'b0);
    if (ev.notify && ev.ack) begin
        n_pending = n_pending - 1'b1;
    end
end
```

Rules the RTL follows:

- The source holds `notify` until the event completes, and never derives `notify` combinationally from `ack`.
- Count events the source has not yet sent. One `notify` held high stands for one event per completion, so a source that must report two events keeps `notify` high through two completions.
- Register `ack`. The block decides `canTake` a clock before the take, so it must still hold at the take edge.
- `ack` never follows another port's input in the same clock. The dst BFM fails a run whose `ack` falls after its sample point with `HDL lowered ready after the sample point where the model's call completed`.
- `ack` is high only while `notify` is high.
- No pin changes between the falling edge and the next rising edge. Drive outputs from flops on the rising edge, or combinationally from inputs that themselves meet this rule.
- Hold `notify` low in reset.

## Reset

- In reset `notify` is low.
- `notify_ack_src_bfm` takes no event while `rst_n` is low. A reset during the model's call abandons the event: the call completes, the BFM drives no `ack` for it, and it takes the HDL's next event afresh.
- `notify_ack_dst_bfm` drives nothing until the first rising edge out of reset. When a later reset asserts, the BFM drives `notify` to 0 in the same timestep. It keeps the outstanding event and drives it again one step after the first rising edge out of reset, the same way it drives a `notify()` the model makes in reset. The HDL acks that event once, in order. A `notify()` that completed at the sample point just before the reset asserted has already returned, so the HDL acks its event only after the reset. This holds with and without `--delay`, because the completion takes no delay once the HDL has acked. `unittest/test_bfm_handover.py` keeps the case as an expected failure of its dst return rule at both of its delays.
- The model and its channels have no mid-run reset.
- The UVM `A2C_SRC` driver drops `notify` until reset release.
- `unittest/test_notify_ack_reset_probe.py` covers these cases. See the "BFM defects" section of the [test plan](notify_ack_testplan.md), and P7 of the [push_ack test plan](../push_ack/push_ack_testplan.md), which notify_ack shares.

## Multicycle transfers

Not applicable: [notify_ack_if.yaml](notify_ack_if.yaml) lists `multicycle_types: []`, and an event carries no data. `make db` warns on a `multiCycleMode` on a `notify_ack` interface and ignores it, because the type lists no modes and generation passes none to its channel.

## Verification support

- UVM agent: yes, [notify_ack_uvm_pkg.sv](notify_ack_uvm_pkg.sv). The `A2C_SRC` role raises `notify` once per sequence item into a DUT `dst` port. Each item has only `gap`, the idle clocks before the event. The `A2C_DST` role only acks a DUT `src` port and has no sequencer. Its knobs `ack_delay_min` and `ack_delay_max` default to 0. The default ready policy draws each delay from `ack_delay_min + 1` to `ack_delay_max + 1` clocks, so with the defaults an event takes two clocks. `a2c_always_ready_policy` acks in the event's clock. The monitor reports `A2C_HOLD` when `notify` drops before `ack`, and `A2C_PROTO` for `ack` with no `notify`. In paired mode `model_cmp` on the `A2C_DST` role pairs the events of the two lanes, so it checks their count. `ack` timing is not compared.
- X/Z checker: [notify_ack_xcheck.sv](notify_ack_xcheck.sv), module `notify_ack_xcheck`. It checks `notify` and `ack` on every clock.
- BFM bench: `verif/bfmBench`, `+bench=notify_ack`, on three lanes of the interface `naEventIf`. It checks the count of events per lane and their clocks. The requirements N1 and N2, with P1 to P7 of the push_ack plan, and the rows that prove them are in the [test plan](notify_ack_testplan.md).
- Topologies: the push_ack topologies, with `bfmBench.uNotifyAck` in place of `bfmBench.uPushAck`. T0 runs models only. T1 puts the RTL sender behind src BFMs, T2 the RTL receiver behind dst BFMs, and T3 the RTL relay between both. T4 is RTL throughout and is the reference. T5 puts both BFMs face to face around a model relay.
- UVM rows: the relay block `notifyAckRelay` is the DUT on Xcelium or VCS, in `model` and `rtl` DUT modes. The [test plan](notify_ack_testplan.md), section "UVM rows", lists them.
- [SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md) sections 9.10 to 9.12 describe the agent, the BFM contract under UVM and paired mode.

## Limits and known issues

- An HDL that drops `notify` inside the model's call fails the run, with `HDL dropped or changed a request between the edge the BFM took it and the edge it completed` at the first such break. Under UVM it is an `A2C_BFM_CONTRACT` `UVM_ERROR` instead, and UVM decides the run (`common/systemc/bfmContractCheck.h`, `bfmHeldRequest`). See P3 in the [push_ack test plan](../push_ack/push_ack_testplan.md).
- No UVM row runs in `both`. The bench's model relay acks its input only once its output's event has been acked, so paired mode raises `A2C_MODEL_THROTTLE`. See "Departures from the proposal" in the [test plan](notify_ack_testplan.md).
- There are no `rt` or `rt_fire` UVM rows, because the monitor keeps no flow counts. See "Rows not built" in the [test plan](notify_ack_testplan.md).
- The src BFM's offer-point path is untested on a second clock, as for push_ack (G12). See "Departures from the proposal" in the [test plan](notify_ack_testplan.md).
- The model has no mid-run reset.
