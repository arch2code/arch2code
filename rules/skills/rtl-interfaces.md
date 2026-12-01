---
name: rtl-interfaces
description: Guide for using standard interface protocols (rdy_vld, push_ack, req_ack, pop_ack, notify_ack, status, external_reg, memory, apb, ahb, axi, axi4_stream, raw) in SystemVerilog RTL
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
| `rdy_vld_if` | Stream, non-blocking | `vld`, `data` from src; `rdy` from dst |
| `push_ack_if` | Push a transaction | `push`, `data` from src; `ack` from dst |
| `req_ack_if` | Request with response data | `req`, `data` from src; `ack`, `rdata` from dst |
| `pop_ack_if` | Pull data from dst | `pop` from src; `ack`, `rdata` from dst |
| `notify_ack_if` | Event with no data | `notify` from src; `ack` from dst |
| `status_if` | State level such as config or mode, never control | `data` |
| `external_reg_if` | Register owned outside the handler | `write`, `wdata` from src; `rdata` from dst |
| `memory_if` | Memory port | `addr`, `write_data`, `enable`, `wr_en` from src; `read_data` from dst |
| `apb_if` | Register bus | `psel`, `penable`, `pwrite`, `paddr`, `pwdata` from src; `pready`, `prdata`, `pslverr` from dst |
| `ahb_if` | AHB-Lite register bus | `hsel`, `haddr`, `htrans`, `hwrite`, `hsize`, `hwdata`, `hready` from src; `hreadyout`, `hresp`, `hrdata` from dst |
| `axi_read_if`, `axi_write_if` | AXI4 | standard AXI4 channel signals |
| `axi4_stream_if` | AXI4-Stream | `tvalid`, `tdata`, `tstrb`, `tkeep`, `tlast`, `tid`, `tdest`, `tuser`; `tready` from dst |
| `raw_if` | Last resort, no handshake | `data` |

The SV definitions are in `builder/base/interfaces/<name>/<name>_if.sv`.

### 3. `rdy_vld_if`
A transfer happens in a cycle where `vld && rdy`. The source must not wait for `rdy` before raising `vld`, and once `vld` is high it holds `vld` and `data` until the transfer completes; `rdy` may wait for `vld`. A FIFO whose `vld` follows its occupancy complies: it does not wait for `rdy` to offer what it holds. The same holds for `push` against `ack` on `push_ack_if`, and for `tvalid` against `tready` on `axi4_stream_if`, as AMBA requires. The UVM real-time checks read a clock with valid high and ready low as an offered beat the destination refused. A pass-through stage passes backpressure upstream:

```systemverilog
always_comb begin
    dataOut.vld  = dataIn.vld;
    dataOut.data = process(dataIn.data);
    dataIn.rdy   = dataOut.rdy;
end
```

Tie `dataIn.rdy = 1'b1` only when the block can accept every cycle.

### 4. `notify_ack_if`
The source raises `notify` and holds it until a cycle where `notify && ack`. The destination raises `ack` for one cycle per event, in the first `notify` cycle or any later one. `notify` still high in the cycle after that handshake is a new event.

`push_ack_if`, `pop_ack_if` and `req_ack_if` end the same way. `push`, `pop` or `req` still high in the cycle after the handshake is a new request. The destination raises `ack` once per request, so an `ack` it holds into that cycle completes the new request, and any `rdata` must belong to it.

### 5. `status_if`
`status_if` carries state, never control. A `status_if` port between two blocks is a warning sign. It usually means the design is not transactional. Check it against `design-architecture.md` before you use it. Drive only a value whose consumers need the current value, never every change, such as a mode, enable, lock or lifecycle state. Such a value may gate a decision. Never use it between blocks for busy, done, valid, grant, interrupt, count or toggle signals. The SystemC channel keeps only the latest value and RTL samples it at clock edges, so a change that does not hold across an edge is lost. A `.dst` side that keeps a `_prev` copy of `data` and compares to find edges is recovering events from a level. That is the sign the link needs `notify_ack_if`, `push_ack_if`, `pop_ack_if`, `req_ack_if` or `rdy_vld_if`. Two cases are fine, each with exactly one converting block. One is the block that receives an unclocked pin input at the design boundary, such as GPIO or an external pps, and turns its edges into transactions. The other is a level that only rises until reset, such as a fatal alert latched until reset, whose single rise one block turns into messages for every consumer. A clocked serial link such as SPI is not a pin level; in RTL it is pins, and between models it carries frames. A level that crosses the hardware/firmware edge, such as an interrupt line, may also be `status_if` when its owner also sends the level's value whenever no message is out and the value differs from the last one sent. `design-architecture.md`, section "`status` carries state, never control", gives the replacements.

`data` is a level, always valid. Read it combinationally on the `.dst` side and drive it on the `.src` side:

```systemverilog
`DFF_INST(logic, modeFlag)
always_comb begin
    n_modeFlag = (cfg.data.mode == ACTIVE);
end

assign status.data = computedResult;
```

`config` is a SystemVerilog keyword, so never name a port `config`.

### 6. `external_reg_if`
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

### 7. `memory_if`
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

The generator instantiates each memory the block declares, inside the generated region. It picks `memory_sp` or `memory_dp` from the port count. It adds `_2clk` when the two ports run on different clocks, and `_ext` for a `local: true` memory. Never hand-write a memory instance or its `memory_if` instances. To get a different memory, change the memory's `memoryType`, `regAccess`, `clock:` or `local:` in YAML.

A block that owns a memory drives the block-side `memory_if` instance the generated region declares, which is named after the memory. A child block that `memoryConnections` connects to its container's memory gets a `memory_if.src` port, and drives it the same way.

To read several addresses in sequence, see `rtl-patterns.md` (FSM-sequenced memory reads).

### 8. `raw_if`
Use `raw_if` only at a design boundary, to match external IP with a free-running data bus and no handshake. Prefer `rdy_vld_if` or another handshaked interface everywhere else.
*   Sample `data` on the clock. Do not add backpressure to this interface.
*   Convert to `rdy_vld_if` at the first internal stage.

```systemverilog
`DFF_INST(videoSt, sampledData)
assign n_sampledData = csiVideoIn.data;
```

### 9. AXI
Drive the channel signals directly. `rdata` is the interface's `data_t`, and `bresp` is on `axi_write_if` only.

```systemverilog
assign axiRd.arvalid = startRead;
assign axiRd.araddr  = targetAddr;
// address accepted in a cycle where axiRd.arvalid && axiRd.arready
```
