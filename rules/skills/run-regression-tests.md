---
name: run-regression-tests
description: Authoritative Arch2Code workflow for creating, editing, running, filtering, and triaging regression tests with regrLauncher.py and project make targets, including the VCS, Xcelium and Questa snapshot regressions. Use when the user mentions regression tests, regrLauncher.py, regression JSON files, make regr, simulator snapshots, DUT_TOPOLOGIES, CI regressions, labels, seeds, or JUnit regression reports.
---
# Skill: Run regression tests

## References
*   Launcher documentation: `builder/base/document/source/modules/ROOT/pages/regrLauncher.adoc`.
*   Working example: `examples/apbDecode/rundir` (`regr_apbDecode.json`, `default.json`, `Makefile`).
*   Related skills: `manage-build`, `verify-testbench`, `verify-uvm` for UVM tests, and in A2C Pro, `run-tandem`.

## Running regressions
1.  Run from `rundir/`. `make regr` runs `regrLauncher.py --build` on `regr_<projectName>.json`. A new project's Makefile has this target, but no regression file and no rules file exist until you write them.

    ```text
    cd rundir
    make regr
    ```

2.  Pass launcher options through `REGR_USER_OPTS`. The make target puts them after the regression file, so a group path can come first:

    ```text
    make regr REGR_USER_OPTS="--labels mdl --count 1"
    make regr REGR_USER_OPTS="/hdl_tests/default --labels hdl"
    ```

    `REGR_JOBS` (default 8) sets how many runs go in parallel. Make's own `-j` does not: `make regr REGR_JOBS=4`.

3.  To run the launcher directly, use the builder copy. Add `--build` to run the regression's build step first:

    ```text
    ../builder/regrLauncher.py --build -j8 <regression>.json
    ../builder/regrLauncher.py <regression>.json /model_tests --labels mdl
    ```

4.  Output goes under `regr/` unless `--dir` names another directory.

## Regression file structure
A regression file is JSON with three sections: `session`, `build` and `run`.

```json
{
  "session": { "name": "regr_name", "jobs": 1, "lrp": 0 },
  "build":   { "command": "make -j all VL_DUT=1", "timeout": 120 },
  "run": {
    "command": "build/run <testbench>",
    "args": "",
    "timeout": 240,
    "rules": ["default.json"],
    "count": 1,
    "seed": 0,
    "labels": [],
    "model_tests": {
      "labels+": ["mdl"],
      "test_group": {
        "test_name": {}
      }
    }
  }
}
```

*   Every run needs `session.name`, `session.lrp`, and `command`, `args`, `timeout`, `rules` and `labels` under `run`. `--build` also needs `build.command` and `build.timeout`. A missing key stops the launcher with a `KeyError`, which can come after the build has run. `count` defaults to 1 and `seed` to 0.
*   `session.lrp` sets log retention: 0 keeps every log, 1 deletes the logs of passing runs, 2 deletes every log, 3 deletes passing logs and gzips failing ones, 4 gzips every log.
*   Set an attribute at the highest level it applies to. Child groups and tests inherit it.
*   A key ending in `+` (`args+`, `rules+`, `labels+`) appends to the inherited value. Without `+`, the child replaces it. A `+` key with no parent value to append to raises a `KeyError`.
*   `run.command` is relative to the directory the launcher runs from, normally `rundir/`.
*   `build` has no parent section, so `command+` there appends to `build.command` itself. It takes a string or a list, and the launcher joins a list with spaces, so a long command can list one entry per line. See "Simulator regressions" below. `--attr build.command+=<value>` appends after those entries, and `--attr build.command=<value>` replaces the resolved command. `--attr` splits its value on commas, so give a comma-separated entry one configuration per `--attr`.

## Adding tests
1.  Read the existing regression file first and keep its grouping style.
2.  Put tests inside a `test_group`. A `test_group` holds only tests.
3.  Use nested groups for categories such as `model_tests`, `hdl_tests` or a block name.
4.  Give each test its own arguments with `args+`. To run one test of a testbench that declares its tests with `testController`, pass `--test <name>`. See `verify-testbench` for which tests can run alone, and for why a run that cannot complete a test fails or hangs.

    ```json
    "test_group": {
      "rdy_vld": { "args+": "--test test_rdy_vld" },
      "req_ack": { "args+": "--test test_req_ack" }
    }
    ```

5.  An RTL test needs `VL_DUT=1` in the build command and `--vlInst <path>` in its arguments; see `verify-cosimulation`. A tandem test also needs `--vlType model|verif` and `--vlTandem`; see `run-tandem` (A2C Pro).
6.  Give tests labels to select them by. `examples/apbDecode` uses `mdl` and `hdl`.

## Simulator regressions (VCS, Xcelium, Questa)
The Verilator flow runs every test on one binary. VCS, Xcelium and Questa fix the SystemC/HDL topology (Questa its HDL side only) when they elaborate the snapshot, so these flows build one snapshot per DUT topology, and a dispatcher picks the snapshot from each test's arguments. The builder has the snapshot build targets but no simulator regression target. A project writes its own regression file per simulator, for example `regr_<project>_vcs.json`, and `regrLauncher.py` runs it like any other regression file. A project may wrap that launch in a target of its own `rundir/Makefile`.

1.  **Environment.** Set the simulator environment before `make`. The builder requires `VCS_HOME` and the `SYSTEMC_*` roots under `USE_VCS`, `XCELIUM_TOOLS` and `XRUN_GCC_VERS` under `USE_XCELIUM`, `QUESTA_HOME` under `USE_QUESTA`, and the Boost settings under each. A builder layer or site setup can require more. `manage-build` lists the variables per flow and the single-snapshot build targets.
2.  **Build command.** The session builds one snapshot per listed topology, and no `run_model`. The regression file holds the topology list, one `build.command+` entry per block:

    ```json
    "build": {
        "command": "make -j8 USE_VCS=1 vcs_snapshots",
        "command+": [
            "DUT_TOPOLOGIES+=top:verif,verif:tandem",
            "DUT_TOPOLOGIES+=top.u_child:verif,verif:tandem"
        ],
        "timeout": 900
    }
    ```

    Xcelium uses `make -j8 USE_XCELIUM=1 xrun_snapshots`, Questa `make -j8 USE_QUESTA=1 questa_snapshots`. An entry is `<inst>:<cfg>[,<cfg>]...`, where `<inst>` is the `--vlInst` path and `<cfg>` is `verif` or `verif:tandem`. A `model:tandem` entry stops the build: model/model tandem runs on the native build. The builder default is `$(HDL_TOP_MODULE):verif,verif:tandem` (`verif:tandem` needs A2C Pro), and the regression file's `DUT_TOPOLOGIES+=` entries replace it. The project `rundir/Makefile` must not define `DUT_TOPOLOGIES`.
3.  **Configurations a block needs.** Take them from the block's tests. `--vlType verif` needs `verif`. `--vlType verif --vlTandem` needs `verif:tandem`. Tests without `--vlInst`, model tests without `--vlTandem`, and model/model tandem tests (`--vlType model --vlTandem`) do not go in a simulator regression file: no simulator flow builds `run_model` or a model/model tandem snapshot, so they run in the native regression (`make regr`), and the dispatcher stops them. Leave out the configurations a block's tests do not use. The `:tandem` configurations need A2C Pro (**run-tandem**).
4.  **Run command.** Keep one run command that names the base binary through the dispatcher: `../builder/dutRun.py build/run <testbench>` for VCS, `../builder/dutRun.py build_xrun/run <testbench>` for Xcelium and `../builder/dutRun.py build_questa/run <testbench>` for Questa. The dispatcher maps the test's `--vlInst`, `--vlType` and `--vlTandem` to `<base>_<inst>_verif[_tandem]`. A test that maps to no RTL, verif tandem or UVM snapshot stops with `dutRun: model tests run on the native build, not under VCS, Xcelium or Questa`, or, for a model/model tandem test, `dutRun: model/model tandem tests run on the native build, ...`. A test whose snapshot is missing fails with `dutRun: no snapshot <binary>`. Fix it by adding the configuration to the block's `DUT_TOPOLOGIES+=` line, never by building the snapshot by hand.
5.  **Rules.** Base and Pro ship no simulator rules file. Copy the sample `vcs.json`, `xcelium.json` or `questa.json` from section 5.6 of `builder/base/specs/SIMULATOR_INTEGRATION.md` into `rundir/` beside `default.json`, then list it after `default.json` in `run.rules`. `vcs.json` classifies `Error-[...]` and `Fatal-[...]` lines, `xcelium.json` classifies `*E,` and `*F,` lines, and `questa.json` classifies `** Error`, `** Fatal` and `** Failure` lines.
6.  **Jobs.** Set `session.jobs` to the number of simulator runtime licences available. A run beyond that waits for a licence until the test times out. Do not pass `-j` to `regrLauncher.py` for a simulator regression, because `-j` overrides `session.jobs`.
7.  **Adding a block.** Add its RTL and verif tandem test groups under `hdl_tests` as for the Verilator regression (its model tests and model/model tandem tests stay in the native file), then add one `DUT_TOPOLOGIES+=<inst>:<cfg>,...` line to `build.command+` in each simulator regression file. A new `unstable` label or delay variant needs no topology change.

## Seeds, counts and filters
*   `seed` is a number, a list, or `"random"`, which gives each run a random 32-bit seed.
*   For each run the launcher replaces `${RL_SEED}` in `run.command` and `run.args` with that run's seed. The started process does not get `RL_SEED` in its environment. `build/run` reads the seed only from its `--seed` option, so `run.args` must pass it: `"args": "--seed ${RL_SEED}"`. The UVM example regression files do. The others do not, so their runs ignore `seed` and use the simulator's default.
*   With a seed list, `count` caps the runs, so the default count of 1 runs only the first seed. `--count 0` runs every seed in the list. With a single seed, `--count 0` queues nothing and the launcher exits 1.
*   `--count N` overrides the top-level `run.count`. A group or test that sets its own `count` keeps it.
*   `--labels a,b` keeps tests that carry both `a` and `b`. `--labels a,~unstable` keeps tests labelled `a` and drops those labelled `unstable`. `examples/apbDecode` has no `unstable` label, so this one only illustrates the syntax. The launcher drops a label that no test carries and prints a warning, so a misspelt label filters nothing.
*   The optional positional group selects tests whose path starts with it. Paths start with `/`, for example `/model_tests` or `/hdl_tests/default`. Without the leading `/` nothing matches, the queue is empty and the launcher exits 1. Shell-style wildcards also work.
*   To run one test with one fixed seed, set the positional group to the test's full path and add `--attr run.seed=42`. In `examples/apbDecode`, first add `--seed ${RL_SEED}` to `run.args`, then run `/hdl_tests/default/blockA --attr run.seed=42`. The group matches by prefix, so it also selects any test whose path extends this one. `run.seed` always exists at the top level, so `--attr` accepts it. A group or test that sets its own `seed` keeps it; give that test `"seed": 42` instead.
*   `--seq` queues all runs of one test before the next test. The default is round-robin.
*   `--attr <section>.<key>=<value>` overrides a key that already exists at the top level of `session`, `build` or `run`, and `<key>+=` appends to it. It ignores an unknown key with a warning. `--attr` takes every argument after it up to the next option but applies only the first. Give one assignment per `--attr`, and never put the regression file or group directly after it.

## Choosing what to run
Run only what a change can break. A run that cannot fail adds time and finds nothing.

1.  **Pick the runs from what changed.**

    | What changed | What to run |
    | :--- | :--- |
    | Only files no build reads, such as `.md` and skill files | Nothing. Check with `git diff --stat`, and cite the last passing run on the same code. |
    | Only `lint_off` and `lint_on` pragmas in an RTL file | `make lint` from `rtl/`. |
    | One block's model | The tests, co-simulation, Tandem and `--uvmDut model` and `both` UVM runs of that block, of each container that holds it, and of every block that receives its traffic, directly or through other models. |
    | One block's RTL | `make lint` from `rtl/`, then the tests, co-simulation, Tandem and `--uvmDut rtl` and `both` UVM runs of that block and of each container that holds it. |
    | Anything else, including any YAML change | The full regression. |

    A comment in YAML, a template or source code is a change to that file, because the build reads it. A change that fits several rows runs all their sets. Say in the commit or report which set ran and why.
2.  **Three levels.**
    *   Per change: the set from rule 1.
    *   Before a commit: that set, one model run of the whole design and, once the top block has RTL, one RTL run of it.
    *   Before merge: the full regression, once, on the commit being merged. That is every regression file: `make regr`, each simulator file and each UVM file.
3.  **One instance per block type and Config**, per change and before a commit. Add another instance only where its parameters, clocks, boundary connections or traffic differ. The full regression keeps every instance.
4.  **Run co-simulation and Tandem with and without `--delay`** (**verify-cosimulation**, "Build and run"; **review-model-tandem** section 1). Give every Tandem run `--tandemStatusFatal`, so its exit status is the verdict and the mismatch count needs no reading (**run-tandem**, "Build and run").
5.  **Run a negative control when its check is written or the code it guards changes** (**review-model** section 4).
6.  **Build once.** One `make VL_DUT=1` binary runs the model, co-simulation and Tandem. VCS, Xcelium and Questa build one snapshot per topology ("Simulator regressions").
7.  **Set jobs to the CPUs you may use.** A container's CPU quota can be lower than `nproc`. Read `cpu.max` (cgroup v2) or `cpu.cfs_quota_us` and `cpu.cfs_period_us` (v1) for your group and its parents. Set `REGR_JOBS` and the `-j` in `build.command` to the smallest quota divided by its period, rounded down. Builds that run at the same time share those CPUs. Simulator files set `session.jobs` instead ("Simulator regressions").
8.  **Seeds.** Use a fixed seed list with `--count 0` per change and before a commit. Add a random sweep, such as `--attr run.seed=random --count 20`, before merge or when the change touches random timing. `run.args` must pass `--seed ${RL_SEED}`, or every run uses the default seed ("Seeds, counts and filters").
9.  **Put every test in a regression file**, with a label or group per block type, so a rule 1 set is one filter: `--labels <block>`, or a group such as `/*/block[AB]/*` for two blocks.

## Rules and failure triage
Rules files parse each run's log. `examples/apbDecode/rundir/default.json` is a working rules file to copy.

*   A rules file has `name`, `filters` and `modifiers`. All three are required, and `modifiers` may be `{}`. Each filter has `re`, `msg`, `file` and `sev`.
*   `sev` is `info`, `warning`, `error` or `fatal`. An `error` or `fatal` match fails the run even when the process exits 0. `info` and `warning` matches never fail it.
*   A nonzero exit, a timeout at `run.timeout`, or a missing command always fails the run, whatever the filters say, unless the test sets `expect_exit` (next section). A run that hangs ends at its timeout and fails. The launcher then kills the run's whole process group, so a simulator its run script started, such as `vsim` under the Questa run script's log check, stops and frees its licence.
*   `modifiers` rewrite failure messages so repeated failures group together.
*   `"rules": []` is accepted. The run's result then comes from its exit status alone.
*   A relative `rules` entry resolves against the directory of the regression file, not the directory the launcher runs from. The same holds for files given with `--attr run.rules=<file>` or `--attr run.rules+=<file>`.
*   The launcher merges the rules files by their `name` field and the filters by their filter name. A file or filter whose name repeats an earlier one replaces that entry but keeps its position, so give a project rules file and its filters names of their own.
*   The JUnit report keeps one failure per run: the first `error` or `fatal` filter that matched, in rules-file order, then in filter order within the file. With no such match, a failed expectation comes next, then `Test execution error`, whose text carries the exit status or the timeout. The launcher writes nothing about a timeout into the run's log, which shows what the run printed before it.

After a run, inspect:

```text
regr/<session.name>.<user>.<date-time>.<pid>/build.log
regr/<session.name>.<user>.<date-time>.<pid>/runs/<group path>/<test>/run_<n>/<test>.log
regr/<session.name>.<user>.<date-time>.<pid>/test-reports/junit.xml
```

With `lrp` set to 1 or above, some of those logs are deleted or gzipped; see `session.lrp` above.

`<date-time>` is `%Y-%d-%m-%H%M%S`, year then day then month, so session directories do not sort by date. Find the latest session by modification time, for example `ls -td regr/*/ | head -1`.

A test that fails in elaboration, in under a second, with `Error: (E549) uncaught exception: Resource temporarily unavailable` hit a host process or thread limit while many runs started at once. It is not a design failure. Report it and rerun the failed tests.

## Expected outcomes
A negative control passes only when the check it provokes fires. Two run attributes say what that looks like. They inherit like `args` and `rules`, and `expect_lines+` appends to the inherited list.

```json
"lowered_ready": {
  "args+": "--test test_lowered_ready",
  "expect_exit": "nonzero",
  "expect_lines": [{ "regex": "HDL lowered ready", "count": 1 }]
}
```

*   `expect_exit` is `0`, the default, or `"nonzero"`. With `"nonzero"`, a non-zero exit passes and exit 0 fails. A timeout or a missing command still fails.
*   Each `expect_lines` entry needs exactly `regex` and `count`. The regex must match exactly `count` log lines. `count` 0 forbids the line. The default is `[]`.
*   A rules-file failure on a line that an `expect_lines` regex matches does not fail the run. Any other `error` or `fatal` match still does.
*   The launcher stops before the build on any other `expect_exit` value or a malformed `expect_lines` entry.
*   A failed expectation prints under the run's `FAIL` line and goes in the JUnit report as failure type `expect`, for example `expected 1 line(s) matching 'HDL lowered ready', observed 0` or `expected a non-zero exit, observed exit 0`.

## UVM regressions
`specs/SIMULATOR_INTEGRATION.md` section 9.7 has the group layout, the `seed_repro` group and its verdicts. `examples/uvmMem/rundir/regr_uvmMem_uvm_xcelium.json` is a working file.

*   List the rules files as `config/regrRules/uvm.json`, any project rules file, `default.json`, then the vendor file.
*   `uvm.json` ships in base. It fails a run on a `UVM_ERROR` or `UVM_FATAL` report, a non-zero count of either in the report summary, or a log with no report summary. A missing summary means UVM never reached its report phase.
*   A project rules file adds failures that `uvm.json` does not catch. `examples/uvmRegs/rundir/regmodel.json` fails a run on any `UVM/RSRC/NOREGEX` warning, which there means the register model's report catcher missed a child block.
*   A `seed_repro` group runs each entry twice under `seedRepro.py`. Select it alone with the group path `/seed_repro`, for example `../builder/regrLauncher.py <regression>.json /seed_repro`.
*   `uvm.json`'s last filter, `seed_repro_fail`, puts the runner's `A2C_SEED_REPRO FAIL:` reason in the JUnit report. In a `seed_repro` entry it outranks every filter of `default.json` and the vendor file, so a run that died on a `Q_ASSERT`, a SystemC exception or a simulator error shows as the verdict's reason, and the run's log holds the specific one.
*   When digests differ, the lines that differ name the ports and lanes whose transactions changed, not when. To find when, compare those ports' `A2C_TXN` lines in the two runs, which the monitors log at `UVM_MEDIUM`.

## Constraints
*   Never hand-edit generated regions to make a regression pass. Fix the YAML, model, RTL, templates or testbench, then regenerate and rebuild.
*   Do not add fallback logic to tests or rules that hides failures.
*   Keep regression changes small and label-selectable so users can run focused subsets.
*   When changing a regression, keep its labels and group paths unless the user asks to reorganize them.
