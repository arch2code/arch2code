---
name: verify-test-plan
description: Decide which tests a design needs before writing them. Covers the test list derived from the specification, the cases each request, arbiter, event, queue and protocol needs, the run that proves each timing requirement, and the judgement of when a case needs a UVM test instead of a SystemC test. Use before writing the tests of a new block, and to check whether a design's tests are enough.
---
# Skill: Verify test plan

## Purpose
Decide what to test before writing tests. A passing test shows only that the case it drives works, so a case nobody listed stays untested. This skill derives the cases from the specification and keeps them in a list, where a missing case shows.

## References
*   **verify-testbench**: how to write a SystemC test.
*   **verify-uvm**: how to write a UVM test.
*   **review-model** sections 3 and 4: what makes a test sound, such as a negative control, and which time waits a test may use.
*   **run-regression-tests**, "Choosing what to run": which runs to repeat after a change, and when.

## 1. The test list
Keep the list with the specification. Each row names the requirement, the case, the test that covers it, the runs it passes in, and for a UVM test the reason (section 4). A requirement with no row is untested. A row with no test yet says so.

## 2. Cases to list
*   **Every reply.** Each request, ended in each way it can end, including each error and timeout reply (**design-architecture**, "Design kernels", kernel 2). The test knows the expected result from the specification and fails on a wrong one. A run that compares the RTL with the model misses a mistake both make (**verify-testbench**, "Check outputs without the model").
*   **Every arbiter.** The exact-order test and the longest-wait test in **review-model** section 4.
*   **Every piece of shared state inside a block** that several state machines use (A2C Pro). A test reads the state back to back while another state machine writes it, and its row lists RTL/model Tandem with `--delay` (**review-model-tandem** section 2).
*   **Every event.** Each occurrence arrives once and in order (kernel 3), including events that come faster than the receiver serves them and events that arrive while the receiver is busy.
*   **Every queue and count.** Drive each queue full and each count to its limit, and check what the specification says happens there.
*   **Every protocol edge.** An ack in the first clock, requests back to back with no idle clock, and slow responses, which `--delay` gives on the channels that take it (**systemc-interfaces**, "Timed delays"). A BFM gentler than the protocol hides receiver bugs.
*   **Every timeout site** the specification names (**design-architecture**, design kernel 15). At least these cases per site: a basic timeout and the recovery after it, a timeout at every start or restart point, a late response after a timeout, and the timeout disabled. A disabled timer starts no wait in the model, which makes no check, and the RTL publishes nothing for it. A run where models decide fires a timeout by injection and gets a response by sending it. It never lets time pass to make a timeout fire, and never sweeps time across a deadline. A run with the RTL deciding makes a real timeout, and may sweep a held response across the RTL's deadline to prove the same-clock rule. **verify-testbench**, "Timeouts", says which runs take injection and how each kind of run makes a timeout. Review the end-of-run `a2cTimeout` report against the plan: every planned site timed out at each planned occurrence and ended by response at least once. Nothing checks that report automatically. An injection never taken does fail the run. The timeout's duration is a timing requirement ("Every timing requirement", below).
*   **Every boundary race the specification allows either way.** Both outcomes, each with the reply that reports which happened (kernel 8).
*   **Every timing requirement**, such as throughput, latency, or an output a set number of clocks after an input. The model takes no time, so it proves none of them. Name the run that proves each one. A latency, or an output a set number of clocks after an input, needs a test with the RTL in place of the model (**verify-cosimulation**, "Build and run"). A hardware timeout's duration needs an absolute check of the measured expiry against its YAML limit, in a run with the RTL in place of the model or in the block's own RTL bench (**review-rtl**, "Timeouts"). Throughput and stalls on a `rdy_vld`, `axi4_stream` or `push_ack` stream can also use a UVM `rtl` run with a real-time checker (**verify-uvm**, "Real-time checks"). That checker proves no latency, and request-response ports have no real-time rule (`specs/SIMULATOR_INTEGRATION.md` section 9.6). Gate-level and SDF timing are outside these flows (`specs/SIMULATOR_INTEGRATION.md` section 10.1).

## 3. SystemC first
Write each case as a SystemC test where a SystemC test can create it, unless section 4 gives a reason for UVM. Place the test, its checks and its end-of-test voter outside the instance that `--vlInst` replaces, in the External or a block the External instantiates, such as a sink BFM beside the DUT (**verify-testbench**, "Ending a run and reporting failures"). The same test then runs on the model alone, with the RTL in place of the model (**verify-cosimulation**), and for a leaf block in Tandem (**run-tandem**, A2C Pro). It runs on Verilator and needs no commercial simulator. A test whose subject is elapsed time stays out of Tandem (**review-model** section 3).

## 4. When a case needs UVM
UVM is a judgement for each case, not a default and not a stage. Use it when a SystemC test cannot create the case reliably in the runs its row lists, or when UVM covers the case with far less work. Otherwise keep the case in SystemC. Write the reason in the row. Cases where the judgement often favours UVM:
*   **Reset in the middle of work**, such as a reset during a transfer. The model has no reset (**systemc-core**). A UVM test resets the RTL with `reset_dut()` (**verify-uvm**, "Write a directed test"). Its row lists only the `--uvmDut rtl` run, and names the check of recovery after the reset (`specs/SIMULATOR_INTEGRATION.md` section 10.1).
*   **A case set by clock-level timing on the RTL**, such as a stall on chosen clocks with `a2c_pattern_ready_policy`, or a set number of idle clocks between requests with an item's `gap` (**verify-uvm**, "Write a sequence" and "Write a directed test"). A SystemC test controls the order of requests, not the clocks between them.
*   **A large stimulus space** that constrained random covers better than directed tests, with a seed to repeat a failure.
*   **A register access pass**: reset values, bit bash and aliasing, with `a2c_reg_test` (**verify-uvm**, "Registers").

A UVM test needs Xcelium or VCS, and the block must meet the UVM rules in `specs/SIMULATOR_INTEGRATION.md` section 9.1. Some cases neither flow creates, such as a reset of one clock domain while the others run, or a reset asserted between clock edges (section 10.1). Where the simulator, the block or the flow rules a case out, mark the row and ask the user.

## Validation
*   The plan is complete when every requirement has a row.
*   The tests are complete when every row names a test that passes in the runs it lists, and each new check has been proved with a negative control (**review-model** section 4).
