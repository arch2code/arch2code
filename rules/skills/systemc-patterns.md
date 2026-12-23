---
name: systemc-patterns
description: Reference for common SystemC implementation patterns including producer-consumer, register access, multi-interface handling, multi-cycle bursts, resource tracking and hardware timeouts (a2cTimeout)
---
# Skill: SystemC patterns

## Purpose
Pick the established pattern for a common modelling problem, and find the skill that owns its details.

## 1. Producer-consumer
The producer calls `port->write(v)` and the consumer calls `port->read(v)` on a `rdy_vld` port. Both calls block, so neither loop needs its own `wait()`. Calls for the other families are in **systemc-interfaces**. For control flow between blocks, hold off only for a short critical step that waits on no other block or device, and queue longer work (**review-model** section 3).

## 2. Register access
The generated register handler, owned registers and memories, and the one allowed hand-written register thread are in **systemc-core** section 3.

## 3. One thread, several ports
Hook one event to several ports with `setExternalEvent` and wait on it. After a wake-up, check `isActive()` on the handshake ports.

`status`, `external_reg` and `raw` ports can share the event but have no `isActive()`. A `status` port fires it on its first `write()`, on each later `write()` that changes the value, and on every firmware write (`reg_write_cmd`). To tell whether it changed, compare `readNonBlocking()` with the last value the thread saw. Only the one block that turns an unclocked boundary pin input, or a level that only rises until reset, into messages waits on a `status` change. Other blocks sample it where they decide (**review-model** section 3).

**systemc-synchronization** lists the families, the full pattern and arbitration.

## 4. Multi-cycle burst
A burst moves one large structure over a narrow interface as several beats.
*   The interface's YAML entry must set `multiCycleMode`, plus `maxTransferSize` where the mode needs it. Without it, `writeClocked` sends each beat as a full transaction.
*   On `rdy_vld`, the writer loops on `writeClocked(beat)` and the reader on `readClocked(beat)`.
*   On AXI, the side sending data loops on `sendDataCycle(beat)` and the receiving side on `receiveDataCycle(beat)`.
*   On `axi4_stream` each burst is one packet. On `fixed_size` and `api_list_size`, `sendInfo()` sends a whole packet from `getWritePtr()`, and after `receiveInfo()` the packet's beats are behind `getReadPtr()`. On `api_list_tracker` the packet sits in a tracker tag: `sendInfo(first, tag)` names it, and the receiver reads it from `get_context()`, or from the tag it queued with `push_context()`. A model that moves one beat per call uses `sendInfoCycle(beat)` and `receiveInfoCycle(beat)` after `setCycleTransaction()`. The channel stops the run on a `sendInfo()` with no `getWritePtr()` call since the previous packet, on `sendInfo(info)` on `api_list_tracker`, and on a `receiveInfo()` after a packet of more than one beat from a receiver that has never called `getReadPtr()`, `getReceiveBeatCount()`, `get_context()` or `push_context()`.
*   Do not mix beat calls and whole-transaction calls on one interface.
*   A model end that moves beats one at a time (`writeClocked`/`readClocked`, `sendDataCycle`/`receiveDataCycle`, `sendInfoCycle`/`receiveInfoCycle`) declares it with `setCycleTransaction()` in the block's `end_of_elaboration()`, never in a thread or after the run starts. The call can create or drop the channel's burst buffer, which a blocked thread may be using, so from the start of the simulation it stops the run with a `Q_ASSERT` that names the channel. `builder/base/examples/axiDemo/model/producer.cppm` shows the form.
*   On `rdy_vld`, `getWritePtr()` and `getReadPtr()` give zero-copy access to the burst buffer. They assert when the interface has a tracker.

The `multiCycleMode` values are in `builder/base/config/schema.yaml`.

## 5. Resource tracking
A tracker tags a transaction from entry to exit and logs its progress. Allocation, logging, deallocation and tandem (A2C Pro) reference counting are in **debug**.

## 6. Timeouts
A hardware timeout (**design-architecture**, design kernel 15) is an `a2cTimeout` member of the block beside the pins. **review-model**, "A timeout is an `a2cTimeout`", has the rules, and **verify-testbench**, "Timeouts", the tests. `builder/pro/examples/timeoutDemo/model/toCtrl.cppm` (A2C Pro) is the full example.

Declare each timeout in the block's `timeouts:` (**design-architecture**, section 1), never in the model's code. Only a testbench probe or negative control of the library itself declares one by hand (**review-model**, "A timeout is an `a2cTimeout`"). `make gen` writes the members into the generated class region of `model/<block>.cppm`, with the `#include "a2cTimeout.h"`:

*   One `a2cTimeoutLocks timeoutLocks`, before the timeouts. C++ builds members in declaration order, and each `a2cTimeout` constructor copies the locks and reads whether they are paired.
*   An `a2cTimeout <name>` for a row without `count:`, or with a literal `count: 1`.
*   An `sc_vector<a2cTimeout> <name>` for a row whose `count:` is a constant or above 1. The vector names its elements `<name>_<i>`, such as `rspTo_0`, and injection patterns use those names.

```yaml
blocks:
    blk:
        timeouts:
            rspTo: { value: RSP_CYCLES, timeUnit: cycles, clock: clk, desc: "The device's answer to a request" }
```

```cpp
// generated
a2cTimeoutLocks timeoutLocks{ *this, getAltName() };
a2cTimeout rspTo{ "rspTo", timeoutLocks }; // The device's answer to a request
```

The demo declares `rspTo` with `count: TO_CHANNELS`, one timer per channel, and gets `sc_vector<a2cTimeout> rspTo{ "rspTo", TO_CHANNELS, ... }`.

The request side calls `rspTo.start(TO_SITE_RSP)` where the RTL starts its counter, then sends the request. The receiver fills a one-response slot and reads the device again only after `take()` empties it. A replayed check in Tandem can hold the response thread while the next response arrives, and without the backpressure the receiver would overwrite a response the thread has not taken yet. A receiver also drops a response that arrives with no request outstanding, or with another request's tag, so it never reaches `waitFor()`. The response thread makes the RTL's one decision with `waitFor()`, and a response in hand when the wait ends wins.

```cpp
void blk::rxThread(void)
{
    while (true) {
        while (haveRsp) {
            wait(takenEv);               // backpressure: one response at a time
        }
        rspSt a;
        devRsp->read(a);
        if (outstanding && a.tag == tag) {
            rsp = a;
            haveRsp = true;
            rspEv.notify();
        }                                // else stale: dropped, decides nothing
    }
}

void blk::rspThread(void)
{
    while (true) {
        while (!outstanding) {
            wait(issueEv);
        }
        if (rspTo.waitFor(rspEv, [this] { return haveRsp; })) {
            finish(STATUS_TMO_RSP, 0);
            if (haveRsp) {
                take();                  // came after the decision, so stale
            }
            continue;
        }
        while (!haveRsp) {               // a replaying copy can get here first
            wait(rspEv);
        }
        rspSt r = take();                // clears haveRsp, notifies takenEv
        if (r.busy) {
            rspTo.start(TO_SITE_RSP);    // the RTL restarts its counter
        } else {
            rspTo.stop();
            finish(STATUS_OK, r.data);
        }
    }
}
```
