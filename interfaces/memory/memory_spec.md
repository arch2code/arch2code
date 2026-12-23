# memory interface

`memory` is a synchronous RAM port. The source makes one access per clock with `enable` high, a write when `wr_en` is high and a read otherwise. The memory returns a read's word on `read_data` in the following clock. There is no handshake: the memory takes every access on the edge it is driven, and the source cannot be stalled. A memory has no reset. Choose it to reach a RAM, either a memory a block declares under `memories:` or a memory block on the far side of an `interfaces:` connection. To reach a block that may need wait states or answers out of fixed timing, use `req_ack`, `apb` or Pro's `lmmi`, which have a ready or acknowledge.

## Signals

| Signal | Driven by | Type or width | Meaning |
| --- | --- | --- | --- |
| `enable` | src | 1 bit | An access in this clock. |
| `wr_en` | src | 1 bit | With `enable`: 1 is a write, 0 a read. |
| `addr` | src | `addr_t` | The word address. Valid while `enable` is high. |
| `write_data` | src | `data_t` | The word to write. Valid on a write. |
| `read_data` | dst | `data_t` | The word of the last read, from the clock after the read until the next read. |

Modports, from [memory_if.sv](memory_if.sv):

- `src`: output `write_data`, `addr`, `enable`, `wr_en`; input `read_data`.
- `dst`: input `write_data`, `addr`, `enable`, `wr_en`; output `read_data`.

## Block diagram

```mermaid
flowchart LR
    src[src block] -- enable / wr_en --> dst[memory dst]
    src -- addr --> dst
    src -- write_data --> dst
    dst -- read_data --> src
```

## Protocol

1. Each rising edge with `enable` high is one access. `wr_en` selects a write.
2. A write stores `write_data` at `addr` on that edge.
3. A read takes `addr` on that edge, and `read_data` carries the word through the next clock. The source uses it there, at the earliest.
4. `read_data` holds until the next read. A write does not change it.
5. A read in the clock after a write to the same word returns the new word.
6. Neither side can stall the other. The memory takes an access on the edge it is driven, and accesses may come every clock.
7. A memory has no reset. An access in reset still happens, and the words survive a reset (M5 in the [test plan](memory_testplan.md)).

A write:

```text
edge              0     1     2     3     4
clk               /--\__/--\__/--\__/--\__/
enable (src)      ______/-----\___________
wr_en (src)       ______/-----\___________
addr (src)        ======X A0  X===========
write_data (src)  ======X D0  X===========
transfer                      ^
```

A read. `read_data` carries D1 from the clock after the access edge:

```text
edge              0     1     2     3     4
clk               /--\__/--\__/--\__/--\__/
enable (src)      ______/-----\___________
wr_en (src)       ________________________
addr (src)        ======X A1  X===========
read_data (dst)   X old       X D1
transfer                      ^
```

Accesses on consecutive clocks: a write of D0 to A0, then reads of A0, A1 and A2. The read of A0 returns the new word:

```text
edge              0     1     2     3     4     5     6
clk               /--\__/--\__/--\__/--\__/--\__/--\__/
enable (src)      ______/-----------------------\_____
wr_en (src)       ______/-----\_______________________
addr (src)        ======X A0        X A1  X A2  X=====
write_data (src)  ======X D0  X=======================
read_data (dst)   X old             X D0  X M1  X M2
transfer                      ^     ^     ^     ^
```

The memory has no stall, so the only wait is the source's idle clocks. `read_data` holds through them:

```text
edge              0     1     2     3     4     5     6
clk               /--\__/--\__/--\__/--\__/--\__/--\__/
enable (src)      ______/-----\___________/-----\_____
wr_en (src)       ____________________________________
addr (src)        ======X A1  X===========X A2  X=====
read_data (dst)   X old       X M1              X M2
transfer                      ^                 ^
```

`memory` has no bursts and no error response.

## Declaring it in YAML

`memory` has two parameters, `addr_t` and `data_t`, both `struct`. The `addr_t` structure marks its address field with `generator: address`. An `interfaces:` entry, from [examples/uvmMem/yaml/uvmMem.yaml](../../examples/uvmMem/yaml/uvmMem.yaml):

```yaml
structures:
    uvmMemAddrSt:
        address: { varType: uvmMemAddrT, generator: address }
    uvmMemWordSt:
        word: { varType: uvmMemDataT }

interfaces:
    uvmMemPortIf:
        interfaceType: memory
        desc: "One port of the shared memory"
        structures:
            - { structure: uvmMemAddrSt, structureType: addr_t }
            - { structure: uvmMemWordSt, structureType: data_t }
```

And `connections:` rows from the same file, where the DUT reaches a memory block through two ports:

```yaml
connections:
    - { interface: uvmMemPortIf, src: u_uvmMem, srcport: wr,  dst: uStore,   dstport: wr }
    - { interface: uvmMemPortIf, src: u_uvmMem, srcport: rd,  dst: uStore,   dstport: rd }
```

A RAM that a block owns needs no `interfaces:` entry. Declare it under `memories:`, and give a child access to one of its ports with `memoryConnections:`. The generator instantiates `memory_sp` or `memory_dp` and every `memory_if` between them ([design-architecture](../../rules/skills/design-architecture.md), section 6; [rtl-interfaces](../../rules/skills/rtl-interfaces.md), section 8). `regAccess` makes such a memory reachable by firmware ([design-register-decode](../../rules/skills/design-register-decode.md), section 4). A `regType: memory` register also maps to this interface (`mappedFrom: ['reg_memory']`).

Per-type options: none. `memory` is `timing: fixed`, so it takes no `backpressure:` key, and a memory row takes no `reset:`.

## SystemC model API

The src port is `memory_out<A, D>` and the dst port is `memory_in<A, D>` ([memory_channel.h](memory_channel.h)). The channel takes one requester and one completer, and holds one request at a time. A memory the block owns is a member of the block, not a port ([SYSTEMC_API_USER_REFERENCE.md](../../SYSTEMC_API_USER_REFERENCE.md), section 3.2).

Src side, the requester:

| Call | Blocks until | Notes |
| --- | --- | --- |
| `request(true, addr, data)` | the previous write has been taken | A write is posted. It returns once the request is in the channel, and the next `request()` waits until the completer has taken it. |
| `request(false, addr, data)` | the completer's `complete()` | A read. Returns the word in `data`. |

`requestNonBlocking()` and `waitComplete()` are for the Pro tandem tee. `observeRelayed()` is for an adapter that relays requests, so the write order stamps each request in the original caller's thread ([SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md), section 9.12).

Dst side, the completer:

| Call | Blocks until | Notes |
| --- | --- | --- |
| `reqReceive(isWrite, addr, data)` | a request | A write returns its address and data and is complete. A read returns its address. |
| `complete(data)` | never | Answers the read `reqReceive()` returned. Calling it for a write is an assertion. |
| `isActive()`, `isNotActive()` | never | Whether a request is waiting. |
| `setExternalEvent(&ev)` | never | Fires `ev` on each request, for a thread that serves several ports. |

From [examples/uvmMem/model/uvmMem.cppm](../../examples/uvmMem/model/uvmMem.cppm), a requester:

```cpp
        rd->request(false, addr, word);
...
        wr->request(true, wrAddr, wrWord);
```

From [examples/uvmMem/model/uvmMemStore.cppm](../../examples/uvmMem/model/uvmMemStore.cppm), a completer:

```cpp
        rd->reqReceive(isWrite, addr, word);
        Q_ASSERT(!isWrite, "uvmMemStore: the DUT wrote through its rd port");
        rd->complete(mem_[addr.address]);
```

A model read from an RTL memory:

```mermaid
sequenceDiagram
    participant M as model thread
    participant C as memory_channel
    participant B as memory_dst_bfm
    participant P as pins
    M->>C: request read addr
    C-->>B: reqReceive returns addr
    B->>P: enable and addr while the clock is high
    Note over P: the next rising edge takes the read
    B->>P: drop enable one step after the edge
    B->>B: wait for the offer point of that clock
    P->>B: read_data
    B->>C: complete word
    C-->>M: request returns word
```

Timing class: fixed. The channel ignores `setTimed`, so `--delay` never delays it, and a delay run logs `setTimed(...) ignored: fixed timing` once for the channel. A block that forwards `setTimed` to the memories it owns, as in `mems.setTimed(nsec, mode)`, still delays its own accesses ([systemc-interfaces](../../rules/skills/systemc-interfaces.md), "Timed delays"). That delay never reaches a `memory_src_bfm`: a run with `--vlInst` sends `setTimed` only to the `--vlInst` instance (`simController::setTimingMode`), which is the HDL wrapper or, in Tandem, its primary model, and the memory a `memory_src_bfm` reads is owned by a model block outside that instance. `memory` has no backpressure.

## RTL usage

The modports are `memory_if.src` and `memory_if.dst`. The `dst` end is normally a generated `memory_sp`, `memory_dp` or one of their variants, never hand-written. A source, from [examples/uvmMem/rtl/uvmMem.sv](../../examples/uvmMem/rtl/uvmMem.sv), with every `src` signal given a default and the read word taken in the clock after the read:

```systemverilog
    assign n_word = rd.read_data;

    always_comb begin
        ...
        rd.enable = 1'b0;
        rd.wr_en = 1'b0;
        rd.addr = uvmMemAddrSt'(cmdReg.rdAddr);
        rd.write_data = '0;
        case (state)
            ...
            READ: begin
                rd.enable = 1'b1;
                n_state = CAPTURE;
            end
```

The `dst` end, from [common/systemVerilog/memory_sp.sv](../../common/systemVerilog/memory_sp.sv):

```systemverilog
    always @(posedge clk) begin
        if (mem_port.enable && mem_port.wr_en) begin
            mem[addr] <= write_data;
        end else if (mem_port.enable) begin
            read_data <= mem[addr];
        end
    end
```

Rules:

- Drive every `src` signal on every clock, each with a default at the top of the `always_comb`.
- Use `read_data` in the clock after the read's `enable`, not in the same clock.
- The X/Z checker checks `enable` on every clock, `addr` and `wr_en` while `enable` is high, and `write_data` on a write. It checks `read_data` in the clock after a read, and an X or Z word fails unless the port's next access writes the same address, so a read-modify-write of a never-written word passes.
- To change the memory, change its `memoryType`, `regAccess`, `clock:` or `local:` in YAML ([rtl-interfaces](../../rules/skills/rtl-interfaces.md), section 8).

## Reset

A memory has no reset (M5 in the [test plan](memory_testplan.md); [common/systemVerilog/memory_sp.sv](../../common/systemVerilog/memory_sp.sv) has no reset input).

- An access sampled in reset still happens, and the words survive a reset.
- `memory_src_bfm` waits for the first reset release after start-up. From then on it serves every edge with `enable` high, in reset too.
- `memory_dst_bfm` also waits for the first reset release after start-up, and from then on puts each model access on the pins, in reset too.
- A reset drops a read word the X/Z checker holds as pending.
- Row G9 of the [test plan](memory_testplan.md) runs a second reset in the middle of traffic behind each BFM, in `unittest/test_memory_reset_probe.py`. Every access reaches the memory once and every read returns its word, including an access sampled in reset and read data due in reset.

## Multicycle transfers

Not applicable: `multicycle_types` is empty in [memory_if.yaml](memory_if.yaml).

## Verification support

- UVM agent: yes, [memory_uvm_pkg.sv](memory_uvm_pkg.sv). The `A2C_SRC` driver makes one access per clock from `sqr`. It calls `item_done()` on the access edge and returns a read's word through `put_response()`, so a sequence extends `memory_base_seq` and waits in `wait_for_reads()`. The `A2C_DST` driver serves accesses from `cfg.mem`, an `a2c_mem_model` the agent creates when the test leaves it null. A test may preload it or share one between two ports.
- Paired mode: `uvmModelCredit: true` gives each DUT `src` port the credit pins `<port>_model_credit` and `<port>_model_held`, and `memory_dst_bfm` holds the model's access n until the credit exceeds n. `bfmWriteOrder: true` keeps the model's program order across two or more memory ports when the run holds the model alone. The `A2C_SRC` role's `model_cmp` is a `memory_comparator` and the `A2C_DST` role's a `memory_access_comparator` ([SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md), section 9.12, "memory responders").
- X/Z checker: [memory_xcheck.sv](memory_xcheck.sv), with the next-access rule above.
- BFM bench: [memory test plan](memory_testplan.md), rows ME1 to ME10, G6, G9, G15, G17 and S4, on `verif/bfmBench` under `/hdl_tests/memory/` and `/model_tests/memory/`. ME5 (write order) and ME8 (model credit) are not built; `unittest/test_memory_bfms.py` covers both at the BFM level.
- Topologies: T0, T1, T2 and T4. A relay would add a clock the protocol does not allow, so T3 and T5 are n/a. [rdy_vld_testplan.md](../rdy_vld/rdy_vld_testplan.md) defines the topologies.
- Loopback: [common/systemVerilog/uvm/loopback/memory_lb_tests.svh](../../common/systemVerilog/uvm/loopback/memory_lb_tests.svh). [examples/uvmMem](../../examples/uvmMem) is a generated UVM bench with two memory ports.

## Limits and known issues

- A memory has no reset. An access in reset happens, and the words keep their values across a reset (M5 in the [test plan](memory_testplan.md)).
- A model completer behind `memory_src_bfm` must answer in zero time. A read it completes after the time step of its access edge fails the run with `SystemC completed a read after the time step of the edge that sampled it`, because the RTL may use the read data from that edge on. A Tandem memory tee that holds the read for the model side gives this report. An enabled edge that passes while the model waits is not served, and the BFM fails the run with `HDL made a memory access while SystemC was still serving the previous one`. Under UVM each is also an `A2C_BFM_CONTRACT` error (M2, ME6 and ME10).
- `memory_dst_bfm` fails the run with `HDL changed read data after the offer point where the model received it` when `read_data` changes between the offer point and the next rising edge (M3 and ME9).
- A channel holds one request. A `request()` from a second thread while a read is open is an assertion.
- Under a write order, two model threads that issue accesses in one evaluation phase race, so the outcome can differ between the Accellera kernel and a vendor kernel ([SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md), section 9.12).
- In paired mode the model lane reads the RTL's words, so paired mode does not check that the model's own order of accesses across ports would read the same words ([SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md), section 9.12, "Coverage boundary").
