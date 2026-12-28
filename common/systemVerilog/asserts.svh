// Assertion macros
`ifndef ASSERTS_SVH
`define ASSERTS_SVH

// Assert with a fatal simulation stoppage
`define qAssertFatal(condition, comment) \
assert(condition) else $fatal(1, comment);

// As qAssertFatal, checked only while the active-low reset rstSig is released.
// Use it on a condition that reads a flop, such as an FSM's default branch:
// the flop is X until reset loads it, and a 4-state simulator runs each
// always_comb once at time 0. The assertion is deferred (#0), so a failure
// seen before the reset driver acts in the same time step is dropped. Xcelium
// warns that it does not support "assert final" and accepts #0.
`define qAssertFatalRst(rstSig, condition, comment) \
if (rstSig) begin \
    assert #0 (condition) else $fatal(1, comment); \
end

// Assert with a error, simulator will decide to stop or not
`define qAssertError(condition, comment) \
assert(condition) else $error(comment);

// Assert with a warning
`define qAssertWarning(condition, comment) \
assert(condition) else $warning(comment);

`endif 
