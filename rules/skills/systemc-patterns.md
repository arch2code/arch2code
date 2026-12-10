---
name: systemc-patterns
description: Reference for common SystemC implementation patterns including producer-consumer, register access, multi-interface handling, multi-cycle bursts and resource tracking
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
*   On `rdy_vld`, `getWritePtr()` and `getReadPtr()` give zero-copy access to the burst buffer. They assert when the interface has a tracker.

The `multiCycleMode` values are in `builder/base/config/schema.yaml`.

## 5. Resource tracking
A tracker tags a transaction from entry to exit and logs its progress. Allocation, logging, deallocation and tandem (A2C Pro) reference counting are in **debug**.
