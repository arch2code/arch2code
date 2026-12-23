# axi4_stream interface

`axi4_stream` carries AMBA AXI4-Stream beats from a source, the `src` end, to a sink, the `dst` end, over one valid and ready handshake. Each beat carries `tdata` with per-byte `tstrb` and `tkeep`, a `tlast` packet marker, the routing fields `tid` and `tdest`, and an optional `tuser`. It moves one beat per clock at full rate. On a multicycle channel one burst is one packet, with `tlast` on its last beat. Choose it to connect AXI4-Stream IP, or for a stream that needs packet boundaries, byte qualifiers or routing fields on the wires. Choose `rdy_vld` for a stream of one structure with none of those fields, and `axi_read` or `axi_write` when the data has an address.

## Signals

| Signal | Driven by | Type or width | Meaning |
| :--- | :--- | :--- | :--- |
| `tvalid` | src | 1 | A beat is on the bus |
| `tready` | dst | 1 | The sink takes the beat |
| `tdata` | src | `tdata_t` | The beat's data |
| `tstrb` | src | one bit per byte of `tdata_t` | Byte qualifier: 1 is a data byte, 0 a position byte |
| `tkeep` | src | one bit per byte of `tdata_t` | Byte qualifier: 0 is a null byte |
| `tlast` | src | 1 | The beat ends a packet |
| `tid` | src | `tid_t` | Stream identifier |
| `tdest` | src | `tdest_t` | Routing destination |
| `tuser` | src | `tuser_t`, 1 bit when unbound | Optional sideband |

The definition derives the widths of `tstrb` and `tkeep` from `tdata_t.to_bytes()`.

`axi4_stream_if.sv` declares two modports:

- `src`: outputs `tvalid`, `tdata`, `tstrb`, `tkeep`, `tlast`, `tid`, `tdest`, `tuser`; input `tready`.
- `dst`: the same signals with the directions reversed.

## Block diagram

```mermaid
flowchart LR
    src[Source src] -->|tvalid tdata tstrb tkeep tlast tid tdest tuser| dst[Sink dst]
    dst -->|tready| src
```

## Protocol

1. A beat transfers on each rising edge where `tvalid` and `tready` are both high.
2. The source raises `tvalid` without waiting for `tready`, and holds `tvalid` and every payload signal until the beat transfers. `tready` may wait for `tvalid`.
3. Every field passes through unchanged, the reserved `tkeep` low with `tstrb` high included. `tlast` arrives on the beat that carried it.
4. On a channel with backpressure off, the sink holds `tready` high and the source ignores it.
5. On a multicycle channel one burst is one packet. `tlast` is high on the burst's last beat and on no other.
6. No `tready` depends combinationally on another port's input, except a pass-through stage whose `tready` follows the downstream `tready` with no grant in the path. A `tready` may follow the same port's `tvalid` and payload.

[`axi4_stream_testplan.md`](axi4_stream_testplan.md) requirements X1, X2 and X5 give the source of each rule: ARM IHI 0051 for X1 and X2, and `axi4_stream_if.yaml` and an owner ruling for X5. In the diagrams `xfer` marks each edge that transfers a beat.

A single beat:

```text
cycle   0     1     2     3     4
clk     /--\__/--\__/--\__/--\__/--\__/
tvalid  ______/-----\_________________
tready  ------------------------------
tdata   ......XD0===X.................
tlast   ______/-----\_________________
xfer                ^
```

Back-to-back beats, one per clock. `tlast` ends a 3-beat packet:

```text
cycle   0     1     2     3     4     5
clk     /--\__/--\__/--\__/--\__/--\__/--\__/
tvalid  ______/-----------------\___________
tready  ------------------------------------
tdata   ......XD0===XD1===XD2===X...........
tkeep   ......XK0===XK1===XK2===X...........
tlast   __________________/-----\___________
xfer                ^     ^     ^
```

A `tready` stall. The source holds the beat:

```text
cycle   0     1     2     3     4     5     6
clk     /--\__/--\__/--\__/--\__/--\__/--\__/--\__/
tvalid  ______/-----------------------\___________
tready  ------------\___________/-----------------
tdata   ......XD0===XD1===============X...........
tlast   ____________/-----------------\___________
xfer                ^                 ^
```

A multicycle burst of 4 beats, one packet with `tlast` on its last beat:

```text
cycle   0     1     2     3     4     5     6
clk     /--\__/--\__/--\__/--\__/--\__/--\__/--\__/
tvalid  ______/-----------------------\___________
tready  ------------------------------------------
tdata   ......XB0===XB1===XB2===XB3===X...........
tlast   ________________________/-----\___________
xfer                ^     ^     ^     ^
```

## Declaring it in YAML

`axi4_stream_if.yaml` declares four parameters, all `datatype: struct`:

- `tdata_t`, `tid_t` and `tdest_t`, required.
- `tuser_t`, optional. Unbound, `tuser` is one undriven bit.

A real `interfaces:` entry with every parameter bound and a multicycle mode, from `examples/axi4sDemo/arch/yaml/axi4sDemo_tb.yaml`:

```yaml
interfaces:
  axi4str_t1:
    interfaceType: axi4_stream
    desc: "AXI4 Stream Interface Type 1 (256 bits data)"
    multiCycleMode: api_list_size
    maxTransferSize: AXIS_T1_FRAME_BEATS
    structures:
      - {structure: data_t1_t, structureType: tdata_t}
      - {structure: tid_t1_t, structureType: tid_t}
      - {structure: tdest_t1_t, structureType: tdest_t}
      - {structure: tuser_t1_t, structureType: tuser_t}

connections:
  - { src: u_axi4s_m_drv, dst: u_axi4sDemo, interface: axi4str_t1, name: axis4_t1 }
```

A valid-only stream, from `verif/bfmBench/yaml/axi4Stream.yaml`:

```yaml
interfaces:
    asData64NbpIf:
        interfaceType: axi4_stream
        desc: "Lane N, 64-bit TDATA, valid only: the sender ignores TREADY and every receiver holds it high"
        backpressure: false
        structures:
            - { structure: pay64St,  structureType: tdata_t }
            - { structure: asIdSt,   structureType: tid_t }
            - { structure: asDestSt, structureType: tdest_t }
```

Per-type options:

- Backpressure. `backpressure: { default: true, overridable: true }`. Set `backpressure: false` on the `interfaces:` entry or on a `ports:` row when nothing may stall the stream. The channel takes a delay only if every port it joins has backpressure on.
- Multicycle. `multiCycleMode` takes `fixed_size`, `api_list_size` or `api_list_tracker`. `maxTransferSize` counts beats. `api_list_tracker` names its tracker with `trackerType:`. See [Multicycle transfers](#multicycle-transfers).
- UVM. The definition sets `uvmAgent: true`.

## SystemC model API

The src port is `axi4_stream_out<TDATA, TID, TDEST, TUSER>` and the dst port `axi4_stream_in<TDATA, TID, TDEST, TUSER>`. Both carry `axi4StreamInfoSt`, with fields `tdata`, `tstrb`, `tkeep`, `tid`, `tlast`, `tdest` and `tuser`. `tstrb` and `tkeep` hold one qualifier per byte, set to `Q_TRUE` or `Q_FALSE`. The channel runs on one `rdy_vld` sub-channel and takes a required `channelBackpressure` constructor argument, `BACKPRESSURE_ALLOWED` or `BACKPRESSURE_NONE`, which the generator passes.

Source side, `axi4_stream_out`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `sendInfo(info)` | the sink's side takes it | One beat on a channel without `multiCycleMode`. One burst on `fixed_size`, from `getWritePtr()` |
| `getWritePtr()`, `sendInfo(first, context)` | the sink's side takes the burst | `api_list_size`: fill `getWritePtr()`, and `context` is the burst's beat count. `api_list_tracker`: `context` is the tag that holds the burst, and `getWritePtr()` stops the run |
| `setCycleTransaction(PORTTYPE_OUT)`, `sendInfoCycle(info)` | the beat is taken. Facing a transactional receiver on a multicycle channel, a middle beat returns after one delta cycle and the last beat when the receiver takes the burst | Per-beat sends on a multicycle channel, from a BFM or a model written for one beat per call |

Sink side, `axi4_stream_in`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `receiveInfo(info)` | a beat, or on a multicycle channel a burst, arrives | On a multicycle channel `info` is the burst's first beat, and the other beats are behind `getReadPtr()` |
| `getReadPtr()`, `getReceiveBeatCount()` | | After `receiveInfo()` on `fixed_size` or `api_list_size`, the burst's beats and their count. Both stop the run on `api_list_tracker`, where the beats are in the tag `get_context()` gives |
| `get_context()` | | After `receiveInfo()` on `api_list_size`, the burst's beat count, and on `api_list_tracker`, its tag. On `fixed_size`, or on a channel without `multiCycleMode`, the call stops the run |
| `push_context(context)` | does not block | `api_list_tracker`: the tag of a burst from a per-beat source such as `axi4_stream_src_bfm`, queued before the burst. On `api_list_size` no sink queues counts, because `tlast` ends each burst. On `fixed_size`, or on a channel without `multiCycleMode`, the call stops the run |
| `setCycleTransaction(PORTTYPE_IN)`, `receiveInfoCycle(info)` | the next beat | Per-beat reads, by a BFM or a model written for one beat per call. On a multicycle channel the channel checks the writer's `tlast` on each beat and stops the run when it is not high on the last beat and low on the others |
| `isActive()`, `isNotActive()`, `setExternalEvent(ev)` | | A beat is pending; [`systemc-synchronization`](../../rules/skills/systemc-synchronization.md) gives the pattern |

A multicycle source, from `examples/axi4sDemo/model/axi4s_m_drv.cppm`. It fills one frame in the burst buffer and sends it as one packet:

```cpp
t1_info_t *frame = reinterpret_cast<t1_info_t *>(axis4_t1->getWritePtr());
for (int i = 0; i < frame_beats; i++) {
    // ... tdata, tstrb, tkeep, tid, tdest, tuser
    frame[i].tlast = (i == frame_beats - 1);
}
axis4_t1->sendInfo(frame[0], frame_beats);
```

A multicycle sink, from `examples/axi4sDemo/model/axi4s_s_drv.cppm`. It queues no sizes, because facing RTL the `tlast` beat ends each burst:

```cpp
t2_info_t first;
axis4_t2->receiveInfo(first);
const uint32_t beats = axis4_t2->getReceiveBeatCount();
const t2_info_t *frame = reinterpret_cast<const t2_info_t *>(axis4_t2->getReadPtr());
```

```mermaid
sequenceDiagram
    participant M as Model source
    participant C as axi4_stream channel
    participant B as axi4_stream_dst_bfm
    participant P as Pins
    M->>C: sendInfo
    C->>B: offered beat
    B->>P: tvalid high
    P->>B: tready high at sample point
    B->>C: takes beat
    C->>M: sendInfo returns
    P->>P: edge transfers beat
```

Timing class: `elastic`. Backpressure: on by default and overridable. `--delay` applies to a channel with backpressure on, as on rdy_vld: on the channel of a src BFM the model's read holds `tready` low for the delay, and the BFM's write takes none. A channel with it off logs `setTimed(...) ignored: no backpressure` and is never delayed, so gaps between beats must come from the source.

The BFMs time each beat as the `rdy_vld` BFMs do ([SIMULATOR_INTEGRATION section 9.11](../../specs/SIMULATOR_INTEGRATION.md)):

- `axi4_stream_dst_bfm` shows the beat the model offers while the clock is high and completes the model's `sendInfo()` at the first sample point where ready is high: one time-resolution step after the BFM drove the pins, or the offer point halfway through the high phase if that is later; otherwise at the last sample point, one step before the falling edge, of the clock whose closing edge takes the beat. A multicycle burst is read when its first beat goes on the pins.
- `axi4_stream_src_bfm` drives `tready` one step after each rising edge from whether the model waits in `receiveInfo()`. It holds no beat of its own, and logs `HDL transferred a beat the BFM did not sample` when it misses one.
- RTL that lowers `tready` after the sample point fails the run with `HDL lowered ready after the sample point where the model's call completed`.
- With backpressure off, `axi4_stream_dst_bfm` logs `HDL stalled a backpressure: false interface` when the HDL holds `tready` low on a beat. Outside UVM that is a warning and the run passes. `axi4_stream_src_bfm` reports `SystemC stalled a backpressure: false producer` when the model is not ready for a beat, and the run fails, because the HDL producer ignores `tready` and the beat is lost. Under UVM each becomes an `A2C_BFM_CONTRACT` error, and UVM decides the run ([SIMULATOR_INTEGRATION section 9.8](../../specs/SIMULATOR_INTEGRATION.md)).

## RTL usage

Modports: `axi4_stream_if.src` on the source, `axi4_stream_if.dst` on the sink. A relay lane, from `axi4StreamRelayLane` in `verif/bfmBench/rtl/axi4StreamLanes.sv`, packs every field into one `rdy_vld` beat and passes the handshake through a two-entry register stage:

```systemverilog
module axi4StreamRelayLane
    ...
(
    axi4_stream_if.dst in,
    axi4_stream_if.src out,
    ...
);
    ...
    assign inBeat.vld  = in.tvalid;
    assign in.tready   = inBeat.rdy;
    assign out.tvalid  = outBeat.vld;
    assign outBeat.rdy = out.tready;
    ...
        assign inBeat.data = {in.tdest, in.tid, in.tlast, in.tkeep, in.tstrb, in.tdata};
        assign {out.tdest, out.tid, out.tlast, out.tkeep, out.tstrb, out.tdata} = outBeat.data;
```

A source drives `tvalid` and the payload from a `rdy_vld` lane, from `axi4StreamSndLane` in the same file:

```systemverilog
    assign out.tvalid = beat.vld;
    assign beat.rdy   = out.tready;
    ...
    assign out.tlast = tlast;
    ...
        assign {out.tdest, out.tid, payloadLast, out.tkeep, out.tstrb, out.tdata} = beat.data;
```

A sink drives `tready`, from `axi4StreamRcvLane`:

```systemverilog
    assign beat.vld  = in.tvalid;
    assign in.tready = beat.rdy;
    ...
        assign beat.data = {in.tdest, in.tid, tlast, in.tkeep, in.tstrb, in.tdata};
```

Rules:

- The source raises `tvalid` without waiting for `tready`, and holds the beat until it transfers ([`rtl-interfaces`](../../rules/skills/rtl-interfaces.md) section 3).
- No `tready` depends combinationally on another port's input, except a pass-through stage whose `tready` follows the downstream `tready` with no grant in the path. A `tready` may follow the same port's `tvalid` and payload ([`rtl-interfaces`](../../rules/skills/rtl-interfaces.md) section 5). Put a register slice at a long path, such as a two-entry stage.
- On a port with backpressure off, tie `tready` high on the sink, and do not wait for it on the source.
- On a multicycle channel drive `tlast` on each burst's last beat and on no other.

## Reset

- In reset nothing transfers and `tvalid` is low, as AXI4-Stream (ARM IHI 0051) requires.
- `axi4_stream_dst_bfm` drives `tvalid` and every payload signal to 0 in the timestep where a reset asserts. It keeps the outstanding beat and drives it again one step after the first rising edge out of reset, the same way it drives a beat the model sends in reset. The HDL takes that beat once, in order. A packet that a reset splits continues after the reset from the beat that was on the pins. The co-simulation wrapper asserts reset only at the start, so only `unittest/test_axi4_stream_reset_probe.py` shows a mid-run reset.
- `axi4_stream_src_bfm` withdraws a beat it showed a polling model when reset asserts, so the model's next `receiveInfo()` takes the next beat.
- The model and its channels keep their state across a mid-run reset.

`axi4_stream_testplan.md` requirement X4 points to Q2 to Q11 and Q13 of the rdy_vld plan. `unittest/test_axi4_stream_reset_probe.py` runs the reset cases.

## Multicycle transfers

`axi4_stream_if.yaml` lists `multicycle_types: ['fixed_size', 'api_list_tracker', 'api_list_size']`. `make db` rejects any other `multiCycleMode` on an `axi4_stream` interface. One burst is one AXI4-Stream packet.

- `maxTransferSize` counts beats. The channel sizes its burst buffer as `maxTransferSize` times the size of one `axi4StreamInfoSt`.
- `fixed_size`: every burst has `maxTransferSize` beats. The source fills `getWritePtr()` and calls `sendInfo(first)`.
- `api_list_size`: the source fills `getWritePtr()` and calls `sendInfo(first, beats)`. A per-beat source, `axi4_stream_src_bfm` or a model calling `sendInfoCycle()`, ends each burst with its `tlast` beat, and the channel sizes the burst from the beats up to it. No sink queues counts. A packet that runs past `maxTransferSize` beats with no `tlast` stops the run. A reset ends the packet in progress: `axi4_stream_src_bfm` drops its beats when reset asserts.
- `api_list_tracker`: the burst sits in a tag of the tracker that `trackerType:` names. The source sends `sendInfo(first, tag)`. The pins carry no tag, so a sink facing `axi4_stream_src_bfm` allocates each tag and queues it with `push_context()` ahead of the burst, and a source facing `axi4_stream_dst_bfm` frees each tag once the BFM has read it. A model on a tracker channel therefore has to know whether a BFM faces it, as on `rdy_vld` (see [Limits and known issues](#limits-and-known-issues)). Lane SK in `verif/bfmBench/model/mcLanes.h` does this.
- `axi4_stream_dst_bfm` reads a burst when its first beat goes on the pins and drives the model's `tlast`. The channel checks it and does not rewrite it: `tlast` high on a middle beat, or low on the last beat, stops the run with `the writer set TLAST`.
- On `fixed_size` and `api_list_tracker`, `axi4_stream_src_bfm` checks the HDL's `tlast` against the burst's end. `tlast` high on a middle beat, or low on the last beat, fails the run with `HDL drove TLAST off the end of a burst`. On `fixed_size` the BFM passes the beat on with the `tlast` its burst position gives, so the BFM's check is the only one that reports the fault.
- The channel keeps its burst buffer while one end is transactional, and `isMultiCycle()` says whether it does. Each BFM declares its own side per beat. The port thunker, the port socket and the A2C Pro tees move single beats, and stop the run on a channel that keeps a burst buffer.

On a channel without `multiCycleMode`, `tlast` is a bit of each beat. The BFMs pass it through and build no packets.

The multicycle bench lanes SF, SL and SK in [the test plan's Multicycle lanes](axi4_stream_testplan.md#multicycle-lanes) run all three modes in every topology, with faults that drop a beat, end a burst late, send a wrong tag, drive `tlast` on a middle beat, clear it on the last beat, and run a packet past `maxTransferSize`.

### Models written for one beat per call

Earlier releases ignored `multiCycleMode` on this type, so `sendInfo()` and `receiveInfo()` moved one beat whatever the interface set. With a mode set they now move one packet. A model written for one beat per call would send stale buffer contents, or lose every beat of a packet after the first, and the run would pass. The channel stops the run on the calls such a model makes:

- `sendInfo(info)` and `sendInfo(first, beats)` on `fixed_size` or `api_list_size` stop the run unless the model called `getWritePtr()` since the previous packet.
- `sendInfo(info)` on `api_list_tracker` stops the run, because it carries no tag.
- `receiveInfo()` stops the run when the previous packet had more than one beat and the receiver has never called `getReadPtr()`, `getReceiveBeatCount()`, `get_context()` or `push_context()`. A channel without `multiCycleMode` offered none of these, so a receiver that has called one of them reads packets. At the end of the simulation the channel reports the same loss for the last packet. A 1-beat packet loses nothing, because `info` is its only beat.

The message names three ways to fix the model:

1. Move whole packets. Fill `getWritePtr()` and send each packet with one `sendInfo()`, and read each packet's beats through `getReadPtr()` and `getReceiveBeatCount()`. On `api_list_tracker` the packet sits in a tracker tag: the sender names it in `sendInfo(first, tag)`, and the receiver reads it from `get_context()`, or from the tag it queued with `push_context()` when the sender is per-beat.
2. Keep one beat per call. Call `setCycleTransaction(PORTTYPE_OUT)` on the src port or `setCycleTransaction(PORTTYPE_IN)` on the dst port before the run starts, as in `end_of_elaboration()`, and use `sendInfoCycle()` and `receiveInfoCycle()`. The sender sets `tlast` on each packet's last beat.
3. Remove `multiCycleMode` from the interface. Each `sendInfo()` and `receiveInfo()` then moves one beat, as before.

`unittest/test_axi4_stream_packet_calls.py` runs each check, a packet sender and receiver on each mode, a tracker receiver that reads the tags it queued, and a receiver that reads only `getReceiveBeatCount()`.

## Verification support

- UVM agent: yes, `axi4_stream_uvm_pkg.sv`. One `axi4_stream_driver` serves both roles and switches on `cfg.role`. The `A2C_SRC` role drives beats from the sequence. The `A2C_DST` role drives `tready`, high on `ready_pct` percent of clocks, and always high under `no_backpressure`, which the generated env sets on a port with backpressure off. In paired mode `model_cmp` compares the beats of the two lanes in order, every field `do_compare` covers. `axi4_stream_tlast_rule` is an `a2c_rt_checker` unit rule that ends a unit on `tlast`.
- X/Z checker: `axi4_stream_xcheck`. It always checks `tvalid` and `tready`, and the other signals while `tvalid` is high. It checks `tuser` only under `CHECK_TUSER`, which the wrapper sets for a port that binds `tuser_t`.
- bfmBench: [test plan](axi4_stream_testplan.md). Lane A has 40-bit TDATA and no TUSER, lane B 64-bit TDATA with TUSER, and lane N 64-bit TDATA with `backpressure: false`. Rows are under `/hdl_tests/axi4_stream/` and `/model_tests/axi4_stream/` in `verif/bfmBench/rundir/regr_bfmBench.json`.
- Topologies: T0 to T5, as the test plan's topology table lists.
- UVM rows: `axi4StreamRelay` is the DUT of a generated UVM bench, with `smoke`, `random`, `rt`, `fail`, `sb_fault`, `rt_fire`, `model_mismatch` and `seed_repro` rows. They pass on Xcelium. The VCS row file lists the block but was not run ([test plan, UVM rows](axi4_stream_testplan.md#uvm-rows)).
- UVM loopback: `common/systemVerilog/uvm/loopback/axi4_stream_lb_tests.svh`.

## Limits and known issues

- `maxTransferSize` counts beats here, as `config/schema.yaml` says. The channel's multicycle constructor multiplies it by the size of one beat (`axi4_stream_channel.h`). The UVM agent has no `max_transfer_bytes`, so the value does not reach the UVM bench.
- `tdata_t` must be a whole number of bytes. A width that is not a multiple of 8 fails to compile (`static_assert` in `axi4_stream_channel.h`).
- On `api_list_tracker` a model has to know whether a BFM faces it. A sink facing a BFM source allocates and queues each tag, and a source facing a BFM sink frees each tag after the BFM reads it. Queuing tags whatever the source is would leak them, because a model source allocates its own. `api_list_size` has no such limit, because `tlast` ends each burst. See "Multicycle lanes" in the [test plan](axi4_stream_testplan.md#multicycle-lanes) and `document/source/modules/ROOT/pages/trackersAndInterfaces.adoc`.
- On `api_list_tracker`, `push_context()` queues at most 2,048 tags ahead of the bursts that use them, and stops the run past that (`common/systemc/multiCycleBase.h`, `push_context`).
- On a channel without `multiCycleMode` the BFMs do not check `tlast`. A packet is only a run of beats that ends with `tlast` high ([test plan, Departures from the proposal](axi4_stream_testplan.md#departures-from-the-proposal)).
- The bench has no `random` UVM row in `both`, because its model relay holds one beat per lane and the RTL relay two, and the run raises `A2C_MODEL_THROTTLE` ([test plan, Departures from the proposal](axi4_stream_testplan.md#departures-from-the-proposal)).
- The bench builds no second-clock rows and no S4 lane-check rows for this type ([test plan, Departures from the proposal](axi4_stream_testplan.md#departures-from-the-proposal)).
