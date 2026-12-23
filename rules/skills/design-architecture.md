---
name: design-architecture
description: Guide for defining regular arch2code YAML architecture including blocks, instances, interfaces, connections, connectionMaps, memoryConnections, registerConnections, registers, memories, clocks and resets. Use for non-parameterized architecture wiring and general block hierarchy.
---
# Skill: Design architecture

## Purpose
Define hardware architecture in arch2code YAML: blocks, instances, interfaces, connections, connection maps, registers, memories, clocks and resets. For constants, types and structures, use `design-types-structures.md`. For parameterizable blocks, variants, `ipParameters` and per-port parameters, use `design-parameterizable-blocks.md`. For making registers and memories reachable by firmware, use `design-register-decode.md`.

## References
*   `ARCH2CODE_AI_RULES.md`, sections "Low-Level Architecture Elements", "Interfaces & Interface Types", "Blocks & Instances" and "Connections & Connection Maps".

## What a block is

A leaf block is one function of the chip, with its own state. It usually has several interfaces and several state machines. A FIFO, a counter or one state machine is a part inside a block. The block that drives a device's pins, and counts its waits, is its own block (design kernel 13, below). Keep together the parts that decide on the same state or gate the same transaction. Split where the parts can talk by messages alone.

## Design kernels

These hold for every arch2code design. When a design choice is unclear, prefer the one that keeps them true. The numbers are for citing in reviews, not an order of importance.

1.  **The block that owns the facts makes the decision.** The block that changes a fact owns it. If a block needs a signal from another block to decide when to act, the decision is probably in the wrong place. Move it to the block that issues the work or receives the requests. Make each decision once. A second check that reads its own copy of the facts can disagree with the first. If a second check is wanted, it reads the same message. The exception is a specification that requires two separate checks for security or safety and says what happens when they disagree.
2.  **Every request gets one reply, and the reply is the result.** When a block finishes a request, it replies with the result, done or which error. Every request gets exactly one reply, even one that fails or times out. A requesting block learns the result from that reply alone, never from a status level afterwards. A success reply goes only after the block has checked that the work happened. A posted write, which the writer does not wait on, and a stream beat end at their handshake and need no reply. A wait on a device outside the design ends at the device's answer or at a timeout. A hardware timeout, where kernel 15 allows one, sits in the block that drives the pins (kernel 13), which replies with an error when it runs out. Firmware times every other such wait. When firmware gives up, it sends the abort or reset request the specification names, and that request ends the outstanding request with its one reply, such as aborted (kernel 15). When requests overlap, the requester tags each one with an ID, and the reply returns the tag. The specification states the order of the replies, or gives it to an arbiter.
3.  **An event is a message.** Deliver each occurrence once and in order. Its payload is the cause the receiver acts on. An event folded into a level change can be merged, missed or raised again. When the receiver needs what changed but not how often, the sender may merge changes (**review-model**, "Avoid long backpressure between blocks").
4.  **Wait for your own work.** A block that must not act while its earlier work is in flight tracks that work itself, from the moment it accepts it to its final response, and gates on that. It never asks downstream whether it is busy.
5.  **Counts are tokens.** The block that issues or receives credits, occupancy or outstanding work counts them, one transaction per unit. A count is never carried as a level.
6.  **State is a value, not a message.** `status` carries what is true now. It may gate a decision when read, but it never triggers one. See [`status` carries state, never control](#status-carries-state-never-control).
7.  **Correctness does not depend on latency.** The design stays correct if any hop takes more or fewer cycles. If it does not, a handshake is missing. `--delay` runs and tandem (A2C Pro) expose this.
8.  **Arbitrate where the requests meet, and make choices that depend on timing explicit.** A stated policy is a sentence in the specification that says which request wins when several are pending at once, and the longest any request waits, such as round robin among three requesters, where a pending request waits for at most two other grants. The grant is the arbiter's pick of the winner. A stated rule is a sentence in the specification that says which goes first when two events, such as a message and a request, land in the same clock. Where one arbiter decides a race under a stated policy, or a stated rule decides it in the same clock, the model makes the choice in plain code that implements that policy or rule (**systemc-synchronization** section 2). In A2C Pro the choice also goes through `synchLock` `arb()`, so every implementation takes the same branch. An order that nothing decides is a design fault. Fix it with a handshake, a message or one arbiter (kernel 7). The exception is a race at the design boundary that the specification allows either way, where the reply reports which happened.
9.  **Fix a lost value in the interface, not in the timing.** Holding a value for a minimum number of clocks, keeping it up until the next one, or adding a toggle bit so the reader notices all mean the information needed a transaction.
10. **Two correct implementations exchange the same transactions, in the same order on each interface.** Model and RTL may differ in timing and internal state. What crosses a block boundary must not. If agreement depends on timing, resolve it with a handshake, or, where the RTL makes a choice kernel 8 allows, a recorded decision.
11. **Every number, width and type the designs share has one definition.** Declare counts, sizes, opcodes, protocol values, register layouts and field widths once in YAML. If the RTL would have to declare a type for a value, such as a counter, tag, index or address, declare that type in YAML. A state field gets a YAML enum. The model, the RTL, the firmware headers and the testbench all take that definition, so they stay in sync. A protocol value's `desc` names the standard it comes from. A literal or a native C++ type such as `uint32_t` in the model, or a local `typedef`, `logic [N:0]` or `localparam` in the RTL, is a second definition. Second definitions drift, and the result is a width, sign or value mismatch between platforms that no single file shows.
12. **No ring of waits.** Requests between two blocks run one way unless the receiver queues them at once. Draw an arrow from each thread or state machine to each one whose reply or ack it waits for. Draw one also to each resource it waits for, and from each resource to the thread or state machine that holds it. The graph has no loop. A receiver that takes an event at once into a queue adds no arrow. A thread that waits for a neighbour's reply does not also serve that neighbour's requests.
13. **A sequencing block has no time counter.** A block that sequences work asks the block that drives the pins for each wait, by kind, such as a power-up hold. The pin block counts the wait and replies. A block that both counts time and sequences work above the pins is two blocks. For each wait, the pin block decides only when it ends: at its set length, when the device answers a poll, or with an error when its hardware timeout runs out (kernel 15). A model run does not prove a wait length. Tandem (A2C Pro) does not compare it either. The test list names the run that proves each bound (**verify-test-plan**, "Every timing requirement").
14. **State inside a block that several state machines use, with at least one of them writing, has one arbiter.** Each access holds the grant until it completes. A write holds it until readers see the new value. The specification states the policy (kernel 8). A reader that takes the value only after the writer's message needs no arbiter. A register that firmware writes only while the block does not use it is ordered by the command that starts the work, and needs no arbiter. A register write to arbitrated state never blocks the register bus for long.
15. **Most timeouts belong in firmware.** This kernel covers a bound on an answer that may never come. A set-length hold the specification gives, such as a power-up hold, is not a timeout. It stays in the pin block under kernel 13. A hardware timeout is right only for a medium-length wait, one too short for firmware to watch that still needs a bound: microseconds, not milliseconds. Examples are a device's answer within one bus access, and a timeout an outside standard defines, such as the UART character timeout, which every received character restarts. Firmware keeps every other timeout, for four reasons. The right limit depends on the device, board and system, and changes after tape-out, while a firmware limit changes with a software update. Recovery, whether retry, reset, report or give up, is policy, which firmware decides with the whole system in view. Firmware already keeps time. Each hardware timeout costs a counter, a limit register, status, an interrupt, tests, and a mechanism in the model and in Tandem (A2C Pro). Add no hardware timeout in these cases:
    *   A long wait, such as an erase, waiting for a device to finish powering up, or a whole operation. Firmware starts it, waits for the completion message and runs its own timer.
    *   A wait of milliseconds, even inside one bus access. Firmware times it easily. Do not hold a bus access that long: take the request, reply when the work is done (kernel 2), and let firmware time the reply.
    *   A wait of a few clocks. A handshake is missing.
    *   A wait where both sides are inside the design. A timeout there hides a bug.
    *   A timer counted in a sequencer. The pin block holds any timeout (kernel 13).
    *   A timeout that stands in for a completion message.

    For each wait that firmware bounds, the specification names the abort or reset request firmware sends when its timer runs out. That request ends the outstanding request with its one reply, such as aborted (kernel 2). The specification states each hardware timeout, its limit, and which wins when the response and the run-out land in the same clock, normally the response (kernel 8). The block's `timeouts:` declares each one, with its limit (section 1), and the model carries it in an `a2cTimeout` object, which decides at numbered sites (**systemc-patterns**, "Timeouts"; **review-model**, "A timeout is an `a2cTimeout`"). The block's specification names each object and each of its sites. For each site it gives the magic number, a YAML constant shared with the RTL and unique in the block, the step at which the RTL starts or restarts its timer, the step at which it decides, and the same-clock winner. In A2C Pro it also gives the order in which the RTL publishes decisions that fall in one clock (**review-rtl**, "Timeouts").

## File structure

*   Design sections: `include`, `constants`, `types`, `variables`, `structures`, `interfaces`, `blocks`, `instances`, `connections`, `connectionMaps`, `memoryConnections`, `registerConnections`, `registers`, `memories`. Parameterizable designs add `ipParameters` and `parameters`.
*   The YAML is relational. Rows link by name through keys such as `container`, `instanceType`, `block`, `src` and `dst`.
*   Write one row per line with an inline dict for `instances:`, `connections:`, `connectionMaps:`, `memoryConnections:`, `registerConnections:`, `registers:` and `memories:`, as the examples below do.

## 1. Blocks (`blocks:`)

| Field | Meaning | Default |
| :--- | :--- | :--- |
| `desc` | Required. | |
| `hasRtl` | Generate RTL. | `true` |
| `hasMdl` | Generate a SystemC model. | `true` |
| `hasVl` | Generate a Verilator wrapper. | `false` |
| `hasTb` | Generate a testbench. | `false` |
| `hasSkt` | Generate a Python-socket shell, `<block>Socket.cppm`, and its socket catalog. A parameterizable block with `hasSkt` also needs `hasMdl`. An AXI socket carries a `data_t` of at most 16 bytes, checked at compile time. | `false` |
| `ports` | Explicit ports keyed by name: `{interface, direction, clock, backpressure, desc}`. `direction` is `src` or `dst`. `desc` documents the port and is not generated into any file. Most blocks declare no `ports:`. Their ports are inferred from their connections, and a list that repeats them adds nothing. Declare `ports:` only in these cases. A reusable-IP boundary block owns its port shape, and sets `ownsPorts: true` to keep its list. A `hasUvm` block must declare `ports:`, because the UVM testbench gives each boundary port an agent. A block with no instance in its own project, such as one a definitions-only project exports, gets its ports only from `ports:`. A port whose interface differs from its connection's is adapted by the generator. So is a port on the connection's own interface when a payload parameter has a different value at the two ends, or when one end takes that parameter from its container. Equal values under different variant names bind directly, with no adapter. See "Cross-parameter connections" in `design-parameterizable-blocks.md`. A port that needs its own `backpressure` sets it on its row; see `systemc-interfaces.md`. A port of a block with several clocks that only a connection map reaches, and that must run on a clock other than the block default, declares that `clock`. A connection-map port takes its domain from inside the block, so a connection's `clock:` can only check it, not set it. Once a block has `ports:`, `make db` rejects the list if it leaves out a port the block's connections give it. The block's own `connectionMaps:` boundary ports, its `registerPorts:` and its register and memory connections are exempt. `make db` warns when the list only repeats the connections. That is when every row has the same interface and direction as each connection that reaches it, and no row sets `clock` or `backpressure`. A `desc` does not count. On a parameterized interface, each connection's channel must also be typed by an instance of the same block at the same variant, and a connection map into the port never counts as a repeat. The check is coarse. It can miss a repeated list, for example where two different parameterizable blocks meet, but it never warns on a list that is needed. Remove `ports:`, or set `ownsPorts: true`. A `hasUvm` block, a block with `ownsPorts: true` and a block another project declares are never warned; only the project that declares a block gives the warning. | inferred from connections |
| `ownsPorts` | The block owns its `ports:` list, as a reusable-IP boundary block does, so `make db` does not warn that the list repeats the connections. A `hasUvm` block needs no `ownsPorts`, because it must declare `ports:` and is never warned; setting it there is harmless. `make db` rejects it on a block with no `ports:`. | `false` |
| `clocks`, `resets` | The block's clock and reset ports. See [Clocks and resets](#7-clocks-and-resets). | one input `clk`, and `rst_n` on it |
| `addressBlock` | Makes the block a register-bus router. | |
| `registerPorts` | The block's own register-bus port. | |
| `timeouts` | The block's hardware timeouts (design kernel 15), keyed by name. The model gets one `a2cTimeout` member, or an `sc_vector` of them, per row (**systemc-patterns**, "Timeouts"). | none |

*   A `timeouts:` row takes `desc`, `count`, `value`, `timeUnit` and `clock`. `count` is the number of timers, an unquoted integer of at least 1, or a constant or enum member that is not parameterizable, default 1. A constant or enum member, or a count above 1, gives an `sc_vector` of timers. `value` is the limit, a positive integer: an unquoted literal, a constant, an enum member or one of the block's `params:`. Give a fraction in a smaller `timeUnit`. Leave `value` out when the limit belongs to the implementation, such as a register firmware programs, and say in `desc` where it comes from. `timeUnit` is `ns`, `us` (the default), `ms`, `s` or `cycles`. `clock` names the block clock that counts a limit in `cycles`, and only such a row names one. `make db` checks these fields. The generator emits none of `value`, `timeUnit` and `clock`. They record the limit the RTL counts. Name each site of a timer with a YAML constant used in the model and the RTL (design kernel 15), not in `timeouts:`. A timeout's name may not repeat another name of the block (section 8) or `timeoutLocks`, the generated locks member.

    ```yaml
    blocks:
      toCtrl:
        desc: "Two channels, each waiting for its device's response"
        timeouts:
          rspTo: { count: TO_CHANNELS, value: TO_RSP_CYCLES, timeUnit: cycles, clock: clk, desc: "One per channel: the wait for the channel's device to answer a request" }
    ```
*   A router's RTL is generated from the `regBusDecodeModule` template. A router owns no registers or `regAccess` memories and declares no `registerPorts:`. `design-register-decode.md` lists the `addressBlock:` fields.
*   `registerPorts:` has at most one row, for example `registerPorts: { regs: { interface: ipReg } }`. A block with no `ports:` may omit it. Its register port is then inferred from what feeds it, the serving router or an enclosing passthrough container. See "Inferring the register bus" in `design-register-decode.md`, which also says when a block with `ports:` needs it.
*   A `hasRtl: true` block may contain only `hasRtl: true` blocks. A model-only child (`hasRtl: false`) needs a model-only parent.
*   A block that owns registers, `regAccess` memories or `registerPorts:` is a register consumer, and a router outside the block must serve it. `design-register-decode.md` says where the router goes and which instances carry `addressGroup:`.
*   Where generated files go depends on the project's layout. See `setup-project.md`.

```yaml
blocks:
  dma_controller:
    desc: "DMA Controller"
    hasVl: true
  stream_filter:
    desc: "Stream filter"
```

## 2. Instances (`instances:`)

| Field | Meaning |
| :--- | :--- |
| `container` | Required. The block that contains the instance. |
| `instanceType` | Required. The block to instantiate. |
| `addressGroup` | The group of the router that serves this instance. Set it on an instance a router serves directly. Leave it off an instance fed through a router-less container, because that container's instance carries it. `design-register-decode.md` gives the rule. |
| `clocks`, `resets` | Binding map from the block's clock and reset ports to the container's nets. See [Clocks and resets](#7-clocks-and-resets). |
| `count` | Not supported. `make db` rejects any value other than 1, so declare each instance separately. |

The project's `topInstance` is the root of the hierarchy, and its container is its own block:

```yaml
instances:
  soc_tb: {container: soc_tb, instanceType: soc_tb}   # topInstance
  u_soc:  {container: soc_tb, instanceType: soc}
  u_dma:  {container: soc, instanceType: dma_controller, addressGroup: system}
```

## 3. Interfaces (`interfaces:`)

| Field | Meaning |
| :--- | :--- |
| `interfaceType` | Required. The protocol, such as `rdy_vld`, `req_ack`, `apb` or `status`. |
| `desc` | Required. |
| `structures` | List of `{structureType, structure}` binding the protocol's payload slots. |
| `maxTransferSize` | For multi-cycle interfaces. Default `0`. |
| `backpressure` | Optional. Set `false` for a valid-only `rdy_vld` or `axi4_stream` stream. A `ports:` row can set it per port. See "Timed delays" in `systemc-interfaces.md`. |

*   Prefer handshaked protocols for links between arch2code blocks. Use `raw` only at a design boundary with a handshake-less external pinout. See `ARCH2CODE_AI_RULES.md` (raw).
*   `status` carries state only, never control. A `status` interface between two blocks is a warning sign. Check it against [`status` carries state, never control](#status-carries-state-never-control), and name its case in a YAML comment.
*   A pin level at a design boundary, such as a GPIO, pps or fsync input, enters as `status`, not `raw`. A `raw` output nobody reads stalls its writer. See `systemc-interfaces.md`.

```yaml
interfaces:
  dma_req_if:
    interfaceType: req_ack
    desc: "DMA Request"
    structures:
      - {structureType: data_t, structure: dma_req_t}
```

### `status` carries state, never control

A `status` channel keeps only the latest value. It has no queue and no handshake. Writes in one delta reach the reader as one wake with the last value. A write that repeats the value raises no event. RTL sees only a value that holds across a clock edge. `status` is `timing: fixed`, so `--delay` never moves it. A change, a pulse or a count carried on it gets lost somewhere between the model, the RTL and tandem (A2C Pro).

Treat a `status` interface between two blocks as a warning sign. Most of the time it means the design is not transactional. Before you add one, and whenever you find one, study the design. Ask which block changes the value, when it changes, and which blocks act on it. If another block acts on a change, replace the link with messages from the block that owns the value (design kernels 1 and 3). The converter cases below are the only exception. Keep `status` only for one of these cases, and name the case in a YAML comment on the line above the `interfaces:` entry:

*   configuration
*   register mirror
*   monitoring
*   boundary input pin
*   level at the hardware/firmware edge, with a message
*   level that only rises until reset

Configuration covers mode, enables, locks, lifecycle state, capability tables and write protection. If two connections of one interface are different cases, give each its own interface. A register's port needs no comment, because it is a register mirror. The bullets below give the conditions for each case.

*   Use `status` only for a value whose consumers need the current value, never every change. That means configuration and mode, enables, capability tables, lifecycle and lock state, register mirrors, monitoring, pin levels at a design boundary, and a permission set the way configuration is, such as write protection. A permission that a transaction grants, such as a key usable after delivery, rides in that transaction's ack.
*   A transaction reads a configuration level once, when the block accepts the transaction, and uses that value until its reply. The exceptions are a level that cannot change before the reply and a level that travels in the request. A second read can see a change that lands partway through, and the model and the RTL can see it at different points.
*   Never use `status`, or a project interface type built on the status channel, to tell another block when to act. No busy, done, valid, start, ack or per-request grant flags. No interrupt or event pulses between blocks. No counts or credits encoded as a level. No toggle or sequence bits added to force an event. Design kernels 3, 6 and 9 give the reasons.
*   A level that crosses the hardware/firmware edge, such as an interrupt line into a CPU, may be `status`. The CPU may be outside the chip, or inside it as wrapped vendor RTL. The edge is level based by nature, so these rules apply to it:
    *   One block owns the level and drives it. No hardware block other than the CPU at the edge reads it. A CPU that runs as RTL, wrapped vendor RTL included, takes the level on its interrupt pin directly. The messages serve the modelled consumers.
    *   The owner keeps, for each consumer, one outstanding-message flag and the last value sent. The flag starts clear. The last value sent starts at the level's reset value. Whenever no message is out and the level differs from the last value sent, the owner sends the level's current value, and nothing else. The owner does not queue a change, so a pulse that comes and goes while a message is out is never sent. The consumer loses nothing, because it reads the causes from registers.
    *   The code that changes the level wakes the owner's sender. The sender never watches the level, and the owner's other work never waits for the ack. If a change and the ack can land in the same clock, the owner orders them under the stated rule (design kernel 8).
    *   Each modelled consumer, the testbench included, keeps its own copy of the level. The copy starts at the level's reset value. Only these messages change it. No model reads or waits on the level. While its copy is set, the consumer reads the status register, handles the enabled bits and clears them with W1C. If a read finds no enabled bit, it waits for the next message. It takes messages between passes. These register reads are the hardware/firmware contract, not polling.
    *   Never send a second copy of the state, such as a cause list, beside the level. A clear can then disagree with a message already sent.
    *   The message port exists in the RTL too, and whoever integrates the design acks it or ties its ack high.
*   The test is whether the consumer must observe every change. If missing a change, or seeing two changes as one, would be wrong, the information is a transaction. Events, completions, counts, credits and handshakes are all transactions. Use `req_ack`, `notify_ack`, `push_ack`, `pop_ack` or `rdy_vld`. If only the current value matters whenever it is read, `status` is correct, even when that value gates a decision, as an engine enable or a lock bit does. The next bullet is the exception.
*   A value that hardware changes on its own while requests are running, such as a zeroize, fault or ready state, is not `status` for a block that decides on it. The change and a request can land in the same clock, and the model and the RTL can then order them differently. The owner sends each consumer a message when the value changes, carrying only what the consumer decides on. The consumer keeps its own copy. Only those messages change it. The copy starts at that value's reset value. The consumer decides from that copy. If a message and a request can land in the same clock, the consumer picks which to take first, in plain code that follows the stated rule (design kernel 8). In A2C Pro that choice also goes through `synchLock` `arb()`, and the RTL publishes the same choice (**systemc-synchlock**). Do not make the consumer ask the owner for a value the owner already holds. A question repeated until the answer changes is polling. A `req_ack` question fits only a fact the owner works out when asked.
*   A model thread does not wake on a `status` change, not even to re-sample or cache it. The consumer reads the value with `readNonBlocking()` where it makes the decision. The next two cases are the exceptions.
*   A level that only rises until reset, such as a fatal alert, may be `status` when the level has one `dst`, the converting block, which sends a message to each consumer. Two blocks that detect the same rise are a FAIL. When a modelled block raises it, that block sends the message (design kernel 1); a converter is only for a level from outside the model or from wrapped vendor RTL.
*   A pin input with no clock of its own, whose source the model does not contain, such as GPIO, pps or fsync, may enter as `status`. The receiving block turns its edges into transactions. If a modelled block drives the level, that block sends the event (design kernel 1), and no consumer converts it.
*   A clocked serial link, such as SPI, I2C or JTAG, is not a pin level. Between modelled blocks it carries frames as transactions, and the pins exist only in RTL. FAIL a model that drives or samples a serial clock with timed waits.
*   Workarounds give the misuse away: a value held for a minimum number of clocks so the reader sees it, a `done` level kept up until the next operation, a toggle bit, edge detection in the consumer to recover events, or a custom interface type adopted because `status` lost a value. In tandem (A2C Pro) the status tee compares the two sides' levels. A difference that lasts the level window, or is left when the run ends, is a mismatch. A shorter difference, such as a pulse on one side only, is not caught. The `final` and `off` policies compare less. See **run-tandem**, "`tandem:` policy".

Replace each control use with its transactional form:

| Control intent | Transactional form |
| :--- | :--- |
| Start or command work | A request on `rdy_vld` or `push_ack`, or on `req_ack` when the requester needs an answer. |
| Take the next item another block holds | A pop on `pop_ack` from the block that needs the item, which is the connection's `src`. The acknowledgement carries the item, one item per pop. Never put the item on `status` with a valid flag or count next to it. |
| Work finished, with its result | The `req_ack` acknowledgement is the completion and carries the result code, error or data. Never return completion as a `status` level. |
| Something happened, such as an error, interrupt cause or alert | One message per occurrence to the block that owns the reaction. Use `push_ack` when the message carries a payload such as the cause, and `notify_ack`, which has no payload, when it does not. A register block latches it for firmware. At the hardware/firmware edge the cause stays in that register, and the level's owner sends only the level. |
| Wait until in-flight work drains | The block that accepted the work tracks it from acceptance to its end-to-end response, with a counter or the state of the FSM that owns it, and gates the dependent action itself. Work still in an internal check stage counts. No busy level from downstream. See design kernel 4. |
| Choose between competing requests | Arbitrate inside the block that receives them. A choice that depends on arrival timing is explicit arbitration code (`systemc-synchronization.md`), recorded with `synchLock` `arb()` in A2C Pro. No per-request grant level from another block. |
| Credits and counts | Tokens on a transactional interface, one per unit. |

Define completion by an end-to-end response. The issuing block then knows when its work is done without a side-band signal.

## 4. Connections (`connections:`)

A connection joins two sibling instances, both with the same `container`. To link a block to its own child, use a connection map. `make db` rejects a connection whose ends sit in different containers, or that names the topInstance.

| Field | Meaning |
| :--- | :--- |
| `interface` | Required. |
| `src`, `dst` | Required. Sibling instances. |
| `name` | Names the connection and, without `srcport`/`dstport`, its ports. Set it, or `srcport:`, when two connections of one interface leave the same instance. |
| `srcport`, `dstport` | Port name at each end. |
| `interfaceName` | Channel name in the container. |
| `clock` | A container clock that sets the domain of both ends. See [Clocks and resets](#7-clocks-and-resets). |
| `tandem` | (A2C Pro) How a Tandem run compares the `src` end's status output. See **run-tandem**, "`tandem:` policy". |

```yaml
connections:
  - {interface: dma_req_if, src: u_dma, dst: u_mem_ctrl}
  - {interface: dma_req_if, src: u_dma, dst: u_periph, name: periph_req}
```

## 5. Connection maps (`connectionMaps:`)

A connection map joins a port of `block` to a port of one of its child instances.

| Field | Meaning |
| :--- | :--- |
| `interface` | Required. |
| `block` | Required. The parent block. |
| `direction` | Required. `src` or `dst`, as seen from the parent's port. |
| `instance` | Required. A child instance of `block`. |
| `port` | The parent's port name. |
| `instancePort` | The child instance's port name. |
| `name` | Used for whichever of `port` and `instancePort` is not given. |
| `tandem` | (A2C Pro) With `direction: src`, how a Tandem run compares the child's status output. See **run-tandem**, "`tandem:` policy". |

To reach a child port named `in_data` while keeping the parent's port named after the interface, set `instancePort: in_data`. `port: in_data` would rename the parent's port instead.

Bind the parent port where the block is instantiated, with a connection or an outer connection map whose direction matches and whose port name matches `port` (else `name`, else the interface name). The interface may differ, as in an adapted bind. `make db` rejects a connection map whose parent port nothing binds, and any connection map on the topInstance's block.

```yaml
instances:
  u_gen:    {container: soc_tb, instanceType: stream_gen}
  u_filter: {container: soc, instanceType: stream_filter}

connections:
  - {interface: stream_if, src: u_gen, dst: u_soc}   # binds soc's stream_if port

connectionMaps:
  - {interface: stream_if, block: soc, direction: dst, instance: u_filter, instancePort: in_data}
```

## 6. Registers, memories and their connections

### Registers (`registers:`)

| Field | Meaning |
| :--- | :--- |
| `register` | Required. Name. |
| `block` | Required. Owner block. |
| `regType` | Required. One of `rw`, `ro`, `ext`, `memory`, `wo`, `w1c`, `w1s`, `rc`, `w1p`, `w1t`, `w0c`, `w0s`, `w0t`, `wc`, `ws`, `rs`, `wrc`, `wrs`, `w1` and `wo1`. `w1` means write once. The generators build `rw`, `ro`, `ext`, `memory`, `wo`, `w1` and `wo1` natively and every other type as `ext`. `wo`, `w1` and `wo1` reach the block on a `status` port, as `rw` does. A read of `wo` or `wo1` returns 0. Each field of a `w1` or `wo1` register takes only its first write after reset. Every field of such a register must lie inside one 32-bit word, and its structure must not be parameterizable; `make db` rejects either. The register specification shows the type as written. Reads do not reach the owning block yet, so `rc`, `rs`, `wrc` and `wrs` do not clear or set on read. An `ext` register's structure is at most 32 bits wide, the register bus width, and `make db` rejects a wider one. |
| `structure` | Required. |
| `addressStruct`, `wordLines` | Required for `regType: memory`. `wordLines` is a literal or a constant. |
| `count` | Makes an `rw`, `ro` or `ext` register an array of `count` elements, even when `count` is 1. An integer or a constant that is not parameterizable, resolving to at least 1. `make db` rejects a block parameter, and `count` on `regType: memory`. Without it the register is a scalar. |
| `desc` | Required. |
| `defaultValue` | Reset value. Default `0`. Every element of an array takes it. |
| `offset` | Assigned by address generation, which overwrites an authored value. |
| `tandem` | (A2C Pro) On an `ro` or `ext` register, the default for every `registerConnections` row of it. On an `ro` or `ext` register no `registerConnections` row connects, how a Tandem run compares firmware reads of it. See **run-tandem**, "`tandem:` policy". |

### Memories (`memories:`)

| Field | Meaning |
| :--- | :--- |
| `memory` | Required. Name. |
| `block` | Required. Owner block. |
| `structure`, `addressStruct` | Required. |
| `wordLines` | Required. Depth, a number or a constant. |
| `desc` | Required. |
| `regAccess` | Firmware access through the register handler: `false`, `rw`, `ro` (firmware only reads) or `wo` (firmware only writes). `true` means `rw`. Default `false`. |
| `local` | Flops instead of SRAM. Default `false`. |
| `memoryType` | What each port can do. `singlePort` has one read/write port. `dualPort` (the default) has two read/write ports, A and B. `portRportRW` has a read-only A and a read/write B. `portRWportW` has a read/write A and a write-only B. `portRportW` has a read-only A and a write-only B. `register` behaves as `singlePort`. |
| `ports` | Block-side port names, filling A then B. With `regAccess` the register handler takes one port, so a dual-port memory lists at most one and a `singlePort` memory lists none. With `regAccess`, no port may be named `reg`. |
| `clock` | One of the owning block's clocks, which the block-side port runs on. The register handler's port always runs on the register clock. Default: the block's default clock. |

A memory has no `reset:`, and setting one is an error.

```yaml
registers:
  - {register: config, block: dma_controller, regType: rw, structure: dma_config_t, desc: "Config"}
  - {register: rwArr, block: blockB, regType: rw, structure: dRegSt, count: REGARR_N, desc: "A Read Write register array"}   # examples/mixed

memories:
  - {memory: buffer, block: dma_controller, structure: buffer_data_t, addressStruct: buffer_addr_t, wordLines: 1024, desc: "Internal RAM", regAccess: true}
```

### Memory connections (`memoryConnections:`)

A memory connection gives an instance access to one block-side port of a memory. `block` is the memory's owner and `port` is one of the memory's `ports:`. The accessor `instance` must be a sibling of an instance of the owning block, or a child inside the owning block.

```yaml
memoryConnections:
  - {memory: blockBTable1, block: blockB, instance: uBlockD, port: port1}
```

### Register connections (`registerConnections:`)

A register connection wires a register the container owns to one of its child instances. The child reads an `rw` register and drives an `ro` register. An `ext` or `memory` register reaches the child as a `dst` port, as `rw` does.

| Field | Meaning |
| :--- | :--- |
| `register` | Required. A register of `block`. |
| `block` | Required. The owner, which contains `instance`. |
| `instance` | Required. The child instance that takes the register. |
| `index` | The one element of an array register this instance takes. An integer or a constant that is not parameterizable, from 0 to `count - 1`. Allowed only on a register with `count`. |

An array register reaches its users in one of three forms. The child ports come from `examples/mixed/rtl/blockF.sv` and `blockD.sv`, and the bindings from `blockB.sv`, where `rwArr` has `count: REGARR_N`:

| Form | YAML | Child port | Container binds |
| :--- | :--- | :--- | :--- |
| Local | No row. The owner uses the array itself, as `blockA` does in `examples/apbDecode`. | none | |
| Whole | A row without `index`. | An array port, `status_if.dst rwArr [REGARR_N]`. | `.rwArr (rwArr)` |
| Element | A row with `index: k`. | A scalar port, `status_if.dst rwArr`. | `.rwArr (rwArr[2])` |

In every form the child port takes the register's name. In `examples/mixed` both `blockF` instances take the whole `rwArr`, `uBlockD` takes element 2 of it, and `uBlockD` takes the whole `ext` array `extArr`:

```yaml
registerConnections:
  - {register: rwD, block: blockB, instance: uBlockF0}
  - {register: rwD, block: blockB, instance: uBlockF1}
  - {register: rwD, block: blockB, instance: uBlockD}
  - {register: rwArr, block: blockB, instance: uBlockF0}
  - {register: rwArr, block: blockB, instance: uBlockF1}
  - {register: rwArr, block: blockB, instance: uBlockD, index: 2}
  - {register: extArr, block: blockB, instance: uBlockD}
```

An instance takes the whole array or one element. A slice, a run of elements to one instance, is not supported. Instance arrays are not supported either (see `count` under [Instances](#2-instances-instances)), so each consumer is its own instance with its own row.

`make db` checks the rows of each register together. Each rule below gives the fix:

*   **One row per register and instance.** `make db` rejects a second row for the same register and instance, including one in another file. Remove one of the two.
*   **A row names a child of the owner.** `make db` rejects a row whose `instance` is not contained in `block`, such as a sibling of the owner or the topInstance, which is in no block. The generator builds the channel inside the owner, so the port of any other instance stays unbound. Name a child instance of `block`, or move the instance into `block`.
*   **`index` needs an array.** `make db` rejects `index` on a register without `count`. Remove `index`, or give the register a `count`. It also rejects an `index` outside 0 to `count - 1` or one that names a parameterizable constant. Use an integer or a plain constant in range.
*   **`count` is fixed.** `make db` rejects `count` below 1, `count` on a `regType: memory` register, and a `count` that names a block parameter or a parameterizable constant. An array has one size in every variant. Use an integer or a plain constant, or remove `count` for a scalar.
*   **Every instance of one child block takes the register the same way.** In one container, the rows for a register and a child block all have `index` or none do. Give every row for that block an `index`, or none.
*   **Every instance of a child block gets its register port.** A row gives a block a port named after the register. Every instance of that block, in every container this project builds, then needs a row from its own container for a register of that name, or its port stays unbound. A container the project declares counts even when nothing instantiates it. A child project's harness does not, because that project builds it. This holds for scalar registers too. Add a row for each instance the message names, from a register of its container with the same `regType`, structure and `count`. An `ro` or `ext` register given whole has one consumer, so when two instances of the block share a container, make the register an array and give each instance an element with `index`, or use a separate block for the instance that takes no register.
*   **An `ro` or `ext` element has one consumer.** The consumer drives an `ro` element and answers an `ext` one. A whole `ro` or `ext` array goes to one instance, with no `index` rows beside it. With `index` rows, each element has exactly one. A scalar `ro` or `ext` register goes to one instance. Connect the whole array to one instance, or give each element its own `index` row.
*   **An `rw` element may have any number of readers.** Whole and `index` rows may mix across different child blocks, as `rwArr` does above, but not within one block.
*   **A child block's register port is one port.** Every owner that gives a block a register of a given name, in any container, gives it the same `regType`, structure, `count` and form. Align the two registers, connect both with `index` or both without, or rename one.
*   **An array's names are its own.** The opt-in `regAddresses` firmware header (`manage-address-space.md` section 4) spells an array's stride and count as `REG_<BLOCK>_<REG>_STRIDE` and `REG_<BLOCK>_<REG>_COUNT`. Element k is named `<reg>_<k>` in the register handler's RTL and the Verilator wrapper's flat pins, and the model registers it as `<reg>[k]`. `make db` rejects a register or `regAccess` memory of the owner whose define matches one of these defines or whose name is an element name `<reg>_<k>`, and a port named `<reg>_<k>` on a block that takes the whole array. Rename one of them.

A row of an `ro` register takes `tandem:` for the status output it gives the child. A row of an `ext` register takes it for the value the child publishes for firmware to read (A2C Pro, **run-tandem**).

## 7. Clocks and resets

A block declares its clocks and resets completely. Nothing is inferred from its connections or its children, so a container whose children use two clocks declares both itself. `clocks:` and `resets:` are maps keyed by port name:

```yaml
blocks:
  uart:
    desc: "UART with a generated baud clock"
    clocks:
      clk:     { desc: "register and datapath clock" }   # sole input, so the default
      baudClk: { desc: "generated baud clock", direction: output }
    resets:
      rst_n:   { desc: "datapath reset", clock: clk }    # baudClk has no reset
```

*   `direction` is `input` (the default) or `output`.
*   On a clock, `default: true` marks the block default clock. A block with one input clock does not need it. On a reset, `default: true` marks the selected reset of its clock. A clock with one candidate reset does not need it.
*   A reset's `clock:` defaults to the block default clock. `resets: {}` means the block has no reset.
*   `clocks: {}` makes a combinational block with no clock and no reset. `make db` rejects one that declares resets, registers, memories, `addressBlock:` or `registerPorts:`, that accesses a memory or register, or that contains a clocked child.
*   `async: true` marks a reset input that the block samples in none of its own clocks, such as a synchroniser's raw input. It may bind to any container reset.
*   `period` and `timeUnit` (`ps`, `ns` or `us`) on an input clock set the rate for a standalone build of the block. A declared `period` wins. Without one, the clock takes the period of the testbench clock that every instance of the block resolves it to. A `hasVl` block must declare `period` when its clock comes from another block's output, resolves to two testbench clocks, or has no instance in its own project. An odd `period` in `ps` is rejected.

### Instance binding

An instance's `clocks:`/`resets:` map is `<block port>: <container net>`. Each input is bound by the first rule that applies:

1.  The instance map.
2.  A container net of the same name.
3.  For `clk` only, the container's default clock.
4.  For `rst_n` only, the container's selected reset on the clock net that the child's `rst_n` clock is bound to. If the child binds its `clk` to the container's `clkSlow`, `rst_n` binds to the selected reset of `clkSlow`, not the container default reset.

Any other unbound input is an error. Every `output` must appear in the map, bound to a net or to `~` to leave it unconnected. A name match never binds an output.

```yaml
instances:
  uSlowTick: { container: twoClk, instanceType: twoClkSlowTick,
               clocks: { clkTick: clkSlow }, resets: { rstTick_n: rstSlow_n } }
```

### Local nets and exports

Binding a child's `output` to a name the container does not declare creates a local net. The child drives it, and at least one input inside the container must consume it by name. Binding a child's `output` to an `output` the container declares exports it. In `examples/clkGen/yaml/clkGen.yaml`, `uDivider`'s `rstDivRaw_n` is a local net of `clkGen`, and `uDivider`'s `clkDiv` is exported through `clkGen`'s own `clkDiv` output.

### Port domains

*   A port that a block does not declare in `ports:` takes its domain from the connection that reaches it. A connection's `clock:` names a container clock, and each end must have exactly one input clock bound to that net. Without `clock:`, each end sits on its own block's default clock.

    ```yaml
    connections:
      # both instances bind one input clock to the container's clkSlow
      - {interface: tick_if, src: u_slowSrc, dst: u_slow, clock: clkSlow}
    ```

*   A block can fix a port's domain itself with `clock:` on a `ports:` or `registerPorts:` row, naming one of its own clocks. A connection `clock:` that reaches such a port must agree with it.
*   `connectionMaps:`, `memoryConnections:` and `registerConnections:` have no `clock:` field. Their domains come from the ports they reach.

### Register bus clock

*   A router's bus clock and reset are its `addressBlock:` `clock:` and `reset:`. Without them, they are the router's default clock and that clock's selected reset. The bus clock needs a synchronous input reset. A router declares at most one clock.
*   A leaf with `registerPorts:` runs its register port and handler on that row's `clock:`, which defaults to the block's default clock. Every instance must bind that clock to the serving router's bus clock. A `registerPorts:` `reset:` must likewise bind to the router's bus reset. Without `reset:`, the port uses the selected reset of its register clock, and `make db` does not check that it binds to the router's bus reset. State `reset:` when the two can differ.
*   A leaf without `registerPorts:` takes its reset from the reset port bound to the router's bus reset, and runs on that reset's clock. Every instance of the block must agree.

### Clock crossings

The generator does not synchronise, report or reject a connection between two container clocks. Crossings are the designer's job. Memories have fixed rules:
*   A `memoryConnections:` accessor must run on the memory's clock: its default clock must be bound to the net the memory's clock is on.
*   A `regAccess` memory may have its block-side port on another clock than the register bus, so a dual-port memory crosses inside the RAM. A `singlePort` or `local: true` memory with `regAccess` must be on the register clock. See `design-register-decode.md`.

### The testbench

The project file's `clocks:`/`resets:` are the testbench and bind the top block's inputs. See `setup-project.md`.

## 8. Names inside one block

A block's generated module and class hold its clocks, resets, ports, registers, memories, child instances and the channels of connections between its children in one scope. `make db` rejects two of them with the same name.

*   A connection's channel is named by `interfaceName:`, else `srcport:`, else `name:`, else the interface name.
*   A memory's channels are `<memory>_<port>` for a port wired to a child, and `<memory>_reg` for a `regAccess` memory.
*   Registers, connection map ports, memory channels and connection channels may not share a name.
*   Connections of one interface that share a channel name are numbered, so that shared name may also match a child instance, a memory, or a port that is not a connection map port. Connections of different interfaces may not share a channel name.
*   Wire each memory port to one instance.

## Validation
Run `make db` to parse and validate. Errors the sections above do not cover:
*   `regAccess: rw` on `portRportW`, which has no read/write port. Use `ro`, `wo` or another `memoryType`.
*   Nesting `instances` inside `blocks`.
