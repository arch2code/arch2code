---
name: rtl-interfaces
description: Guide for using standard interface protocols (rdy_vld, push_ack, req_ack, pop_ack, notify_ack, status, external_reg, memory, apb, axi, axi4_stream, ahb, raw) in SystemVerilog RTL
---
# Skill: RTL interfaces

## Purpose
Drive and read the standard arch2code interfaces in hand-written SystemVerilog.

## Ports come from YAML
The generator declares every interface port, every interface instance between YAML child instances, and every memory instance from the YAML, inside the generated region. Do not declare them by hand. A local interface instance that connects your logic to a library module is yours to declare (see `rtl-datapath.md`). To add or change a port, edit the YAML connection and regenerate (`design-architecture.md`). Your logic goes after `// GENERATED_CODE_END`.

## Instructions

### 1. Modports
Every interface has two modports and no others:

| Modport | Side | Example |
| :--- | :--- | :--- |
| `.src` | Producer, initiator | stream output, AXI initiator, `ro` value driver |
| `.dst` | Consumer, target | stream input, AXI target, `status` input |

### 2. Interface types

| Interface | Purpose | Signals |
| :--- | :--- | :--- |
| `a2c_rdy_vld_if` | Stream, non-blocking | `vld`, `data` from src; `rdy` from dst |
| `a2c_push_ack_if` | Push a transaction | `push`, `data` from src; `ack` from dst |
| `a2c_req_ack_if` | Request with response data | `req`, `data` from src; `ack`, `rdata` from dst |
| `a2c_pop_ack_if` | Pull data from dst | `pop` from src; `ack`, `rdata` from dst |
| `a2c_notify_ack_if` | Event with no data | `notify` from src; `ack` from dst |
| `a2c_status_if` | State level such as config or mode, never control | `data` |
| `a2c_external_reg_if` | Register owned outside the handler | `write`, `wdata` from src; `rdata` from dst |
| `a2c_memory_if` | Memory port | `addr`, `write_data`, `enable`, `wr_en` from src; `read_data` from dst |
| `a2c_apb_if` | Register bus | `psel`, `penable`, `pwrite`, `paddr`, `pwdata` from src; `pready`, `prdata`, `pslverr` from dst |
| `a2c_axi_read_if`, `a2c_axi_write_if` | AXI4 | standard AXI4 channel signals |
| `a2c_axi4_stream_if` | AXI4-Stream | `tvalid`, `tdata`, `tstrb`, `tkeep`, `tlast`, `tid`, `tdest`, `tuser`; `tready` from dst |
| `a2c_ahb_if` | AHB-Lite, one manager, point to point; a register bus | `haddr`, `hsel`, `htrans`, `hwrite`, `hsize`, `hburst`, `hprot`, `hmastlock`, `hwdata`, `hready` from src; `hreadyout`, `hrdata`, `hresp` from dst |
| `a2c_raw_if` | Last resort, no handshake | `data` |

The SV definitions are in `builder/base/interfaces/<name>/a2c_<name>_if.sv`. Each declares `a2c_<name>_if` (the definition's `svInterfaceName`), a2c's own name space, so no a2c interface clashes with a module or interface of third-party RTL (caliptra-ss i3c-core has a module `a2c_ahb_if`). A project's own interface type is `<type>_if` unless its definition sets `svInterfaceName`; `make migrate` renames old references in user code.

### 3. `a2c_rdy_vld_if`
A transfer happens in a cycle where `vld && rdy`. The source must not wait for `rdy` before raising `vld`, and once `vld` is high it holds `vld` and `data` until the transfer completes; `rdy` may wait for `vld`. A FIFO whose `vld` follows its occupancy complies: it does not wait for `rdy` to offer what it holds. The same holds for `push` against `ack` on `a2c_push_ack_if`, and for `tvalid` against `tready` on `a2c_axi4_stream_if`, as AMBA requires. The UVM real-time checks read a clock with valid high and ready low as an offered beat the destination refused. A pass-through stage passes backpressure upstream:

```systemverilog
always_comb begin
    dataOut.vld  = dataIn.vld;
    dataOut.data = process(dataIn.data);
    dataIn.rdy   = dataOut.rdy;
end
```

Tie `dataIn.rdy = 1'b1` only when the block can accept every cycle.

### 4. `a2c_notify_ack_if`
The source raises `notify` and holds it until a cycle where `notify && ack`. The destination raises `ack` for one cycle per event, in the first `notify` cycle or any later one. `notify` still high in the cycle after that handshake is a new event.

`a2c_push_ack_if`, `a2c_pop_ack_if` and `a2c_req_ack_if` end the same way. `push`, `pop` or `req` still high in the cycle after the handshake is a new request. The destination raises `ack` once per request, so an `ack` it holds into that cycle completes the new request, and any `rdata` must belong to it. `ack` is high only while the request is high.

Register `ack`. A registered `ack` rises the cycle after the request and drops for a cycle after each transfer, so the port moves one transfer every 2 clocks. The destination takes the request when `ack` is high:

```systemverilog
`DFF_INST(logic, cmdAck)
always_comb begin
    n_cmdAck = cmd.push && !cmdAck && canTake;
end
assign cmd.ack = cmdAck;
// the request and its data are taken in a cycle where cmd.push && cmd.ack
```

`canTake` is high when the block can take the request. The block decides it a clock before the take, so it must still hold at the take edge.

An `ack` in the request's first cycle is legal, but it needs a combinational path from the request to `ack`, and to any `rdata` sent with it. Avoid it. A port that needs one transfer per clock back to back uses `a2c_rdy_vld_if`. The source never derives its request combinationally from `ack`, because a same-cycle `ack` would close a loop. `ack` and `rdata` never depend combinationally on another port's input, such as another requester's request in an arbiter (`specs/SIMULATOR_INTEGRATION.md` section 9.11).

### 5. Combinational paths across the block boundary
These rules cover every handshake interface: `a2c_rdy_vld_if`, `a2c_axi4_stream_if`, the AXI channels, `a2c_push_ack_if`, `a2c_pop_ack_if`, `a2c_req_ack_if` and `a2c_notify_ack_if`. Here "ready" means `rdy`, `tready`, an AXI `*ready` or `ack`. "Valid" means `vld`, `tvalid`, an AXI `*valid`, `push`, `pop`, `req` or `notify`.

**A source does not wait for ready.** Section 3 states this rule. The source raises valid without waiting for ready. It holds valid and data until the transfer.

**No ready depends combinationally on another port.** A ready on a boundary port must not follow any input of another port in the same clock, such as its valid, request, data or ready. The same holds for the `rdata` that `a2c_pop_ack_if` and `a2c_req_ack_if` return with `ack`. These are the usual offenders:
*   an arbiter grant used as a ready in the same clock;
*   an interlock, where a request on port B holds off port A's ready;
*   a ready that depends on another port's data.

The fix decides at the clock edge and drives the ready from a flop. On an `_ack` port, the registered `ack` of section 4 is that flop. With a busy flop, `!busy` is its `canTake` term. With several `_ack` ports, the `ack` flops are the grant. Use one of these:
*   a registered grant (`rtl-arbitration.md`, section "Combinational grants and boundary readies");
*   a busy flop, set when the other port's transfer is accepted;
*   a queue on each input ahead of the arbiter, such as an A2C Pro `rdyVldFifo` whose ready is "not full" (`rtl-datapath.md`).

A registered grant costs a port that does not hold the grant at least a clock before it is taken. A queue accepts at once and adds a clock of latency.

This is a correctness rule, not a timing rule. A dst BFM completes the model's send at a sample point before the falling edge (`systemc-interfaces.md`, section "A send returns before the handshake edge"). The model's next call may then drive port B at once, in the same clock in which port A's beat was accepted. If B's request then flips a combinational grant, A's ready falls after A was told its beat was taken. The RTL and the model then disagree on which beat moved. The BFM contract check fails such a run with "HDL lowered ready after the sample point where the model's call completed". A changed `rdata` fails it with "HDL changed read data after the sample point where the model received it", or on a `memory` port "after the offer point".

**A `rdy` or `tready` may follow its own port.** A `rdy` or `tready` that depends on the same port's own valid or data is fine. The source holds that valid and data stable to the edge (section 3), so the ready cannot fall after the sample point. An `_ack` port registers `ack` (section 4), and an AXI port registers its outputs (section 10). The pass-through stage in section 3 is also fine. Its `rdy` follows the downstream `rdy`, which does not fall between the sample point and the next edge. RTL that keeps these rules does not lower it there, and a src BFM lowers ready only just after a rising edge. A pass-through whose path a combinational grant selects falls under the previous rule.

**Register slices.** Where synthesis reports a long path through a `a2c_rdy_vld_if` or `a2c_axi4_stream_if` port, such as at a subsystem or physical-partition boundary, put a register slice there. An A2C Pro `rdyVldFifo` with `DEPTH` 2 is one. It gives full throughput, and its outputs all come from flops.

### 6. `a2c_status_if`
`a2c_status_if` carries state, never control. A `a2c_status_if` port between two blocks is a warning sign. It usually means the design is not transactional. Check it against `design-architecture.md` before you use it. Drive only a value whose consumers need the current value, never every change, such as a mode, enable, lock or lifecycle state. Such a value may gate a decision. Never use it between blocks for busy, done, valid, grant, interrupt, count or toggle signals. The SystemC channel keeps only the latest value and RTL samples it at clock edges, so a change that does not hold across an edge is lost. A `.dst` side that keeps a `_prev` copy of `data` and compares to find edges is recovering events from a level. That is the sign the link needs `a2c_notify_ack_if`, `a2c_push_ack_if`, `a2c_pop_ack_if`, `a2c_req_ack_if` or `a2c_rdy_vld_if`. Two cases are fine, each with exactly one converting block. One is the block that receives an unclocked pin input at the design boundary, such as GPIO or an external pps, and turns its edges into transactions. The other is a level that only rises until reset, such as a fatal alert latched until reset, whose single rise one block turns into messages for every consumer. A clocked serial link such as SPI is not a pin level; in RTL it is pins, and between models it carries frames. A level that crosses the hardware/firmware edge, such as an interrupt line, may also be `a2c_status_if` when its owner also sends the level's value whenever no message is out and the value differs from the last one sent. `design-architecture.md`, section "`status` carries state, never control", gives the replacements.

`data` is a level, always valid. Read it combinationally on the `.dst` side and drive it on the `.src` side:

```systemverilog
`DFF_INST(logic, modeFlag)
always_comb begin
    n_modeFlag = (cfg.data.mode == ACTIVE);
end

assign status.data = computedResult;
```

`config` is a SystemVerilog keyword, so never name a port `config`.

### 7. `a2c_external_reg_if`
`write` is nonzero for one cycle per firmware write, with the value on `wdata`. The owner drives `rdata`. `write` is a 2-bit vector. Test it with `|write`. `rtl-registers.md` has the full owner pattern.

```systemverilog
`DFF_INST(logic, cmdFlag)
always_comb begin
    n_cmdFlag = cmdFlag;
    if (|cmdReg.write) begin
        n_cmdFlag = cmdReg.wdata.trigger;
    end
    if (doneCondition && cmdFlag) begin
        n_cmdFlag = 1'b0;
    end
end
```

### 8. `a2c_memory_if`
*   `enable` must be high for a read or a write. `wr_en` selects write (1) or read (0).
*   `read_data` is registered inside the memory, so it is valid the cycle after the read's `enable`. Drive the address in cycle N and use `read_data` in cycle N+1.
*   Drive every `.src` signal on every cycle. Give each a default at the top of the `always_comb`.

```systemverilog
always_comb begin
    mem.write_data = '0;
    mem.wr_en      = 1'b0;
    mem.addr       = '0;
    mem.enable     = 1'b0;
    if (readCondition) begin
        mem.addr   = targetAddr;
        mem.enable = 1'b1;
    end
end
```

The generator instantiates each memory the block declares, inside the generated region. It picks `memory_sp` or `memory_dp` from the port count. It adds `_2clk` when the two ports run on different clocks, and `_ext` for a `local: true` memory. Never hand-write a memory instance or its `a2c_memory_if` instances. To get a different memory, change the memory's `memoryType`, `regAccess`, `clock:` or `local:` in YAML.

A block that owns a memory drives the block-side `a2c_memory_if` instance the generated region declares, which is named after the memory. A child block that `memoryConnections` connects to its container's memory gets a `a2c_memory_if.src` port, and drives it the same way.

To read several addresses in sequence, see `rtl-patterns.md` (FSM-sequenced memory reads).

### 9. `a2c_raw_if`
Use `a2c_raw_if` only at a design boundary, to match external IP with a free-running data bus and no handshake. Prefer `a2c_rdy_vld_if` or another handshaked interface everywhere else.
*   Sample `data` on the clock. Do not add backpressure to this interface.
*   Convert to `a2c_rdy_vld_if` at the first internal stage.

```systemverilog
`DFF_INST(videoSt, sampledData)
assign n_sampledData = csiVideoIn.data;
```

### 10. AXI
Drive the channel signals directly. `rdata` is the interface's `data_t`, and `bresp` is on `a2c_axi_write_if` only. No output of an AXI port depends combinationally on one of its inputs, so register `arready`, `awready`, `wready` and the response valids (AMBA AXI4, IHI 0022 section A3.2).

```systemverilog
assign axiRd.arvalid = startRead;
assign axiRd.araddr  = targetAddr;
// address accepted in a cycle where axiRd.arvalid && axiRd.arready
```

### 11. `a2c_ahb_if`
AHB-Lite between one manager (`.src`) and one subordinate (`.dst`). It is an address bus, so it can feed a generated `apbDecode` router and be a block's register bus (`design-register-decode` section 12).
*   The subordinate drives `hreadyout`. `hready` is the bus's ready, which the subordinate samples. With one manager and one subordinate the manager drives `hready` from `hreadyout`.
*   An address phase starts a transfer at a clock edge where `hsel`, `hready` and `htrans[1]` are high. `htrans[1]` is high for NONSEQ and SEQ.
*   The subordinate holds `hreadyout` low for wait states and drives `hrdata` in the cycle it raises `hreadyout`. `hresp` is OKAY in wait states. For an ERROR it is high in both ERROR cycles, from the first, where `hreadyout` is still low. The manager holds the next address phase and `hwdata` while `hready` is low.
*   `hresp` is one bit, high for ERROR. An ERROR response takes two cycles, the first with `hreadyout` low.
*   No SV package ships the `AHBTRANS_*` and `AHBBURST_*` names. To compare `htrans` or `hburst` by name, a project restates them in its own YAML types, for example an `ahbStd.yaml` with the same names and encodings.

```systemverilog
assign xferStart = ahbIn.hsel && ahbIn.hready && ahbIn.htrans[1];
```

The manager makes the point-to-point tie, and a subordinate IP connects its pins one to one:

```systemverilog
// manager
assign ahbOut.hready = ahbOut.hreadyout;   // one subordinate, so HREADY is its HREADYOUT
// subordinate IP
.HREADYOUT (ahbIn.hreadyout),
.HREADY    (ahbIn.hready),
```
