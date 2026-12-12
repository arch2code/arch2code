---
name: rtl-registers
description: Guide for the hand-written RTL behind a block's registers - driving ro registers, reading rw registers, implementing ext registers, the register clock domain, and wide-register access
---
# Skill: RTL registers

## Purpose
Write the RTL a routed leaf needs behind its registers. The generator writes the decoder and each block's register handler. You write only the logic that drives `ro` values, reads `rw` values and backs `ext` registers.

## References
*   `design-register-decode.md` owns the decode hierarchy: routers, routed leaves, `registerPorts:`, register clocks, memories on another clock, and what an unclaimed address reads (`32'hBADD_C0DE`).
*   `rtl-core.md` owns the flop macros and clock domains.

## Prerequisites
*   The registers and memories are defined in YAML (`design-architecture.md`).
*   A generated `addressBlock:` router serves the block (`design-register-decode.md`).

## Instructions

### 1. What is generated
*   **Router.** The `addressBlock:` block's RTL comes from the `regBusDecodeModule` template. The module is named after the router block.
*   **Register handler.** Each routed leaf gets a handler instance in its generated region. The handler module is named `<block>` plus the suffix in `project.yaml` `fileGeneration: regBlockNaming: blockSuffix`. The default is `_regs`, and the examples set `Regs` (`blockARegs`). Every access completes without PSLVERR unless the project sets `fileGeneration: regBusErrorResponses: true` (`design-register-decode.md` §7). The handler takes the leaf's `params:` and inherits the leaf instance's variant, so a parameterized leaf's handler module carries the same parameters as the leaf.
*   **Register ports.** The generated region declares one interface instance per register and binds it to the handler. Your RTL uses these instances by register name.

| `regType` | Interface instance | Your RTL |
| :--- | :--- | :--- |
| `ro` | `status_if` | drives `<reg>.data` |
| `rw` | `status_if` | reads `<reg>.data` |
| `wo`, `w1`, `wo1` | `status_if` | reads `<reg>.data`, as for `rw` |
| `ext` | `external_reg_if` | reads `<reg>.write` and `<reg>.wdata`, drives `<reg>.rdata`, and with `regBusErrorResponses` drives `<reg>.pslverr` |

The handler holds a `wo`, `w1` or `wo1` register in the same flops as an `rw` one. A read of `wo` or `wo1` returns 0. Every bit of a `w1` or `wo1` register is write-once. The handler keeps one written flag per field, Reserved fields such as `align` padding included, cleared by reset and set by the first write to the field's word, and a field whose flag is set keeps its value on later writes. A Reserved field that crosses a 32-bit word boundary has one flag per word. With no byte strobes a write covers every field in its word, so the flags of one word always change together; they are kept per field to match the SystemRDL `w1` and UVM `W1` and `WO1` behavior, and for byte strobes. The generators build a register of any other access type, such as `w1c`, as `ext` until they support it natively, so its RTL follows the `ext` row. `rc`, `rs`, `wrc` and `wrs` do not clear or set on read yet, because of the missing read strobe described next.

`external_reg_if` has no read strobe, so reading an `ext` register cannot trigger logic such as clear-on-read.

An array register (`count:` in YAML) is an interface array with one instance per element. The block that owns it declares `status_if #(.data_t(arrRegSt)) rwArr [REGARR_N]();`, and the handler takes it as the port `status_if.src rwArr [REGARR_N]`. A child that takes the whole array gets the port `status_if.dst rwArr [REGARR_N]`. A child that takes one element with `index:` gets a scalar `status_if.dst rwArr`, and the container binds it to `rwArr[k]`. `ext` arrays use `external_reg_if` the same way.

Index an interface array with a constant or a genvar only, never a variable. The index must be known at elaboration, so `rwArr[i]` with `i` a signal, or a plain loop variable in `always_comb`, is an error. Use a `for (genvar ...)` block. In `examples/apbDecode/rtl/blockA.sv`, `blockA` owns both arrays and derives `roArr` from `rwArr`:

```systemverilog
for (genvar gi = 0; gi < REGARR_N; gi++) begin : gen_roArr
    assign roArr[gi].data.d = rwArr[(gi + 1) % REGARR_N].data.d + u16T'(gi) + u16T'(ROARR_BIAS);
end
```

`(gi + 1) % REGARR_N` is a constant expression of the genvar, so it is a legal index.

To pick an element at run time, copy each element's data into an unpacked array of the register's structure in a genvar loop, then index that array with the signal. In `examples/mixed/rtl/blockF.sv`, which takes the whole `rwArr`, that would read:

```systemverilog
dRegSt rwArrData [REGARR_N];
for (genvar gi = 0; gi < REGARR_N; gi++) begin : gen_rwArrData
    assign rwArrData[gi] = rwArr[gi].data;
end

rwArrIdxT rwArrSel;   // driven by your logic
dRegSt    rwArrPick;
assign rwArrPick = rwArrData[rwArrSel];
```

`rwArrIdxT` stands for an index type you declare in YAML with `widthLog2minus1: REGARR_N`. The examples declare none. When the count is not a power of two, the block's logic keeps the index below the count.

Lint and synthesis support for interface-array ports varies by tool. Verilator lints and simulates the examples. Check your synthesis tool before you depend on an interface-array port at a block boundary. The VCS, Xcelium and Questa flows have no register-array coverage.

### 2. Register clock domain
The handler runs on the block's register clock and reset. For a top-down leaf, these are the leaf's synchronous input reset bound to the serving router's bus reset, and the clock that owns that reset. A `registerPorts:` row can name them instead. `design-register-decode.md` covers both.

*   Write flops that capture `<reg>.write` and `<reg>.wdata` on the register clock. If the register clock and reset are the block's `clk` and `rst_n`, use the bare macros. Otherwise use the `_DOM` form, for example `` `DFFR_INST_DOM(<regClock>, <regReset>, <type>, <name>, <rval>) ``.
*   The handler samples `ro` and `ext` read data on the register clock without synchronising it. If your logic for that data runs on another clock, the read crosses clock domains.

### 3. `ro` registers
Drive the whole structure or its fields:

```systemverilog
assign roA.data.busy     = busy;
assign roA.data.errorCnt = errorCnt;
```

### 4. `rw` registers
The handler holds the value. Read it as `<reg>.data` or `<reg>.data.<field>`:

```systemverilog
assign enable = ctrlReg.data.enable;
```

### 5. `ext` registers
The handler gives no storage. `<reg>.write` is nonzero for one cycle per firmware write, with `<reg>.wdata` holding the value. Drive `<reg>.rdata` with the value firmware reads back.

```systemverilog
localparam un0ExtRegSt EXTA_RESET = '{fa: 8'h61, fb: 16'h1234, fc: 8'h63};
`DFFR_INST(un0ExtRegSt, extAReg, EXTA_RESET)
always_comb begin
    n_extAReg = extAReg;
    if (|extA.write) begin
        n_extAReg = extA.wdata;
    end
end

assign extA.rdata = extAReg;
```

`un0ExtRegSt` is the register's YAML `structure:`. The generator writes it into the context package under the same name and declares `extA` as `external_reg_if #(.data_t(un0ExtRegSt))`. The reset value is yours to write, as `EXTA_RESET` is here. The handler applies `defaultValue:` to `rw` registers only.

Put side effects of the write, such as starting a command, in the same `if (|extA.write)` branch.

In a project that sets `fileGeneration: regBusErrorResponses: true`, the handler
returns `<reg>.pslverr` as PSLVERR for each write to the register, or as the
ERROR response on an AHB register bus. Drive it
combinationally, valid in the cycle `<reg>.write` is set. Drive it low if the
register never refuses a write. Without the option the handler never reads it,
so leave it undriven.

```systemverilog
assign extA.pslverr = (extA.wdata.fa == 8'hEE); // refuse this value
```

The model returns the same error from a handler set on the register, for
example `extA.setWriteErrorHandler([](uint64_t, uint32_t v) { return (v >> 24) == 0xEE; });`.

#### A register that starts a command
Take the command into a flop, run it, and report the result in an `ro` register (`design-register-decode.md` §1, "A register that starts a command"). Here `cmd` is an `ext` register of `cmdSt`, `rsp` is an `ro` register of `rspSt` with fields `busy`, `done` and `result`, and `doCmd` is a `req_ack_if.src` port to the block that carries out the command. `doCmd.rdata` and `rsp.result` are both `resultSt`. The example is for a project with `regBusErrorResponses`, so it drives `cmd.pslverr`:

```systemverilog
`DFF_INST(logic, busy)
`DFF_INST(logic, done)
`DFF_INST(cmdSt, cmdQ)
`DFF_INST(resultSt, resultQ)

always_comb begin
    n_busy    = busy;
    n_done    = done;
    n_cmdQ    = cmdQ;
    n_resultQ = resultQ;
    if (|cmd.write && !busy) begin
        // Take the command. The write completes in this access.
        n_busy = 1'b1;
        n_done = 1'b0;
        n_cmdQ = cmd.wdata;
    end else if (doCmd.req && doCmd.ack) begin
        // The answer came back. Report it.
        n_busy    = 1'b0;
        n_done    = 1'b1;
        n_resultQ = doCmd.rdata;
    end
end

assign doCmd.req   = busy;
assign doCmd.data  = cmdQ;
assign cmd.rdata   = cmdQ;
assign cmd.pslverr = busy;   // refuse a command while one is running
assign rsp.data    = '{busy: busy, done: done, result: resultQ};
```

`busy` falls at the handshake edge, so `doCmd.req` ends with the handshake. A write in the handshake clock still sees `busy` and is refused, and firmware that waits for done never writes then. `done` stays high until the next command write. Set the block's done interrupt cause in the same branch as the answer.

### 6. Unused memory ports
A block-side memory port your RTL does not use, such as the read port of a table only firmware touches, still needs driving. Tie it off after the generated region:

```systemverilog
assign tbl.enable     = 1'b0;
assign tbl.wr_en      = 1'b0;
assign tbl.addr       = '0;
assign tbl.write_data = '0;
```

### 7. Registers wider than 32 bits
*   The register bus is 32 bits wide, so a wider register spans consecutive words: bits `[31:0]` at offset `+0`, bits `[63:32]` at `+4`, and so on.
*   Each word write to an `rw` register takes effect on its own. After a write to `+0` the register holds the new low word next to the old high word.
*   A memory row behaves differently. The handler stages the lower words and writes the whole row to the memory when firmware writes the row's highest word.
*   An `ext` register is at most the bus width, and `make db` rejects a wider one. Firmware writes it in one access, so its owner sees one `write` carrying the whole value. Split wider external state into several `ext` registers.
*   An `rw` or `ro` register with a parameterizable structure spans the words of its widest variant in every variant. Words above the bound variant's width read 0 and drop writes.
*   Firmware that needs a consistent `rw` value writes the word that completes it last, usually the highest. To read a value that hardware changes, read the high word, the low word, then the high word again, and retry if the two high reads differ.
