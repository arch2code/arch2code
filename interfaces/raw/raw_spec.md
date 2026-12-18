# raw interface

`raw` carries a free-running data bus: one word of type `data_t` that the source drives on every clock and the destination samples at every rising edge. The pins have no valid, ready or acknowledge, so any validity has to live inside the payload. In SystemC the same port is a blocking rendezvous: `write()` waits until the reader takes the word, and `read()` waits for one. That rendezvous is not on the wire. `raw` is a last resort, for a design boundary to legacy or external IP that has exactly this pinout. Between arch2code blocks, use `rdy_vld`, `push_ack`, `pop_ack` or `axi4_stream` instead, and convert a `raw` input to `rdy_vld` at the first internal stage. `status` has the same wire shape, but it carries a level that the reader samples, with a non-blocking `write()`.

## Signals

| Signal | Driven by | Type or width | Meaning |
| --- | --- | --- | --- |
| `data` | src | `data_t` | The word for this clock. |

Modports, from [a2c_raw_if.sv](a2c_raw_if.sv):

- `src`: output `data`.
- `dst`: input `data`.

## Block diagram

```mermaid
flowchart LR
    src[src block] -- data --> dst[dst block]
```

## Protocol

1. The source drives `data` on every clock.
2. Every rising edge samples one word. There is no idle state, so a word the source holds for two clocks is sampled twice.
3. Nothing on the pins marks a valid word or stalls the source. Any validity the IP needs is encoded in `data`.
4. In SystemC, `write(v)` blocks until the reader's `read()` takes `v`, and `read()` blocks until a word is written. A BFM maps this rendezvous onto the pins as rules 5 and 6 describe.
5. Behind `raw_src_bfm`, the model reader gets one word per rising edge, repeats included. An edge that passes while the previous word still waits for the reader loses its word.
6. Behind `raw_dst_bfm`, each word the model writes goes on the pins and holds until the next write. The BFM takes at most one word per clock, so each word is on the pins for at least one edge.

The `transfer` row marks the edges that sample a word. The `SystemC reads` row is what a model reader behind `raw_src_bfm` gets.

One word per clock:

```text
edge              0     1     2     3     4     5
clk               /--\__/--\__/--\__/--\__/--\__/
data (src)        X A   X B   X C   X D   X E
transfer                ^     ^     ^     ^     ^
SystemC reads           A     B     C     D     E
```

A word held for two clocks is sampled twice:

```text
edge              0     1     2     3     4     5
clk               /--\__/--\__/--\__/--\__/--\__/
data (src)        X A   X B         X C   X D
transfer                ^     ^     ^     ^     ^
SystemC reads           A     B     B     C     D
```

The RTL side has no stall. A SystemC reader that has not taken B by edge 3 loses that edge's word, C. `raw_src_bfm` counts the lost edge in a warning and the run passes:

```text
edge              0     1     2     3     4     5
clk               /--\__/--\__/--\__/--\__/--\__/
data (src)        X A   X B   X C   X D   X E
transfer                ^     ^     ^     ^     ^
SystemC reads           A     B     (lost)D     E
```

`raw` has no bursts and no error response.

## Declaring it in YAML

`raw` has one parameter, `data_t`, a `struct`. An `interfaces:` entry from [verif/bfmBench/yaml/raw.yaml](../../verif/bfmBench/yaml/raw.yaml):

```yaml
interfaces:
    rwPay37If:
        interfaceType: raw
        desc: "Lane A, 37-bit word"
        structures:
            - { structure: pay37St, structureType: data_t }
```

And a `connections:` row from the same file:

```yaml
connections:
    - { interface: rwPay37If,  src: uSnd, srcport: outA, dst: uRcv, dstport: inA, interfaceName: sndRcvA }
```

Per-type options: none. `raw` is `timing: fixed`, so it takes no `backpressure:` key, and `make db` rejects one. Confirm with the design's owner before you propose `raw` ([systemc-interfaces](../../rules/skills/systemc-interfaces.md), "`raw`").

## SystemC model API

The src port is `raw_out<T>` and the dst port is `raw_in<T>` ([raw_channel.h](raw_channel.h)). The channel takes one writer and one reader.

Src side:

| Call | Blocks until | Notes |
| --- | --- | --- |
| `write(v)` | the reader takes `v` | An optional second argument is the lock key a Tandem run uses. Two threads writing one port at once is an assertion. |

Dst side:

| Call | Blocks until | Notes |
| --- | --- | --- |
| `read(v)`, `read()` | a word is written | Takes the word and releases the writer. |
| `setExternalEvent(&ev)` | never | Replaces the reader's event. `write()` still waits on the channel's own event. There is no `isActive()`. |

From [verif/bfmBench/model/levelLanes.h](../../verif/bfmBench/model/levelLanes.h), which drives both `status` and `raw` lanes:

```cpp
        out->write(v);
```

```cpp
        T v;
        in->read(v);
```

One word from the RTL to a model reader:

```mermaid
sequenceDiagram
    participant P as pins
    participant B as raw_src_bfm
    participant C as raw_channel
    participant M as model thread
    P->>B: rising edge samples data
    B->>C: write word
    C-->>M: read returns word
    C-->>B: write returns
    B->>B: wait for the next rising edge
```

Timing class: fixed. The channel ignores `setTimed`, so `--delay` never delays it, and a delay run logs `setTimed(...) ignored: fixed timing` once for the channel. `raw` has no backpressure.

## RTL usage

The modports are `a2c_raw_if.src` and `a2c_raw_if.dst`. The bench lanes in [verif/bfmBench/rtl/rawSnd.sv](../../verif/bfmBench/rtl/rawSnd.sv) and [rawRcv.sv](../../verif/bfmBench/rtl/rawRcv.sv) connect the port's `data` straight to a lane, a source:

```systemverilog
    levelSndLane #(`BENCH_NAME(BENCH) .STREAM(RW_LANE_A), .W($bits(pay37St)), .FAULTS(1'b1), .RESET_FAULT(1'b1)) uLaneA (
        .data(outA.data), .cyc, .finished(finished[RW_LANE_A]), .pass(pass[RW_LANE_A]), .clk, .rst_n);
```

And a destination:

```systemverilog
    levelRcvLane #(`BENCH_NAME(BENCH) .STREAM(RW_LANE_A), .W($bits(pay37St))) uLaneA (
        .data(inA.data), .cyc, .finished(finished[RW_LANE_A]), .pass(pass[RW_LANE_A]), .clk, .rst_n);
```

Rules:

- The source drives `data` on every clock. The X/Z checker fails a run on an X or Z `data` on any clock once reset has been asserted and released.
- The destination samples `data` on the clock. Do not add backpressure to this interface.
- Convert to `a2c_rdy_vld_if` at the first internal stage ([rtl-interfaces](../../rules/skills/rtl-interfaces.md), section 9).

## Reset

The protocol has no reset behaviour of its own.

- `raw_src_bfm` samples every rising edge, in reset too.
- `raw_dst_bfm` drives each word as SystemC writes it, in reset too.
- Neither BFM holds a transfer across an edge on the RTL side. A word SystemC has not taken when reset asserts is still delivered after the reset. The words of the edges that pass in the meantime are lost, as rule 5 allows. The [test plan](raw_testplan.md) ("Reset probe") records that no reset case applies.

## Multicycle transfers

Not applicable: `multicycle_types` is empty in [raw_if.yaml](raw_if.yaml).

## Verification support

- UVM agent: yes, with limited support ([raw_uvm_pkg.sv](raw_uvm_pkg.sv)). The `A2C_SRC` driver drives 0 until reset releases, then puts one item from `sqr` on `data` per clock, and holds the last word on a clock with no item. The `A2C_DST` role drives nothing. The monitor writes every word it samples out of reset and logs each at `UVM_HIGH`. Against the RTL DUT the agent sees every clock. Against the model DUT it is best effort, because the model can drop or repeat a word. In paired mode nothing is compared, and an `A2C_DST` agent reports `A2C_UNCOMPARED` at `end_of_elaboration_phase`.
- X/Z checker: [raw_xcheck.sv](raw_xcheck.sv) checks `data` on every clock.
- BFM bench: [raw test plan](raw_testplan.md), rows RW1 to RW4, G15 and G17, on `verif/bfmBench` under `/hdl_tests/raw/` and `/model_tests/raw/`. The lanes are the `status` bench's lanes.
- Topologies: T0, T1, T2 and T4. T3 and T5 need a relay, and `raw` has none. [rdy_vld_testplan.md](../rdy_vld/rdy_vld_testplan.md) defines the topologies.
- Loopback: [common/systemVerilog/uvm/loopback/raw_lb_tests.svh](../../common/systemVerilog/uvm/loopback/raw_lb_tests.svh).

## Limits and known issues

- A SystemC reader behind `raw_src_bfm` that falls behind loses words, and the run still passes. The BFM counts each lost edge, from the reader's first read on, and reports the first and the total through `bfmContractCheck`, built warn-only (W2, W3 and RW4 in the [test plan](raw_testplan.md)).
- The SystemC rendezvous is not on the wire, so a timed or Tandem run can order `raw` words differently from the RTL ([SYSTEMC_API_USER_REFERENCE.md](../../SYSTEMC_API_USER_REFERENCE.md), section 4.9).
- Without `setExternalEvent()`, one channel event signals both "word written" and "word taken", so each side gets a spurious wake-up per word. No word is lost, because `write()` checks that the word was taken ([raw_channel.h](raw_channel.h)).
- UVM against the model DUT is best effort, and paired mode compares nothing on a `raw` port ([raw_uvm_pkg.sv](raw_uvm_pkg.sv) header; [SIMULATOR_INTEGRATION.md](../../specs/SIMULATOR_INTEGRATION.md), section 9.12).
