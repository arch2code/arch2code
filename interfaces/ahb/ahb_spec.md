# ahb interface

`ahb` carries AMBA AHB-Lite transfers on a point-to-point link from one manager, the `src` end, to one subordinate, the `dst` end. The address phase of one transfer overlaps the data phase of the one before, so with no wait states the bus moves one transfer per clock. It carries SINGLE, INCR and fixed-length INCR and WRAP bursts, BUSY cycles inside a burst, a two-cycle ERROR response and locked sequences. It is an address bus, so it can feed a generated `apbDecode` router and be a block's register bus. Choose it to connect AHB-Lite IP, or for a register or memory bus that must move a transfer per clock. Choose `apb` when one transfer every 2 clocks is enough, and `axi_read` and `axi_write` when transfers must be outstanding out of order by ID or reads and writes must run in parallel.

## Signals

| Signal | Driven by | Type or width | Meaning |
| :--- | :--- | :--- | :--- |
| `haddr` | src | `addr_t` | Byte address of the address phase |
| `hsel` | src | 1 | Selects the subordinate. The src end is the manager with its decoder, so it drives `hsel` |
| `htrans` | src | `_ahbTransT`, 2 bits | IDLE 0, BUSY 1, NONSEQ 2, SEQ 3 |
| `hwrite` | src | 1 | 1 for a write, 0 for a read |
| `hsize` | src | `_ahbSizeT`, 3 bits | Bytes in the transfer as log2: 0 is 1 byte, 2 is 4 bytes |
| `hburst` | src | `_ahbBurstT`, 3 bits | SINGLE, INCR, WRAP4, INCR4, WRAP8, INCR8, WRAP16, INCR16 |
| `hprot` | src | `_ahbProtT`, 4 bits | Bit 0 data or opcode, bit 1 privileged, bit 2 bufferable, bit 3 cacheable |
| `hmastlock` | src | 1 | The transfer is part of a locked sequence |
| `hwdata` | src | `data_t` | Write data, driven in the write's data phase |
| `hready` | src | 1 | The bus's ready, which the subordinate samples. On this point-to-point link the manager drives it from `hreadyout`, and `ahb_src_bfm` fails the run at a rising edge where they differ |
| `hreadyout` | dst | 1 | Low for a wait state; high ends the data phase |
| `hrdata` | dst | `data_t` | Read data, valid in the last clock of a read's data phase |
| `hresp` | dst | 1 | 1 for ERROR, 0 for OKAY |

`ahb_types.yaml` declares the four `_ahb*` types, and `common/systemc/ahbCommon.h` mirrors them for C++.

`ahb_if.sv` declares two modports:

- `src`: outputs `haddr`, `hsel`, `htrans`, `hwrite`, `hsize`, `hburst`, `hprot`, `hmastlock`, `hwdata`, `hready`; inputs `hreadyout`, `hrdata`, `hresp`.
- `dst`: the same signals with the directions reversed.

## Block diagram

```mermaid
flowchart LR
    src[Manager src] -->|haddr hsel htrans hwrite hsize hburst hprot hmastlock| dst[Subordinate dst]
    src -->|hwdata| dst
    src -->|hready| dst
    dst -->|hreadyout hrdata hresp| src
```

## Protocol

1. A transfer's address phase is taken at a rising edge where `hsel` and `hready` are high and `htrans` is NONSEQ or SEQ. IDLE and BUSY carry no transfer and get a zero-wait OKAY.
2. The clock after that edge is the transfer's data phase. It ends at the first rising edge where `hreadyout` is high. The same edge takes the next address phase, so phases overlap.
3. The subordinate holds `hreadyout` low for a wait state. The manager holds the pending address phase and `hwdata` through every wait state.
4. A read's `hrdata` and every transfer's `hresp` are valid in the last clock of its data phase.
5. An ERROR takes two cycles. In the first `hresp` is high and `hreadyout` low. In the second both are high. The manager may cancel the next transfer by driving IDLE in the second cycle.
6. A burst starts with NONSEQ. Its other beats are SEQ with the same control. BUSY may come between beats of any burst except SINGLE. No burst crosses a 1 KB boundary.
7. `hsize` is no wider than the bus, and `haddr` is aligned to it.
8. `hmastlock` holds through a locked sequence. IHI 0033 recommends an IDLE after a locked sequence. The a2c rule is stricter: `ahb_dst_bfm` always drives one IDLE with `hmastlock` low between two locked sequences, and the bench's RTL manager does the same.

`ahb_testplan.md` requirements H1 to H5 give the source of each rule, ARM IHI 0033. In the diagrams below `addr` marks the edge that takes an address phase and `data` the edge that ends a data phase. `hready` follows `hreadyout`.

A single read with no wait state:

```text
cycle      0     1     2     3     4
clk        /--\__/--\__/--\__/--\__/--\__/
hsel       ______/-----\_________________
htrans     IDLE==XNSEQ=XIDLE=============
haddr      ......XA0===X.................
hwrite     ______________________________
hreadyout  ------------------------------
hready     ------------------------------
hrdata     ............XR0===X...........
hresp      ______________________________
addr                   ^
data                         ^
```

Back-to-back writes, one per clock:

```text
cycle      0     1     2     3     4     5     6
clk        /--\__/--\__/--\__/--\__/--\__/--\__/--\__/
hsel       ______/-----------------\_________________
htrans     IDLE==XNSEQ=============XIDLE=============
haddr      ......XA0===XA1===XA2===X.................
hwrite     ______/-----------------\_________________
hwdata     ............XD0===XD1===XD2===X...........
hreadyout  ------------------------------------------
hready     ------------------------------------------
hresp      __________________________________________
addr                   ^     ^     ^
data                         ^     ^     ^
```

A read with two wait states. The next address phase waits on the pins until the wait states end:

```text
cycle      0     1     2     3     4     5     6
clk        /--\__/--\__/--\__/--\__/--\__/--\__/--\__/
hsel       ______/-----------------------\___________
htrans     IDLE==XNSEQ===================XIDLE=======
haddr      ......XA0===XA1===============X...........
hwrite     __________________________________________
hreadyout  ------------\___________/-----------------
hready     ------------\___________/-----------------
hrdata     ........................XR0===XR1===X.....
hresp      __________________________________________
addr                   ^                 ^
data                                     ^     ^
```

An INCR4 write burst with one BUSY cycle. BUSY carries the next beat's address and is not a transfer:

```text
cycle      0     1     2     3     4     5     6     7
clk        /--\__/--\__/--\__/--\__/--\__/--\__/--\__/--\__/
hsel       ______/-----------------------------\___________
htrans     IDLE==XNSEQ=XSEQ==XBUSY=XSEQ========XIDLE=======
hburst     ......XINCR4========================X...........
haddr      ......XA0===XA4===XA8=========XAC===X...........
hwrite     ______/-----------------------------\___________
hwdata     ............XD0===XD1===X.....XD2===XD3===X.....
hreadyout  ------------------------------------------------
hready     ------------------------------------------------
hresp      ________________________________________________
addr                   ^     ^           ^     ^
data                         ^     ^           ^     ^
```

A two-cycle ERROR on a read. The manager does not cancel the next transfer, which `ahb_dst_bfm` and the UVM master never do:

```text
cycle      0     1     2     3     4     5     6
clk        /--\__/--\__/--\__/--\__/--\__/--\__/--\__/
hsel       ______/-----------------\_________________
htrans     IDLE==XNSEQ=============XIDLE=============
haddr      ......XA0===XA1=========X.................
hwrite     __________________________________________
hreadyout  ------------\_____/-----------------------
hready     ------------\_____/-----------------------
hresp      ____________/-----------\_________________
hrdata     ........................XR1===X...........
addr                   ^           ^
data                               ^     ^
```

## Declaring it in YAML

`ahb_if.yaml` declares two required parameters, both `datatype: struct`:

- `addr_t`, the structure that types `haddr`.
- `data_t`, the structure that types `hwdata` and `hrdata`.

The control signals take the `_ahb*` types from `ahb_types.yaml`, which the definition brings with it. A real `interfaces:` entry, from `examples/ahbDecode/arch/yaml/ahbDecode.yaml`:

```yaml
interfaces:
  ahbReg:
    desc: "CPU access to the registers in the design"
    interfaceType: ahb
    structures:
      - {structure: ahbRegAddrSt, structureType: addr_t}
      - {structure: ahbRegDataSt, structureType: data_t}
```

Its `connections:` row and the connection map into the router:

```yaml
connections:
  - {interface: ahbReg, src: uCPU, dst: uAhbSoc}

connectionMaps:
  - {interface: ahbReg, block: ahbSoc, direction: dst, instance: uRouter, instancePort: ahbReg}
```

Per-type options:

- Register bus. The definition sets `addressBus: true` and `svRegBusFrontEnd: ahb`. In `ahbDecode` the router `ahbRouter` names `ahbReg` as its `upstreamPort` and `registerDecoderPort`. [`design-register-decode`](../../rules/skills/design-register-decode.md) covers the decode hierarchy.
- Backpressure. `backpressure: { default: true, overridable: false }`. `make db` rejects a `backpressure:` key on an `ahb` interface or port.
- Multicycle. The type lists no `multicycle_types`, so `make db` warns on a `multiCycleMode` and ignores it, because generation passes none to its channel. A burst is a sequence of single-transfer calls, described below.

## SystemC model API

The src port is `ahb_out<A, D>` and the dst port `ahb_in<A, D>`. `ahbAddrSt<A>` carries `haddr`, `htrans`, `hwrite`, `hsize`, `hburst` and `hprot`. `ahbRespSt<D>` carries `hrdata` and `hresp`, where `hresp` true is ERROR. The address and the response each run on a sub-channel, so a manager that sends addresses from one thread and takes responses from another overlaps the address of transfer N+1 with the data phase of transfer N.

Manager side, `ahb_out`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `sendAddr(addr, data)` | the subordinate takes the address phase | `data` is the write data, ignored on a read. `htrans` must be NONSEQ or SEQ |
| `receiveResp(resp)` | the oldest transfer's data phase ends | Call once per transfer, in address order |
| `hmastLock()` | does not block | Transfers sent from now on are locked. `hmastlock` rises with the first of them |
| `hmastUnlock()` | does not block | Ends the locked sequence once the subordinate has taken every transfer sent before the call |
| `request(isWrite, addr, data)` | the response arrives | Register-bus call: one SINGLE NONSEQ of a whole data word with HPROT `0b0011`. A write waits for its response too, unlike a posted `apb` write |
| `requestWithResponse(isWrite, addr, data)` | the response arrives | As `request()`, and returns true on ERROR |

Subordinate side, `ahb_in`:

| Call | Blocks until | Notes |
| :--- | :--- | :--- |
| `receiveAddr(addr, data)` | an address phase is pending | `data` is the write data on a write |
| `receiveAddr(addr, data, hmastlock)` | as above | Also returns the transfer's `hmastlock` |
| `sendResp(resp)` | the manager's side takes it | Completes the oldest transfer |
| `hmastLocked()`, `hmastUnlockEvent()` | | The lock level now, and the event at its release. Test the level before waiting on the event |
| `reqReceive(isWrite, addr, data)`, `complete(data, error)` | as `receiveAddr()`, `sendResp()` | Register-bus calls. `complete()` is required for every request. `reqReceive()` stops the run on a transfer narrower than the data word |
| `isActive()`, `isNotActive()`, `setExternalEvent(ev)` | | Reflect the address sub-channel |

A burst is one `sendAddr()` per beat: a NONSEQ, then SEQ beats with the same `hburst`. The manager in `verif/bfmBench/model/ahbLanes.h` sends from one thread and takes responses in another:

```cpp
if (locked) {
    out_->hmastLock();
}
for (unsigned i = 0; i < len; i++) {
    // ... fill a from the burst script
    out_->sendAddr(a, d);
}
if (locked) {
    out_->hmastUnlock();
}
```

```cpp
ahbRespSt<DATA> r;
out_->receiveResp(r);
```

A register-bus manager, from `examples/ahbDecode/model/cpu.cppm`:

```cpp
const bool error = ahbReg->requestWithResponse(false, addr, data);
```

```mermaid
sequenceDiagram
    participant M as Model manager
    participant C as ahb channel
    participant B as ahb_dst_bfm
    participant P as Pins
    M->>C: sendAddr
    C->>B: offered transfer
    B->>P: address phase NONSEQ
    P->>B: hreadyout high at last sample point
    B->>C: takes address
    C->>M: sendAddr returns
    P->>P: edge takes address phase
    P->>B: hreadyout high at last sample point of data phase
    B->>C: response hrdata hresp
    C->>M: receiveResp returns
```

Timing class: `elastic`. Backpressure: on and not overridable. `--delay` delays the manager's `sendAddr()`, which `ahb_dst_bfm` shows on the pins as IDLE, or BUSY inside a burst. Behind `ahb_dst_bfm` it never delays a response, because an AHB manager cannot stall one, so the response sub-channel logs `setTimed(...) ignored: the RTL completes before this call`. Between two models both sub-channels take the delay. Behind `ahb_src_bfm` the delay runs twice, in the BFM's own `sendAddr()` on the channel and in the subordinate's `sendResp()`, and the pins show both as wait states.

The BFMs time each transfer this way:

- `ahb_dst_bfm` completes `sendAddr()` and reads `hrdata` and `hresp` at the last sample point, one time-resolution step before the falling edge, of the clock whose closing edge takes the address phase or ends the data phase with `hreadyout` high. This is later than the first sample point the other dst BFMs use. By the owner's timing ruling the ahb BFMs stay at the last sample point ([test plan, Departures from the proposal](ahb_testplan.md#departures-from-the-proposal), G18).
- Behind `ahb_dst_bfm` the manager must have called `receiveResp()` by the end of the time step of the sample point that ended the data phase. While it has a `sendAddr()` the HDL has not taken, the deadline moves to the end of the time step in which the HDL takes it. A manager whose response thread is always waiting meets this. One that collects responses later fails the run with `SystemC was not waiting for a response when the HDL ended the data phase`.
- `ahb_src_bfm` hands a read to the model at the edge that takes its address phase, and a write at the last sample point of its first data-phase clock, with `hwdata` read there. For a read `hreadyout` falls one step after the edge unless the model has answered by then. For a write it falls one step after the edge and rises as the model answers at the last sample point. Either way a model that answers in zero time gives zero wait states.

[SYSTEMC_API_USER_REFERENCE section 4.14](../../SYSTEMC_API_USER_REFERENCE.md) and [SIMULATOR_INTEGRATION section 9.11](../../specs/SIMULATOR_INTEGRATION.md) give the full pin behaviour.

## RTL usage

Modports: `ahb_if.src` on the manager, `ahb_if.dst` on the subordinate. No SV package ships the `AHBTRANS_*` and `AHBBURST_*` names. Compare `htrans[1]` for NONSEQ or SEQ, or restate the encodings in project YAML ([`rtl-interfaces`](../../rules/skills/rtl-interfaces.md) section 11).

A subordinate, trimmed from `ahbRcvLane` in `verif/bfmBench/rtl/ahbLanes.sv`. `dpVld` and `errPhase` are flops that track the data phase, `dpErr` is the top bit of the data phase's flopped address, which marks the ERROR range, and `allowedNow` is the stall pattern:

```systemverilog
always_comb begin
    hresp    = 1'b0;
    hrdata   = '0;
    readyNow = 1'b1;
    if (dpVld && dpErr) begin
        readyNow = errPhase;              // ERROR: first cycle low, second high
        hresp    = errPhase || allowedNow;
    end else if (dpVld) begin
        readyNow = allowedNow;
        hrdata   = dpWrite ? '0 : mem[word];
    end
    hreadyout = readyNow;
    take      = rst_n && hready && hsel && htrans[1];
end
```

A manager makes the point-to-point tie, from `ahbSndLane` in the same file:

```systemverilog
// HREADY follows HREADYOUT on a point-to-point link.
assign hready = hreadyout;
```

Rules:

- The manager drives `hready` from `hreadyout`.
- The manager holds the pending address phase, `hsel` included, and a write's `hwdata` through every wait state. During the second ERROR cycle it may change the pending phase to IDLE or drop `hsel`, which cancels the transfer.
- `hreadyout`, `hrdata` and `hresp` do not change between the falling edge and the next rising edge. Behind `ahb_dst_bfm` a change after the last sample point fails the run.
- `hreadyout`, `hrdata` and `hresp` must not depend combinationally on any input of another port.
- Bursts, sizes and alignment follow protocol rules 6 and 7. `ahb_src_bfm` checks none of them, so only RTL assertions or the UVM monitor see an RTL manager's break. `ahb_dst_bfm` stops the run with `ahb SEQ with no burst in progress` on a model manager's SEQ past a fixed-length burst's last beat or across 1 KB, and checks neither `hsize` nor alignment.

## Reset

- `ahb_dst_bfm` drives IDLE with `hsel`, `hmastlock`, `haddr`, `hwrite`, `hsize`, `hburst`, `hprot` and `hwdata` low from the timestep where reset asserts until the reset ends, as AMBA AHB-Lite (ARM IHI 0033) requires. A rising edge in reset abandons the transfer in its data phase, and the one in its address phase if its `sendAddr()` has completed or it is a SEQ. The model gets an ERROR response for each, with no response deadline. If the reset ends a burst with beats left, each SEQ the model sends after it, up to its next NONSEQ, also gets an ERROR. A NONSEQ still offered goes on the pins one step after the first rising edge out of reset.
- `ahb_src_bfm` drives `hreadyout` high and `hresp` and `hrdata` low from the timestep where reset asserts until the reset ends, the zero-wait OKAY an IDLE gets, also for a reset that asserts and releases between two rising edges. A reset abandons the transfer the model is serving: the model's call completes, and the HDL gets no response for it. A write whose `hwdata` the reset reaches first never goes to the model. The BFM releases a lock the RTL held, also through a locked IDLE, so `hmastUnlockEvent()` fires in reset. Out of reset it takes the first transfer the RTL raises and holds that data phase in wait states until the abandoned call returns.

`ahb_testplan.md` requirement H9, its "Reset probe" section and `unittest/test_ahb_reset_probe.py` cover these cases.

## Multicycle transfers

Not applicable: `ahb_if.yaml` lists no `multicycle_types`. An AHB burst is a sequence of single-transfer calls, as the SystemC section shows.

## Verification support

- UVM agent: yes, `ahb_uvm_pkg.sv`. The `A2C_SRC` role is `ahb_master_driver`, the AMBA 5 Manager. One item is one transfer, a burst is a NONSEQ item and its SEQ items, and the address and data phases are pipelined, so a sequence extends `ahb_base_seq` to receive responses. The `A2C_DST` role is `ahb_slave_driver`, the Subordinate, memory-backed with knobs `max_wait` and `error_ranges`, and no sequencer. In paired mode `ahb_comparator` compares the address phase, `hwdata` on a write, `hresp`, and `hrdata` on a read answered OKAY.
- X/Z checker: `ahb_xcheck`. It always checks `hsel`, `htrans`, `hready`, `hreadyout` and `hresp`, checks the address-phase signals while `hsel` is high and `htrans` is not IDLE, `hwdata` through a write's data phase, and `hrdata` in the last clock of a read answered OKAY.
- bfmBench: [test plan](ahb_testplan.md). Two lanes, 12-bit address with 32-bit data and 16-bit address with 64-bit data, cycling through ten burst shapes, two of them locked, and an ERROR range. Rows are under `/hdl_tests/ahb/` and `/model_tests/ahb/` in `verif/bfmBench/rundir/regr_bfmBench.json`.
- Topologies: T0 to T5, as the test plan's topology table lists.
- Unit tests: `unittest/test_ahb_bfm.py` and `unittest/test_ahb_reset_probe.py`.
- UVM loopback: `common/systemVerilog/uvm/loopback/ahb_lb_tests.svh`. The bfmBench has no `ahb` UVM row ([test plan, UVM rows](ahb_testplan.md#uvm-rows)).

## Limits and known issues

- A model manager cannot tell the ERROR `ahb_dst_bfm` gives an abandoned call from an ERROR the subordinate gave. [SYSTEMC_API_USER_REFERENCE section 4.14](../../SYSTEMC_API_USER_REFERENCE.md) and [test plan, BFM changes](ahb_testplan.md#bfm-changes).
- `ahb_dst_bfm` reads the response at the last sample point. A transfer with `hreadyout` high there is told OKAY when reset asserts after that point, even though a subordinate with a synchronous reset drops it on the reset edge. `unittest/test_bfm_handover.py` marks this `SAMPLE_RESET` case as an expected failure. [Test plan, BFM changes](ahb_testplan.md#bfm-changes).
- `ahb_src_bfm` checks none of burst length, 1 KB crossings, `hsize` or alignment, and `ahb_dst_bfm` checks neither `hsize` nor alignment. `ahb_dst_bfm` asserts `ahb SEQ with no burst in progress` on a SEQ past a fixed-length burst's last beat. It ends an INCR at 1 KB and asserts the same on the SEQ after it, so a model manager cannot put a SEQ across 1 KB on the pins. [Test plan, Departures from the proposal](ahb_testplan.md#departures-from-the-proposal).
- `reqReceive()` stops the run on a transfer narrower than the data word, while the generated RTL handler drops a sub-word write and serves a sub-word read as a word. A firmware test with byte accesses therefore runs against the RTL only ([SYSTEMC_API_USER_REFERENCE section 4.14](../../SYSTEMC_API_USER_REFERENCE.md)).
- The UVM agent has no `ahb_reg_adapter`, so `make db` rejects a `hasUvm` block whose register model's bus is an `ahb` port (`pysrc/processYaml.py`, the `_reg_adapter` check).
- The UVM slave serves whole bytes only and stops in `build_phase` with `A2C_CFG` for a `data_t` that is not a whole number of bytes.
- Neither `ahb_dst_bfm` nor the UVM master cancels the rest of a burst after an ERROR. The UVM monitor accepts a cancel from a design.
