---
name: review-rtl
description: Checklist-driven review of SystemVerilog RTL for arch2code conventions, industry best practices, FUSA, and model-RTL conformity, with awareness of tandem mode's role in A2C Pro
---
# Skill: Review RTL

## Purpose
Review a hand-written SystemVerilog module for arch2code conventions, industry practice, functional safety (FUSA) and conformity with its SystemC model.

## References
*   `rtl-core.md` owns the rules this review checks: flop macros and clock domains, FSMs, naming, package imports and idioms. Judge against it, not against memory.
*   `rtl-interfaces.md`, `rtl-registers.md`, `rtl-patterns.md` and `systemc-to-rtl.md` cover interfaces, register ports, patterns and conversion.
*   `run-tandem.md` (A2C Pro) and `verify-cosimulation.md` cover tandem and co-simulation.

## How tandem changes the review (A2C Pro)
Tandem mode (A2C Pro) runs a leaf block's RTL and its SystemC model on the same stimulus and compares what each sends out. A mismatch on any interface except `status` fails the run. A `status` mismatch only warns unless the run sets `--tandemStatusFatal`. Tandem shows that model and RTL agree on that stimulus. It does not show either is correct, because a bug both share passes. Review with that in mind:

*   Treat the interface behaviour as the contract. Pipeline depth and internal signals matter only when they change it.
*   Do not ask for assertions on things tandem compares, such as "output value in range".

## Instructions

### 1. Arch2code conventions

*   **Generated regions.** Nothing between `// GENERATED_CODE_BEGIN` and `// GENERATED_CODE_END` is hand-edited.
*   **Flops.** Every flop uses a macro from the `rtl-core.md` table, in its bare, `_CLK` or `_DOM` form. `always_ff` is allowed only on a reset supplier's assertion path, and (A2C Pro) in a simulation-only `` `ifdef VERILATOR `` block that holds no flop and only calls `synch_lock_arb`. When the project rules set their own flop convention, check against that instead (`rtl-core.md` section 3). FAIL a file whose resettable flops mix that convention with the reset macros.
*   **Flop clock and reset.** Check each flop's domain:
    *   A bare macro is correct for the default clock, whatever its port is called. The generated region aliases `clk` and `rst_n` onto it. Do not flag a bare macro because the clock port is not named `clk`.
    *   A flop on any other clock uses `_DOM` with that clock and its own reset. PASS.
    *   `_CLK` resets on `rst_n`. It is correct only on a clock that shares `rst_n`, where that reset is safe to use. FAIL `_CLK` on a clock that has its own reset.
    *   A library instance on a non-default clock binds `.clk` and `.rst_n` explicitly. FAIL one that relies on `.*` there.
    *   Under a project flop convention, each raw flop uses the reset of its own clock.
    *   Check the cases in `rtl-core.md` where the aliases are missing or point elsewhere.
*   **FSMs.** The state is a flop macro, or a flop in the project's convention. Either the plain `case` form or the A2C Pro `fsmDefs.svh` macros with the YAML enum aliased as `statesT` passes. Several FSMs in one module are each scoped with `if (1) begin: gen_<fsm> ... end: gen_<fsm>`.
*   **Naming.** Do not flag names generated from YAML: modules, ports, instances, YAML types and constants. Hand-written names follow `rtl-core.md` and stay consistent within the module. Report naming as WARN.
*   **Types.** Declare with `logic`, never `reg`. A value that needs a type, such as a counter, tag, index, address or state, uses a generated package type from YAML, including a value internal to the module. A state field uses a YAML enum. The model takes the same type, so the two designs stay in sync (design kernel 11 in `design-architecture.md`). FAIL a local `typedef` or a raw `logic [N:0]` for such a value, and ask for the type in YAML. The one exception is the alias the A2C Pro FSM macros need, `typedef <yamlEnum> statesT;`, where `<yamlEnum>` is a YAML enum type (`rtl-core.md` section 5). A width derived from package types or constants is fine for an arithmetic intermediate whose model counterpart is native scratch, such as an accumulator.
*   **Parameterized types.** The generated region declares a parameterized block's parameterizable types inside the module, not in the package. Do not flag them as missing from the package or as local typedefs.
*   **Package imports.** FAIL any hand-written package import in a module. A package the generated region does not import comes through `--importPackages` on the `GENERATED_CODE_PARAM` line (`rtl-core.md`). Packages are per context, not per block, so `<block>_package` does not exist.
*   **`status_if` used for control.** FAIL a `status_if` port, or a project interface type built on the status channel, that tells another block when to act (design kernels 3, 6 and 9 in `design-architecture.md`). The model's channel keeps only the latest value and RTL samples it at clock edges, so a short change is lost and model and RTL can see different numbers of changes. Treat every other `status_if` port between two blocks as a warning sign too. Check which block changes it, when, and which blocks act on it. If it is not one of the cases `design-architecture.md` keeps, report a WARN and propose messages from the block that owns the value. If it is a kept case but its YAML has no comment naming the case, report a WARN and ask for the comment. A register's port needs no comment, because it is a register mirror. Look for:
    *   A `.dst` side that keeps a `_prev` copy of `data` and compares to find edges, then grants, blocks, starts or completes something.
    *   A toggle or sequence bit in a status struct.
    *   A `.src` value held for a minimum number of clocks, or kept sticky until the next operation, so the reader sees it.
    *   A busy, done, valid or count carried as a level, or a permission that a transaction grants, such as a key usable after delivery, which belongs in that transaction's ack.
    *   A custom interface type adopted because `status` lost a value.

    The fix is a transaction (`req_ack_if`, `notify_ack_if`, `push_ack_if`, `pop_ack_if` or `rdy_vld_if`). `design-architecture.md`, section "`status` carries state, never control", maps each case. Exempt a value where the consumer only needs the current value, never every change, such as configuration, mode, an enable, a lock, lifecycle state or a register mirror, even when it gates a decision. A transaction samples such a configuration level once, when the module accepts the transaction, and uses that sample until its reply, unless the level cannot change before the reply or travels in the request. FAIL logic that samples the level again later in the same transaction. A value that hardware changes on its own while requests are running is not exempt. Also exempt the one block that turns a level that only rises until reset, such as a fatal alert, or an unclocked pin input whose source the design does not contain, such as GPIO, into messages. A serial link such as SPI is not a pin level. Also exempt a level that crosses the hardware/firmware edge, such as an interrupt line, when its owner also sends the level's value whenever no message is out and the value differs from the last one sent. That section gives the conditions.
*   **Workarounds.** FAIL a flop added only so a simulation passes, such as an ack-hold or re-accept guard whose comment cites `--delay`, a BFM or Tandem (A2C Pro). Fix the BFM or the interface. A guard the protocol needs is not a workaround. When the receiver registers `ack` in the cycle after it takes `req`, `req` is still high in the ack cycle, so it takes `req && !ack`. A receiver that acks later holds a busy state from the take to the ack.
*   **Combinational paths through a port.** Check what each handshake output depends on in the same cycle.
    *   WARN an `ack` on `push_ack_if`, `notify_ack_if`, `req_ack_if` or `pop_ack_if` that depends combinationally on the request, such as `assign ack = push;` or `ack = push && !full`, and any `rdata` that comes with it. The contract allows it (`rtl-interfaces.md` section 4), but the path runs from the requester's logic through this block and back, and it lengthens with each block that passes it on. The fix is a registered `ack`: it rises the cycle after the request and drops for a cycle after each transfer, so the port moves one transfer every 2 clocks. A port that needs one transfer per clock back to back uses `rdy_vld_if`.
    *   FAIL a `push`, `notify`, `req` or `pop` that depends combinationally on its own port's `ack`. Against a same-cycle `ack` it closes a loop.
    *   FAIL a `rdy`, `tready` or `ack`, or the `rdata` of `req_ack_if` or `pop_ack_if`, that depends combinationally on another port's input, such as an arbiter whose `ack` on one port falls when another port's request rises. The pass-through below is the one exception. The BFMs complete a model's call at a sample point and report this as `HDL lowered ready` or `HDL changed read data` (`specs/SIMULATOR_INTEGRATION.md` section 9.11). The fix drives it from a flop, such as a registered grant, a busy flop or a queue on each input (`rtl-interfaces.md` section 5).
    *   FAIL any combinational path from an input to an output of an `axi_read_if` or `axi_write_if` port. AMBA AXI4 forbids it (IHI 0022, section A3.2).
    *   Do not flag a `rdy` or `tready` that passes downstream backpressure upstream, as the pass-through stage in `rtl-interfaces.md` section 3 does. AXI-Stream has no such rule.
*   **Shared state.** For each register, RAM or flop group, list the state machines that read or write it. Where two or more use it, with at least one of them writing, the state has one arbiter (**design-architecture**, design kernel 14). Each access asks for the grant and holds it until the access is complete. A write holds it until its new value has landed, which is often some clocks after the block takes the request, after a pipeline stage, a RAM write or a read-modify-write. A reader in those clocks sees the old value. FAIL shared state with no arbiter, including state guarded by special cases that each cover part of it, such as a RAM port priority, a stall in one state or a hold on a ready. FAIL an arbiter whose policy the specification does not state, and one that releases a write before its value has landed. No arbiter is needed for state that one state machine both writes and reads, or for a reader that takes the value only after the writer's completion message or handshake, such as a done or valid from the writer, because that orders the two. A register that firmware writes only while the block does not use it, such as before the command that starts the work, is ordered by that command and needs no arbiter. A register that firmware may write while a state machine of the block uses it is shared state. A firmware write to that state never blocks the register bus for long. Whether it waits for the grant or is queued to the arbiter is the designer's choice. State shared between blocks follows **design-architecture**, section "`status` carries state, never control". In A2C Pro, the RTL publishes each grant with `synch_lock_arb` and the model replays it (**review-model-tandem**, section 2).
*   **Competing requests.** Check every place two requests compete, not only shared state. That includes an arbiter, a shared port or bus, and a state machine that serves several requesters. FAIL any such place where the specification does not state the policy and the longest wait (**design-architecture**, design kernel 8). **rtl-arbitration** gives the order and longest wait of `rrArb`, `memArb` and `vldAckArb`.
*   **No ring of waits.** Draw an arrow from each state machine to each one, in this module or another, whose reply or ack it waits for. Draw one also to each resource it waits for, and from each resource to the state machine that holds it. FAIL a loop. A receiver that takes an event at once into a queue adds no arrow. A state machine that waits for a neighbour's reply does not also serve that neighbour's requests (**design-architecture**, design kernel 12).
*   **Time counters.** FAIL a time counter, such as a delay or hold counter, in a module that sequences work above the pins. The module asks the block that drives the pins for each wait by kind. That block counts the wait and replies (**design-architecture**, design kernel 13). FAIL a pin block that decides anything about a wait other than when it ends, such as a retry after an error, or the next step.
*   **Timeouts.** A hardware timeout is one the specification states (**design-architecture**, design kernel 15). A run with the RTL in place of the model (**verify-cosimulation**), or the block's own RTL bench, checks its duration absolutely: the measured expiry against the `value` of its `timeouts:` row or, when `value` is left out, against the register or other source its `desc` names, with a test that fails if the duration is wrong. Measure on the RTL's own ports, so that no BFM latency or `--delay` enters it. A model run and Tandem prove no duration. When the response and the run-out land in the same clock, the RTL decides as the specification states, normally for the response. In A2C Pro the RTL publishes every decision at a wait, timeout or response alike, from one `always_ff` inside `` `ifdef VERILATOR ``: first `synch_lock_arb($sformatf("%m"), "toOrder", longint'(SITE))`, then `synch_lock_arb($sformatf("%m"), "toOutcome", longint'(timedOut))`. `SITE` is the site's YAML constant, the one the model's `start()` takes, unique in the block. Decisions in one clock publish in the order they are written. A comment beside the publish block and the block's specification both give that order. It matters when one model thread makes both checks or the threads share state. FAIL a timeout whose duration no test checks against that limit, and a same-clock decision the specification does not state. FAIL a timeout decision with no publish, a publish conditional on the outcome, and publishes out of the written order. **systemc-synchlock**, "Timeout locks", has the wrapper side.
*   **Published sites (A2C Pro).** FAIL a `synch_lock_arb` triggered by a status input changing, and one that publishes data, such as a read word or a response code. See `review-model-tandem.md`, section 2.
*   **Generated modules.** Do not review the generated register handler (`<block>_regs` by default, `<block>Regs` in the examples) or the router module, which is named after the router block. Review only the hand-written RTL.
*   **Module end.** The module ends with `endmodule: <module_name>`.

### 2. Industry practice

*   **No latches.** Every `always_comb` gives each driven signal a default at the top.
*   **Combinational logic.** Procedural logic is `always_comb`. No `always @*`.
*   **Widths.** Expressions match in width, or a Verilator `WIDTHTRUNC`/`WIDTHEXPAND` waiver covers an intended mismatch.
*   **X propagation.** Flops that reach an output or control state have a reset value. Uninitialized signals do not reach outputs.
*   **Magic numbers.** Flag numeric literals in logic, comparisons, slice bounds and shift amounts. Each should be a `localparam` or package constant. A value the architecture defines, such as a count, size, opcode, field position or width, comes from a package constant generated from YAML, or a `localparam` derived from one. FAIL a literal or a free-standing `localparam` that repeats such a value (design kernel 11 in `design-architecture.md`). A `localparam` is fine for a value internal to the module. `'0`, `'1`, `1'b0`, `1'b1`, `+ 1'b1` and `32'hBADD_C0DE` are fine.
*   **Loop exits.** A counted loop exits on a value its counter's type can hold. FAIL `for (i = 0; i < N; i++)` when N is 2^width of the type of `i`, and an enum loop that steps with `next()` and waits for a bound, because `next()` wraps from `last()` to `first()`. The fix is the test-then-increment form in `rtl-core.md`, section 9.
*   **Combinational loops.** No `always_comb` reads a signal it drives without a flop in between.
*   **Register commands.** A register write that starts a command completes in its own access, and the result comes back in an `ro` register (`design-register-decode.md` §1, "A register that starts a command"). FAIL a module that holds PREADY or HREADYOUT until another block answers.
*   **Order inside `always_comb`.** No block reads a signal before the statement in the same block that assigns it. Verilator reports this as `ALWCOMBORDER`.
*   **Functions.** Functions are `automatic` and have no side effects.
*   **Generate blocks.** Each has a `gen_<desc>` label. Generate loops use `genvar`, procedural loops `int`.

### 3. Functional safety

*   **Reset coverage.** Every flop resets, except where a no-reset flop (`DFFNR`, `DFFNR_INST` and their variants, or the project convention's equivalent) is justified, such as datapath storage that a valid bit qualifies.
*   **FSM default.** Every FSM `case` has a `default:` branch with `` `qAssertFatalRst(<reset>, 0, "...") ``, where `<reset>` is the state flop's reset. An illegal state otherwise hangs the simulation, or tandem (A2C Pro), without naming the cause. FAIL a plain `qAssertFatal` there, because it fails at time 0 in Xcelium and VCS (`rtl-core.md`, section 7).
*   **Unreachable states.** Unused state encodings either do not exist or go to a known state.
*   **Assertions.** Use `qAssertFatal`, `qAssertError` or `qAssertWarning` for internal invariants: illegal FSM states, FIFO pointer corruption, arbiter grant conflicts, and counters that control flow, such as credits. In A2C Pro, do not flag a missing assertion that tandem covers.
*   **Error propagation.** Error signals from sub-blocks reach an output or are handled.
*   **Every request ends in a reply.** For each request the module accepts, list every way it can end, such as done, refused, failed or timed out, and the reply each sends. FAIL an ending with no reply or with two, an OKAY sent before the module has checked that the work happened, a wait on a device outside the design that neither a hardware timeout nor firmware bounds, a wait that firmware bounds with no abort or reset request in the specification to end it, an abort or reset that ends the outstanding request with no reply or with two, a hardware timeout kept anywhere but beside the pins, or a bound that runs out with no error reply, and overlapping requests whose replies carry no tag, the ID the requester gives each one (**design-architecture**, design kernel 2). FAIL also overlapping requests whose reply order the specification neither states nor gives to an arbiter. A posted write or a stream beat ends at its handshake and needs no reply.
*   **Determinism.** Nothing depends on evaluation order between combinational blocks.

### 4. Model-RTL conformity

*   Read `model/<block>.cppm` next to the RTL.
*   RTL signal names are recognisable counterparts of the model's variables.
*   RTL types correspond to the model's C++ types. Flag silent truncation and sign mismatches.
*   Review the algorithm independently: math, rounding, saturation, interpolation. Model and RTL can share a bug.

### 5. Output format

Report a checklist per category:

```
## <Category>
- [PASS] <item>
- [FAIL] <item>: <why, and the fix>
- [WARN] <item>: <note>
- [N/A]  <item>: <why it does not apply>
```

End with the counts: `X PASS, Y FAIL, Z WARN, W N/A`.

## Constraints
*   This review covers RTL only (`rtl/**/*.sv`). Use `review-model` for model code.
*   Do not modify generated regions.
*   Use WARN, not FAIL, for style issues that do not change behaviour.
