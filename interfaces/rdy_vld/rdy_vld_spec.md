# rdy_vld interface

`rdy_vld` carries one `data_t` value per transfer from a source to a destination. A beat moves on each rising edge where `vld` and `rdy` are both high, so the link can move one beat per clock. Choose it for streams and pipelines between blocks, and for any link that must run at full rate. Choose `push_ack` when the destination acknowledges each item and one transfer every two clocks is enough. Choose `req_ack` when the source needs an answer, and `axi4_stream` when the stream needs the AXI4-Stream side signals `tlast`, `tkeep`, `tid`, `tdest` or `tuser`. A `rdy_vld` channel can also carry multicycle bursts: a model moves a burst as one transaction, and the pins move it as plain beats.

## Signals

| Signal | Driven by | Type or width | Meaning |
| :--- | :--- | :--- | :--- |
| `vld` | src | 1 bit | The source offers `data` in this cycle. |
| `data` | src | `data_t`, the width of the bound structure | The payload. It is defined only while `vld` is high. |
| `rdy` | dst | 1 bit | The destination takes the offered beat at the next rising edge. |

The modports, from [rdy_vld_if.sv](rdy_vld_if.sv). [rdy_vld_if.yaml](rdy_vld_if.yaml) lists the same directions under `modports:`.

```systemverilog
modport src  (output vld, data, input rdy);
modport dst  (input vld, data, output rdy);
```

## Block diagram

```mermaid
flowchart LR
    src[src block] -- vld --> dst[dst block]
    src -- data --> dst
    dst -- rdy --> src
```

## Protocol

1. A beat transfers on each rising edge where `vld` and `rdy` are both high.
2. The source raises `vld` without waiting for `rdy`. A FIFO whose `vld` follows its occupancy meets this rule.
3. Once `vld` is high, the source holds `vld` and `data` unchanged until the edge that transfers the beat. It never withdraws an offered beat. Where the RTL is the source, `rdy_vld_src_bfm` checks this on a port with backpressure: an edge out of reset with `vld` high and `rdy` low must be followed by an edge with `vld` still high and the same beat, or the run fails with `HDL lowered vld or changed the beat between an edge with rdy low and the next edge`. A `backpressure: false` source may drop a beat the sink did not take (rule 7), and the `SystemC stalled a backpressure: false producer` check covers that port.
4. `rdy` may wait for `vld`. It may follow its own port's `vld` and `data` combinationally.
5. `rdy` never depends combinationally on an input of another port. The one exception is a pass-through stage whose `rdy` is the downstream `rdy`.
6. `vld` still high after a transfer offers the next beat, so back-to-back beats move one per clock.
7. With `backpressure: false` the destination holds `rdy` high outside reset, and the source may ignore `rdy`.
8. In reset `vld` is low and nothing transfers.

Each diagram shows one value per clock. A registered signal changes just after the rising edge that starts its cycle. `^` marks each edge that transfers a beat.

A single transfer into a destination that is already ready. The beat moves on edge 2.

```text
edge      0     1     2     3     4     5
clk     __/--\__/--\__/--\__/--\__/--\__
vld     ________/-----\_________________
data    xxxxxxxx|D0   |xxxxxxxxxxxxxxxxx
rdy     --------------------------------
transfer              ^
```

Back-to-back beats at full rate. The source keeps `vld` high and changes `data` after each transfer.

```text
edge      0     1     2     3     4     5     6
clk     __/--\__/--\__/--\__/--\__/--\__/--\__
vld     ________/-----------------\___________
data    xxxxxxxx|D0   |D1   |D2   |xxxxxxxxxxx
rdy     --------------------------------------
transfer              ^     ^     ^
```

Backpressure. The destination holds `rdy` low for two clocks. The source holds `D0` until edge 4 transfers it, then offers `D1`.

```text
edge      0     1     2     3     4     5     6     7
clk     __/--\__/--\__/--\__/--\__/--\__/--\__/--\__
vld     ________/-----------------------\___________
data    xxxxxxxx|D0               |D1   |xxxxxxxxxxx
rdy     --------\___________/-----------------------
transfer                          ^     ^
```

A multicycle burst of four beats, for example a `fixed_size` channel with `maxTransferSize: 32` and an 8-byte `data_t`. The pins carry plain beats and no burst boundary. The destination stalls once inside the burst, and `B1` waits for edge 4.

```text
edge      0     1     2     3     4     5     6     7     8
clk     __/--\__/--\__/--\__/--\__/--\__/--\__/--\__/--\__
vld     ________/-----------------------------\___________
data    xxxxxxxx|B0   |B1         |B2   |B3   |xxxxxxxxxxx
rdy     --------------\_____/-----------------------------
transfer              ^           ^     ^     ^
```

## Declaring it in YAML

[rdy_vld_if.yaml](rdy_vld_if.yaml) declares one parameter, `data_t`, of `datatype: struct`. The `interfaces:` entry binds it to a structure. From `examples/twoClk/ip/yaml/twoClkIp.yaml`:

```yaml
interfaces:
    twoClkDataIf:
        desc: "twoClkIpSrc -> assembler sink data stream"
        interfaceType: rdy_vld
        structures:
            - { structure: twoClkDataSt, structureType: data_t }
```

A connection names the interface and its two ends. From `examples/twoClk/yaml/twoClk.yaml`. The second row puts both ends on the container clock `clkSlow`:

```yaml
connections:
    - { interface: twoClkDataIf, src: uIpSrc, srcport: out, dst: uSink, dstport: in }
    - { interface: twoClkDataIf, src: uSlowTick, srcport: out, dst: uSlowSink, dstport: in, clock: clkSlow }
```

The type-specific keys of an `interfaces:` entry:

| Key | Where | Effect |
| :--- | :--- | :--- |
| `backpressure: false` | `interfaces:` entry, or a `ports:` row for one port | The stream is valid only. The destination must hold `rdy` high, and the channel ignores `--delay`. The default is `true`. A `ports:` row overrides the entry for its port. |
| `multiCycleMode` | `interfaces:` entry | `fixed_size`, `api_list_size`, `api_list_tracker` or `header_tracker`. See [Multicycle transfers](#multicycle-transfers). |
| `maxTransferSize` | `interfaces:` entry; a `connections:` row overrides it | The burst size in bytes for `fixed_size`, and the largest burst for `api_list_size`. A literal or a constant. |
| `trackerType` | `interfaces:` entry | The tracker whose buffers hold the bursts of an `api_list_tracker` or `header_tracker` channel. Required on `api_list_tracker`. On `header_tracker` it defaults to the tracker the beat structure's tracker field names. |

A valid-only stream, from `verif/bfmBench/yaml/rdyVld.yaml`:

```yaml
    rvPay37NbpIf:
        interfaceType: rdy_vld
        desc: "Lane N, 37-bit payload, valid only: the sender ignores rdy and every receiver holds it high"
        backpressure: false
        structures:
            - { structure: pay37St, structureType: data_t }
```

A channel takes a `--delay` only when every port it joins has backpressure on. A container port has backpressure off when the child port it maps to has it off, at any depth.

## SystemC model API

The generated base class declares each port: `rdy_vld_out< data_t >` on the source and `rdy_vld_in< data_t >` on the destination. Call a port through `->`, as in `out->write(d)`. The channel is [rdy_vld_channel.h](rdy_vld_channel.h).

Source side, `rdy_vld_out`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `write(v)` | the reader takes `v` | Against RTL through a dst BFM it returns in the clock whose closing edge transfers the beat: at a sample point, or at that edge when the BFM read `rdy` low at both sample points. Under `--delay` it waits out the delay first. |
| `write(v, context)` | the reader takes the burst | Multicycle `api_list_size` and `api_list_tracker` only. `context` is the burst size in bytes, or the tracker tag. |
| `writeClocked(beat)` | the last beat of a burst: the reader takes the burst. Any other beat: one delta cycle | Multicycle, one beat per call. On a channel with no `multiCycleMode` it is `write()`. |
| `getWritePtr()` | does not block | The burst buffer for `fixed_size` and `api_list_size`. Fill it before `write()`. It asserts on a channel with a tracker. |
| `get_rdy()` | does not block | True while a reader waits in `read()`. |

Destination side, `rdy_vld_in`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `read(v)`, `read()` | a writer's beat | Calling `read()` is the only way to signal ready. Against RTL through a src BFM, `rdy` is high while the call waits, and the call returns on the edge that transfers the beat. |
| `readClocked(beat)` | first beat of a burst: the whole burst. Any later beat: one delta cycle | Multicycle, one beat per call. On a channel with no `multiCycleMode` it is `read()`. |
| `peek(v)` | a beat is offered | Copies the beat without taking it and does not raise `rdy`. A later `read()` takes it. Behind a src BFM it returns at the offer point, halfway through the clock's high phase. If reset asserts or the RTL lowers `vld` with no handshake, the BFM withdraws the beat, and `read()` takes the next one. On a port with backpressure that drop also fails the run (rule 3). On a burst channel it returns the burst's first beat, and during a burst the beat `readClocked()` gives next. |
| `isActive()`, `isNotActive()` | does not block | Whether a beat is offered. |
| `get_rdy()` | does not block | True while a reader waits in `read()`. |
| `setExternalEvent(&ev)` | does not block | Adds `ev` to the channel's own events, so one thread can service several ports. Each write and each BFM offer also notifies `ev`. |
| `push_context(n)` | does not block | Queues the size in bytes, or the tag, of a coming burst, before its first beat. On `api_list_size` a model reader queues every size whatever its writer is, and the channel ignores the queue when the writer is a transactional model. On `api_list_tracker` only a reader whose writer is a BFM queues tags, see [Multicycle transfers](#multicycle-transfers). |
| `getReadPtr()` | does not block | The data of the burst `read()` last returned. It asserts on a channel with a tracker. |
| `getReadBufferSize()` | does not block | The size in bytes of the burst `read()` last returned, on `fixed_size` and `api_list_size`. |
| `get_context()` | does not block | The size or tag of the burst `read()` last returned, on `api_list_size` and `api_list_tracker`. It asserts on any other channel. |
| `get_max_size()` | does not block | The channel's `maxTransferSize`. |

A model writer facing RTL. The dst BFM shows the writer's beat on the pins and completes `write()` once the transfer is certain:

```mermaid
sequenceDiagram
    participant M as Model writer thread
    participant C as rdy_vld_channel
    participant B as rdy_vld_dst_bfm
    participant P as RTL pins
    M->>C: write v
    C->>B: offered v through the external event
    B->>P: vld high and data v at the drive point
    P->>B: rdy high at a sample point
    B->>C: read v
    C-->>M: write returns
    Note over P: the next rising edge transfers v
```

A model reader facing RTL. The src BFM raises `rdy` while the reader waits and writes the beat into the channel on the transfer edge:

```mermaid
sequenceDiagram
    participant M as Model reader thread
    participant C as rdy_vld_channel
    participant B as rdy_vld_src_bfm
    participant P as RTL pins
    M->>C: read
    C->>B: readEnteredEvent
    B->>P: rdy high
    P->>B: vld high and data v at the rising edge
    B->>C: writeClocked v
    C-->>M: read returns v
```

Timing class and delays:

- `timing: elastic`. A handshake paces each beat, so idle cycles change only timing.
- Backpressure defaults to on and is overridable (`backpressure: { default: true, overridable: true }`). The generator passes `BACKPRESSURE_ALLOWED` or `BACKPRESSURE_NONE` to every channel it builds. A channel built by hand in user code must pass one: `rdy_vld_channel<data_st> ch("ch", "blk", BACKPRESSURE_NONE);`.
- `--delay` delays `write()`: the call waits out the delay before it offers the beat. `read()` takes no delay, except on the channel of a src BFM, where the BFM writes only a beat the RTL hands over at a handshake. There `read()` waits out the delay before it raises ready, so the RTL sees ready held low, and the BFM's `write()` takes no delay. A channel with backpressure off ignores `setTimed` and logs it once, for example `setTimed(10ns) ignored: no backpressure`.

Pacing against RTL:

- Write the model transactionally. Call the port again as soon as the model can take or give the next beat.
- A model that returns from `read()` or `write()`, waits for the next clock edge and calls again moves one beat per two clocks. After 32 such beats in a row the BFM logs one notice for the port, `the model came back exactly one clock after each of 32 transfers in a row`. The run still passes.
- A model that reads one port and writes another in one thread moves one beat per clock while the RTL's `rdy` is high. Its `write()` returns at a sample point, so its next `read()` raises `rdy` before the edge.
- The BFMs hold no beat of their own. The model's own queuing is the port's only buffering.

One thread writes a port at a time. A second writer fails `multiple threads driving interface, did you set multiwrite?`, and `setMultiDriver()` fails `multiple drivers on <name> rdyVld interface is invalid`.

## RTL usage

A source port is `rdy_vld_if.src` and a destination port is `rdy_vld_if.dst`. The generator declares both inside the generated region, so hand-written logic goes after `// GENERATED_CODE_END`.

A source, from `examples/twoClk/rtl/twoClkSlowTick.sv`. `vld` comes from the `pending` flop and never from `rdy`, and the source advances only on a transfer:

```systemverilog
        out.vld = pending;
        out.data.data = tick;
        if (out.vld && out.rdy) begin
            n_pending = 1'b0;
            n_tick = tick + 1'b1;
        end
```

A destination that can take a beat on every clock, from `examples/twoClk/rtl/twoClkSink.sv`:

```systemverilog
    assign in.rdy = 1'b1;

    always_comb begin
        n_received = received;
        n_lastData = lastData;
        if (in.vld) begin
            n_lastData = in.data.data;
```

A pass-through stage, from [rtl-interfaces](../../rules/skills/rtl-interfaces.md) section 3:

```systemverilog
always_comb begin
    dataOut.vld  = dataIn.vld;
    dataOut.data = process(dataIn.data);
    dataIn.rdy   = dataOut.rdy;
end
```

Rules the RTL follows:

- The source never derives `vld` from `rdy`. It holds `vld` and `data` until the transfer.
- `rdy` may follow its own port's `vld` and `data`, and may pass a downstream `rdy` through. It never follows any input of another port in the same clock: no arbiter grant, interlock or other port's data. Decide such a choice at a clock edge and drive `rdy` from a flop. The dst BFM fails a run whose `rdy` falls after its sample point with `HDL lowered ready after the sample point where the model's call completed`.
- `data` may be anything while `vld` is low. The X/Z checker tests it only while `vld` is high.
- A `backpressure: false` destination ties `rdy` high outside reset, as `twoClkSink` does.
- Drive boundary outputs from flops on the port's rising clock edge. A pin that changes between the falling edge and the next rising edge breaks the BFM pin timing that `rdy_vld_testplan.md` calls R1.
- Hold `vld` low in reset.
- Where synthesis reports a long path through the port, put a register slice there, such as an A2C Pro `rdyVldFifo` with `DEPTH` 2.

## Reset

- The RTL source holds `vld` low in reset, and nothing transfers on an edge in reset.
- `rdy_vld_src_bfm` starts on the first rising edge out of reset. A beat the BFM offered to the model is withdrawn on a rising edge in reset, so `isActive()` is false there. A beat the HDL transfers in reset is still delivered to the model, but the BFM counts only transfers out of reset. RTL that keeps `vld` low in reset never hits that case.
- `rdy_vld_dst_bfm` drives nothing until the first rising edge out of reset. When a later reset asserts, the BFM drives `vld` and `data` to 0 in the same timestep, without waiting for a clock edge. It keeps the outstanding beat and drives it again one step after the first rising edge out of reset, the same way it drives a `write()` the model makes in reset. The HDL takes that beat once, in order, and the model's `write()` returns at that handshake. A burst continues from the beat that was on the pins.
- The model and its channels have no mid-run reset. The model keeps its place in the sequence across a reset, and no beat is dropped. A `write()` that returned at the sample point before the reset asserted has already completed, and the BFM drives its beat again after the reset, where the HDL takes it. The co-simulation wrapper asserts reset only at the start, so only the reset probe shows a mid-run reset.
- The UVM `A2C_SRC` driver drives `vld` and `data` to 0 until reset release. The `A2C_DST` driver drives `rdy` from time 0, high from the start on a `backpressure: false` port.
- `unittest/test_rdy_vld_reset_probe.py` covers a reset with a beat outstanding and stalled, with the reader away or polling `isActive()`, inside a burst on both BFMs, and with a `write()` made inside the reset (row G9 of the [test plan](rdy_vld_testplan.md)).

## Multicycle transfers

[rdy_vld_if.yaml](rdy_vld_if.yaml) lists `multicycle_types: ['fixed_size', 'api_list_tracker', 'api_list_size', 'header_tracker']`. A multicycle channel moves a burst of several beats as one transaction between models. A model fills or reads the burst in a buffer, and the BFM moves it beat by beat on the pins.

| Mode | Burst size comes from | Burst data lives in | Writer call | Reader call |
| :--- | :--- | :--- | :--- | :--- |
| `fixed_size` | `maxTransferSize`, in bytes, the same for every burst | the channel's ping-pong buffer | fill `getWritePtr()`, then `write(first)` | `read(first)`, then `getReadPtr()` |
| `api_list_size` | the writer's `write(first, bytes)`, or the reader's `push_context(bytes)` | the channel's ping-pong buffer, `maxTransferSize` bytes long | fill `getWritePtr()`, then `write(first, bytes)` | `read(first)`, then `getReadPtr()` and `getReadBufferSize()` |
| `api_list_tracker` | the length of the tracker tag, set with the tracker's `setLen()` | the backdoor buffer of tag `t` in the `trackerType` tracker | fill the tag's buffer, then `write(first, t)` | `read(first)`, then `get_context()` for the tag |
| `header_tracker` | the length of the tag in the tracker field of every beat, set with the tracker's `setLen()` | the backdoor buffer of that tag in the `trackerType` tracker | fill the tag's buffer, then `write(first)` | `read(first)`, then the tag from its tracker field |

How each mode behaves:

- A burst has `ceil(size / sizeof(data_t))` beats. A size that ends in a part beat still moves the whole last beat.
- The value passed to `write()` and returned by `read()` is the burst's first beat. The rest of the burst is in the buffer.
- On `api_list_size` the pins carry no burst boundary, so a model reader queues each burst's size with `push_context()` before the burst's first beat. It queues them whatever its writer is. When the writer is a transactional model, the channel takes the size from `write()` and ignores the queue, so the reader does not ask what faces it. Without the queue a BFM writer or a `writeClocked()` writer asserts `Write attempting to perform transaction without setting transaction size`.
- On `api_list_tracker` a transactional writer gives the tag in `write(first, t)`. A cycle-based writer, such as a src BFM or a model on `writeClocked()`, takes the tag the reader queued with `push_context()`, or with none queued, the tag in the tracker field of the burst's first beat. The channel stops the run with `no tracker field in the first beat, and no push_context` when there is neither. The pins carry no tag, so a model reader whose writer is a BFM allocates each tag and queues it, and a model writer whose reader is a BFM frees each tag once the BFM has read it. This is the one case where a model asks whether a BFM faces it (see [Limits and known issues](#limits-and-known-issues)).
- `mcReader` in `verif/bfmBench/model/mcLanes.h` queues every size on lane RL, and queues tags on lane RK only when a BFM faces it.
- `getWritePtr()`, `getReadPtr()` and `getReadBufferSize()` assert on an `api_list_tracker` or `header_tracker` channel. Use the tracker's backdoor pointer for the tag.
- A model that moves beats one at a time uses `writeClocked()` and `readClocked()`, and calls `setCycleTransaction()` on its port. Call it before the run starts, in the module's `end_of_elaboration()` (the axi4_stream_spec.md rule): the call can create or drop the channel's burst buffer, which a thread blocked on the channel may be using, so a call once the run has started stops it with a `Q_ASSERT` that names the channel. Each BFM declares its own end the same way, from its `end_of_elaboration()`. A channel keeps its burst buffer while at least one end is transactional. When both ends are cycle-based it has no buffer, and each beat is a transaction of its own.
- `rdy_vld_dst_bfm` reads a whole burst from the model with `readClocked()` when it starts the burst, then drives one beat per clock at the rate the RTL's `rdy` allows. The writer's `write()` therefore returns when the BFM starts the burst, before the RTL takes the first beat.
- `rdy_vld_src_bfm` hands a burst to the model once the burst's last beat has transferred. A model relay that reads from a src BFM sees each burst later than the RTL would: 1 clock later for a 2-beat burst and 3 clocks later for a 4-beat burst. After that the lanes move a beat per clock.
- On `header_tracker` every beat carries its burst's tag in a tracker field, so the pins carry it too, and neither end queues tags. The channel keeps each burst in the tracker that `trackerType` names, or, with no `trackerType`, in the one the beat structure's tracker field names. `unittest/test_multicycle_header_tracker.py` moves bursts between models on both APIs and through both BFMs.
- `make db` rejects `api_list_tracker` on an interface with no `trackerType`, because the channel has no other way to find the tracker.
- `make db` rejects a `multiCycleMode` that the type does not list, so `header_size` is refused on `rdy_vld` (`pysrc/processYaml.py`). A transactional `write()` does not read the header's length field, so a `header_size` burst would take `maxTransferSize` bytes whatever the header says.

An `api_list_size` and an `api_list_tracker` interface, from `verif/bfmBench/yaml/multicycle.yaml`:

```yaml
    mcRvListIf:
        interfaceType: rdy_vld
        desc: "Lane RL, 64-bit beats in bursts whose size the sender or the receiver gives"
        multiCycleMode: api_list_size
        maxTransferSize: MC_RV_BYTES
        structures:
            - { structure: pay64St, structureType: data_t }
    mcRvTagIf:
        interfaceType: rdy_vld
        desc: "Lane RK, 64-bit beats in bursts held in the mcTag tracker's buffers"
        multiCycleMode: api_list_tracker
        trackerType: mcTag
        structures:
            - { structure: pay64St, structureType: data_t }
```

A transactional `api_list_size` writer, from `examples/nested/model/producer.cppm`:

```cpp
        uint8_t * data = outPort->getWritePtr(); // get a pointer to the backdoor data buffer
        memset(data, testCase, testSize);

        outPort->write(test, testSize); // passing in size to the write function to provide context in variable size case
```

The matching reader, from `examples/nested/model/consumer.cppm`. It queues every size first. That is safe whatever the writer is, because the channel ignores the queue when the writer is transactional:

```cpp
    for( auto testSize : testSizes )
    {
        inPort->push_context(testSize);
    }
    int testCase = 0;
    for( auto testSize : testSizes )
    {
        inPort->read(test);
        uint8_t *data = inPort->getReadPtr();
```

A cycle-based writer on the same kind of channel, from `examples/nested/model/producer.cppm`:

```cpp
void producer::end_of_elaboration()
{
    src_clock_dest_trans_rv_size->setCycleTransaction();
    ...
}
...
        for(int cycle=0; cycle<num_cycles; cycle++)
        {
            src_clock_dest_trans_rv_size->writeClocked(test);
        }
```

## Verification support

- UVM agent: yes, [rdy_vld_uvm_pkg.sv](rdy_vld_uvm_pkg.sv). The roles are `A2C_SRC`, which drives `vld` and `data` from sequence items into a DUT `dst` port, and `A2C_DST`, which drives `rdy` for a DUT `src` port. Each item has `data` and `gap`, the idle clocks before the beat. The `A2C_DST` knobs are `ready_pct` (default 100), `burst` (default 0), `burst_max` (default 8) and `no_backpressure`, which the env sets on a `backpressure: false` port. The monitor reports `A2C_HOLD` when a stalled source on a port with backpressure drops `vld` or changes `data`, and `A2C_STALL` when a `backpressure: false` destination holds `rdy` low. In paired mode `model_cmp` on the `A2C_DST` role compares each beat of the two lanes in order. `rdy` and `vld` timing are not compared.
- X/Z checker: [rdy_vld_xcheck.sv](rdy_vld_xcheck.sv), module `rdy_vld_xcheck`. It checks `vld` and `rdy` on every clock and `data` while `vld` is high, from the first reset release on.
- BFM bench: `verif/bfmBench`, `+bench=rdy_vld` and `+bench=rdy_vld_clk2`. The requirements and the rows that prove them are in the [test plan](rdy_vld_testplan.md). Requirement Q14 and the section "Multicycle lanes" cover the multicycle modes. The lanes carry 1, 37, 64 and 130 bits, a `backpressure: false` lane, and fixed bursts of 1, 2 and 4 beats. The multicycle bench, `+bench=multicycle`, adds the `api_list_size` and `api_list_tracker` lanes RL and RK.
- Topologies: T0 runs models only. T1 puts the RTL sender behind src BFMs, T2 the RTL receiver behind dst BFMs, and T3 the RTL relay between both. T4 is RTL throughout and is the reference. T5 puts both BFMs face to face around a model relay. `rdy_vld_clk2` repeats T0 to T4 on a 7 ns clock.
- UVM rows: the relay block `rdyVldRelay` is the DUT on Xcelium or VCS, in `model`, `rtl` and `both` DUT modes. `random` runs in `model` and `rtl` only. The [test plan](rdy_vld_testplan.md), section "UVM rows", lists the rows and their controls.
- [SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md) sections 9.10 to 9.12 describe the agent, the BFM contract under UVM and paired mode.

## Limits and known issues

- The model has no mid-run reset. `rdy_vld_dst_bfm` keeps the beat across a later reset, with `vld` low, and drives it again after the reset, so the HDL sees after the reset a beat it was offered before it. A `write()` that returned at the sample point just before the reset has already completed, although the HDL takes its beat only after the reset.
- A model that waits on the clock between port calls runs at one beat per two clocks. The BFM logs one notice per port and the run passes. See Q9 in the [test plan](rdy_vld_testplan.md).
- A rdy_vld pin carries no burst boundary. RTL cannot check where a burst ends, and a burst that ends one beat late leaves the RTL stream correct. Only a model receiver whose writer is a model catches it. A model receiver behind a src BFM takes the sizes it queued itself, so it sees the stream as correct too. See "Multicycle lanes" in the [test plan](rdy_vld_testplan.md).
- On `api_list_tracker` a model has to know whether a BFM faces it. A reader facing a BFM writer allocates and queues each tag, and a writer facing a BFM reader frees each tag after the BFM reads it. Queuing tags whatever the writer is would leak them, because a model writer allocates its own. See "Multicycle lanes" in the [test plan](rdy_vld_testplan.md) and `document/source/modules/ROOT/pages/trackersAndInterfaces.adoc`.
- A src BFM hands a burst to the model only after its last beat, which delays a model relay's output and turns off the exact-clock checks in the multicycle T5 rows. See "Multicycle lanes" in the [test plan](rdy_vld_testplan.md).
- A beat whose `vld` or `data` comes through a combinational path from an input of the same clock, or from another clock, is offered at the next clock's offer point instead, and that timing may differ by simulator. The data and order do not change. See [SYSTEMC_API_USER_REFERENCE.md](../../SYSTEMC_API_USER_REFERENCE.md) section 4.1, "BFM Side".
- The UVM `random` row does not run in `both`. The bench's model relay holds one beat per lane and its RTL relay two, so paired mode raises `A2C_MODEL_THROTTLE`. See the [test plan](rdy_vld_testplan.md), section "Departures".
- G14 is not built in T1: the paced model relay there writes through a channel, so the BFM does not count it as clock-paced. See "Rows not built" in the [test plan](rdy_vld_testplan.md).
