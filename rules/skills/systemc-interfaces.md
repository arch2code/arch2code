---
name: systemc-interfaces
description: Guide for calling interface ports (rdy_vld, push_ack, pop_ack, req_ack, notify_ack, apb, memory, axi_read, axi_write, axi4_stream, ahb, status, external_reg, raw) in SystemC models, and for which ports a --delay run delays
---
# Skill: SystemC interfaces

## Purpose
Pick the right port call for each interface family in a SystemC model.

## References
*   `builder/base/SYSTEMC_API_USER_REFERENCE.md`, section "Communication Channels", covers every family. The channel source is `builder/base/interfaces/<type>/<type>_channel.h`, where the `_in_if` class is the dst side and the `_out_if` class is the src side.
*   Where hand-written code goes in `model/<block>.cppm`: **systemc-core**.

## Ports
*   The generator declares every port in the block's base class. Do not declare ports by hand.
*   Call a port's methods through `->`, as in `dataIn->read(v)`.
*   A register or memory the block owns is a member, not a port. See **systemc-core**.

### Register array ports
A child that takes a whole array register (`count:`, a `registerConnections:` row without `index:`) gets an `sc_vector` of ports. A child that takes one element (`index: k`) gets a plain port. A container that owns the array and gives it to children holds an `sc_vector` of channels. A leaf that owns the array and uses it itself holds `std::array< hwRegister<...>, N >` and no channels, as `blockA` in `examples/apbDecode` does. From `examples/mixed`:

```cpp
// blockFBase: the whole array
sc_vector< status_in< dRegSt > > rwArr;
// blockDBase: element 2 of rwArr
status_in< dRegSt > rwArr;
// blockB, the owner
sc_vector< status_channel< dRegSt > > rwArr;

// blockB constructor: the whole form binds the vector, the element form binds one channel
uBlockF0->rwArr.bind(rwArr);
uBlockD->rwArr(rwArr[2]);
```

*   Call an element as `rwArr[i]->read()`. Each element is its own `status` or `external_reg` port, with the calls in the table below.
*   To wait on every element, spawn one thread per element, as `blockF` does in its constructor:

    ```cpp
    for (size_t i = 0; i < REGARR_N; i++) {
        sc_spawn([this, i]() { rwWatch(i, rwArr[i]); }, sc_gen_unique_name("rwWatch", false));
    }
    ```

*   See **systemc-core** for an owned array.

## Calls per family
"Src" is the side that starts a transaction. "Dst" is the side that answers it.

| Family | Src side | Dst side |
| :--- | :--- | :--- |
| `rdy_vld` | `write(v)` | `read(v)` |
| `push_ack` | `push(v)` | `pushReceive(v)`, then `ack()` |
| `pop_ack` | `pop(v)` | `popReceive()`, then `ack(v)` |
| `req_ack` | `req(reqV, ackV)` | `reqReceive(reqV)`, then `ack(ackV)` |
| `notify_ack` | `notify()` | `waitNotify()`, then `ack()` |
| `apb` | `request(isWrite, addr, data)` | `reqReceive(isWrite, addr, data)`, then `complete(data)` on reads only |
| `memory` | `request(isWrite, addr, data)` | `reqReceive(isWrite, addr, data)`, then `complete(data)` on reads only |
| `axi_read` | `sendAddr(a)`, `receiveData(r)` | `receiveAddr(a)`, `sendData(r)` |
| `axi_write` | `sendAddr(a)`, `sendData(d)`, `receiveResp(b)` | `receiveAddr(a)`, `receiveData(d)`, `sendResp(b)` |
| `axi4_stream` | `sendInfo(i)` | `receiveInfo(i)` |
| `ahb` | `sendAddr(a, d)`, `d` ignored on reads, then `receiveResp(r)` | `receiveAddr(a, d)`, then `sendResp(r)` |
| `status` | `write(v)` | `readNonBlocking()` or `read()`, see below |
| `external_reg` | `reg_write_cmd(v)`, `readNonBlocking()`, see below | `read(v)`, `update_mirror(v)`, see below |
| `raw` | `write(v)` | `read(v)` |

Multi-cycle bursts (`writeClocked`, `readClocked`, `sendDataCycle`) are in **systemc-patterns**.

### `status`
*   `status` carries state, never control. It keeps only the latest value, so writes in one delta merge into one wake and an unchanged write raises no event. Never use it for busy, done, grant, interrupt, count or toggle signals, or for anything where the consumer must observe every change. A value the consumer needs only as it stands when read, such as a mode, enable or lock, is correct as `status` even when it gates a decision. `design-architecture.md`, section "`status` carries state, never control", gives the transactional replacements.
*   `readNonBlocking()` samples the current value.
*   `read()` blocks until a `write()` or a firmware write. A `write()` that repeats the current value raises no event, but the first `write()` always does, even when it matches the initial value. The initial value itself raises no event, so a thread that needs it at start-up samples it with `readNonBlocking()` first. `read()` can return the value it returned last, so compare with the last value seen.
*   `setExternalEvent(&ev)` replaces the port's own event, so `read()` then also returns when another port fires `ev`. There is no `isActive()`.

### `external_reg`
*   **Dst side, the block that owns the register.**
    *   `read(v)` blocks until firmware writes and returns the written value.
    *   `update_mirror(v)` publishes the value firmware reads back, without waking `read()`.
    *   `reg_write(v)` also wakes `read()`, so do not use it to publish from a block that loops on `read()`.
*   **Src side.** This is normally the generated register handler. It issues `reg_write_cmd(v)` and reads back with `readNonBlocking()`. A test driver emulating firmware uses `reg_write_cmd`. `write()` never wakes the owner's `read()`.

### `raw`
`raw` is a last resort. `read()` blocks until a value arrives, and `write()` blocks until the reader takes the value. Use it only at a design boundary to legacy or external IP that has a free-running data bus and no ready, valid or ack wires. Between arch2code blocks, use a handshaked family, and confirm with the user before proposing `raw`. The `raw` entry under "Interfaces & Interface Types" in `ARCH2CODE_AI_RULES.md` explains why.

### `ahb`
`ahb` is AHB-Lite with one manager and one subordinate. The manager is the src side, with port type `ahb_out<A, D>`. The subordinate is the dst side, `ahb_in<A, D>`.
*   `ahbAddrSt<A>` carries `haddr`, `htrans`, `hwrite`, `hsize`, `hburst` (`AHBBURST_*`) and `hprot`. `htrans` must be `AHBTRANS_NONSEQ` or `AHBTRANS_SEQ`, because IDLE and BUSY carry no transfer. `sendAddr` asserts on any other value.
*   `ahbRespSt<D>` carries `hrdata` and `hresp`. `hresp` true is ERROR.
*   HMASTLOCK belongs to a sequence of transfers, not to one address. The manager calls `hmastLock()` before the first transfer of a locked sequence and `hmastUnlock()` after the last one's `sendAddr`. Each transfer carries the lock state at its `sendAddr`. `hmastUnlock()` followed at once by `hmastLock()` starts a new sequence, and `ahb_dst_bfm` puts an unlocked IDLE between the two. Do not call `hmastLock()` or `hmastUnlock()` between a burst's beats. The BFM asserts on a SEQ whose lock differs from its burst's, and on a locked SEQ sent after an `hmastUnlock()` inside the burst.
*   The subordinate reads a transfer's lock with `receiveAddr(a, d, hmastlock)`. `hmastLocked()` is the current level, and `hmastUnlockEvent()` fires at the release, before any later transfer arrives. Test the level before waiting, because the release can come first: `while (ahbIn->hmastLocked()) wait(ahbIn->hmastUnlockEvent());`. A subordinate that ignores the lock keeps calling `receiveAddr(a, d)`.
*   `sendAddr(a, d)` carries a write's data with its address, because an AHB manager cannot stall its data phase and so has the data when it issues the address. `d` is ignored on a read. Call `receiveResp` once per transfer, in address order. The subordinate mirrors this with `receiveAddr(a, d)` and `sendResp`.
*   The address and the response run on separate sub-channels, so a manager that calls `sendAddr` from one thread and `receiveResp` from another sends the address of transfer N+1 while transfer N is in its data phase.
*   Behind `ahb_dst_bfm` the manager must have called `receiveResp` for a response by the end of the time step of the sample point, one resolution step before the falling edge, that ended its data phase. While the manager has a `sendAddr` the HDL has not yet taken, the deadline moves to the end of the time step in which the HDL takes it. A manager whose response thread is always waiting meets this, and so does one thread that calls `receiveResp` for N right after the `sendAddr` for N+1 returns, with or without `--delay`. A manager that collects responses later holds a response buffer the RTL does not have. The BFM keeps the response and reports `SystemC was not waiting for a response when the HDL ended the data phase`, which fails the run and which a UVM run also raises as `A2C_BFM_CONTRACT`. Give the model that buffer itself, for example a response thread that writes a `registeredFifo`.
*   Under `--delay`, behind `ahb_dst_bfm` the delay falls on the manager's `sendAddr`, which the BFM shows on the pins as IDLE or, inside a burst, BUSY. It never falls on a response, because an AHB manager cannot stall one: the response sub-channel logs `setTimed(...) ignored: no backpressure`. Behind `ahb_src_bfm` the delay falls on the subordinate's `sendResp`, which the BFM shows as wait states.

Here `busAddrSt` and `busDataSt` are the structures the interface binds:

```cpp
void blk::addrThread(void)
{
    ahbAddrSt<busAddrSt> a;
    a.htrans = AHBTRANS_NONSEQ;
    a.hsize = 2;                    // 4 bytes
    for (uint32_t i = 0; i < 4; i++) {
        a.haddr.addr = 0x100 + 4 * i;
        a.hwrite = (i < 2);
        busDataSt d;
        d.data = 0xA5;                  // ignored on a read
        ahbOut->sendAddr(a, d);
    }
}

void blk::respThread(void)
{
    while (true) {
        ahbRespSt<busDataSt> r;
        ahbOut->receiveResp(r);
        Q_ASSERT(!r.hresp, "ahb ERROR response");
    }
}
```

A subordinate takes one transfer at a time:

```cpp
void blk::subThread(void)
{
    while (true) {
        ahbAddrSt<busAddrSt> a;
        busDataSt d;
        ahbIn->receiveAddr(a, d);
        ahbRespSt<busDataSt> r;
        if (a.hwrite) {
            // store d at a.haddr
        } else {
            // fill r.hrdata from a.haddr
        }
        ahbIn->sendResp(r);
    }
}
```

`ahb` has no Python socket. `ahb_dst_bfm`, which drives an RTL subordinate, does not support reset after start-up and asserts if `rst_n` is low at a clock edge while a transfer is in its address or data phase.

Interfaces outside this table come from A2C Pro (`builder/pro/interfaces/`) or the user. Read their channel header for the calls.

## Ports that face HDL
In co-simulation and in a UVM bench a BFM joins a model's `rdy_vld` or `axi4_stream` port to HDL pins. Write the model transactionally. Call the port again as soon as the model can take or give the next beat, and never wait on the clock between port calls.

At each rising edge the BFM drives the pins from what the model is doing:
*   `rdy` (`tready`) is high while the model has a `read()` outstanding.
*   `vld` (`tvalid`) is high while the model has a `write()` outstanding. The `write()` returns on the edge the HDL takes the beat.
*   The BFM holds no beat of its own, so the model's own queuing is all the buffering the port has.

The blocking call already spends the transfer edge. A model that returns from `read()` or `write()`, waits for the next edge and then calls again has missed that edge, so the port moves one beat per two clocks. A transactional model must not wait on clock edges. The model still runs, at half rate. After 32 such beats in a row the BFM logs one notice for the port, which never fails the run, UVM included:

```text
tb.dut.din_bfm_inst:port tb.din: the model came back exactly one clock after each of 32 transfers in a row, so it waits on the clock between port calls and the port moves one beat per two clocks. A transactional model must not wait on clock edges: remove the wait from the model
```

The BFM counts a return only when the model called the port in the clock edge's own delta cycle or earlier, which is when a model that waits on the clock runs. A model that another channel wakes with a delta notification runs a delta later and is not counted. Nor is a model that a memory BFM wakes at the edge: the HDL paces it, not a wait of its own.

A model that reads one port and writes another in the same thread also moves one beat per two clocks. It comes back to its input only when its output write returns, on the edge the HDL takes the beat, too late to take an input beat on that edge. For one beat per clock, give the model a second thread with a channel between the two, the queuing an RTL output register gives.

A multicycle `rdy_vld` burst is the exception to the no-beat rule. The dst BFM takes the whole burst from the model when its first beat goes on the pins.

## Timed delays
`--delay` and `--delayMode` insert delays into a block's interface calls. They exist to expose ordering problems between interfaces in timed and tandem runs. They do not model hardware latency.

The YAML decides which channels take a delay:

| Interface type | Delay |
| :--- | :--- |
| `status`, `memory`, `raw`, `external_reg` (`timing: fixed`) | Never. The channel ignores `setTimed`. |
| `rdy_vld`, `axi4_stream` | Yes, unless backpressure is off on any port the channel joins. |
| `ahb` | Yes, except on the response sub-channel when `ahb_dst_bfm` drives an RTL subordinate. See `ahb` above. |
| Every other type | Always. |

RTL on the far side of a channel that ignores `setTimed` cannot wait for a delayed call, so a delay there loses beats or accesses. For a Pro or project interface type, read `timing:` and `backpressure:` in its `_if.yaml`.

A delay run logs each channel that ignores `setTimed` once, with the reason:

```text
blockB.blockB_rwD:setTimed(10ns) ignored: fixed timing
producer.consumer_video:setTimed(10ns) ignored: no backpressure
```

Turn backpressure off when nothing may stall the stream. Either the producer ignores `rdy` (`tready` for `axi4_stream`), or the consumer always holds it high, as in a valid-only video stream. Set it on the `interfaces:` entry:

```yaml
interfaces:
  video_rgb_stream:
    interfaceType: rdy_vld
    desc: "RGB video, valid only"
    backpressure: false
    structures:
      - {structure: rgb_st, structureType: data_t}
```

*   Other interface types reject the key at `make db`.
*   A `ports:` row overrides the entry for that port.
*   A channel takes the delay only if every port it joins has backpressure on.
*   A container port has backpressure off when the child port it maps to has it off, at any depth.

An excludeInst testbench builds the channels between itself and the DUT in `<DUT>Channels`. Those channels see only the DUT's ports, not the peers in the External, so set the value on the `interfaces:` entry or on the DUT's `ports:` row.

Nothing delays a channel with backpressure off, so gaps between beats have to come from the testbench source.

Generated code passes the value to the channel constructor, `BACKPRESSURE_ALLOWED` or `BACKPRESSURE_NONE`. A `rdy_vld` or `axi4_stream` channel constructed by hand in user code takes the same required argument: `rdy_vld_channel<data_st> ch("ch", "blk", BACKPRESSURE_NONE);`.

The generated `setTimed` sets every port and then calls `setTimedLocal`. The YAML covers the usual cases. Override `setTimedLocal` only for a port whose behavior depends on the test configuration, such as a `rdy_vld` port whose RTL peer ignores `rdy` in one `--cfg` mode. It can remove a delay but cannot restore one on a channel that ignores `setTimed`. In an RTL run the block whose `setTimed` the run calls is the Verilator wrapper, `verif/<block>_hdl_sc_wrapper.h`, which derives from the block's base class and not from the model, so the override goes in the wrapper's user region. In a model run it goes in the model:

```cpp
// Local override of the interface delays
void setTimedLocal(int nsec, timedDelayMode mode) override {
    // In some --cfg modes the RTL sink ignores rdy on pix_out, so it cannot wait
    // for a delayed write. m_sinkIgnoresRdy is this block's own flag, set from
    // the test configuration.
    if (m_sinkIgnoresRdy) {
        pix_out->setTimed(0, TIMED_DELAY_FIXED_INIT);
    }
}
```

An existing `setTimedLocal` override that zeroes a `memory`, `status`, `raw` or `external_reg` port is now redundant. Remove it.

A block that forwards `setTimed` to the memories it owns, as in `mems.setTimed(nsec, mode)`, delays its own memory accesses. Owned memories are block members, not channels, so `timing: fixed` does not stop their delay.

## Shared events
Servicing several ports from one thread uses `setExternalEvent` and `isActive()`. **systemc-synchronization** lists which families support them and gives the pattern.
