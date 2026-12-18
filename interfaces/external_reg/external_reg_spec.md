# external_reg interface

`external_reg` joins a firmware register to the block that owns its storage. The source, normally the generated register handler, sends each firmware write as a one-clock strobe with the written value. The destination, the owner, takes the write on that edge, keeps the value, and drives the value firmware reads back on every clock. Neither side can stall the other. The owner may store, transform or refuse a write, and the read-back value is whatever it drives. Choose it through `regType: ext` on a register whose write starts something in the owner or whose value the owner computes, such as a command register. An `rw` register keeps its storage in the handler and reaches readers as `status`, and an `ro` register is a `status` value the owner drives. Neither tells the owner that firmware wrote. A command whose answer the requester waits for belongs on `req_ack` or `push_ack` between blocks, not on a register.

## Signals

| Signal | Driven by | Type or width | Meaning |
| --- | --- | --- | --- |
| `write` | src | `_extRegWriteT`, 2 bits | Non-zero for one clock per write. Any set bit is a write. |
| `wdata` | src | `data_t` | The written value. Valid only while `write` is non-zero. |
| `rdata` | dst | `data_t` | The value firmware reads back. Valid on every clock. |
| `pslverr` | dst | 1 bit | RTL only. High with `write` to refuse the write. The handler reads it only when `project.yaml` sets `fileGeneration.regBusErrorResponses`. |

`pslverr` is declared in [a2c_external_reg_if.sv](a2c_external_reg_if.sv) but not in [external_reg_if.yaml](external_reg_if.yaml), so it has no SystemC side and no boundary pin.

Modports, from [a2c_external_reg_if.sv](a2c_external_reg_if.sv):

- `src`: output `write`, `wdata`; input `rdata`, `pslverr`.
- `dst`: input `write`, `wdata`; output `rdata`, `pslverr`.

## Block diagram

```mermaid
flowchart LR
    src[register handler src] -- write --> dst[owning block dst]
    src -- wdata --> dst
    dst -- rdata --> src
    dst -- pslverr RTL only --> src
```

## Protocol

1. A write is one clock with `write` non-zero. `wdata` carries the value in that clock. The owner takes it at the closing rising edge.
2. Strobes may come on consecutive clocks. Each is one write.
3. The owner drives `rdata` on every clock. A registered owner shows a write's effect from the clock after its strobe, and firmware reads back what `rdata` shows.
4. The owner cannot stall a write. It has no ready signal.
5. The owner refuses a write by raising `pslverr` in the strobe's clock. Under `regBusErrorResponses` the handler then answers the bus write with an error. Without it, the handler ignores `pslverr`.
6. A read has no strobe. Firmware reading `rdata` has no effect on the owner, so an `ext` register cannot clear on read.

The generated handler drives `write` as `2'b01`, because an `ext` register is at most 32 bits wide and fits one bus word. Another source may set either bit.

One write. The owner shows W from the clock after the strobe:

```text
edge              0     1     2     3     4     5
clk               /--\__/--\__/--\__/--\__/--\__/
write (src)       X 00  X 01  X 00
wdata (src)       ======X W   X=================
rdata (dst)       X R0        X W
transfer                      ^
```

Writes on consecutive clocks:

```text
edge              0     1     2     3     4     5
clk               /--\__/--\__/--\__/--\__/--\__/
write (src)       X 00  X 01              X 00
wdata (src)       ======X W1  X W2  X W3  X=====
rdata (dst)       X R0        X W1  X W2  X W3
transfer                      ^     ^     ^
```

The owner has no stall, so the only wait is the source's idle clocks. `rdata` holds while no write comes:

```text
edge              0     1     2     3     4     5     6
clk               /--\__/--\__/--\__/--\__/--\__/--\__/
write (src)       X 00  X 01  X 00              X 01  X 00
wdata (src)       ======X W1  X=================X W2  X=====
rdata (dst)       X R0        X W1                    X W2
transfer                      ^                       ^
```

A refused write, RTL only, under `regBusErrorResponses`. The owner keeps R0:

```text
edge              0     1     2     3     4
clk               /--\__/--\__/--\__/--\__/
write (src)       X 00  X 01  X 00
wdata (src)       ======X BAD X===========
pslverr (dst)     ______/-----\___________
rdata (dst)       X R0
transfer                      ^
```

`external_reg` has no bursts.

## Declaring it in YAML

`external_reg` has one parameter, `data_t`, a `struct`. Firmware reaches it through a register, not an `interfaces:` entry. `make db` synthesizes the handler block (`<block>` plus `fileGeneration.regBlockNaming.blockSuffix`), its instance and the register bus to it, and connects the handler's `src` end to the owner ([design-register-decode](../../rules/skills/design-register-decode.md); [specs/spec-register-bus-distribution.md](../../specs/spec-register-bus-distribution.md), section 7). From [examples/ahbDecode/arch/yaml/ahbDecode.yaml](../../examples/ahbDecode/arch/yaml/ahbDecode.yaml):

```yaml
  - {register: cmdA,  regType: ext, block: leafA, structure: cmdRegSt,  desc: "ext register whose owner refuses a write of 0x0bad"}
```

A container that owns an `ext` register gives it to a child with a `registerConnections:` row, and the child gets an `a2c_external_reg_if.dst` port named after the register. From [examples/mixed/arch/yaml/mixed.yaml](../../examples/mixed/arch/yaml/mixed.yaml):

```yaml
  - {register: extArr, regType: ext, block: blockB, structure: dRegSt, count: REGARR_N, desc: An External register array}
...
  - {register: extArr, block: blockB, instance: uBlockD }
```

An `ext` element has one consumer, and an `ext` structure is at most 32 bits wide. `make db` rejects a wider one ([design-architecture](../../rules/skills/design-architecture.md), section 6).

Outside the register path an `external_reg` interface connects like any other. From [verif/bfmBench/yaml/externalReg.yaml](../../verif/bfmBench/yaml/externalReg.yaml), where `uSnd` plays the handler:

```yaml
interfaces:
    erReg37If:
        interfaceType: external_reg
        desc: "Lane A, 37-bit register"
        structures:
            - { structure: pay37St, structureType: data_t }
connections:
    - { interface: erReg37If,  src: uSnd, srcport: outA, dst: uRcv, dstport: inA, interfaceName: sndRcvA }
```

Per-type options:

- `fileGeneration.regBusErrorResponses: true` in `project.yaml` makes the handler return the owner's `pslverr` on an `ext` write ([design-register-decode](../../rules/skills/design-register-decode.md), section 7).
- `external_reg` is `timing: fixed`, so it takes no `backpressure:` key.

## SystemC model API

In a model, a block that uses its own `ext` register holds it as a `hwRegister` member and no `external_reg` channel exists. It refuses a write through `setWriteErrorHandler()`, as `leafA` does in [examples/ahbDecode/model/leafA.cppm](../../examples/ahbDecode/model/leafA.cppm). An `external_reg` channel exists where the register is forwarded to a child, or where an `interfaces:` entry declares one. The src port is `external_reg_out<T>` and the dst port is `external_reg_in<T>` ([external_reg_channel.h](external_reg_channel.h)). A channel that carries a register starts at the register's `defaultValue`.

Src side, normally the generated handler through `hwRegisterIf`:

| Call | Blocks until | Notes |
| --- | --- | --- |
| `reg_write_cmd(v)` | the owner calls `read()` again | A firmware write. It wakes the owner's `read()` and leaves the read-back value alone. A test that stands in for firmware uses it too. One write is open at a time. |
| `readNonBlocking()` | never | The read-back value the owner last published. After `reg_write_cmd()` returns, it is the owner's value for that write. |
| `write(v)` | never | Never wakes the owner's `read()`. Do not use it to drive the owner. |

Dst side, the owner:

| Call | Blocks until | Notes |
| --- | --- | --- |
| `read(v)` | a firmware write | Returns the written value. Calling `read()` again completes the write it returned last. |
| `update_mirror(v)` | never | Publishes the read-back value without waking `read()`. |
| `reg_write(v)` | never | Publishes the read-back value and also wakes `read()`. Do not use it from a thread that loops on `read()`. It asserts while a firmware write is open. |
| `readNonBlocking()` | never | The current read-back value. |
| `setExternalEvent(&ev)` | never | The event fires only on `write()`, never on a firmware write. There is no `isActive()`. |

The thread that waits in `read()` publishes the write's read-back value with `update_mirror()` before it calls `read()` again. Give each `external_reg` port its own thread, and never wait on another port, on firmware or on time between two `read()` calls, because firmware's write stays open until the thread is back in `read()` ([systemc-interfaces](../../rules/skills/systemc-interfaces.md), "`external_reg`"). From [examples/mixed/model/blockD.cppm](../../examples/mixed/model/blockD.cppm):

```cpp
    while (true) {
        dRegSt w;
        p->read(w);
        extWdata_[i] = w;
        publish();
```

`publish()` there calls `p->update_mirror(r)`. A firmware write from a model handler to an RTL owner:

```mermaid
sequenceDiagram
    participant H as register handler
    participant C as external_reg_channel
    participant B as external_reg_dst_bfm
    participant P as pins
    H->>C: reg_write_cmd v
    C-->>B: read returns v
    B->>P: write 01 and wdata v
    Note over P: the next rising edge takes the write
    B->>P: write 00 one step after the edge
    B->>B: wait for the offer point of that clock
    P->>B: rdata
    B->>C: update_mirror rdata
    B->>C: read again completes the write
    C-->>H: reg_write_cmd returns
```

Timing class: fixed. The channel ignores `setTimed`, so `--delay` never delays it, and a delay run logs `setTimed(...) ignored: fixed timing` once for the channel. `external_reg` has no backpressure.

## RTL usage

The modports are `a2c_external_reg_if.src`, which the generated handler takes, and `a2c_external_reg_if.dst`. A block that owns an `ext` register it uses itself has no port for it. The generator declares an `a2c_external_reg_if` instance inside the block and connects it to the handler, and the block drives `rdata` on it. An owner from [examples/ahbDecode/rtl/leafA.sv](../../examples/ahbDecode/rtl/leafA.sv), which refuses one value:

```systemverilog
    logic cmdRefused;
    assign cmdRefused = cmdA.wdata.value == 16'h0bad;
    assign cmdA.pslverr = cmdRefused;
    localparam cmdRegSt CMD_RESET = '{value: 16'h0c0d};
    `DFFR_INST(cmdRegSt, cmdReg, CMD_RESET)
    always_comb begin
        n_cmdReg = cmdReg;
        if (|cmdA.write && !cmdRefused) begin
            n_cmdReg = cmdA.wdata;
        end
    end
    assign cmdA.rdata = cmdReg;
```

A child owner with a `dst` port, from [examples/mixed/rtl/blockF.sv](../../examples/mixed/rtl/blockF.sv):

```systemverilog
    a2c_external_reg_if.dst extFArr,
...
dRegSt extFWdata;
`DFFEN(extFWdata, extFArr.wdata, |extFArr.write)
assign extFArr.rdata.d = extFWdata.d + sevenBitT'(fred);
```

The source side, as the generated handler in [examples/ahbDecode/rtl/leafARegs.sv](../../examples/ahbDecode/rtl/leafARegs.sv) drives it:

```systemverilog
                REG_LEAFA_CMDA : begin
                    cmdA.write = 1;
                    nxt_wr_slverr = cmdA.pslverr;
                    cmdA.wdata[15:0] = ahbReg.hwdata[15:0];
                end
```

Rules:

- Test `write` with `|write`. It is a 2-bit vector.
- Read `wdata` only while `write` is non-zero.
- Drive `rdata` on every clock, reset included. Registering it is the usual form, so firmware reads a write's effect one clock after the write. The X/Z checker checks `write` and `rdata` on every clock once reset has been asserted and released, and `wdata` while `write` is non-zero.
- `pslverr` may depend combinationally on `wdata`, as in `leafA`. The handler reads it only in the strobe's clock. [rtl-registers](../../rules/skills/rtl-registers.md), section 5, has the owner pattern for a command register.

## Reset

- `external_reg_src_bfm` drives `rdata` to 0 at each rising edge in reset and takes no strobe at an edge in reset. From the first edge out of reset it forwards every strobe and drives `rdata` from the owner's read-back value.
- `external_reg_dst_bfm` drives no strobe in reset. A `reg_write_cmd()` made in reset is strobed once reset releases. A write whose strobe is on the pins when reset asserts is lost, because its edge lands in reset, where the RTL takes no write ([SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md), section 9.11).
- `external_reg_dst_bfm` copies the RTL's `rdata` into the read-back value at each edge out of reset where it changes, and starts again after a reset.
- Row G9 of the [test plan](external_reg_testplan.md) covers both BFMs, in `unittest/test_external_reg_reset_probe.py` and `unittest/test_external_reg_dst_bfm.py`.

## Multicycle transfers

Not applicable: `multicycle_types` is empty in [external_reg_if.yaml](external_reg_if.yaml).

## Verification support

- UVM agent: yes, [external_reg_uvm_pkg.sv](external_reg_uvm_pkg.sv). The `A2C_SRC` driver sends each item as a one-clock strobe, `write` `2'b01` by default. The `A2C_DST` driver is a level responder: it holds `rdata` at `cfg.value`, default 0, and with `update_on_write`, default 1, loads each write's `wdata` into it, so `rdata` follows a write one clock later. It has no sequencer. The monitor writes each write to `ap`, and each `rdata` level, at reset release and on each change, to `rdata_ap`. In paired mode the `A2C_SRC` role's `model_cmp`, an `external_reg_comparator`, compares `rdata` under the status policy, and the `A2C_DST` role's compares the writes in order.
- X/Z checker: [external_reg_xcheck.sv](external_reg_xcheck.sv).
- BFM bench: [external_reg test plan](external_reg_testplan.md), rows ER1 to ER8, G6, G9, G15, G17 and S4, on `verif/bfmBench` under `/hdl_tests/external_reg/` and `/model_tests/external_reg/`. No UVM row is built yet ("UVM rows" in the plan).
- Topologies: T0, T1, T2 and T4. T3 and T5 need a relay, and `external_reg` has none. [rdy_vld_testplan.md](../rdy_vld/rdy_vld_testplan.md) defines the topologies.
- Loopback: [common/systemVerilog/uvm/loopback/external_reg_lb_tests.svh](../../common/systemVerilog/uvm/loopback/external_reg_lb_tests.svh).

## Limits and known issues

- `pslverr` is RTL only. It is not in [external_reg_if.yaml](external_reg_if.yaml), so the SystemC channel, the BFMs and the Verilated wrapper's boundary pins do not carry it. A model owner behind an `external_reg` channel cannot refuse a write, and an RTL owner behind a BFM cannot refuse a write from a model handler. In the model only a `hwRegister` owner refuses, through `setWriteErrorHandler()`.
- With `regBusErrorResponses: true`, `make db` rejects an `ext` `registerConnections` row into a `hasVl` block, because the Verilated wrapper and the BFMs carry no `pslverr` (arch2code#222).
- A model owner behind `external_reg_src_bfm` must complete each write in the time step of its strobe. If it waits, the BFM asserts `external_reg has fixed timing` and samples no strobe while it waits (E3 and ER8 in the [test plan](external_reg_testplan.md)).
- Against a model DUT, `rdata` trails a write by up to two clocks, where an RTL register's trails it by one. Paired mode therefore compares `rdata` only at stable points ([external_reg_uvm_pkg.sv](external_reg_uvm_pkg.sv) header; [SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md), section 9.12).
- There is no read strobe, so an `ext` register cannot clear on read ([SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md), section 9.12, "The quiescent-configuration rule").
