# SystemC API Reference for arch2code

**Audience:** C++ developers implementing hardware blocks  
**Scope:** User-facing SystemC APIs for module implementation

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Module Logging](#2-module-logging-user-api)
3. [Hardware Objects](#3-hardware-objects-user-api)
   - [Register Access](#31-direct-register-access)
   - [Memory Access](#32-direct-memory-access)
4. [Communication Channels](#4-communication-channels-user-api)
   - [rdy_vld_channel](#41-rdy_vld_channel---readyvalid-handshake)
   - [apb_channel](#42-apb_channel---apb-bus-protocol)
   - [memory_channel](#43-memory_channel---memory-access-protocol)
   - [req_ack_channel](#44-req_ack_channel---requestacknowledge-protocol)
   - [push_ack_channel](#45-push_ack_channel---push-with-acknowledge)
   - [pop_ack_channel](#46-pop_ack_channel---pop-with-acknowledge)
   - [notify_ack_channel](#47-notify_ack_channel---notify-with-acknowledge)
   - [status_channel](#48-status_channel---status-monitoring)
   - [raw_channel](#49-raw_channel---last-resort-handshake-less-boundary)
   - [axi_read_channel](#410-axi_read_channel---axi-read)
   - [axi_write_channel](#411-axi_write_channel---axi-write)
   - [axi4_stream_channel](#412-axi4_stream_channel---axi4-stream)
   - [external_reg_channel](#413-external_reg_channel---register-owned-by-another-block)
   - [ahb_channel](#414-ahb_channel---ahb-lite)
5. [Transaction Tracking](#5-transaction-tracking-user-api)
6. [Framework Reference](#6-framework-reference-minimal-documentation)
7. [Advanced Topics](#7-advanced-topics-power-users)
   - [Multi-Cycle Channel Patterns](#71-multi-cycle-channel-patterns)
   - [Synchronization](#72-synchronization-synchlock)
   - [Tag Encoding](#73-tag-encoding-encoderbase)
   - [External Thread Integration](#74-external-thread-integration-threadsafeevent)
   - [Backdoor Access](#75-backdoor-access)
8. [Common Implementation Patterns](#8-common-implementation-patterns)
9. [Best Practices](#9-best-practices)

---

## 1. Introduction

### Purpose and Scope

This document is the reference for **user-facing SystemC APIs** in the arch2code toolchain. It focuses on the APIs that C++ developers use to implement hardware module behavior in `model/<block>.cppm` files.

**What You'll Learn:**
- How to access registers and memories
- How to use communication channels for data transfer
- How to implement common hardware patterns
- How to debug and track transactions
- Best practices for SystemC implementation

**What's NOT Covered:**
- Code generation workflow (see `ARCH2CODE_AI_RULES.md`)
- YAML architecture definition
- SystemVerilog/RTL implementation

### Generated vs. User Code

arch2code generates two types of files:

**Generated Files (DO NOT EDIT):**
- `base/<block>Base.cppm` - The block's base class with its port declarations
- `model/<includeName>Includes.cppm` - The constants, types and structures of one YAML context
- Code between `GENERATED_CODE_BEGIN` and `GENERATED_CODE_END` markers

**User Implementation Files (YOUR CODE):**
- `model/<block>.cppm` - One C++20 module file per block. Your code goes outside the generated markers.
- Your `SC_THREAD` and `SC_METHOD` implementations
- Business logic, algorithms, protocols

### Key Concepts

**Blocks:** SystemC modules (`sc_module`) that represent hardware components
**Ports:** Connection points between blocks (declared in Base classes)
**Channels:** Communication infrastructure connecting ports
**Registers:** CPU-accessible storage with structure types
**Memories:** Arrays of structured data with optional CPU access
**Trackers:** Transaction tracking system for debug

### HW Dimensions vs. C++ Dimensions

Every generated structure carries two separate notions of size:

| Member | Represents | Used For |
|--------|-----------|----------|
| `_bitWidth` | **HW bit width**, the sum of all field widths as defined in YAML | `sc_bv<>` sizing, pack/unpack serialization, address-map calculations |
| `_byteWidth` | **HW byte width**, `(_bitWidth + 7) >> 3` | Register/memory byte footprint in address maps, `addMemory()` calls. A parameterizable structure's footprint is its widest variant's, not this |
| `sizeof(T)` | **C++ storage size**, the actual memory footprint of the C++ struct | Multi-cycle burst sizing, `memcpy`, array allocation |

These are **deliberately different**. C++ storage types are typically wider than the hardware reality they model. For example, a 1-bit `eol_t` field is stored in a `uint8_t` (8× wider), and a 3-field struct of single-bit types has `_byteWidth = 1` but `sizeof = 3`.

**Concrete example:**

```cpp
struct video_frame_t {
    eof_t eof;   // 1 HW bit, stored in uint8_t
    sof_t sof;   // 1 HW bit, stored in uint8_t
    eol_t eol;   // 1 HW bit, stored in uint8_t

    static constexpr uint16_t _bitWidth  = 1 + 1 + 1;       // 3 HW bits
    static constexpr uint16_t _byteWidth = (_bitWidth + 7) >> 3; // 1 HW byte
    typedef uint8_t _packedSt;
    // ...
};
// sizeof(video_frame_t) == 3  (three uint8_t members in C++)
// _byteWidth            == 1  (3 HW bits → 1 byte on the wire)
```

**`_packedSt`** is the C++ integer type (or array of `uint64_t` for wide structs) chosen to hold the bit-packed HW representation. `pack()` serializes the C++ struct fields into `_packedSt` using HW-accurate bit positions; `unpack()` does the reverse.

**When each size matters:**

- Use **`_bitWidth` / `_byteWidth`** when reasoning about the hardware: register byte widths, address-space allocation, `sc_bv` template parameters, and pack/unpack operations.
- Use **`sizeof`** when reasoning about C++ memory: multi-cycle channel burst lengths, buffer allocation, `memcpy` sizes, and pointer arithmetic.
- Never assume `sizeof(T)` equals `_byteWidth`. They are independent by design.

### Understanding Code Markers

An abridged `model/myBlock.cppm` for a block without its own `params:` in project `proj`. The `moduleScaffold` and `moduleExport` regions above the class are omitted. The `systemc-core` skill (`rules/skills/systemc-core.md`, sections 1 and 2) shows the whole file and every user slot.

```cpp
// GENERATED_CODE_BEGIN --template=classDecl
using namespace proj_ns;
export SC_MODULE(myBlock), public blockBase, public myBlockBase
{
    // ... generated register and memory members ...
    myBlock(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    // GENERATED_CODE_END
    // block implementation members
    uint32_t myUserVariable;
    void myThread(void);
};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(myBlock);
// ... factory registration ...
myBlock::myBlock(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("myBlock", name(), bbMode)
        ,myBlockBase(name(), variant)
// GENERATED_CODE_END
        ,myUserVariable(0)
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    // ... generated body: register and memory registration, SC_THREAD(regHandler) ...
    // GENERATED_CODE_END
    SC_THREAD(myThread);
}

void myBlock::myThread(void)
{
    // your implementation
}
```

**Important Notes:**
- **Base files (`base/<block>Base.cppm`)** and **Include files (`model/<includeName>Includes.cppm`)** contain only generated code between markers
- These files are **NOT regenerated** from scratch - they use in-place generation
- The markers allow selective regeneration of sections while preserving the file
- **Model files (`model/<block>.cppm`)** allow user code outside markers

**Rules:**
- Never edit between `GENERATED_CODE_BEGIN` and `GENERATED_CODE_END`
- Add your member initializers between the `constructor --section=init` end marker and the `--section=body` begin marker, each starting with a comma
- Implement your logic outside these markers
- Re-running generators preserves your user code

---

## 2. Module Logging (USER API)

Every module inherits a `log_` member for hierarchical logging.

### API Reference

#### `log_.logPrint(message)`
Log a message at `LOG_NORMAL` level.

```cpp
log_.logPrint("Starting transaction");
```

#### `log_.logPrint(message, loglevel)`
Log a message at specific level.

```cpp
log_.logPrint("Debug info", LOG_DEBUG);
log_.logPrint("Important event", LOG_IMPORTANT);
```

#### Log Levels

| Level | Value | Use Case |
|-------|-------|----------|
| `LOG_ALWAYS` | Highest | Critical errors, test results |
| `LOG_IMPORTANT` | High | Major events, initialization |
| `LOG_NORMAL` | Medium | Regular transactions |
| `LOG_DEBUG` | Low | Detailed debug information |

The run's `--verbosity` decides which levels print. Each verbosity adds one level: `low` prints `LOG_ALWAYS`, `medium` adds `LOG_IMPORTANT`, `high` adds `LOG_NORMAL`, and `full` adds `LOG_DEBUG`. The default is `medium`, so `logPrint(msg)` with no level (`LOG_NORMAL`) prints only with `--verbosity high` or above.

### Usage Examples

#### Basic Logging

```cpp
void myModule::processData() {
    log_.logPrint("Process started", LOG_IMPORTANT);
    
    // Process data
    data_st data;
    inputPort->read(data);
    
    log_.logPrint(std::format("Received data: 0x{:x}", data.value), LOG_NORMAL);
    
    // More processing...
    
    log_.logPrint("Process complete", LOG_IMPORTANT);
}
```

#### Conditional Logging

```cpp
void myModule::debugTransaction() {
    if (log_.isMatch(LOG_DEBUG)) {
        // Only compute expensive debug string if debug logging enabled
        std::string debugInfo = computeExpensiveDebugInfo();
        log_.logPrint(debugInfo, LOG_DEBUG);
    }
}
```

#### Using Lambda for Lazy Evaluation

```cpp
void myModule::efficientLogging() {
    // Lambda only executed if log level matches
    log_.logPrint([&]() { 
        return std::format("Complex: {} + {}", expensive1(), expensive2()); 
    }, LOG_DEBUG);
}
```

### Best Practices

**Do:**
- Use appropriate log levels
- Include context in log messages
- Log at transaction boundaries
- Use lazy evaluation for expensive formatting

**Don't:**
- Log every cycle in tight loops
- Include sensitive data without filtering
- Use `std::cout` directly (breaks logging hierarchy)

---

## 3. Hardware Objects (USER API)

### 3.1 Direct Register Access

A register the block owns is an `hwRegister` member that the generator declares in the block's `classDecl` region. Its accessors take no simulation time.

**API:**
- `myRegister.read()` - Returns the current value
- `myRegister.write(value)` - Sets the value and notifies the event passed to `registerEvent()`
- `myRegister.registerEvent(&ev)` - Hooks an `sc_event` that fires on each firmware write and on each `write()`. The register holds one event, so a second call replaces the first
- `myRegister.m_val` - The stored value. Assigning to it directly notifies no event
- `myRegister.setWriteErrorHandler(fn)` - Calls `fn(byteOffset, word)` at each firmware write of a 32-bit word, in the thread performing the firmware write, after the word is stored. On a read-only register it runs and nothing is stored. This is the place to act on a firmware write, because it runs in bus order. On an `rw` register the RTL sees only the stored value, so `fn` only derives state from it. A refusal or other per-write action needs `regType: ext`, where returning `true` answers with a bus error when the project sets `regBusErrorResponses`

An `hwRegister` has no `->`, no `setExternalEvent` and no `readNonBlocking`.

An array register (`count:` in YAML) is a `std::array` of `hwRegister`, one per element, for example `std::array< hwRegister< arrRegSt, 4 >, REGARR_N > rwArr;`. The generator registers element k at the array's offset plus k times its stride. To act on a firmware write to any element, give each element a write handler: `for (auto &r : rwArr) r.setWriteErrorHandler([this](uint64_t, uint32_t) { onArrWrite(); return false; });`.

**Example - React to firmware writes:**

```cpp
// constructor body
controlReg.setWriteErrorHandler([this](uint64_t, uint32_t) {
    controlRegSt ctrl = controlReg.read();
    // derive state from ctrl (rw), or act on this write (ext)
    return false;
});
```

Do not apply firmware writes in a thread that waits on the `registerEvent()` event. It runs after the bus access completes, so a later access can overtake it.

Firmware writes a register wider than 32 bits one word at a time, and each word write calls the write handler and notifies the event. The handler for the low word still sees the old high word. A read-only register ignores firmware writes.

### 3.2 Direct Memory Access

**IMPORTANT:** Always use memory APIs, not direct member access.

#### Basic Access

**API:**
- `myMemory.read(index)` - Timed read with delay (preferred for functional code)
- `myMemory.write(index, value)` - Timed write with delay (preferred for functional code)
- `myMemory.writeNoDelay(index, value)` - Write without timing delay (for streaming data with clocked interfaces)
- `myMemory[index]` - **Backdoor access** that skips timing and locking. Use it only for backdoor work such as logging and test initialization

**Example - Functional Access:**

```cpp
void myModule::functionalMemoryAccess() {
    // Timed memory read (includes configured delay)
    aMemSt data = myMemory.read(0x100);
    
    // Process data
    data.field += 1;
    
    // Timed memory write (includes configured delay)
    myMemory.write(0x100, data);
}
```

**Example - Streaming Data (No Delay):**

```cpp
void myModule::streamToMemory() {
    data_st data;
    
    while (true) {
        // Receive data on clocked interface
        inputPort->readClocked(data);
        
        // Write to memory without additional delay
        // (timing already provided by clocked interface)
        myMemory.writeNoDelay(index++, data);
    }
}
```

**Example - Test Initialization (Backdoor):**

```cpp
void myModule::initializeMemory() {
    // ONLY for test initialization - bypasses all locking/synchronization
    for (uint32_t i = 0; i < 256; i++) {
        myMemory[i].data = i * 0x100;  // Direct backdoor access
    }
}
```

**Important - Backdoor Access (`[]`):**
- **Bypasses:** Locking, synchronization, timing delays
- **Use ONLY for:** Logging, test initialization, verification backdoor reads
- **DO NOT use for:** Functional module behavior
- **Functional code:** Always use `read()`, `write()`, or `writeNoDelay()`

#### Atomic Read-Modify-Write

For thread-safe modifications when multiple threads or instances access the same memory.

**API:**
- `myMemory.readRMW(index, magicNumber)` - Start atomic RMW, returns value
- `myMemory.writeRMW(index, value)` - Complete atomic RMW
- `myMemory.releaseRMW(index)` - Release RMW lock without write
- `myMemory.lock(index, magicNumber)` - Acquire lock only
- `myMemory.configureSynch(getAltName(), nullptr)` - Sets the memory up for row locking. Call it once in the constructor body. `readRMW`, `writeRMW`, `releaseRMW` and `lock` assert without it

**Magic Number:** The tandem match key, as for `synchLock::lock` (see section 7.2). In tandem, the memory records each (magic number, row) pair the first copy locks, and the second copy waits until the next recorded pair equals its own. Give each call site its own value.

**Example:**

```cpp
// constructor body, after the generated region:
//     myMemory.configureSynch(getAltName(), nullptr);

void myModule::atomicUpdate() {
    // Match key for this call site (important for tandem mode)
    const uint64_t MAGIC = 0x12345;
    
    // Start atomic RMW (locks the row)
    aMemSt data = myMemory.readRMW(0x50, MAGIC);
    
    // Modify data (exclusive access)
    data.counter += 1;
    
    if (data.counter > 100) {
        // Write modified data and release lock
        myMemory.writeRMW(0x50, data);
    } else {
        // Release lock without writing
        myMemory.releaseRMW(0x50);
    }
}
```

**Use Cases:**
- Multiple SystemC threads accessing same memory
- Tandem mode: both copies of the block take the row locks in the same order
- Coordinated access across module instances

### Memory Access Summary

| Method | Timing | Thread-Safe | Use Case |
|--------|--------|-------------|----------|
| `[index]` | None | No | Backdoor (logging, test init, verification) |
| `read(index)` | Yes | No | Timed single-thread |
| `write(index, value)` | Yes | No | Timed single-thread |
| `writeNoDelay(index, value)` | None | No | Interface already provides the timing |
| `readRMW()` | Yes | Yes, after `configureSynch` | Multi-threaded access |
| `writeRMW()` | Yes | Yes, after `configureSynch` | Complete atomic update |

---

## 4. Communication Channels (USER API)

All channels are created and connected in generated code. Users call methods on port objects to send and receive data.

**Timed delays.** `status`, `memory`, `raw` and `external_reg` channels ignore `setTimed`. `rdy_vld` and `axi4_stream` channels take a required `channelBackpressure` constructor argument after the block name, `BACKPRESSURE_ALLOWED` or `BACKPRESSURE_NONE`. With `BACKPRESSURE_NONE` they ignore `setTimed` too. The generator works out the value from the `backpressure:` settings in the YAML and passes it. A `rdy_vld` or `axi4_stream` channel built by hand in user code must pass one. Every other channel applies the delay. A channel that ignores `setTimed` logs the first nonzero delay it drops. The section "Timed delays" in `rules/skills/systemc-interfaces.md` has the rules.

### Channel Overview

| Channel Type | Protocol | Use Case |
|--------------|----------|----------|
| `rdy_vld` | Ready/Valid handshake | Streaming data, FIFOs, pipelines |
| `apb` | APB bus protocol | Register access, control |
| `ahb` | AHB-Lite, one manager | Register access, memory-mapped access to AHB IP |
| `memory` | Memory access | Memory-mapped access |
| `req_ack` | Request/Acknowledge | Command/response protocols |
| `push_ack` | Push with ack | Data streaming with backpressure |
| `pop_ack` | Pop with ack | FIFO-like pull interfaces |
| `notify_ack` | Notify with ack | Event signaling |
| `status` | Status monitoring | Read-only state sharing |
| `raw` | Handshake-less data (**last resort**) | External boundary pinouts only |
| `axi_read` | AXI read | Burst read transactions |
| `axi_write` | AXI write | Burst write transactions |
| `axi4_stream` | AXI4-Stream | High-speed streaming |
| `external_reg` | Firmware register owned by another block | Register whose storage lives outside the register handler |

### 4.1 rdy_vld_channel - Ready/Valid Handshake

Simple streaming protocol with ready/valid handshaking. Most commonly used for data pipelines.

#### Source Side (Writing Data)

**API:**
- `myPort->write(data)` - Blocking write. It returns when the reader takes the value. When the reader is RTL behind a dst BFM, it returns in the clock whose closing edge transfers the beat, at the first sample point where the BFM reads `rdy` high, or at the rising edge when `rdy` was low at both sample points. "BFM Side" below gives the sample points.
- `myPort->writeClocked(data)` - Multi-cycle burst write (one beat per call). Against RTL, the call that ends a burst returns when the BFM starts the burst, before the RTL takes its first beat.
- `myPort->write(data, size)` - Transactional write with size/tag
- `myPort->getWritePtr()` - Get buffer pointer for multi-cycle writes
- `myPort->get_rdy()` - Check if sink is ready (non-blocking)

**Example - Basic Write:**

```cpp
void producer::producerOutRdyVld(void)
{
    data_st data;
    data.b = 0;
    log_.logPrint("RV1");
    test_rdy_vld->write(data);  // Blocks until sink ready
    
    log_.logPrint("RV2");
    data.b = 1;
    test_rdy_vld->write(data);  // Next write
}
```

#### Sink Side (Reading Data)

**API:**
- `myPort->read(data)` - Blocking read, calling this signals module is ready to receive
- `myPort->readClocked(data)` - Multi-cycle burst read (one beat per call)
- `myPort->push_context(size)` - Set transaction size for multi-cycle
- `myPort->getReadPtr()` - Get buffer pointer for multi-cycle reads
- `myPort->getReadBufferSize()` - Size in bytes of the burst `read()` last returned, on `fixed_size` and `api_list_size`
- `myPort->get_context()` - Size or tag of the burst `read()` last returned, on `api_list_size` and `api_list_tracker`
- `myPort->get_max_size()` - The channel's `maxTransferSize`
- `myPort->peek(data)` - Blocks until a beat is offered and copies it without taking it. A later `read()` or `readClocked()` takes it, and a second `peek()` before then returns the same beat at once while the beat stays offered. Behind a src BFM the offer is withdrawn if reset asserts or the RTL lowers `vld` with no handshake (which fails the run on a port with backpressure), and then `peek()` waits for the next beat and `read()` takes that one, not the beat peeked first. On a burst channel `peek()` returns the burst's first beat, before any `readClocked()`; during a burst it returns the next beat `readClocked()` will give. Use it to look at a request before accepting it. Peeking does not signal ready: behind a src BFM the RTL keeps the beat until the model calls `read()`. The src BFM offers the RTL's held beat at the offer point, halfway through the clock's high phase, so `peek()` returns there and a `read()` made at once still raises ready for the next rising edge
- `myPort->isActive()` / `myPort->isNotActive()` - Check whether a value is pending
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*` for multi-interface arbitration (see `rules/skills/systemc-synchronization.md` Section 1)

**Important - Ready Signaling:**
- Calling `read()` on a destination (sink) interface **signals the module is ready**
- The `read()` function asserts the ready signal and waits for valid data
- This is the standard way to indicate readiness. There is no manual ready control.
- When the writer is RTL behind a BFM, the RTL sees ready only while the model waits in `read()`, and `read()` returns at the edge where the RTL hands the beat over.

**Example - Basic Read:**

```cpp
void consumer::consumerInRdyVld(void)
{
    data_st data;
    
    log_.logPrint("RV1");
    // Calling read() signals ready and waits for data
    test_rdy_vld->read(data);  // Blocks until data available
    
    log_.logPrint("RV2");
    test_rdy_vld->read(data);  // Next read - ready signaled again
}
```

#### BFM Side

The rdy_vld, axi4_stream and AXI BFMs use these calls to move beats between the model and the RTL. Models do not call them; a model looks at the next beat with `peek()`.

- `channel.offered(data)` - Does not block. Copies the value a blocked writer sends, without taking it, and returns false when no writer waits. A dst BFM shows the copy on the pins and takes it with `read()` at the first sample point where `rdy` is high, in the clock whose closing edge transfers the beat. A multicycle channel has no single value to offer, so its BFM reads the burst with `readClocked()` when the first beat goes on the pins.
- `outPort->readEnteredEvent()` - Notified as each `read()` raises ready: as it starts, or, on the channel of a src BFM under `--delay`, after its delay. A src BFM raises `rdy` when it fires, up to the last sample point of the clock. A `read()` that starts after the last sample point raises `rdy` one step after the next rising edge.
- `outPort->offer(data)` - Shows a beat the RTL holds while the model is not reading. `isActive()` becomes true and the external event fires, so a model that reads only an active port sees it. `read()` returns only on the `write()` that follows at the handshake edge.
- `outPort->withdraw()` - Takes back an offered beat the RTL dropped, as when reset takes `vld` down or the RTL lowers `vld` with no handshake, so `isActive()` is false again. On a port with backpressure an RTL drop with no handshake also fails the run through the src BFM's hold check. The hold check compares beats with `operator==`, so the data type of a port that a src BFM serves needs one. Generated structures have it.

These BFMs, and the `_ack`, `apb`, memory, `status`, `raw` and `external_reg` dst BFMs, drive a model call only while the clock is high. A call that reaches the BFM while the clock is high goes on the pins at once, unless it comes in the timestep of the rising edge after the clock rose: then it goes on them one step later, so no HDL edge process in that timestep can see it, and it costs no clock. A call made while the clock is low, including one in the timestep of a rising edge before the clock has changed, goes on them one step after the next rising edge, so the RTL takes it at the edge after that. A call made after the last sample point, one time-resolution step before the falling edge, therefore costs a clock. A src BFM hands the model what the RTL drove at the offer point, halfway through the clock's high phase: a beat for `peek()` or `isActive()`, or a request on an `_ack` port. A `memory_dst_bfm` read completes at the offer point of the clock after its access edge, where the read data has settled. A dst BFM completes the model's call in the clock whose closing edge transfers the beat, at the first sample point where it reads ready high. The first sample point is one time-resolution step after the BFM drove the call's pins, or the offer point if that is later. If ready is low there, the BFM reads it again at the last sample point. The BFM never reads a ready in the timestep in which it drove the call's pins, because a ready that follows those pins settles some deltas later. If ready is low at both, or the BFM drove the call at the last sample point, the BFM reads ready at the next rising edge. If it is high there, the call returns at that edge. If not, the BFM reads it again at the next clock's sample points. So when the RTL's ready is already high at each send, a model that reads one port and writes another in one thread moves a beat per clock, as does one that peeks, writes and then reads, takes a push, writes and then acks, or writes to two ports between two input calls. Each send in such a chain returns one time-resolution step after it goes on the pins, so the chain keeps pace while it ends before the last sample point. The clock's high phase must be at least four time-resolution steps, or the run fails with an assertion. A src BFM sets ready one step after a rising edge, and raises it when a `read()` starts, up to the last sample point. The one exception is a send that blocked across an edge: the src BFM sets ready one step after that send returns, in either clock phase. When a reset asserts, a dst BFM drives its valid or request and its payload to 0 in the same timestep. It keeps the model's call and drives it again one step after the first rising edge out of reset, so the RTL takes it once, in order, and a call still outstanding returns at that handshake. `specs/SIMULATOR_INTEGRATION.md` section 9.11 has the full contract.

The `ahb` BFMs, the `rdata` of `external_reg_src_bfm` and the read data of `memory_src_bfm` use a clock prediction instead. Any pin these drive from a model call made in the timestep of a clock edge reaches the RTL at the next edge, on every simulator, on a clock with a steady period from its fourth change. Before it drives the pins, the BFM checks whether its clock is due to change in this timestep and has not changed yet. If so, it waits for the change. After a rising edge it then waits one time-resolution step and drives the pins there, so they change after the edge. Verilator would otherwise see the pins at that edge, while Xcelium and VCS sample the edge before a SystemC write reaches the HDL. The BFM predicts the next change from the times of the clock's last three changes. So the rule holds for any clock with a steady period, whether it changes in the first delta of its timestep, as `sc_clock` and the wrapper's free-running clock do, or a delta or more later, as the gated lockstep clock does. The gated lockstep clock is steady only between gating changes. When lockstep gating starts after the clock has free-run, its first gated change comes one lockstep step early, and when the sync link is lost the clock free-runs from that moment. Within the first three clock changes after such a step, the BFM mispredicts twice: a call in an edge's timestep can reach the RTL at that edge, or a pin can be held to the next clock change. Reset is released when gating starts, so the first calls out of reset can fall in this window. A model stays out of it by making its first pin-driving call no earlier than two full clocks after reset release. After link loss the partner is gone, so only the local run is affected.

A BFM's clock must come from the wrapper. A clock the DUT produces reaches the BFM only after the Verilated model has evaluated the edge, so the BFM would read the RTL's outputs from after that edge.

A model that reads a port only while `isActive()` is true, through `setExternalEvent()`, moves as fast against RTL as a model that waits in `read()`. With no delay, that is one beat per clock. The src BFM offers a beat at the offer point after the RTL raises `vld`, so the model's `read()` raises `rdy` before the next rising edge. The BFM reads the RTL's outputs there because they have settled by then, and the protocol holds `vld` and the data until the handshake.

This assumes `vld` and the data come from flops on the BFM clock's rising edge. An output with a combinational path from an input driven in that clock, or launched by another clock such as one the DUT divides, is held at that edge and offered at the next clock's offer point instead, and that timing may differ by simulator. Data and order do not change, because the BFM samples the wires again at the rising edge where the RTL hands the beat over. The `push_ack`, `pop_ack`, `notify_ack` and `req_ack` src BFMs also take the request at the offer point. The `ahb` src BFM reads a write's HWDATA at the last sample point of its data phase's first clock and has no fallback.

The AXI and axi4_stream BFMs reach these calls through the channel's public inner rdy_vld ports, such as `m_addr_in` and `m_tx_out`.

### 4.2 apb_channel - APB Bus Protocol

Request/response protocol for register and memory access. Supports single outstanding transaction.

#### Requester Side (Initiating Transactions)

**API:**
- `myPort->request(isWrite, addr, data)` - Blocking request (write or read)
  - For writes: `data` contains write data
  - For reads: `data` receives read data on return
  - A write is posted: it returns at once, and the next `request()` blocks
    until the completer takes this one. Any `complete()` the completer issues
    for it is ignored.
- `myPort->requestWithResponse(isWrite, addr, data)` - Wait for the APB response
  to a read or write and return `PSLVERR`; read data is returned through `data`.
- `myPort->requestNonBlocking(isWrite, addr, data)` - Non-blocking request, for tee use only
- `myPort->waitComplete(data)` - Wait for the non-blocking read to complete, for tee use only
- `myPort->requestNonBlockingWithResponse(isWrite, addr, data)` /
  `myPort->waitCompleteWithResponse(data)` - Response-aware non-blocking pair,
  for tee use only; returns `PSLVERR` for reads and writes

**Example - APB Master:**

```cpp
void myModule::apbMaster() {
    apbAddrSt addr;
    apbDataSt data;
    
    // Write transaction
    addr.address = 0x100;
    data._setData(0xDEADBEEF);
    apbPort->request(true, addr, data);  // Blocking write
    
    // Read transaction
    addr.address = 0x100;
    apbPort->request(false, addr, data);  // Blocking read, data returned
    
    log_.logPrint(std::format("Read value: 0x{:x}", data._getData()));
}
```

#### Completer Side (Responding to Requests)

**API:**
- `myPort->reqReceive(isWrite, addr, data)` - Wait for and receive request
  - Returns `isWrite` flag and request data
- `myPort->complete(data, slverr)` - Complete a read, or a response-aware write;
  `data` is used for reads and `slverr` is returned by `requestWithResponse`.
  Calling it for a posted write is allowed and has no effect.
- `myPort->receivedWantsResponse()` - True when the last received request came
  from `requestWithResponse()`; an adapter forwards the request in the same mode
- `myPort->isActive()` / `myPort->isNotActive()` - Check whether a request is pending
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*` for multi-interface arbitration (see `rules/skills/systemc-synchronization.md` Section 1)

**Register bus ports:** When a block's `apb` port is its register bus, the generator writes the handler (`regHandler`, which calls `registerHandler(_a2cRegs, ...)`, and `SC_THREAD(regHandler)`). Never add a thread on the register bus port. See section 8.5.

**AHB-Lite:** `ahb` is a register bus too. `ahb_channel` has the register-bus calls of `apb_channel`, built on its AHB-Lite calls (section 4.14), so the generated register handler and the register API work on an `ahb` port.

### 4.3 memory_channel - Memory Access Protocol

1-cycle latency memory interface. The API is close to APB's, with two differences: `complete(data)` takes no `slverr` and is for reads only, and `memory_out_if` has no `requestWithResponse()`.

**API:**
- `request()` on requester side (`requestNonBlocking()` and `waitComplete()` are for tee use only)
- `reqReceive()`, `complete()`, `isActive()`/`isNotActive()`, `setExternalEvent(event)` on completer side

**Timed delays:** RTL memories have fixed one-cycle timing and no backpressure, so `memory` is `timing: fixed` and a memory channel ignores `setTimed`. The section "Timed delays" in `rules/skills/systemc-interfaces.md` explains which channels take a delay.

**Example:**

```cpp
void myModule::memoryAccess() {
    bSizeSt addr;
    aRegSt data;
    
    // Memory write
    addr.index = 0x50;
    data.a = 0x12345678;
    memPort->request(true, addr, data);
    
    // Memory read
    addr.index = 0x50;
    memPort->request(false, addr, data);
    
    Q_ASSERT(data.a == 0x12345678, "Memory readback failed");
}
```

### 4.4 req_ack_channel - Request/Acknowledge Protocol

General-purpose request/response with separate request and acknowledgement data types.

#### Initiator Side

**API:**
- `myPort->req(request, ack)` - Send request, wait for ack (blocking)
- `myPort->reqNonBlocking(request)` - Send request (non-blocking). For the Tandem tee only; models do not call it
- `myPort->waitAck(ack)` - Wait for the acknowledgement of `reqNonBlocking()`. For the Tandem tee only

**Example:**

```cpp
void producer::producerOutReqAck(void)
{
    data_st reqData;
    data_st ackData;
    
    reqData.b = 0;
    log_.logPrint("RQA1");
    test_req_ack->req(reqData, ackData);  // Blocking req/ack
    
    log_.logPrint(std::format("Received ack: {}", ackData.b));
}
```

#### Target Side

**API:**
- `myPort->reqReceive(request)` - Wait for and receive request
- `myPort->ack(ack)` - Send acknowledgement
- `myPort->isActive()` / `myPort->isNotActive()` - Check request status
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*` for multi-interface arbitration

**Example:**

```cpp
void consumer::consumerInReqAck(void)
{
    data_st reqData;
    data_st ackData;
    
    // Wait for request
    test_req_ack->reqReceive(reqData);
    
    // Process and create ack
    ackData = reqData;
    ackData.b += 1;
    
    // Send acknowledgement
    test_req_ack->ack(ackData);
}
```

### 4.5 push_ack_channel - Push with Acknowledge

Source pushes data, sink acknowledges receipt. Good for streaming with explicit flow control.

#### Source Side

**API:**
- `myPort->push(data)` - Push data (blocking until ack)

**Example:**

```cpp
void producer::producerOutPushAck(void)
{
    data_st data;
    data.b = 0;
    
    log_.logPrint("VA1");
    test_push_ack->push(data);  // Push and wait for ack
    
    log_.logPrint("VA2");
}
```

#### Sink Side

**API:**
- `myPort->pushReceive(data)` - Receive pushed data
- `myPort->ack()` - Acknowledge receipt
- `myPort->isActive()` / `myPort->isNotActive()` - Check whether a push is pending
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*` for multi-interface arbitration

**Example:**

```cpp
void consumer::consumerInPushAck(void)
{
    data_st data;
    
    // Receive push
    test_push_ack->pushReceive(data);
    
    // Process data
    processData(data);
    
    // Acknowledge
    test_push_ack->ack();
}
```

### 4.6 pop_ack_channel - Pop with Acknowledge

Requester pops data, provider acknowledges with data. Pull-based interface.

#### Requester Side

**API:**
- `myPort->pop(data)` - Request data (blocking until available)

**Example:**

```cpp
void producer::producerOutPopAck(void)
{
    data_st ackData;
    
    log_.logPrint("RDA1");
    test_pop_ack->pop(ackData);  // Pop request, receive data
    
    log_.logPrint(std::format("Popped: {}", ackData.b));
}
```

#### Provider Side

**API:**
- `myPort->popReceive()` - Wait for pop request
- `myPort->ack(data)` - Provide data
- `myPort->isActive()` / `myPort->isNotActive()` - Check whether a pop is pending
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*` for multi-interface arbitration

**Example:**

```cpp
void consumer::consumerInPopAck(void)
{
    data_st ackData;
    
    // Wait for pop request
    test_pop_ack->popReceive();
    
    // Prepare data
    ackData.b = getData();
    
    // Send data
    test_pop_ack->ack(ackData);
}
```

### 4.7 notify_ack_channel - Notify with Acknowledge

Simple event notification with acknowledgement. No data transfer.

#### Notifier Side

**API:**
- `myPort->notify()` - Send notification (blocking until ack)
- `myPort->notifyNonBlocking()` - Send notification (non-blocking). For the Tandem tee only; models do not call it
- `myPort->waitAck()` - Wait for the acknowledgement of `notifyNonBlocking()`. For the Tandem tee only

**Example:**

```cpp
void myModule::sendNotification() {
    // Blocks until the receiver acks
    startDone->notify();
}
```

#### Receiver Side

**API:**
- `myPort->waitNotify()` - Wait for notification
- `myPort->ack()` - Acknowledge notification
- `myPort->isActive()` / `myPort->isNotActive()` - Check notification status
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*` for multi-interface arbitration

**Example:**

```cpp
void myModule::waitForEvent() {
    // Wait for notification
    startDone->waitNotify();
    
    // Process event
    handleEvent();
    
    // Acknowledge
    startDone->ack();
}
```

### 4.8 status_channel - Status Monitoring

Broadcast read-only status information. Writer updates status, readers can poll.

#### Writer Side

**API:**
- `myPort->write(value)` - Update status (non-blocking). A `write()` that repeats the current value raises no event, except the first `write()`, which always does
- `myPort->reg_write(value)` - Set the value with no event
- `myPort->reg_write_cmd(value)` - Set the value and always raise an event. The generated register handler calls it for a firmware write of an `rw` register
- `myPort->readNonBlocking()` - Return the current value

**Example:**

```cpp
void myModule::updateStatus() {
    bSizeRegSt status;
    status.index = currentState;
    
    // Update status (non-blocking)
    statusPort->write(status);
}
```

#### Reader Side

**API:**
- `myPort->read(value)` - Blocks until the next event, then returns the current value
- `myPort->readNonBlocking(value)` - Samples the current value (non-blocking)
- `myPort->setExternalEvent(event)` - Replaces the port's own event, so `read()` also returns when another port fires it. There is no `isActive()`

A block samples a `status` input with `readNonBlocking()` where it makes the decision. Only the one block that turns an unclocked boundary pin input, or a level that only rises until reset, into messages waits on `read()` (the **review-model** skill, section 3).

`read()` wakes on each firmware write, on the first `write()`, and on each later `write()` that changes the value. The initial value raises no event, so a thread that needs it at start-up samples it with `readNonBlocking()` first. `read()` can return the value it returned last time, so compare with the last value seen.

**Example:**

```cpp
void myModule::handleRequest(const reqSt& req) {
    // Sample the status where the block decides
    bSizeRegSt status;
    statusPort->readNonBlocking(status);
    if (status.index == req.index) {
        // ...
    }
}
```

### 4.9 raw_channel - Last Resort Handshake-Less Boundary

**`raw` is supported but is an interface of last resort.** Prefer `rdy_vld`,
`push_ack`/`pop_ack`, or `axi4_stream` for new interconnect. Use `raw` only at
design **boundaries** when adapting to **external IP** whose pinout is
a free-running data bus with **no ready/valid/ack wires** (validity usually
encoded in the payload). Do **not** use `raw` for new internal pipeline links
between arch2code blocks.

RTL exposes only `data`. SystemC provides a blocking `write()` / `read()`
rendezvous so threads stay in lockstep in simulation. That rendezvous is **not**
on the wire, so tandem runs can diverge from the RTL. `raw` is `timing: fixed`,
so its channel ignores `setTimed` and `--delay` never applies to it.

**Do not confuse with `status`:** same wire shape; `status` is publish/sample
(non-blocking write), `raw` is a one-shot transfer that blocks both sides until
the beat is consumed.

**Note:** `raw_channel` signals both "value written" and "value taken" on one
`sc_event` unless the reader passes its own event to `setExternalEvent()`. On
that single-event path each side gets a spurious wake-up per beat. Prefer a
handshaked protocol whenever possible.

#### Source Side

**API:**
- `myPort->write(data)` - Blocking write; waits until the sink consumes the value

```cpp
void producer::driveExternalBoundary(void)
{
    video_csi_t beat;
    // ... fill beat (validity may live in payload fields) ...
    csi_video_in->write(beat);
}
```

#### Sink Side

**API:**
- `myPort->read(data)` - Blocking read; waits until a value is written
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*`. `raw` has no `isActive()`

```cpp
void consumer::sampleExternalBoundary(void)
{
    video_csi_t beat;
    csi_video_in->read(beat);
    // Convert to rdy_vld (or similar) at the first internal hop
}
```

### 4.10 axi_read_channel - AXI read

AXI read with an address channel (`axiReadAddressSt`: `arid`, `araddr`, `arlen`, `arsize`, `arburst`) and a read data channel (`axiReadRespSt`: `rid`, `rdata`, `rresp`, `rlast`). Responses are matched to requests by ID. The burst buffer calls (`push_burst`, `getReadPtr`, `getWritePtr`, `sendData(first, beats)`) need the interface's YAML entry to set `multiCycleMode` and `maxTransferSize`. The per-beat calls work with or without it. On a channel without `multiCycleMode`, `sendData()` and `receiveData()` move one beat each and the channel counts it as a whole burst, which works model to model. Facing a BFM on such a channel the BFM's `setCycleTransaction()` puts both sides on the per-beat calls: `sendData()` and `receiveData()` stop the run, and the model uses `sendDataCycle()` and `receiveDataCycle()` with no `setCycleTransaction()` of its own.

#### Source side (manager)

**API:**
- `myPort->sendAddr(addr)` - Send a read request
- `myPort->receiveData(resp)` - Blocking read of the response
- `myPort->push_burst(beats)` - Not needed. When the subordinate sends beats one at a time, a BFM or `sendDataCycle`, the channel queues `arlen + 1` on each R burst's first beat and `push_burst` queues nothing; R bursts of different IDs may then return in any order but must not interleave. Kept for models written before
- `myPort->getReadPtr()` - After `receiveData`, a pointer to the received burst buffer
- `myPort->getReceiveBeatCount()` - After `receiveData`, the beat count of the received burst
- `myPort->receiveDataCycle(resp)` - Receive one beat. Needs `setCycleTransaction(PORTTYPE_OUT)` on this port, or a BFM on the other side of a channel without `multiCycleMode`. Call `setCycleTransaction()` before the run starts, in the module's `end_of_elaboration()` (axi4_stream_spec.md): it can create or drop the channel's burst buffer, so a call once the run has started stops it with a `Q_ASSERT` that names the channel. The same holds for every `setCycleTransaction()` below

```cpp
axiReadAddressSt<axiAddrSt> addr;
addr.arid = 0x1;
addr.arlen = 255;               // 256 beats
addr.arsize = 0x2;              // 4 bytes per beat
addr.arburst = AXIBURST_INCR;
axiReadRespSt<axiDataSt> data;
axiRd0->sendAddr(addr);
axiRd0->receiveData(data);
auto *buff = reinterpret_cast<axiReadRespSt<axiDataSt> *>(axiRd0->getReadPtr());
```

#### Sink side (subordinate)

**API:**
- `myPort->receiveAddr(addr)` - Blocking wait for a read request
- `myPort->sendData(resp)` - Send one response
- `myPort->sendData(first, beats)` - Send `beats` responses from the buffer that `getWritePtr()` returns. `first` is its first element
- `myPort->getWritePtr()` - The send buffer, to fill before `sendData(first, beats)`
- `myPort->sendDataCycle(resp)` - Send one beat. Needs `setCycleTransaction(PORTTYPE_IN)` on this port, or a BFM on the other side of a channel without `multiCycleMode`
- `myPort->isActive()` / `myPort->isNotActive()` - Whether a read request is pending on the address channel
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*` to the address channel

```cpp
axiReadAddressSt<axiAddrSt> addr;
auto *resp = reinterpret_cast<axiReadRespSt<axiDataSt> *>(axiRd0->getWritePtr());
axiRd0->receiveAddr(addr);
int beats = addr.arlen + 1;
for (int i = 0; i < beats; i++) {
    resp[i].rid = addr.arid;
    resp[i].rresp = AXIRESP_OKAY;
    resp[i].rdata.data = i;
}
axiRd0->sendData(*resp, beats);
```

### 4.11 axi_write_channel - AXI write

AXI write with an address channel (`axiWriteAddressSt`: `awid`, `awaddr`, `awlen`, `awsize`, `awburst`), a write data channel (`axiWriteDataSt`: `wid`, `wdata`, `wstrb`, `wlast`) and a response channel (`axiWriteRespSt`: `bid`, `bresp`). As for `axi_read`, the burst buffer calls need `multiCycleMode` and `maxTransferSize` on the interface, and the per-beat calls work with or without it. On a channel without `multiCycleMode` the channel counts each `sendData()` as one whole burst, so a manager sends a multi-beat burst with `sendDataCycle()`, to a model or a BFM. `receiveData()` takes one beat per call there, from a model or a BFM.

#### Source side (manager)

**API:**
- `myPort->sendAddr(addr)` - Send a write request
- `myPort->sendData(data)` - Send one data beat
- `myPort->sendData(first, beats)` - Send `beats` data beats from the buffer that `getSendDataPtr()` returns. `first` is its first element
- `myPort->getSendDataPtr()` - The send buffer, to fill before `sendData(first, beats)`
- `myPort->receiveResp(resp)` - Blocking read of the write response
- `myPort->sendDataCycle(data)` - Send one beat. Call `setCycleTransaction(PORTTYPE_OUT)` on this port first

```cpp
axiWr0->sendAddr(addr);
auto *buff = reinterpret_cast<axiWriteDataSt<axiDataSt, axiStrobeSt> *>(axiWr0->getSendDataPtr());
for (int i = 0; i < 256; i++) {
    buff[i].wid = addr.awid;
    buff[i].wdata.data = i;
    buff[i].wstrb.strobe = 0xF;
    buff[i].wlast = (i == 255);
}
axiWr0->sendData(*buff, 256);
axiWriteRespSt<> resp;
axiWr0->receiveResp(resp);   // often in a separate thread
```

#### Sink side (subordinate)

**API:**
- `myPort->receiveAddr(addr)` - Blocking wait for a write request
- `myPort->receiveData(data)` - Blocking read of the data
- `myPort->getReceiveDataPtr()` / `myPort->getReceiveBeatCount()` - After `receiveData`, the received burst buffer and its beat count
- `myPort->sendResp(resp)` - Send the write response
- `myPort->receiveDataCycle(data)` - Receive one beat. Call `setCycleTransaction(PORTTYPE_IN)` on this port first
- `myPort->isActive()` / `myPort->isNotActive()` - Whether a write request is pending on the address channel
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*` to the address channel

```cpp
axiWriteAddressSt<axiAddrSt> addr;
axiWriteDataSt<axiDataSt, axiStrobeSt> first;
axiWr0->receiveAddr(addr);
axiWr0->receiveData(first);
auto *data = reinterpret_cast<axiWriteDataSt<axiDataSt, axiStrobeSt> *>(axiWr0->getReceiveDataPtr());
// check data[0 .. addr.awlen]
axiWriteRespSt<> resp;
resp.bid = addr.awid;
resp.bresp = AXIRESP_OKAY;
axiWr0->sendResp(resp);
```

### 4.12 axi4_stream_channel - AXI4-Stream

One data channel carrying `axi4StreamInfoSt` (`tdata`, `tstrb`, `tkeep`, `tid`, `tlast`, `tdest`, and `tuser` when the interface has one). `tstrb` and `tkeep` hold one qualifier per byte, indexed with `[]` and set to `Q_TRUE` or `Q_FALSE`.

With `multiCycleMode` set on the interface, each transfer is one packet, a burst of beats with `tlast` set on the last beat and clear on the others. `maxTransferSize` counts beats. The modes are `fixed_size`, `api_list_size` and `api_list_tracker`. On `api_list_size` an RTL sender's `tlast` ends each packet, so a model receiver queues no sizes. On `api_list_tracker` the pins carry no tag, so a model receiver whose sender is a BFM allocates each packet's tag and queues it with `push_context()`, and a model sender whose receiver is a BFM frees each tag once the BFM has read it. A model on a tracker channel therefore has to know whether a BFM faces it. This is the limit `rdy_vld` has on the same mode.

Earlier releases ignored `multiCycleMode` on axi4_stream, so every `sendInfo()` and `receiveInfo()` moved one beat. A model written that way stops the run on a multicycle channel: `sendInfo()` without a `getWritePtr()` call since the previous packet, `sendInfo(info)` on `api_list_tracker`, and `receiveInfo()` after a packet of more than one beat from a receiver that has never called `getReadPtr()`, `getReceiveBeatCount()`, `get_context()` or `push_context()`. The channel reports the same for the last packet at the end of the simulation. The fixes are in "Models written for one beat per call" in `interfaces/axi4_stream/axi4_stream_spec.md`.

#### Source side

**API:**
- `myPort->sendInfo(info)` - Blocking send of one transfer, or on `fixed_size` of one packet of `maxTransferSize` beats from the buffer that `getWritePtr()` returns. On `fixed_size` and `api_list_size` the run stops if `getWritePtr()` was not called since the previous packet, and on `api_list_tracker` it always stops
- `myPort->sendInfo(first, context)` - On `api_list_size`, send a packet of `context` beats from the `getWritePtr()` buffer; on `api_list_tracker`, send the packet in tracker tag `context`. `first` is its first beat. On `api_list_size` the run stops if `getWritePtr()` was not called since the previous packet
- `myPort->getWritePtr()` - The send buffer, to fill before a packet send on `fixed_size` or `api_list_size`. The run stops if it is called on `api_list_tracker`, where the packet is in the tag's tracker buffer
- `myPort->sendInfoCycle(info)` - Send one beat of a packet. BFMs use it, and so does a model written for one beat per call, after `setCycleTransaction(PORTTYPE_OUT)`

#### Sink side

**API:**
- `myPort->receiveInfo(info)` - Blocking receive of one transfer, or of one packet whose first beat is `info`. On a multicycle channel the run stops if the previous packet had more than one beat and the receiver has never called `getReadPtr()`, `getReceiveBeatCount()`, `get_context()` or `push_context()`
- `myPort->getReadPtr()` - After `receiveInfo` of a packet, the received beats. The run stops if it is called on `api_list_tracker`, where the beats are in the tag `get_context()` gives
- `myPort->getReceiveBeatCount()` - After `receiveInfo` of a packet, its beat count. The run stops if it is called on `api_list_tracker`
- `myPort->push_context(context)` - On `api_list_tracker`, before the packet arrives from a BFM sender, queue its tag. Not needed on `api_list_size`, where `tlast` ends each packet. The run stops if it is called on `fixed_size` or on a channel without `multiCycleMode`
- `myPort->get_context()` - After `receiveInfo` of a packet, on `api_list_size` its beat count and on `api_list_tracker` its tag. The run stops if it is called on `fixed_size` or on a channel without `multiCycleMode`
- `myPort->receiveInfoCycle(info)` - Receive one beat of a packet. BFMs use it, and so does a model written for one beat per call, after `setCycleTransaction(PORTTYPE_IN)`. The run stops if the writer set `tlast` anywhere but on the packet's last beat
- `myPort->isActive()` / `myPort->isNotActive()` - Whether a transfer is pending
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*` for multi-interface arbitration

```cpp
void myBlock::streamThread(void)
{
    while (true) {
        // the port's template arguments, as declared in the base class
        axi4StreamInfoSt<data_t, tid_t, tdest_t, tuser_t> info;
        axisIn->receiveInfo(info);
        // ...
        axisOut->sendInfo(info);
    }
}
```

### 4.13 external_reg_channel - Register owned by another block

A firmware register whose storage lives in the block that owns it, not in the register handler. The src side is normally the generated register handler. The dst side is the owning block.

#### Source side (register handler)

**API:**
- `myPort->reg_write_cmd(value)` - Issues a firmware write. It wakes the owner's `read()`, leaves the readback value unchanged, and returns when the owner calls `read()` again. A test driver that emulates firmware uses this call too
- `myPort->readNonBlocking(value)` - The readback value the owner last published
- `myPort->write(value)` - Never wakes the owner's `read()`. Do not use it to drive the owner

#### Sink side (owning block)

**API:**
- `myPort->read(value)` - Blocks until firmware writes and returns the written value. A write made while the owner is elsewhere waits for the next call. The next call completes the write, so publish its readback value first
- `myPort->update_mirror(value)` - Publishes the value firmware reads back, without waking `read()`
- `myPort->reg_write(value)` - Publishes the readback value and also wakes `read()`, so do not use it from a block that loops on `read()`
- `myPort->setExternalEvent(event)` - Hooks a shared event. It fires only on `write()`, never on a firmware write. There is no `isActive()`

```cpp
void myBlock::ctrlThread(void)
{
    ctrlRegSt ctrl;
    while (true) {
        ctrlReg->read(ctrl);          // wait for a firmware write
        // apply ctrl, then publish the readback value
        ctrlReg->update_mirror(ctrl);
    }
}
```

### 4.14 ahb_channel - AHB-Lite

AHB-Lite between one manager and one subordinate, with an address phase (`ahbAddrSt`: `haddr`, `htrans`, `hwrite`, `hsize`, `hburst`, `hprot`), write data, and a response (`ahbRespSt`: `hrdata`, `hresp`). `hresp` true is ERROR. A write carries its data in the address call, since an AHB manager cannot stall its data phase. The address and the response each have a sub-channel, so a manager that sends addresses from one thread and takes responses from another overlaps the address of transfer N+1 with the data phase of transfer N. `rules/skills/systemc-interfaces.md` has a two-thread example. Behind `ahb_dst_bfm` the manager must have called `receiveResp()` for a response by the end of the time step of the sample point (one resolution step before the falling edge) that ended its data phase, a single-thread pipelined manager one delta late inside the `sendAddr()` that completed there. While the manager has a `sendAddr()` that the HDL has not yet taken, the deadline moves to the end of the time step in which the HDL takes it. Otherwise the BFM keeps the response and reports `SystemC was not waiting for a response when the HDL ended the data phase`, which fails the run. Behind `ahb_dst_bfm`, `--delay` delays the manager's `sendAddr()`, which the BFM shows on the pins as IDLE or BUSY; it never delays a response, since an AHB manager cannot stall one, so `setTimed()` on the response sub-channel is ignored with `setTimed(...) ignored: the RTL completes before this call`. Between two models both sub-channels take the delay. Behind `ahb_src_bfm` the delay runs twice, in the BFM's own `sendAddr()` on the channel and in the subordinate's `sendResp()`, and the pins show both as wait states. A reset abandons the transfers in flight. Behind `ahb_dst_bfm` the manager gets an ERROR response for the transfer in its data phase, and for one in its address phase whose `sendAddr()` has completed or that is a SEQ. If the reset ended a burst with beats left, each SEQ the manager sends after that, up to its next NONSEQ, also gets an ERROR. The manager cannot tell an abandoned call's ERROR from one the subordinate gave. A transfer whose data phase had `HREADYOUT` high at the last sample point before reset asserted gets OKAY, even though a subordinate with a synchronous reset drops it on the reset edge. Behind `ahb_src_bfm` the subordinate's call completes and the HDL gets no response for it. `SIMULATOR_INTEGRATION.md` section 9.11 has the pin behaviour.

The interface has both HREADY and HREADYOUT. The subordinate drives HREADYOUT, and HREADY is the bus's ready that every subordinate samples. With one manager and one subordinate, the manager ties HREADY to HREADYOUT. `ahb_dst_bfm` drives HREADY from the HREADYOUT it reads, and `ahb_src_bfm` drives HREADYOUT and takes a transfer only when HREADY is high.

#### Register bus

`ahb` is a register bus (`addressBus: true`, `svRegBusFrontEnd: ahb`), so it can feed an `apbDecode` router and serve as a block's register bus. The register-bus calls of `apb_channel` (section 4.2) are built on the calls below:

- `request(isWrite, addr, data)` and `requestWithResponse(isWrite, addr, data)` send one SINGLE NONSEQ transfer of a whole data word (HSIZE is log2 of the data word's bytes), with HPROT `0b0011` (data, privileged), then wait for its response. A transfer sent between `hmastLock()` and `hmastUnlock()` is locked like any other. A write returns only once the subordinate has answered it, since every AHB transfer has a response. `requestWithResponse()` returns true on HRESP ERROR, and a read returns HRDATA.
- `reqReceive(isWrite, addr, data)` calls `receiveAddr()`, and `complete(data, error)` calls `sendResp()`. HRDATA is zero on a write, and `error` true answers ERROR. `receivedWantsResponse()` is always true.
- `reqReceive()` stops the run with an assertion on a transfer narrower than the data word. The generated RTL handler instead drops a sub-word write, answering OKAY, or ERROR under `regBusErrorResponses`, and serves a sub-word read as a whole word. A firmware negative test that makes byte accesses therefore runs against the RTL only.

The register-bus calls and the AHB-Lite calls share the channel, so a manager on either side meets a subordinate on either side.

#### Source side (manager)

**API:**
- `myPort->sendAddr(addr, data)` - Send an address phase with a write's data. `data` is ignored on a read. `addr.htrans` must be `AHBTRANS_NONSEQ` or `AHBTRANS_SEQ`
- `myPort->receiveResp(resp)` - Blocking read of the response to the oldest transfer
- `myPort->hmastLock()` - Lock the transfers sent from now on. HMASTLOCK rises with the first of them, not at the call
- `myPort->hmastUnlock()` - End the locked sequence. Later transfers are unlocked, and the subordinate sees the release once it has taken every transfer sent before the call. A call with no lock held does nothing

#### Sink side (subordinate)

**API:**
- `myPort->receiveAddr(addr, data)` - Blocking wait for an address phase and, on a write, its data
- `myPort->receiveAddr(addr, data, hmastlock)` - As above, and `hmastlock` is the transfer's HMASTLOCK
- `myPort->hmastLocked()` - Whether the manager's lock is held now. It rises when the subordinate takes a locked transfer and falls at the release
- `myPort->hmastUnlockEvent()` - Notified at the release, before any later transfer from the manager arrives
- `myPort->sendResp(resp)` - Complete the oldest transfer
- `myPort->isActive()` / `myPort->isNotActive()` - Whether an address phase is pending
- `myPort->setExternalEvent(event)` - Bind an external `sc_event*` to the address sub-channel

#### Locked sequences

HMASTLOCK is not part of `ahbAddrSt`. It belongs to the sequence of transfers and to the cycles between them. The manager calls `hmastLock()` before the first transfer of a sequence and `hmastUnlock()` after the last one's `sendAddr()`. Each transfer carries the lock state at its `sendAddr()`. Calling `hmastUnlock()` and then `hmastLock()` straight away starts a second sequence. The subordinate sees the release between the two, and `ahb_dst_bfm` puts an unlocked IDLE cycle between them on the pins.

A subordinate that waits for the release tests the level first, because the release may already have happened:

```cpp
while (myPort->hmastLocked()) {
    wait(myPort->hmastUnlockEvent());
}
```

Behind `ahb_dst_bfm`, a transfer drives its own HMASTLOCK. IDLE cycles drive the level, and a release shows from the next address phase. AHB-Lite keeps a SEQ's control identical to the beat before it, and HMASTLOCK has control timing, so a burst's beats share one lock and BUSY drives its burst's lock. The BFM asserts `ahb hmastLock() or hmastUnlock() between the beats of a burst` on a SEQ whose lock differs from its burst's, and on a locked SEQ sent after an `hmastUnlock()` inside the burst, even when `hmastLock()` came before it. A release while an undefined-length INCR burst is idle ends the burst with IDLE. Behind `ahb_src_bfm`, the subordinate sees the lock from the first locked transfer the RTL sends. Locked IDLE cycles before that transfer do not raise the level. The release comes at the rising edge that ends a cycle with HMASTLOCK low and HREADYOUT high, before the transfer sampled at that edge arrives. The transaction log prints each transfer's `hmastlock` and a `hmastlock released` line at each release.

### Channel Selection Guide

| Need | Use Channel |
|------|-------------|
| Simple data streaming | `rdy_vld` |
| Register/control access | `apb` |
| Memory access | `memory` |
| Command/response | `req_ack` |
| Push with backpressure | `push_ack` |
| Pull-based transfer | `pop_ack` |
| Event notification | `notify_ack` |
| Status broadcasting | `status` |
| Burst read/write | `axi_read`/`axi_write` |
| High-speed streaming | `axi4_stream` |
| AHB-Lite manager or subordinate | `ahb` |
| Firmware register stored in the block that owns it | `external_reg` |
| External handshake-less boundary only | `raw` (**last resort**) |

---

## 5. Transaction Tracking (USER API)

Trackers follow transactions and resources as they flow through your design.

### Overview

**Purpose:** Track transactions, commands, and shared resources with unique identifiers through complex data flows.

**What Are Trackers?**
- **Tag Management System:** Allocate unique IDs (tags) to track transactions
- **Resource Tracking:** Monitor commands using shared resources (buffers, channels, queues)
- **Debug Visibility:** See transaction flow through the system with unique sequence numbers
- **Multi-Cycle Support:** Track data across multi-cycle transfers with buffer pointers

**Why Use Trackers?**
- **Debug Complex Flows:** Follow a specific command through multiple processing stages
- **Resource Management:** Track which command is using which buffer/resource
- **Verification:** Ensure transactions complete correctly without loss or duplication
- **Performance Analysis:** Measure transaction latency through the system
- **Correlation:** Match requests with responses in command/response protocols

**How They Work:**
- User code allocates a tag, such as a command ID, when a transaction enters the system
- Tag carries an info object of the tracker's type `T` (source, destination, size, type)
- Tag flows with the transaction through channels and modules
- Each tag gets a unique sequence number for identification
- User code deallocates the tag when transaction completes

**Common Use Case Example:**
A DMA command enters your system and needs to:
1. Allocate a buffer for data transfer
2. Flow through command decode → address translation → data movement
3. Track which buffer is associated with this specific command
4. Release the buffer when transfer completes

The tracker tag stays with the command throughout, linking it to its allocated buffer.

### Accessing Trackers

The testbench registers each tracker by name in `<dut>Config::createTestBench()`, before `createTbTop()`. The `debug` skill (`rules/skills/debug.md`) shows how. `getTracker` asserts `Tracker not found` for a name not yet registered.

**By Name:** `alloc`, `dealloc` and `info` belong to `tracker<T>`, so cast the `trackerBase` pointer:
```cpp
// member, initialized in the constructor
std::shared_ptr<tracker<tagInfo>> cmdTracker;
,cmdTracker(std::static_pointer_cast<tracker<tagInfo>>(trackerCollection::GetInstance().getTracker("cmd")))
```

**From Ports:** `myPort->getTracker()` returns the `trackerBase` bound to the port, which offers the printing and backdoor calls below.

### User API Reference

#### `tracker->alloc(tag, info, getTrackerRefCountDelta())`
Allocate `tag` and attach the info object `info` (a `std::shared_ptr<T>`).

**Use Case:** Call when a transaction enters your system or when allocating a resource. The tag must be allocated before the first transfer that carries it.

**Example:**
```cpp
void myModule::newCommand(uint32_t tag, uint32_t cmdId) {
    auto info = std::make_shared<tagInfo>();
    info->cmdId = cmdId;
    cmdTracker->alloc(tag, info, getTrackerRefCountDelta());
    log_.logPrint(cmdTracker->prt(tag, "Command allocated"), LOG_NORMAL);
}
```

#### `tracker->dealloc(tag, getTrackerRefCountDelta())`
Deallocate a tag when the transaction completes.

**Use Case:** Call when transaction finishes or resource is released. `getTrackerRefCountDelta()` halves the reference count step in tandem, where both copies allocate and release the same tag, so pass it to both `alloc` and `dealloc`.

**Example:**
```cpp
void myModule::commandComplete(uint32_t tag) {
    log_.logPrint(cmdTracker->prt(tag, "Command complete"), LOG_NORMAL);
    cmdTracker->dealloc(tag, getTrackerRefCountDelta());
}
```

#### `tracker->prt(tag)`
Print tag information as a formatted string.

**Returns:** String with tracker prefix, sequence number, and transaction data

**Example:**
```cpp
void myModule::logTransaction(uint32_t tag) {
    auto tracker = myPort->getTracker();
    log_.logPrint(tracker->prt(tag), LOG_NORMAL);
    // Output: "PKT#3a{src:0x10 dst:0x20 len:256}"
}
```

#### `tracker->prt(tag, message)`
Print tag with additional message.

**Example:**
```cpp
tracker->prt(tag, "Processing packet");
// Output: "Processing packet PKT#3a{...}"
```

#### `tracker->getString(tag)`
Get parseable tag string (uses `[]` instead of `{}`).

**Example:**
```cpp
std::string tagStr = tracker->getString(tag);
// Output: "PKT#3a[src:0x10 dst:0x20 len:256]"
```

#### `tracker->info(tag)`
Get the info object attached at `alloc`. Only `tracker<T>` has it.

**Returns:** `std::shared_ptr<T>`

**Example:**
```cpp
auto info = cmdTracker->info(tag);
// Access fields from info structure
log_.logPrint(std::format("Command: {}", info->cmdId));
```

#### `tracker->getBackdoorPtr(tag)`
Get data buffer pointer for multi-cycle transfers.

**Returns:** `uint8_t*` pointer to transaction buffer

**Use Case:** Zero-copy data access in multi-cycle channels

**Example:**
```cpp
void myModule::processMultiCycle() {
    axiReadRespSt<axiDataSt> *buff = 
        reinterpret_cast<axiReadRespSt<axiDataSt>*>(
            axiRd0->getTracker()->getBackdoorPtr(tag)
        );
    
    // Direct access to buffer
    for (int i = 0; i < 256; i++) {
        processData(buff[i]);
    }
}
```

#### `tracker->getLen(tag)`
Get transaction length/size.

**Returns:** `uint64_t` length in bytes

**Example:**
```cpp
uint64_t packetSize = tracker->getLen(tag);
log_.logPrint(std::format("Packet size: {} bytes", packetSize));
```

### Usage Patterns

#### Complete Example: Command Flow with Resource Tracking

A DMA block takes a free buffer for each command and uses the buffer number as the tag. Every stage logs through the tag, and the last stage releases it. `cmdTracker` is a `std::shared_ptr<tracker<dmaInfo>>` member initialized as in "Accessing Trackers". `dmaInfo` is an info type like the `debug` skill's `tagInfo`: a `cmdId` member, a default constructor, a constructor that takes a `std::string`, and a `std::string prt()` method.

```cpp
void dmaController::commandReceive(void)
{
    while (true) {
        dma_cmd_t cmd;
        cmdIn->read(cmd);
        uint32_t bufferId = takeFreeBuffer();
        auto info = std::make_shared<dmaInfo>();
        info->cmdId = cmd.cmdId;
        cmdTracker->alloc(bufferId, info, getTrackerRefCountDelta());
        cmd.bufferId = bufferId;
        log_.logPrint(cmdTracker->prt(bufferId, "DMA cmd accepted"), LOG_NORMAL);
        moveOut->write(cmd);
    }
}

void dmaController::dataMove(void)
{
    while (true) {
        dma_cmd_t cmd;
        moveIn->read(cmd);
        log_.logPrint(cmdTracker->prt(cmd.bufferId, std::format("Moving {} bytes", cmd.length)), LOG_NORMAL);
        performTransfer(cmd);
        log_.logPrint(cmdTracker->prt(cmd.bufferId, "DMA complete"), LOG_NORMAL);
        cmdTracker->dealloc(cmd.bufferId, getTrackerRefCountDelta());
        releaseBuffer(cmd.bufferId);
    }
}
```

**Output Example** (prefix `C#`, sequence number in hex, then the info object's `prt()`):
```
DMA cmd accepted C#1{cmd:7}
Moving 4096 bytes C#1{cmd:7}
DMA complete C#1{cmd:7}
```

#### Basic Transaction Logging

```cpp
void myModule::processWithLogging() {
    data_st data;
    myPort->read(data);
    
    // Tag embedded in data structure
    uint32_t tag = data.getStructValue();
    
    // Log transaction
    auto tracker = myPort->getTracker();
    log_.logPrint(tracker->prt(tag, "Received"), LOG_NORMAL);
    
    // Process
    processData(data);
    
    log_.logPrint(tracker->prt(tag, "Processed"), LOG_NORMAL);
}
```

#### Multi-Cycle with Tracker

```cpp
void producer::outAXI0Rd(void) {
    for(int loop = 0; loop < LOOPCOUNT; loop++) {
        axiReadAddressSt<axiAddrSt> addr;
        addr.araddr.addr = loop;
        addr.arlen = 255;  // 256 transfers
        
        axiReadRespSt<axiDataSt> data;
        axiRd0->push_burst(256);
        axiRd0->sendAddr(addr);
        axiRd0->receiveData(data);
        
        // Use backdoor pointer for efficient access
        axiReadRespSt<axiDataSt> *buff = 
            reinterpret_cast<axiReadRespSt<axiDataSt>*>(
                axiRd0->getReadPtr()
            );
        
        // Direct buffer access
        for (int i = 0; i < 256; i++) {
            Q_ASSERT(buff[i].rdata.data == i * 0x01010101, "Data mismatch");
        }
    }
}
```

### Important Notes

**User-Managed Allocation:**
- `alloc()` and `dealloc()` are **commonly used in user code** for resource tracking
- Allocate when transaction enters system or resource acquired
- Deallocate when transaction completes or resource released
- A channel that carries a tracker field logs every transfer through the tracker. A transfer whose tag is not allocated fails the run with `Invalid tracker interface data`

**Tag Validity:**
- Tags are valid only between `alloc` and `dealloc`
- `prt`, `info`, `getLen` and the other per-tag calls assert on a tag that is out of range or not allocated

**Performance:**
- `prt()` creates formatted strings - avoid in performance-critical loops
- Use backdoor pointers for zero-copy access
- Logging is conditional on verbosity level

**Best Practices:**
- Allocate at system entry points (command receive, request decode)
- Flow tag with transaction through all stages
- Use `prt()` with meaningful messages at key stages
- Deallocate at completion points (response sent, transaction done)
- Consider tag as a "handle" linking command to resources (buffers, queues, etc.)

---

## 6. Framework Reference (Minimal Documentation)

These APIs are used in generated code. Users rarely need to call them directly. This section provides brief reference for understanding generated code only.

### 6.1 blockBase (Framework)

**Purpose:** Base class for all SystemC modules, provides logging and infrastructure.

**Framework APIs (in generated code):**
- Constructor: `blockBase(loggingName, hierarchyName, mode)`
- Tandem mode: `isTandem()`, `getAltName()`, `getAltNameSafe()`
- Verilator tracing: `vl_trace()`

**User-Accessible:**
- `log_` member (documented in Section 2)

**Where Used:** Generated constructor initialization lists

### 6.2 interfaceBase (Framework)

**Purpose:** Base functionality for all channel interfaces.

**Framework APIs:**
- `setTracker()` - Attach tracker to interface
- `setTimed()` - Configure timing delays
- `setLogging()` - Set logging verbosity
- `setMultiDriver()` - Enable multi-driver synchronization
- `setTandem()` - Configure tandem mode
- Auto-allocation modes: `INTERFACE_AUTO_OFF`, `INTERFACE_AUTO_ALLOC`, `INTERFACE_AUTO_DEALLOC`
- The constructor takes a required `timedDelayRule`: `TIMED_DELAY_APPLIES`, `TIMED_DELAY_FIXED_TIMING` or `TIMED_DELAY_NO_BACKPRESSURE`. With anything but `TIMED_DELAY_APPLIES` the channel ignores `setTimed`.

**Where Used:** Channel constructors and configuration

**User Access:** Via channel methods, not direct calls

### 6.3 portBase (Framework)

**Purpose:** Common interface for all port types.

**Framework APIs:**
- `getTracker()` - Get attached tracker
- `getChannel()` - Get underlying channel
- `setTeeBusy()` - Set tee busy status
- `setTandem()` - Configure tandem mode
- `setLogging()` - Set logging level
- `setTimed()` - Configure timing
- `setMultiDriver()` - Enable multi-driver

**Where Used:** Port configuration and management

**User Access:** Call channel-specific methods instead

### 6.4 addressMap (Framework)

**Purpose:** Address space management for register and memory access.

**Framework APIs:**
- `addRegister(address, size, name, ptr)` - Register a register. The generator calls it once per element of an array register, in a loop at `base + i * stride`
- `addMemory(address, size, name, ptr)` - Register a memory. A memory with a parameterizable structure is registered this way, with `size` the row stride times the row count
- `addMemory(address, structByteWidth, wordLines, name, ptr)` - Register memory with dimensions
- `cpu_read(address)` - Read from address space
- `cpu_write(address, value)` - Write to address space
- `registerHandler<ADDR, DATA>(regs, apbPort, addressMask)` - Template helper the generated `regHandler` thread calls

**Where Used:** Generated register handler initialization. The generator emits the `_a2cRegs` member, every `addRegister`/`addMemory` call, `regHandler` and `SC_THREAD(regHandler)`. Never hand-write them.

**Example (generated code):**
```cpp
// In generated constructor body:
_a2cRegs.addMemory( REG_ADDR_BLOCKA_BLOCKATABLELOCAL, aRegSt::_byteWidth, BSIZE,
               std::string(this->name()) + ".blockATableLocal", &blockATableLocal_adapter);
_a2cRegs.addRegister( REG_ADDR_BLOCKA_ROA, 1, "roA", &roA );
```

**User Access:** Access registers/memories via direct APIs (Section 3)

### 6.5 instanceFactory (Framework)

**Purpose:** Factory for creating module instances dynamically.

**Framework APIs:**
- `registerBlock(blockType, factory, variant, projectName)` - Register a constructor under the key `(blockType, variant, projectName)`. `blockType` is `<block>_model`, `<block>_verif`, `<block>_socket` or `<block>_tandem`. The first registration under a key wins; a later one is ignored.
- `createInstance(hierarchy, instanceName, blockType, variant, projectName)` - Create a module instance from the registration under that key, falling back to the empty variant.
- `createInstance<Impl>(hierarchy, instanceName, blockType, variant, projectName)` - Same lookup, but when the exact key has no registration and the request is for the model, construct `Impl`. Generated code uses this form for a child whose Config comes from its container.
- `createInstance(hierarchy, instanceName, blockType, variant, projectName, containerSuppliedFactory)` - The non-template form behind `createInstance<Impl>`. The factory answers model requests only.

The fifth argument is a factory domain, not always a bare project name. At a site whose child declares its own `params:` (every variant site) it is the dotted registration key `<owner>.<parentModule>.<childModule>`. For any other child it is the child's owning project.

**Where Used:** Generated constructors, testbenches and registrar files

**Example (generated code):**
```cpp
uBlockD(std::dynamic_pointer_cast<blockDBase>(
    instanceFactory::createInstance(name(), "uBlockD", "blockD", "", "mixed")
))
uLeafA(std::dynamic_pointer_cast<xpInhLeafBase<Config>>(
    instanceFactory::createInstance<xpInhLeaf<Config>>(name(), "uLeafA", "xpInhLeaf", variant,
        "xpInhVar.xpInhVar_xpInhCont.xpInhVar_xpInhLeaf")
))
```

**User Access:** Instances created automatically, users just use them. The key, lookup order and registrar files are specified in `specs/spec-block-registration.md`.

### 6.6 hwRegister/hwMemory Constructors (Framework)

**Purpose:** Construct register and memory objects.

**Framework APIs:**
- `hwRegister<REG_DATA, N, RO>(initialValue)` - Construct register. `N` is the register size in bytes (default 4) and `RO` is `true` for a read-only register
- `hwMemory<MEM_DATA, ROW_BYTES>(hierarchicalName, memName, memories, rows, type, fwAccess)` - Construct memory. `fwAccess` is `HWMEMORYFWACCESS_RW` (default), `_RO` or `_WO`, from the memory's `regAccess`
- `hwMemoryPort<ADDR, DATA, ROW_BYTES>(port, fwAccess, name)` - Firmware adapter a register handler uses to reach a memory over its channel; `fwAccess` and `name` default to rw and empty
- `bindPort()` - Bind memory to channel port

`ROW_BYTES` is the address stride between rows. It defaults to the structure's byte width rounded up to a power of two, at least 4. A value that is not a power of two, or is smaller than that default, fails to compile. For a parameterizable structure the generated code passes the address map's stride, sized for the widest variant, so row N sits at the same address in every variant. Bytes of a row past the bound variant's width read 0 and drop writes, as in the RTL.

Firmware access goes through `cpu_read`/`cpu_write`. On an `ro` memory `cpu_write` drops the write, and on a `wo` memory `cpu_read` returns 0; each logs at `LOG_ALWAYS`, so it prints at every verbosity, naming the memory and the offset. Block-side `read`/`write` ignore the mode.

**Where Used:** Generated initialization lists and constructor body

**Example (generated code):**
```cpp
// Registers in init list:
rwUn0A(un0ARegSt::_packedSt(0x1234abcdef))

// Memories in init list:
blockATable0(name(), "blockATable0", mems, MEMORYA_WORDS)

// Memory binding in body:
blockBTable1.bindPort(blockBTable1_port1);
```

**User Access:** Use direct access APIs (Section 3)

### 6.7 endOfTest and endOfTestState (Framework and User)

**Purpose:** Decide when a run ends. Every consumer imports the C++20 module `a2c.endOfTest`, which holds one shared state for the whole run. Never `#include` it.

**APIs:**
- `endOfTest(bool registerVoter)` - A voter. Pass `true` to register it at construction.
- `endOfTest::registerVoter()` - Register later.
- `endOfTest::setEndOfTest(bool isEnd)` - Cast or withdraw this voter's vote. Only a change of state is counted.
- `endOfTest::isEndOfTest()` - True once end-of-test has latched.
- `endOfTestState::GetInstance()` - The shared state. `isEndOfTest()`, `registeredVoters()`, and `eotEvent`, which is notified when the last registered voter votes, after framework startup.
- `endOfTestState::forceEndOfTest()` - Latches end-of-test without a vote and without notifying `eotEvent`. `Q_ASSERT` uses it on failure. A testbench votes instead.

**Where Used:** The generated External's `eotThread` waits on `eotEvent` and stops the simulation. The watchdog fails a run with no registered voter and no `--scTimeLimit`.

**User Access:** One voter thread per testbench. See `verify-testbench`, "Ending a run and reporting failures" and "Test sequencing with `testController`".

### 6.8 testController (User)

**Purpose:** Run named tests in a fixed order. `#include "testController.h"`; the singleton is `testController::GetInstance()`.

**APIs:**
- `set_test_names(std::list<std::string>)` - The tests, in run order. Call once, before any `ADD_TEST`.
- `ADD_TEST(fn)` / `add_test(name, body)` - Run a member function, or a callable, as the named test in its turn.
- `register_test_name(name)`, `wait_test(name, delay)`, `test_complete(name)` - The thread-based form.
- `wait_test_complete(name)`, `wait_all_tests_complete()` - Block until one test, or all, complete.
- `are_all_tests_complete()` - True once every listed test has completed. False when no test was listed.

**Where Used:** The scaffolded `<dut>Config.cpp` seeds `set_test_names` and asserts `are_all_tests_complete()` in `final()`.

**User Access:** See `verify-testbench`, "Test sequencing with `testController`".

### Framework Summary

| Component | Purpose | User Action |
|-----------|---------|-------------|
| blockBase | Module base | Use `log_` member |
| interfaceBase | Channel base | Use channel methods |
| portBase | Port interface | Use channel methods |
| addressMap | Register/memory map | Use direct access |
| instanceFactory | Module creation | Use created instances |
| hwRegister/hwMemory | Hardware objects | Use access APIs |
| endOfTest | End-of-test voting | One voter per testbench |
| testController | Test sequencing | List and register tests |

**Key Principle:** Framework APIs are called in generated code. Users interact with the system through high-level APIs documented in Sections 2-5.

---

## 7. Advanced Topics (Power Users)

These APIs are for specialized use cases. Most designs won't need them.

### 7.1 Multi-Cycle Channel Patterns

Transfer data larger than channel width over multiple cycles.

#### Fixed-Size Bursts

Use `readClocked()` / `writeClocked()` for burst transfers with known size.

**API:**
- `myPort->writeClocked(data)` - Write one beat of burst
- `myPort->readClocked(data)` - Read one beat of burst
- Call once per cycle/beat
- Channel handles buffering automatically

**Example - Cycle-by-Cycle Transfer:**

```cpp
// Declared before the run starts (see 4.10)
void producer::end_of_elaboration() {
    axiRd1->setCycleTransaction(PORTTYPE_OUT);
}

void producer::outAXI1Rd(void) {
    for(int loop = 0; loop < LOOPCOUNT; loop++) {
        axiReadAddressSt<axiAddrSt> addr;
        addr.arlen = 255;  // 256 transfers
        axiRd1->sendAddr(addr);
        
        // Read 256 beats, one per call
        for (int i = 0; i < 256; i++) {
            axiReadRespSt<axiDataSt> cycleData;
            axiRd1->receiveDataCycle(cycleData);
            
            // Process beat
            processData(cycleData);
        }
    }
}
```

#### Variable-Size Transactions

Use size/tag parameter to specify transaction length dynamically.

**Source Side:**
- Use `write(data, size)` with size or tag parameter
- Size determines transfer length

**Sink Side:**
- Use `push_context(size)` before reading to set expected size
- Supports tracker-based or list-based size management

**Example - Variable Size:**

```cpp
void myModule::variableSizeTransfer() {
    data_st data;
    uint32_t packetSize = computePacketSize();
    
    // Write with size/tag
    myPort->write(data, packetSize);
}

void myModule::variableSizeReceive() {
    data_st data;
    uint32_t expectedSize = getExpectedSize();
    
    // Set context before read
    myPort->push_context(expectedSize);
    myPort->read(data);
}
```

#### Buffer Pointer Access (Zero-Copy)

Direct buffer access for maximum performance.

**API:**
- `myPort->getReadPtr()` - Get read buffer pointer
- `myPort->getWritePtr()` - Get write buffer pointer
- Use with `readClocked()` / `writeClocked()` or standalone

**Example - Zero-Copy Read:**

```cpp
void producer::outAXI0Rd(void) {
    axiReadRespSt<axiDataSt> data;
    axiRd0->push_burst(256);
    axiRd0->sendAddr(addr);
    axiRd0->receiveData(data);
    
    // Get direct pointer to buffer
    axiReadRespSt<axiDataSt> *buff = 
        reinterpret_cast<axiReadRespSt<axiDataSt>*>(
            axiRd0->getReadPtr()
        );
    
    // Direct access - no copying
    for (int i = 0; i < 256; i++) {
        if (buff[i].rdata.data != i * 0x01010101) {
            Q_ASSERT(false, "Data mismatch");
        }
    }
}
```

### 7.2 Synchronization (synchLock)

`synchLock` records a block's ordering decisions so Tandem (A2C Pro) can replay them. Outside Tandem, `lock()` and `unlock()` are a plain mutex and `arb(v)` returns `v`. The **systemc-synchlock** skill (A2C Pro) has the full rules, and **systemc-synchronization** section 2 has the arbitration code that picks each value.

**Purpose:** Record the decisions the RTL makes, such as an arbiter's winner, so both Tandem copies take the same branch. It is not a way to share state between threads. review-model FAILs a mutex added for convenience and asks for one arbiter or the writer's message.

**Note:** Memory RMW operations use a row lock internally (see section 3.2).

**API:**
- `synchLockFactory<T>::getInstance().newLock(getAltName(), lockName)` - Create a lock. `T` defaults to `uint64_t`. `getAltName()` gives both tandem copies the same key. Lock names must be unique within a block instance
- `lock->arb(value)` - Record the winner your code chose. Outside tandem it returns `value`. In tandem the second copy returns the first copy's value
- `lock->lock(value)` and `lock->unlock()` - A site that matches one decision the RTL makes. `value` is the tandem match key, so give each call site its own value. There is no RAII guard, so unlock on every path out. Keep `arb()` and `lock()` on separate locks

**Example - Record an arbiter's winner:**

```cpp
// block implementation members
std::shared_ptr<synchLock<>> srcArb;

// constructor initializers
        ,srcArb(synchLockFactory<>::getInstance().newLock(getAltName(), "srcArb"))

void myModule::serve(void)
{
    src_t winner = pickNext();                         // the stated arbitration policy
    winner = static_cast<src_t>(srcArb->arb(winner));  // Tandem replays the first copy's choice
    switch (winner) { /* ... */ }
}
```

### 7.3 Tag Encoding (encoderBase)

Multiplexing multiple tag spaces into a single field.

**Purpose:** Encode different tag types into one tag value.

**API:**
- `encode(tag, type)` - Encode tag with type
- `decode(encodedTag)` - Extract tag and type
- `prt(encodedTag)` - Pretty print
- `getName(type)` - Get type name

**Example - Multiple Tag Types:**

```cpp
enum TransactionType {
    TYPE_READ = 0,
    TYPE_WRITE = 1,
    TYPE_CONTROL = 2
};

class myEncoder : public encoderBase<uint32_t, TransactionType> {
public:
    myEncoder() : encoderBase<uint32_t, TransactionType>(
        {
            // encVal  encMask    max      hexW  name            var
            {0x0000, 0xE000, 0x1FFF, 4, "TYPE_READ",    "rd"},
            {0x2000, 0xE000, 0x1FFF, 4, "TYPE_WRITE",   "wr"},
            {0x4000, 0xE000, 0x0FFF, 3, "TYPE_CONTROL", "ctl"}
        }, 16, 0xFFFF, true) {}
};

void myModule::useEncoder() {
    myEncoder encoder;
    
    // Encode
    uint32_t encodedTag = encoder.encode(0x123, TYPE_READ);
    
    // Decode
    auto [tag, type] = encoder.decode(encodedTag);
    
    // Print
    log_.logPrint(encoder.prt(encodedTag));
    // Output: "rd:0x0123"
}
```

### 7.4 External Thread Integration (ThreadSafeEvent)

Signal SystemC from external threads.

**Purpose:** External C++ threads can trigger SystemC events safely.

**API:**
- `ThreadSafeEventFactory::newEvent(name)` - Create thread-safe event
- `ThreadSafeEventFactory::getEvent(name)` - Get existing event
- `event->notify(delay)` - Signal from any thread (thread-safe)
- `event->default_event()` - Get sc_event for waiting

**Example - External Stimulus:**

```cpp
// In SystemC thread:
void myModule::waitForExternal() {
    auto event = ThreadSafeEventFactory::newEvent("external_trigger");
    
    while (true) {
        // Wait for external event
        wait(event->default_event());
        
        // Handle trigger
        handleExternalEvent();
    }
}

// In external C++ thread:
void externalThread() {
    auto event = ThreadSafeEventFactory::getEvent("external_trigger");
    
    // Do work in external thread
    performExternalWork();
    
    // Signal SystemC (thread-safe)
    event->notify();
}
```

### 7.5 Backdoor Access

Zero-copy data transfer via pointers.

**Purpose:** Direct memory access without copying for large data transfers.

**API (via Tracker):**
- `tracker->getBackdoorPtr(tag)` - Get data buffer pointer
- `tracker->setBackdoorPtr(tag, ptr)` - Set custom buffer
- `tracker->setLen(tag, length)` - Set buffer length
- `tracker->getLen(tag)` - Get buffer length

**Example - DMA-Like Transfer:**

```cpp
void myModule::dmaTransfer() {
    const uint32_t BUFFER_SIZE = 4096;
    uint8_t *externalBuffer = allocateExternal(BUFFER_SIZE);
    
    auto tracker = myPort->getTracker();
    uint32_t tag = allocateTag();
    
    // Point tracker to external buffer
    tracker->setBackdoorPtr(tag, externalBuffer);
    tracker->setLen(tag, BUFFER_SIZE);
    
    // Transfer uses backdoor pointer (no copy)
    performTransfer(tag);
    
    // Access data directly
    uint8_t *data = tracker->getBackdoorPtr(tag);
    processData(data, BUFFER_SIZE);
}
```

**Example - Memory Backdoor:**

```cpp
void myModule::memoryBackdoor() {
    // Access memory data pointer directly
    aMemSt *memData = myMemory.data();
    
    // Direct manipulation (use with caution)
    for (uint32_t i = 0; i < rows; i++) {
        memData[i].field = initialValue;
    }
}
```

### Advanced Topics Summary

| Feature | Use Case | Complexity |
|---------|----------|------------|
| Multi-cycle bursts | Large data transfers | Medium |
| Buffer pointers | Zero-copy, performance | Medium |
| synchLock | Multi-threading | High |
| encoderBase | Tag multiplexing | Medium |
| ThreadSafeEvent | External integration | High |
| Backdoor access | DMA, external memory | High |

**When to Use:**
- Use for performance-critical paths
- Use when standard APIs insufficient
- Requires careful testing
- Can bypass safety checks

---

## 8. Common Implementation Patterns

Complete examples of common module implementation patterns.

### 8.1 Basic Module Structure

The file layout, generated regions and user slots of `model/<block>.cppm` are in section 1, "Understanding Code Markers". Register the thread with `SC_THREAD(mainThread);` after the `constructor --section=body` end marker, and declare it in the class after the `classDecl` region.

```cpp
void myModule::mainThread(void)
{
    while (true) {
        data_st data;
        inputPort->read(data);   // blocks, so the loop needs no wait()

        log_.logPrint(std::format("Received: 0x{:x}", data.value));

        result_st result = processData(data);
        outputPort->write(result);
    }
}
```

### 8.2 Producer Pattern (rdy_vld source)

```cpp
void producer::dataGenerator() {
    data_st data;
    uint32_t counter = 0;
    
    while (true) {
        // Generate data
        data.value = counter++;
        data.timestamp = sc_time_stamp().value();
        
        log_.logPrint(std::format("Producing: 0x{:x}", data.value));
        
        // Send (blocks if sink not ready)
        outputPort->write(data);
        
        // The source's rate: one beat every 10 ns
        wait(10, SC_NS);
    }
}
```

### 8.3 Consumer Pattern (rdy_vld sink)

```cpp
void consumer::dataProcessor() {
    data_st data;
    
    while (true) {
        // Receive (blocks until data available)
        inputPort->read(data);
        
        log_.logPrint(std::format("Consuming: 0x{:x}", data.value));
        
        // Process data
        processData(data);
        
        // The time the hardware takes to process a beat
        wait(5, SC_NS);
    }
}
```

### 8.4 APB Master Pattern

```cpp
void myModule::apbMasterThread() {
    apbAddrSt addr;
    apbDataSt data;

    // Write transaction
    addr.address = 0x1000;
    data._setData(0xDEADBEEF);

    log_.logPrint(std::format("APB Write addr:0x{:x} data:0x{:x}",
                              addr._getAddress(), data._getData()));

    apbPort->request(true, addr, data);

    // Read the value back
    apbPort->request(false, addr, data);

    log_.logPrint(std::format("APB Read addr:0x{:x} data:0x{:x}",
                              addr._getAddress(), data._getData()));
}
```

### 8.5 APB Slave / Register Handler Pattern

The generator writes the register handler: `regHandler`, its `registerHandler(_a2cRegs, ...)` call, `SC_THREAD(regHandler)`, and the `_a2cRegs.addRegister`/`addMemory` calls. Never add a thread on the register bus port.

The one hand-written register thread serves a local `regType: memory` register. It answers on `<reg>_channel` with `reqReceive` and `complete`, against storage the block declares:

```cpp
void blockA::blockATableLocalModel(void)
{
    while (true) {
        bool isWrite = false;
        bSizeSt addr;
        aRegSt data;
        blockATableLocal_channel.reqReceive(isWrite, addr, data);
        const uint32_t idx = static_cast<uint32_t>(addr.index);
        if (idx >= blockATableLocal_shadow_.size()) {
            log_.logPrint(std::format("blockATableLocalModel: addr out of range idx={}", idx), LOG_ALWAYS);
            if (!isWrite) {
                blockATableLocal_channel.complete(aRegSt());
            }
            continue;
        }
        if (isWrite) {
            blockATableLocal_shadow_[idx] = data;
        } else {
            blockATableLocal_channel.complete(blockATableLocal_shadow_[idx]);
        }
    }
}
```

### 8.6 Multi-Cycle Burst Pattern

The interface's YAML entry must set `multiCycleMode`, plus `maxTransferSize` where the mode needs it. Without it, `writeClocked` sends each beat as a full transaction. Do not mix beat calls and whole-transaction calls on one interface.

```cpp
void myModule::burstWrite() {
    const int BURST_LEN = 256;
    
    // Prepare burst data
    data_st burstData[BURST_LEN];
    for (int i = 0; i < BURST_LEN; i++) {
        burstData[i].value = i;
    }
    
    // Send burst cycle-by-cycle
    for (int i = 0; i < BURST_LEN; i++) {
        burstPort->writeClocked(burstData[i]);  // blocks per beat
    }
}

void myModule::burstRead() {
    const int BURST_LEN = 256;
    data_st burstData[BURST_LEN];
    
    // Receive burst cycle-by-cycle
    for (int i = 0; i < BURST_LEN; i++) {
        burstPort->readClocked(burstData[i]);  // blocks per beat
    }
    
    // Process received burst
    processBurst(burstData, BURST_LEN);
}
```

### 8.7 Register/Memory Access Pattern

```cpp
void myModule::registerAccess() {
    // Register access takes no simulation time
    controlRegSt ctrl = controlReg.read();
    ctrl.enable = 1;
    ctrl.mode = 3;
    controlReg.write(ctrl);  // also notifies the registerEvent() event
}

void myModule::memoryAccess() {
    // Timed memory access
    aMemSt data = myMemory.read(0x100);
    data.field += 1;
    myMemory.write(0x100, data);
    
    // Backdoor read for logging only (no timing)
    log_.logPrint(myMemory[0x100].prt(), LOG_DEBUG);
}

// needs myMemory.configureSynch(getAltName(), nullptr) in the constructor body
void myModule::atomicMemoryUpdate() {
    const uint64_t MAGIC = 0x1234;
    
    // Atomic read-modify-write
    aMemSt data = myMemory.readRMW(0x50, MAGIC);
    data.counter += 1;
    
    if (data.counter < 100) {
        myMemory.writeRMW(0x50, data);
    } else {
        myMemory.releaseRMW(0x50);
    }
}
```

### 8.8 Pipeline Stage Pattern

```cpp
void myModule::pipelineStage() {
    while (true) {
        data_st input;
        
        // Read from previous stage
        inputPort->read(input);
        
        // Process
        result_st output = stageProcess(input);
        
        // Forward to next stage
        outputPort->write(output);
    }
}
```

---

## 9. Best Practices

### 9.1 Thread Design

#### Use SC_THREAD for Most Communication

```cpp
// Good: SC_THREAD for blocking I/O
SC_THREAD(communicationThread);

void myModule::communicationThread() {
    while (true) {
        data_st data;
        inputPort->read(data);  // Blocking
        processData(data);
        outputPort->write(data);  // Blocking
    }
}
```

#### Add an initial wait(SC_ZERO_TIME) only when the thread needs other threads to start first

A thread that blocks in a port call needs no initial wait. Add one only when the thread's first action reads state that another thread sets when it starts. The wait gives the other threads their first delta cycle.

```cpp
void myModule::myThread() {
    wait(SC_ZERO_TIME);   // let the other threads run their first delta cycle
    while (true) {
        // ...
    }
}
```

#### Use while(true) for Continuous Operation

```cpp
// Good: Continuous processing
void myModule::processor() {
    while (true) {
        data_st data;
        inputPort->read(data);   // blocks, so the loop needs no wait()
        processData(data);
    }
}

// Bad: Thread ends prematurely
void myModule::badProcessor() {
    processData();  // Only runs once!
}
```

### 9.2 Channel Usage

#### Prefer Blocking Calls

```cpp
// Good: Simple and clear
void myModule::simpleIO() {
    data_st data;
    inputPort->read(data);   // Blocks until available
    outputPort->write(data);  // Blocks until accepted
}
```

#### Let Channels Handle Handshaking

```cpp
// Good: Channel handles ready/valid
void myModule::autoHandshake() {
    data_st data;
    outputPort->write(data);  // Channel manages handshake
}
```

A send returns when the receiver takes the value, and against RTL that is the RTL's handshake edge. A model that sends A and then does something the RTL needs before it can accept A deadlocks. That is a model bug. Do the other work first, or in another thread.

### 9.3 Logging

#### Use Appropriate Log Levels

```cpp
// Initialization and major events
log_.logPrint("Module initialized", LOG_IMPORTANT);

// Regular transactions
log_.logPrint(std::format("Processing packet {}", id), LOG_NORMAL);

// Detailed debug
log_.logPrint(std::format("State: {} -> {}", oldState, newState), LOG_DEBUG);

// Critical errors
log_.logPrint("Fatal error detected!", LOG_ALWAYS);
```

#### Include Context in Messages

```cpp
// Good: Clear context
log_.logPrint(std::format("DMA transfer addr:0x{:x} len:{} bytes", 
                          addr, len), LOG_NORMAL);

// Bad: Vague
log_.logPrint("Transfer done", LOG_NORMAL);
```

#### Use Lazy Evaluation for Expensive Formatting

```cpp
// Good: Only formats if debug enabled
log_.logPrint([&]() {
    return std::format("Complex: {}", expensiveComputation());
}, LOG_DEBUG);

// Bad: Always computes even if not logged
log_.logPrint(std::format("Complex: {}", expensiveComputation()), LOG_DEBUG);
```

### 9.4 Error Handling

#### Use Q_ASSERT for Internal Consistency

```cpp
void myModule::processData(uint32_t index) {
    Q_ASSERT(index < MAX_SIZE, "Index out of range");
    
    data_st data = dataArray[index];
    // ...
}
```

`Q_ASSERT` passes `name()` as its context, so it compiles only inside an `sc_module` member. Firmware code is not an `sc_module`; use `Q_ASSERT_CTX(cond, ctx, msg)` there and pass the context string, as `examples/simple_ip/fw/src/fwModelMain.cpp` does.

### 9.5 Performance

#### Skip the memory delay only where an interface already times the access

```cpp
// Timed access in datapath code
value = myMemory.read(index);

// The clocked interface already provided the timing
inputPort->readClocked(beat);
myMemory.writeNoDelay(index, beat);
```

`myMemory[index]` skips timing too, but it is only for backdoor uses such as logging.

#### Use Backdoor Pointers for Large Transfers

```cpp
// Efficient: Zero-copy
uint8_t *buff = tracker->getBackdoorPtr(tag);
processLargeBuffer(buff, size);

// Inefficient: Multiple copies
for (int i = 0; i < size; i++) {
    data[i] = readByte(i);
}
```

#### Avoid Logging in Tight Loops

```cpp
// Good: Log at transaction boundaries
log_.logPrint(std::format("Processing {} items", count));
for (int i = 0; i < count; i++) {
    processItem(i);  // No logging
}
log_.logPrint("Processing complete");

// Bad: Spam log
for (int i = 0; i < count; i++) {
    log_.logPrint(std::format("Item {}", i));  // Too much!
}
```

### 9.6 Debugging

#### Enable Tracker Logging

```cpp
void myModule::debugTransaction() {
    auto tracker = myPort->getTracker();
    uint32_t tag = data.getStructValue();
    
    log_.logPrint(tracker->prt(tag, "Start processing"));
    processData(data);
    log_.logPrint(tracker->prt(tag, "Complete"));
}
```

#### Use prt() Methods on Data Structures

```cpp
// Good: Use built-in prt() methods
log_.logPrint(std::format("Data: {}", data.prt()), LOG_DEBUG);

// Tedious: Manual formatting
log_.logPrint(std::format("Data: a:{} b:{} c:{}", 
                          data.a, data.b, data.c), LOG_DEBUG);
```

#### Check Interface Status

```cpp
// If data seems stuck, check channel status
if (timeout) {
    log_.logPrint("Checking interface status:", LOG_IMPORTANT);
    logging::GetInstance().interfaceStatus();
}
```

#### Add Strategic Log Points

```cpp
void myModule::complexProcess() {
    log_.logPrint("=== Starting complex process ===", LOG_NORMAL);
    
    step1();
    log_.logPrint("Step 1 complete", LOG_DEBUG);
    
    step2();
    log_.logPrint("Step 2 complete", LOG_DEBUG);
    
    step3();
    log_.logPrint("=== Complex process complete ===", LOG_NORMAL);
}
```

### Best Practices Summary

| Category | Do | Don't |
|----------|-----|-------|
| Threads | Use `SC_THREAD` and `while(true)` | End threads prematurely |
| Channels | Use blocking calls | Over-complicate with non-blocking |
| Logging | Use levels, include context | Log in tight loops |
| Errors | Check assertions, handle failures | Ignore error conditions |
| Performance | Use zero-copy buffer pointers | Copy unnecessarily, or use `[]` in datapath code |
| Debug | Use trackers, prt() methods | Ignore available tools |

---

## Conclusion

This reference covers the essential SystemC APIs for implementing hardware blocks in arch2code. Remember:

- **User APIs** (Sections 2-5): Your primary tools
- **Framework Reference** (Section 6): Understanding generated code
- **Advanced Topics** (Section 7): Specialized features
- **Patterns** (Section 8): Proven implementation approaches
- **Best Practices** (Section 9): Thread, channel, logging, error-handling, performance and debug guidelines

For code generation workflow and YAML architecture, see `ARCH2CODE_AI_RULES.md`.

