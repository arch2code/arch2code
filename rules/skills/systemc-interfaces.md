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
*   Read a `status` element with `rwArr[i]->readNonBlocking()` where the block decides, as for a scalar port. No thread waits on its changes (**review-model** section 3). `blockF` checks every element of `rwArr` when firmware writes its `extFArr`.
*   An `external_reg` element the block answers needs its own thread blocked in `read()`. Spawn one per element in the constructor, as `blockD` does for `extArr`:

    ```cpp
    for (size_t i = 0; i < REGARR_N; i++) {
        sc_spawn([this, i]() { extModel(i, extArr[i]); }, sc_gen_unique_name("extModel", false));
    }
    ```

    Copy only the per-element threads from `blockD`. Its `extRwTrack` thread waits on `rwArr->read()`, a `status` change, which breaks **review-model** section 3.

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
| `apb` | `request(isWrite, addr, data)` (a write is posted); `requestWithResponse(...)` waits and returns `PSLVERR` | `reqReceive(isWrite, addr, data)`, then `complete(data, slverr)`; required for reads and response-aware writes, ignored for posted writes |
| `memory` | `request(isWrite, addr, data)` | `reqReceive(isWrite, addr, data)`, then `complete(data)` on reads only |
| `axi_read` | `sendAddr(a)`, `receiveData(r)` | `receiveAddr(a)`, `sendData(r)` |
| `axi_write` | `sendAddr(a)`, `sendData(d)`, `receiveResp(b)` | `receiveAddr(a)`, `receiveData(d)`, `sendResp(b)` |
| `axi4_stream` | `sendInfo(i)` | `receiveInfo(i)` |
| `ahb` | `sendAddr(a, d)`, `d` ignored on reads, then `receiveResp(r)`; as a register bus, `request(...)` and `requestWithResponse(...)` as `apb`, but every write waits for its response | `receiveAddr(a, d)`, then `sendResp(r)`; as a register bus, `reqReceive(...)`, then `complete(data, error)` for every request |
| `status` | `write(v)` | `readNonBlocking()` or `read()`, see below |
| `external_reg` | `reg_write_cmd(v)`, `readNonBlocking()`, see below | `read(v)`, `update_mirror(v)`, see below |
| `raw` | `write(v)` | `read(v)` |

Multi-cycle bursts (`writeClocked`, `readClocked`, `sendDataCycle`) are in **systemc-patterns**.

### A send returns before the handshake edge
A `rdy_vld`, `axi4_stream` or AXI send (`write`, `sendInfo`, `sendAddr`, `sendData`, `sendResp` and their `Cycle` forms) blocks until the receiver takes the value. When the receiver is RTL, the BFM returns it in the clock whose closing rising edge takes the beat, at the first sample point where ready is high. The first sample point is one time-resolution step after the BFM drove the beat, or the offer point, halfway through the high phase, if that is later. If ready is low there, the last sample point, one step before the falling edge, reads it again. The transfer is certain there, so the model's next call is on the pins before that edge. When ready is already high at each send, a model can send on several ports in one clock: each send returns one step after it goes on the pins. A send driven at the last sample point has no sample point in that clock, because RTL ready that follows the beat's pins settles some deltas after them. For that send, or one whose ready is low at both points, the BFM reads ready at the next rising edge. If it is high there, the send returns at that edge. If not, the BFM reads it again at the next clock's sample points. A burst sent with `writeClocked` returns when the burst's first beat goes on the pins. The `_ack` and `apb` dst BFMs complete the model's call the same way. Src BFMs hand the model its values at the offer point, and `status_src_bfm` one step before it once the high phase is measured, so a status the RTL sets at the edge that first offers a beat reaches the model before the beat. A `memory` dst read completes at the offer point of the clock after its access edge, where the read data has settled. The clock's high phase must be at least four time-resolution steps; a shorter one fails the run with an assertion.

When a reset asserts, a dst BFM drives its valid or request low until the reset ends and then drives the model's call again, so a call still outstanding returns after the reset. The model keeps its place and sees no reset.

These BFMs, and the `status`, `raw` and `external_reg` dst BFMs, drive a model call only while the clock is high. A call that reaches the BFM while the clock is high goes on the pins at once, or one step later if it comes in the timestep of the rising edge after the clock rose, which costs no clock. A call made while the clock is low, including one in the timestep of a rising edge before the clock has changed, goes on them one step after the next rising edge, so a call made after the last sample point costs a clock. So a call in the timestep of a clock edge reaches the RTL at the next edge, on every simulator. A ready a BFM drives for a model's read is the exception: after a send that blocked across an edge it is set one step after the send returns, in either clock phase. So a status write and a handshake answer that the model makes in the same low phase reach the RTL at the same edge. The `ahb` BFMs, `external_reg_src_bfm`'s `rdata` and `memory_src_bfm`'s read data instead reach the RTL at the next edge after a call in an edge's timestep by predicting the clock, which holds on a clock with a steady period from its fourth change. The free-running clock is always steady. The gated lockstep clock is steady except for the first three changes after gating starts or the sync link is lost, which can include the first calls out of reset. In that window a call to one of those BFMs can reach the RTL one edge early or one edge late, but it is not lost. That is a limit of the BFMs, not a defect a test may wait for (**review-model** section 3). Do not add a wait in a model or test to avoid it.

A model can look at the next beat with `peek()` before it accepts it with `read()`. `peek()` blocks until a beat is offered and does not raise `rdy`. On a port with backpressure the RTL keeps the beat until the model reads. With `backpressure: false` the RTL does not wait, so a model that peeks still reads in the same clock ("Deadlines against RTL"). Behind a src BFM, `peek()` returns at the offer point, and a `read()` made at once still takes the beat on the next rising edge. The beat stays the same only while it stays offered: if reset asserts or the RTL lowers `vld` with no handshake, the BFM withdraws it, and `read()` takes the next beat instead. On a port with backpressure such a drop also fails the run with `HDL lowered vld or changed the beat between an edge with rdy low and the next edge`. On a burst channel `peek()` returns the burst's first beat, and during a burst the next beat `readClocked()` will give.

A model that reads a port only while `isActive()` is true moves as fast against RTL as one that waits in `read()`, with or without a `--delay`. The src BFM shows it a beat at the offer point after the RTL raises `vld`, so its `read()` raises `rdy` in time for the next rising edge. The `_ack` src BFMs also take the request at the offer point. The `ahb` src BFM reads a write's HWDATA at the last sample point of its data phase's first clock, with no fallback.

A model that sends A and then does something the RTL needs before it can accept A deadlocks against that RTL. For example, the model writes a command and then writes the data, but the RTL takes the command only once the data is there. That is a model bug. Do the other work first, or in another thread.

### Deadlines against RTL
Between two models no call has a deadline: a slow call only makes its partner wait. Against RTL four calls have one, because the RTL on the far side cannot wait for the model. `--delay` never applies to these calls. A model that misses a deadline stops or fails the run, as the table says, and passes in a model-only run.

| Model role | Deadline | When it is missed |
| :--- | :--- | :--- |
| Owner of the words behind `memory_src_bfm`: the RTL makes the accesses | Complete a read, `reqReceive()` and then `complete()`, in the time step of the edge that sampled it. A memory cannot stall, so the RTL may make an access on every edge. A write is posted, and the channel holds one | `SystemC completed a read after the time step of the edge that sampled it; request() must not consume simulated time`, and for an access the RTL makes while the model still serves the previous one, `HDL made a memory access while SystemC was still serving the previous one, so the BFM did not take it`. Each fails the run |
| Owner of an `external_reg` register behind `external_reg_src_bfm` | Complete a firmware write, by returning to `read()`, in the time step of the RTL's write strobe | The assertion `external_reg has fixed timing: the owner must complete a write in the time step of its strobe` stops the run |
| `ahb` manager behind `ahb_dst_bfm` | Be in `receiveResp()` by the end of the time step of the sample point that ended the data phase, or, while a `sendAddr()` the HDL has not taken is outstanding, by the end of the time step in which the HDL takes it (`ahb` below) | `SystemC was not waiting for a response when the HDL ended the data phase` fails the run |
| Reader of a `rdy_vld` or `axi4_stream` port with `backpressure: false`, behind a src BFM | Be in `read()` or `receiveInfo()` at every rising edge where the RTL has a beat: one read per clock | `SystemC stalled a backpressure: false producer` fails the run |

A model meets each of these by doing nothing but the call between two calls on that port: it puts slow work in a queue that another thread serves, as the RTL holds it in a register. A UVM run reports the breaks that fail the run as `A2C_BFM_CONTRACT`.

### `status`
*   `status` carries state, never control. A `status` port between two blocks is a warning sign. It usually means the design is not transactional. Check it against `design-architecture.md` before you use it. It keeps only the latest value, so writes in one delta merge into one wake and an unchanged write raises no event. Never use it between blocks for busy, done, grant, interrupt, count or toggle signals, or for anything where the consumer must observe every change. A value the consumer needs only as it stands when read, such as a mode, enable or lock, is correct as `status` even when it gates a decision. A level that crosses the hardware/firmware edge, such as an interrupt line, may be `status` when its owner also sends the level's value whenever no message is out and the value differs from the last one sent. `design-architecture.md`, section "`status` carries state, never control", gives the transactional replacements.
*   `readNonBlocking()` samples the current value. A model reads `status` this way. A transaction that a configuration level gates reads it once, when the block accepts the transaction, and uses that value until its reply, unless the level cannot change before the reply or travels in the request. Do not read it again in the same transaction, or after a later port call or `wait` (**review-model** section 3). Only the one block that turns an unclocked boundary pin input, or a level that only rises until reset, into messages waits on `read()` (**review-model** section 3).
*   `read()` blocks until a `write()` or a firmware write. A `write()` that repeats the current value raises no event, but the first `write()` always does, even when it matches the initial value. The initial value itself raises no event, so a thread that needs it at start-up samples it with `readNonBlocking()` first. `read()` can return the value it returned last, so compare with the last value seen.
*   `setExternalEvent(&ev)` replaces the port's own event, so `read()` then also returns when another port fires `ev`. There is no `isActive()`.

### `external_reg`
*   **Dst side, the block that owns the register.**
    *   `read(v)` blocks until firmware writes and returns the written value. A write made while the owner is not in `read()` waits for its next call.
    *   The owner's next `read()` call completes the write. In the RTL the bus never waits for the owner, and firmware reads back what the owner shows one clock after the write.
    *   `update_mirror(v)` publishes the value firmware reads back, without waking `read()`.
    *   The thread that waits in `read()` publishes the write's read-back value with `update_mirror(v)` before it returns to `read()`. A publish of an unchanged value is fine. Slow work may go to a queue or another thread, which publishes again when the work is done.
    *   Give each `external_reg` port its own thread. Between two `read()` calls that thread never waits on another port, on firmware or on time, because firmware's write stays open until the thread is back in `read()`.
    *   `reg_write(v)` also wakes `read()`, so do not use it to publish from a block that loops on `read()`.
*   **Src side.** This is normally the generated register handler. It issues `reg_write_cmd(v)` and reads back with `readNonBlocking()`. `reg_write_cmd(v)` returns when the owner completes the write, so a read-back after it sees the owner's value. A test driver emulating firmware uses `reg_write_cmd`. `write()` never wakes the owner's `read()`.

### `raw`
`raw` is a last resort. `read()` blocks until a value arrives, and `write()` blocks until the reader takes the value. Use it only at a design boundary to legacy or external IP that has a free-running data bus and no ready, valid or ack wires. Between arch2code blocks, use a handshaked family, and confirm with the user before proposing `raw`. The `raw` entry under "Interfaces & Interface Types" in `ARCH2CODE_AI_RULES.md` explains why.

### `ahb`
`ahb` is AHB-Lite with one manager and one subordinate. The manager is the src side, with port type `ahb_out<A, D>`. The subordinate is the dst side, `ahb_in<A, D>`.
*   `ahbAddrSt<A>` carries `haddr`, `htrans`, `hwrite`, `hsize`, `hburst` (`AHBBURST_*`) and `hprot`. `htrans` must be `AHBTRANS_NONSEQ` or `AHBTRANS_SEQ`, because IDLE and BUSY carry no transfer. `sendAddr` asserts on any other value.
*   `ahbRespSt<D>` carries `hrdata` and `hresp`. `hresp` true is ERROR.
*   `ahb` is a register bus. It can feed an `apbDecode` router and be a block's register bus, and the generated register handler and register API call the `apb` register-bus calls on it. `request` and `requestWithResponse` send one SINGLE NONSEQ transfer of a whole data word with HPROT `0b0011`, locked only between `hmastLock()` and `hmastUnlock()` like any other transfer, and wait for its response, so an AHB write is never posted. `requestWithResponse` returns true on ERROR. `reqReceive` takes the transfer and `complete(data, error)` answers it, HRDATA zero on a write. `reqReceive` stops the run on a transfer narrower than the data word, where the generated RTL handler drops a sub-word write and serves a sub-word read as a word, so byte-access negative tests run against the RTL only. `receivedWantsResponse()` is always true. The two sets of calls share the channel, so a register-bus manager meets a subordinate that calls `receiveAddr`, and the other way round.
*   The subordinate drives HREADYOUT. HREADY is the bus's ready, which a point-to-point manager ties to HREADYOUT. `ahb_dst_bfm` does that tie for an RTL subordinate. `ahb_src_bfm` drives HREADYOUT and takes a transfer only when the RTL manager's HREADY is high.
*   HMASTLOCK belongs to a sequence of transfers, not to one address. The manager calls `hmastLock()` before the first transfer of a locked sequence and `hmastUnlock()` after the last one's `sendAddr`. Each transfer carries the lock state at its `sendAddr`. `hmastUnlock()` followed at once by `hmastLock()` starts a new sequence, and `ahb_dst_bfm` puts an unlocked IDLE between the two. Do not call `hmastLock()` or `hmastUnlock()` between a burst's beats. The BFM asserts on a SEQ whose lock differs from its burst's, and on a locked SEQ sent after an `hmastUnlock()` inside the burst.
*   The subordinate reads a transfer's lock with `receiveAddr(a, d, hmastlock)`. `hmastLocked()` is the current level, and `hmastUnlockEvent()` fires at the release, before any later transfer arrives. Test the level before waiting, because the release can come first: `while (ahbIn->hmastLocked()) wait(ahbIn->hmastUnlockEvent());`. A subordinate that ignores the lock keeps calling `receiveAddr(a, d)`.
*   `sendAddr(a, d)` carries a write's data with its address, because an AHB manager cannot stall its data phase and so has the data when it issues the address. `d` is ignored on a read. Call `receiveResp` once per transfer, in address order. The subordinate mirrors this with `receiveAddr(a, d)` and `sendResp`.
*   The address and the response run on separate sub-channels, so a manager that calls `sendAddr` from one thread and `receiveResp` from another sends the address of transfer N+1 while transfer N is in its data phase.
*   Behind `ahb_dst_bfm` the manager must have called `receiveResp` for a response by the end of the time step of the sample point, one resolution step before the falling edge, that ended its data phase. While the manager has a `sendAddr` the HDL has not yet taken, the deadline moves to the end of the time step in which the HDL takes it. A manager whose response thread is always waiting meets this, and so does one thread that calls `receiveResp` for N right after the `sendAddr` for N+1 returns, with or without `--delay`. A manager that collects responses later holds a response buffer the RTL does not have. The BFM keeps the response and reports `SystemC was not waiting for a response when the HDL ended the data phase`, which fails the run and which a UVM run also raises as `A2C_BFM_CONTRACT`. Give the model that buffer itself, for example a response thread that writes a `registeredFifo`.
*   Under `--delay`, behind `ahb_dst_bfm` the delay falls on the manager's `sendAddr`, which the BFM shows on the pins as IDLE or, inside a burst, BUSY. It never falls on a response there, because an AHB manager cannot stall one: the response sub-channel logs `setTimed(...) ignored: the RTL completes before this call`. Between two models both sub-channels take the delay. Behind `ahb_src_bfm` the delay runs twice, in the BFM's own `sendAddr` on the channel and in the subordinate's `sendResp`, and the BFM shows both as wait states.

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

`ahb` has no Python socket. A reset abandons the transfers in flight. Behind `ahb_dst_bfm` the model manager gets an ERROR response for each one, and for each SEQ of the burst the reset ended that it sends up to its next NONSEQ. The manager cannot tell that ERROR from one the subordinate gave. A transfer whose `HREADYOUT` was high at the last sample point before reset asserted gets OKAY, even though a subordinate with a synchronous reset drops it.

Interfaces outside this table come from A2C Pro (`builder/pro/interfaces/`) or the user. Read their channel header for the calls.

## Ports that face HDL
In co-simulation and in a UVM bench a BFM joins a model's `rdy_vld` or `axi4_stream` port to HDL pins. Write the model transactionally. Call the port again as soon as the model can take or give the next beat, and never wait on the clock between port calls.

At each rising edge the BFM drives the pins from what the model is doing:
*   `rdy` (`tready`) is high while the model has a `read()` outstanding, once the read's `--delay`, if any, has run.
*   `vld` (`tvalid`) is high while the model has a `write()` outstanding, once the write's `--delay`, if any, has run. The `write()` returns at a sample point before the edge the HDL takes the beat, or at that edge when ready was low at the sample points.
*   The BFM holds no beat of its own, so the model's own queuing is all the buffering the port has.

The blocking call already spends the transfer edge. A model that returns from `read()` or `write()`, waits for the next edge and then calls again has missed that edge, so the port moves one beat per two clocks. A transactional model must not wait on clock edges. The model still runs, at half rate. After 32 such beats in a row the BFM logs one notice for the port, which never fails the run, UVM included:

```text
tb.dut.din_bfm_inst:port tb.din: the model came back exactly one clock after each of 32 transfers in a row, so it waits on the clock between port calls and the port moves one beat per two clocks. A transactional model must not wait on clock edges: remove the wait from the model
```

The BFM counts a return only when the model called the port in the clock edge's own delta cycle or earlier, which is when a model that waits on the clock runs. A model that another channel wakes with a delta notification runs a delta later and is not counted. Nor is a model that a memory BFM wakes at the edge: the HDL paces it, not a wait of its own. Nor is a model whose `read()` took a beat that a timed delay held until the edge, as `--delay 10` on a 10 ns clock does. The count is a heuristic: on a channel with an active `--delay` the notice says the model may wait on the clock and claims no rate, because on a gated clock a model whose next call follows its delayed write in the edge's delta, after `wait(SC_ZERO_TIME)` or an untimed channel handshake, is counted though it never waits on the clock (`specs/SIMULATOR_INTEGRATION.md` section 9.11).

A model that reads one port and writes another in the same thread moves one beat per clock while the RTL's ready is high. Its output write returns at a sample point before the edge the HDL takes the beat, so its next `read()` raises `rdy` in time for that edge. It needs no second thread or channel between the two, and a model that adds one queues beats the RTL does not have.

A multicycle `rdy_vld` burst is the exception to the no-beat rule. The dst BFM takes the whole burst from the model when its first beat goes on the pins.

## Timed delays
`--delay` and `--delayMode` insert delays into a block's interface calls. They exist to expose ordering problems between interfaces in timed runs and in tandem (A2C Pro). They do not model hardware latency.

The YAML decides which channels take a delay:

| Interface type and place | Delay |
| :--- | :--- |
| `status`, `memory`, `raw`, `external_reg` (`timing: fixed`) | Never. The channel ignores `setTimed`. |
| `rdy_vld`, `axi4_stream` with backpressure off on any port the channel joins | Never. The channel ignores `setTimed`. |
| `rdy_vld`, `axi4_stream` and AXI channels, between two models | On the send. |
| The same, the model sends into a dst BFM | On the send, which holds valid low on the pins. |
| The same, the model receives from a src BFM | On the model's `read()` or receive call, which holds ready low on the pins before the handshake. The BFM's send of the beat it took takes no delay. |
| `push_ack`, `pop_ack`, `req_ack`, `notify_ack` | On the request and on `ack()`, each with a delay of its own. Behind a dst BFM the RTL acks before the BFM calls `ack()`, so that `ack()` ignores the delay. |
| `apb` | On the request: idle cycles before `psel` behind `apb_dst_bfm`, wait states behind `apb_src_bfm`, where the delay runs twice: in the BFM's request and in the model's answer. Behind `apb_dst_bfm` the RTL completes before the BFM calls `complete()`, so the completion ignores the delay. |
| `ahb` | Yes, except on the response sub-channel when `ahb_dst_bfm` drives an RTL subordinate. Behind `ahb_src_bfm` it runs twice, in the BFM's `sendAddr()` and in the model's `sendResp()`, as wait states. See `ahb` above. |
| Every other type | Always. |

A delay never makes the pins break the interface. It holds valid or ready low, or adds idle cycles or wait states, before a handshake. Where the pins have no such form, the call ignores the delay.

RTL on the far side of a channel that ignores `setTimed` cannot wait for a delayed call, so a delay there loses beats or accesses. For a Pro or project interface type, read `timing:` and `backpressure:` in its `_if.yaml`.

A delay run logs each channel that ignores `setTimed` once, with the reason:

```text
blockB.blockB_rwD:setTimed(10ns) ignored: fixed timing
producer.consumer_video:setTimed(10ns) ignored: no backpressure
tb.ch_ack:setTimed(25ns) ignored: the RTL completes before this call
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
