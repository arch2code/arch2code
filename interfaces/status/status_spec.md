# status interface

`status` carries a level: one value of type `data_t` that the source drives on every clock and the destination reads whenever it needs it. There is no transfer, no handshake and no queue. The reader sees the value as it stands, so a change that does not hold across a clock edge is lost, and two edges with the same value are one value. Choose `status` for configuration, modes, enables, locks, register mirrors and monitoring, where the consumer needs the current value and never every change. The `ro` and `rw` registers a block forwards to its children with `registerConnections:` are `status` ports (`mappedFrom: ['reg_ro', 'reg_rw']`). If the consumer must see every change, use `notify_ack`, `push_ack`, `req_ack` or `rdy_vld` instead. `raw` has the same wire shape, but its SystemC side is a blocking rendezvous meant for handshake-less external IP. [design-architecture, "`status` carries state, never control"](../../rules/skills/design-architecture.md) lists the cases where `status` is allowed between blocks.

## Signals

| Signal | Driven by | Type or width | Meaning |
| --- | --- | --- | --- |
| `data` | src | `data_t` | The current value. Valid on every clock. |

Modports, from [status_if.sv](status_if.sv):

- `src`: output `data`.
- `dst`: input `data`.

## Block diagram

```mermaid
flowchart LR
    src[src block] -- data --> dst[dst block]
```

## Protocol

1. The source drives `data` on every clock. There is no valid signal, so `data` is always the value.
2. The destination samples `data` at the rising edge. A value counts only if it holds across an edge.
3. There are no transfer boundaries. Two edges that sample the same value see one value. A change that comes and goes inside one clock is invisible to RTL.
4. Out of reset an RTL source drives its reset value; a generated `rw` register handler drives the register's `defaultValue`. In SystemC the channel starts at the register's `defaultValue` on a register channel and at 0 otherwise (`set_initial_value: true` in [status_if.yaml](status_if.yaml)).
5. In SystemC, a `write()` that repeats the current value raises no event, and several writes in one delta reach the reader as one wake with the last value.

The `transfer` row marks the first edge that samples each new value.

One change, from V0 to A:

```text
edge              0     1     2     3     4     5
clk               /--\__/--\__/--\__/--\__/--\__/
data (src)        X V0        X A
transfer                            ^
```

A new value every clock:

```text
edge              0     1     2     3     4     5
clk               /--\__/--\__/--\__/--\__/--\__/
data (src)        X V0  X A   X B   X C
transfer                      ^     ^     ^
```

`status` has no stall. Neither side can hold the other. A change shorter than a clock is lost, which is why `status` never carries events:

```text
edge              0     1     2     3
clk               /--\__/--\__/--\__/
data (src)        X V0  X A X V0
transfer                (no edge samples A)
```

`status` has no bursts and no error response.

## Declaring it in YAML

`status` has one parameter, `data_t`, a `struct`. An `interfaces:` entry from [verif/bfmBench/yaml/status.yaml](../../verif/bfmBench/yaml/status.yaml), with the comment that names its case, as the options below require:

```yaml
interfaces:
    # Monitoring: the bench's receiver samples the level to test the status BFMs
    stPay37If:
        interfaceType: status
        desc: "Lane A, 37-bit value"
        structures:
            - { structure: pay37St, structureType: data_t }
```

And a `connections:` row from the same file:

```yaml
connections:
    - { interface: stPay37If,  src: uSnd, srcport: outA, dst: uRcv, dstport: inA, interfaceName: sndRcvA }
```

Per-type options:

- `status` is `timing: fixed`, so it takes no `backpressure:` key. `make db` rejects one.
- A `status` interface between two blocks needs a YAML comment on the line above its `interfaces:` entry that names its case, such as configuration or monitoring ([design-architecture](../../rules/skills/design-architecture.md)). A register's port needs none.
- A register reaches a child as a `status` port through `registers:` and `registerConnections:`, with no `interfaces:` entry. From [examples/mixed/arch/yaml/mixed.yaml](../../examples/mixed/arch/yaml/mixed.yaml):

  ```yaml
  registers:
    - {register: rwD,      regType: rw,  block: blockB,   structure: dRegSt,     desc: A Read Write register}
  registerConnections:
    - {register: rwD,     block: blockB, instance: uBlockD }
  ```

## SystemC model API

The src port is `status_out<T>` and the dst port is `status_in<T>` ([status_channel.h](status_channel.h)).

Src side:

| Call | Blocks until | Notes |
| --- | --- | --- |
| `write(v)` | never | Sets the value. Raises an event only when `v` differs from the current value, or on the first `write()`. |
| `readNonBlocking()` | never | Returns the current value. |
| `reg_write_cmd(v)` | never | Sets the value and always raises an event. The generated register handler calls it for a firmware write of an `rw` register. |
| `reg_write(v)` | never | Sets the value with no event. |

Dst side:

| Call | Blocks until | Notes |
| --- | --- | --- |
| `readNonBlocking()` | never | Returns the current value. A model reads `status` this way, at the point where it decides. |
| `read()` | the next event | Returns the current value. The initial value raises no event, and `read()` can return the value it returned last time. Only a block that turns an unclocked pin level, or a level that only rises until reset, into messages waits here ([review-model](../../rules/skills/review-model.md), section 3). |
| `setExternalEvent(&ev)` | never | Replaces the port's own event, so `read()` also wakes when another port fires `ev`. There is no `isActive()`. |

From [examples/mixed/model/blockF.cppm](../../examples/mixed/model/blockF.cppm):

```cpp
dRegSt v = rwArr[i]->readNonBlocking();
```

```cpp
sc_spawn([this]() { dRegSt v; v.d = (ROFARR_SEED + fred) & D_MASK; roFArr->write(v); }, sc_gen_unique_name("roFDrive", false));
```

One value from a model source to an RTL destination:

```mermaid
sequenceDiagram
    participant M as model thread
    participant C as status_channel
    participant B as status_dst_bfm
    participant P as pins
    M->>C: write v
    C-->>B: event wakes read
    B->>B: wait for the drive point, now while the clock is high or one step after the next rising edge while it is low
    B->>C: readNonBlocking
    B->>P: drive data with v
    Note over P: RTL samples data at the next rising edge
```

Timing class: fixed. The channel ignores `setTimed`, so `--delay` never delays it, and a delay run logs `setTimed(...) ignored: fixed timing` once for the channel. `status` has no backpressure.

## RTL usage

The modports are `status_if.src` and `status_if.dst`. From [examples/mixed/rtl/blockF.sv](../../examples/mixed/rtl/blockF.sv), a source:

```systemverilog
    status_if.src roFArr,
...
assign roFArr.data.d = sevenBitT'(ROFARR_SEED + fred);
```

And a destination that reads each element of an array port:

```systemverilog
    status_if.dst rwArr [REGARR_N],
...
        `qAssertFatal(!rst_n || rwArr[gi].data.d == '0 || rwArr[gi].data.d == sevenBitT'(RWARR_SEED + gi), "blockF rwArr element misrouted")
```

Rules:

- The source drives `data` on every clock, reset included. The X/Z checker fails a run on an X or Z `data` on any clock once reset has been asserted and released.
- The destination may read `data` combinationally.
- A value must hold across an edge to be seen. Do not stretch a value or add a toggle bit to make a change visible. That information needs a handshaked interface.
- A destination that keeps a `_prev` copy of `data` to find edges is recovering events from a level. Use a handshaked interface instead ([rtl-interfaces](../../rules/skills/rtl-interfaces.md), section 6).

## Reset

The protocol has no reset behaviour of its own. The source drives a value in reset like on any other clock.

- `status_src_bfm` copies the pins into the channel within each clock, in reset too, at its sample point: one time-resolution step before the offer point once a high phase of at least four steps is measured, one step after the rising edge until then. A src BFM first offers a beat no earlier than the offer point, so a model that peeks at or reads a beat the RTL first offers at an edge sees the status the RTL set at that edge. A status that depends combinationally on pins the BFMs drive one step after the edge is seen in the same clock only when the high phase is at least six steps; one that depends on a UVM driver's drive 100 ps after the edge only when half the high phase less one step exceeds 100 ps. Otherwise it reaches the model at the next clock's sample point, as does a change after the sample point or while the clock is low. The BFM waits for the pins to change between samples (`A2C_BFM_POLL=1` samples every clock).
- `status_dst_bfm` drives the channel's initial value at time 0, as the channel held it before any process ran, and then drives the pins whenever the channel's value changes, in reset too. A write at time 0 follows the rules below, whichever process runs first. A change made while the clock is high goes on the pins at once, one step later in the timestep of a rising edge, and one made while the clock is low goes on them one step after the next rising edge, as a handshake dst BFM drives a call.
- Neither BFM holds anything across an edge, so a reset in the middle of a run has nothing to drop or repeat. The pins and the channel agree again at the src BFM's next sample point and at the dst BFM's next drive. The [test plan](status_testplan.md) ("Reset probe") records that no reset case applies.

## Multicycle transfers

Not applicable: `multicycle_types` is empty in [status_if.yaml](status_if.yaml).

## Verification support

- UVM agent: yes, [status_uvm_pkg.sv](status_uvm_pkg.sv). The `A2C_SRC` driver holds `data` at `cfg.value`, default 0, and has no sequencer: a test changes the value through `cfg.value`. The `A2C_DST` role drives nothing. The monitor reports the value at reset release and at each change. In paired mode the `A2C_DST` role's `model_cmp`, a `status_comparator`, compares the two lanes under the status policy, `A2C_STATUS_STABLE` by default ([SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md), section 9.12).
- X/Z checker: [status_xcheck.sv](status_xcheck.sv) checks `data` on every clock.
- Socket: the `dst` end has an observe socket (`socket: dst: { kind: observe, observe: true }`), and [status_port_socket.h](status_port_socket.h) provides `port_observe()`.
- BFM bench: [status test plan](status_testplan.md), rows ST1 to ST3, ST5, ST6, G6, G15 and G17, on `verif/bfmBench` under `/hdl_tests/status/` and `/model_tests/status/`.
- Topologies: T0, T1, T2 and T4. T3 and T5 need a relay, and `status` has none. [rdy_vld_testplan.md](../rdy_vld/rdy_vld_testplan.md) defines the topologies.
- Loopback: [common/systemVerilog/uvm/loopback/status_lb_tests.svh](../../common/systemVerilog/uvm/loopback/status_lb_tests.svh).

## Limits and known issues

- One `connections:` row joins one source and one destination. `multiDst: true` is set, but only an `rw` register forwarded to several children builds a channel with more than two ends. The [test plan](status_testplan.md), "Departures from the proposal", records why ST4 does not run.
- Paired mode compares a `status` output only at stable points. Intermediate values are not compared ([SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md), section 9.12, "What each type compares").
