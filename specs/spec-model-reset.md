# Specification: reset of the SystemC model

## Summary

A reset returns the SystemC model, or part of it, to its starting state during
a run, as it does in RTL. The resets are the ones the YAML declares
(`spec-clock-reset-requirements.md`). There is no other YAML.

- Any of a block's input resets resets the whole block. Its threads stop at the
  assert and start again from the top at the release.
- A block's resets differ only in how its initial state is set. The block
  registers one state lambda that sets it, and the lambda reads which resets
  are asserted.
- Channels, registers, locks and the other library objects clear themselves.
- A design that resets only at the start of a run needs no code.

The code is `common/systemc/a2cReset.h` and `a2cReset.cpp`.

## Terms

| Term | Meaning |
| :--- | :--- |
| Reset net | One reset signal. Every reset bound to the same driver is on one net and has one level. |
| In reset | A block is in reset while any of its input resets is asserted. |
| State lambda | The function a block passes to `reset.onAssert()`. |
| Offered | A request the `src` end has made and the `dst` end has not taken. |
| Open | A transaction the `dst` end has taken and not completed. |
| Reset factory | `a2cResetFactory`, which carries out each assert and release. |

## What a block author writes

```cpp
SC_THREAD(logThread);
reset.onAssert([this](const a2cResets &rst) {
    count_ = 0;                              // any reset
    if (rst.asserted(por_n)) history_ = {};  // power-good only
});
```

`reset` is a member of `blockBase`. `por_n` is a member of the generated Base
class, one for each reset the block declares. A lambda that treats every reset
alike takes no argument. A block that has threads and no state of its own, such
as a generated router, calls `reset.noState()` in place of a lambda.

A block, or a testbench, that drives a reset calls `assertReset()` and
`releaseReset()` on its own output reset. A block that keeps two reset domains
apart calls `reset.allowFarReset(port)` in its constructor (see
[Channels](#channels)).

A testbench class that is not a `blockBase`, such as a generated External,
declares an `a2cBlockReset reset;` when it needs one of these calls. A test that
resets the design in the middle of its own request needs `allowFarReset()`.

Rules for the author:

- **A1.** Register the state lambda in the constructor. It must not wait, and
  must not depend on another block's lambda having run.
- **A2.** Set every variable a flop would reset, including those with an
  initial value in their declaration.
- **A3.** Cancel, in the lambda, each event the block schedules for itself. A
  pending event outlives the restart of a thread.
- **A4.** Create a block's own threads in its constructor, and do not return
  from one. SystemC cannot start a thread again once it has returned. End it
  with `wait()`.
- **A5.** Do not write model state in the destructor of a thread's local
  object. It runs at the release, after the state lambda.
- **A6.** Do not catch every exception in a thread. SystemC restarts a thread
  by throwing one.

## Which block an object belongs to

A generated Base class constructs an `a2cReset` for each reset of the block, or
an `a2cNoReset` for a block with `resets: {}`. Either one marks the module as a
block. Everything else belongs to the nearest enclosing block:

- its own processes, and those of a helper `sc_module` inside it;
- a state lambda that a helper derived from `blockBase` registers;
- a library object that the constructor of the block or of a helper builds;
- a port, and with it one end of a channel.

A child block is reset by its own resets and never by its container's.

## Nets

The generated constructor of each container binds the resets of its children
beside their ports. Each reset is bound to the reset that drives its net:

```cpp
uSlowTick->rstTick_n.bind(this->rstSlow_n);      // the container's own reset
uSync->rstRaw_n.bind(uDivider->rstDivRaw_n);     // a sibling's output
this->rstDiv_n.bind(uDivider->rstDiv_n);         // a child's output, exported
```

A chain of binds ends at an output reset of a block or of the testbench. An
output bound to `~` or to a local net has no bind of its own, and neither has a
container output that the container's own code drives.

- **N1.** An output reset is asserted while the block that drives it is in
  reset, and while the block holds it asserted with `assertReset()`. A
  synchroniser therefore needs no reset code. A reset of the block ends what it
  held, and its state lambda can call `assertReset()` to hold it again.
- **N2.** Nets are independent. The driver of a power-good reset also asserts
  the warm reset, as in RTL.
- **N3.** Only the driver can assert or release a reset.

### The testbench

The generated External drives the resets of the DUT, so a test calls
`assertReset()` and `releaseReset()` on a member of the External.

- With `--excludeInst`, the External stands for the DUT's container. It has an
  output reset for each reset the container declares, of the same name, and
  its constructor binds the DUT's peers as a container binds its children.
- Without it, the External has an output reset for each input reset of the DUT,
  of the same name.

`bindResets()` of the External makes the binds that need the DUT. The Testbench
constructor calls it, because the External is built without a pointer to the
DUT:

```cpp
void bindResets(twoClkBase *u_twoClk)
{
    u_twoClk->rst_n.bind(this->rst_n);           // the External drives it
    u_twoClk->rstWarm_n.bind(uPmu->rstWarm_n);   // a peer drives it
    uMonitor->rstDut_n.bind(u_twoClk->rstOut_n); // the DUT drives a peer
}
```

A DUT that declares no reset has no `bindResets()`.

## The start of a run

Before the first process runs, every reset is asserted and every state lambda
runs once, at the point where a value set in a constructor would already be in
place. Library objects are as their constructors, and any preload, left them.
Each reset is then released, unless its driver called `assertReset()` before
the first process runs. The blocks on such a reset stay stopped until it is released.

A block with no state lambda starts with the run, whatever its resets do.

If no block registers a state lambda or a reset handler, the library adds no
module and no process to the design.

## An assert during the run

`assertReset()` and `releaseReset()` ask the factory, which acts in the next
delta in a process of its own. So a block can ask for its own reset. From a
thread, the call returns when the change is complete, unless the assert stops
the calling thread. From a method or a state lambda the
call returns at once.

One assert takes no simulated time and has this order:

1. The factory finds the blocks that enter reset, including those reached
   through an output reset (N1).
2. It suspends their processes, and ends each thread that was created during
   the run.
3. Each channel with an end in reset clears what belongs to that end.
4. In each block with a reset that rose, the library objects clear and then the
   state lambdas run. A block that is already in reset does this again, with
   both resets asserted.
5. Calls that `allowFarReset()` applies to return.
6. Reset handlers and observers are called.

The order among blocks within a step is not specified.

**A reset and a transaction at the same time.** The assert takes effect in one
delta. What a process did in an earlier delta happened before the reset. Within
that delta the order is the kernel's, as between any two processes, so a model
must not depend on it.

## A release

A block leaves reset when the last of its input resets is released. The factory
starts its threads from the top, in the same delta for every block on the net.
A thread created during the run is not started again. Its creator creates a new
one.

An `SC_METHOD` keeps its sensitivity. It does not run during the reset. If one
of its events happened during the reset, it runs once at the release.

## Channels

Each end of a channel belongs to the block whose port is bound there. An end
with several ports, as a `status` can have, is in reset while any of their
blocks is.

| State at the assert | Only the `src` block resets | Only the `dst` block resets | Both reset |
| :--- | :--- | :--- | :--- |
| Nothing offered | No effect | A request made during the reset waits for the release | No effect |
| Offered | Withdrawn | Kept until the release | Cleared |
| Open | Error E3 | Error E3 | Cleared, and logged |

The two blocks need not enter reset together. E3 is decided when the first of
them leaves reset: by then the other must have entered it. Until then the
channel drops an answer to a transaction that the reset cleared.

**`allowFarReset(port)`** changes this for the end that `port` is bound to. When
the block at the other end resets, the channel clears everything it holds,
offered and open, with the records it keeps for each transaction ID. Each call
that this end is blocked in returns, with no result. E3 does not apply. The
block knows from its own state that the far end is isolated. It checks that
state after each call, and makes no further call for a transaction from before
the reset.

## Tees and adapters

A tee, or an adapter that joins two channels, moves transactions in
threads of its own. It is a relay, and a reset passes through it:

- At its end of a channel, the relay stands for the blocks at the far end of
  its other side. A channel between a block and a tee therefore behaves as if
  the tee were not there, and so does `allowFarReset()`. Where a tee
  joins several blocks at one side, each of them must allow the far reset.
- The relay's threads stop while a block at either side is in reset, and start
  again from the top when neither is.
- A request that the relay has taken counts as open, even if the block at the
  far end has not taken it.

A wrapper that uses `handleReset()` allows a far reset on every port. What it
wraps decides for itself what to do, as an isolator in RTL does. Whoever drives
the reset holds it for as long as that RTL needs to see it.

## Errors

Each stops the run and names the block, thread, reset or channel.

- **E1.** A reset during the run reaches a block that has a process, and has
  called neither `reset.onAssert()` nor `reset.noState()`.
- **E2.** A reset reaches a block with a thread that has returned (A4).
- **E3.** One end of an open transaction was reset and the other was not. The
  message gives the transaction.
- **E4.** `assertReset()` or `releaseReset()` on an input reset, or on an
  output reset that a child drives (N3).
- **E5.** A reset that reaches some blocks and not others, after
  `a2cResetFactory::refusePartial()`. It is decided when the first block leaves
  reset, so a driver can assert its nets one after the other. An environment that cannot follow a
  partial reset, such as a UVM bench that pairs model and RTL, calls it with
  the reason.
- **E6.** A call to `onAssert()`, `noState()`, `allowFarReset()` or
  `handleReset()` after the run has started.

## Library interfaces

**An object in one block** derives from `a2cResetClient` and implements
`resetClear(rst)`. An object that follows one particular reset, as a register
does, tests `rst.asserted()` for it. `resetClear()` is called at each assert
during the run and not at the start.

**An object that several blocks use**, such as a tracker, passes
`a2cResetShared{}` to the constructor of `a2cResetClient`. It is then called for
each block that resets, and clears what that block holds. It records the holder
from `a2cResetFactory::callerBlock()`, and compares it with `rst.block()`.

**A library object with a thread** that moves transactions between channels of
different blocks is a relay. The thread of any other belongs to the block that
the object is in.

**A channel** derives from `a2cResetChannel` as well as from its interfaces.

- It calls `resetPort(end, port)` from `register_port()` for each end.
- `resetOpen()` describes the open transactions, or returns an empty string.
- `resetAssert(ends, farAllowed)` clears. `ends` gives the level of both ends
  after the change, and clearing an end twice has no further effect.
- `resetRelease(ends)` is for a channel that has to act at a release.
- Each interface call that can wait runs its body in `resetCall(end, body)`.
  This is how the call returns under `allowFarReset()`. The body is left at its
  wait, wherever that is, so a call that loops or waits twice needs no other
  code. `resetCall` returns false when that happened. One `resetCall` inside
  another at the same end is part of the outer one.

The factory decides whether a reset is an error. A channel does not.

**A relay** has an `a2cResetRelay`, constructed with the ports of its two sides.
It starts its threads with `thread(name, body)`, and clears what it holds
between two calls in `onAssert(fn)`.

**A generated wrapper** that passes the reset to something other than a model,
such as RTL, calls `reset.handleReset(fn)`. The factory then leaves the
wrapper's processes alone, and calls `fn` at each change of a reset.

**Code outside the reset blocks**, such as a scoreboard or a test in another
language, finds a reset with `a2cResetFactory::find("<module>.<reset>")` and
follows it with `observe()`.
