---
name: manage-build
description: Guide for building, simulating, creating implementation file scaffolds, and managing the arch2code project using make targets
---
# Skill: Manage build

## Workflow
1.  Edit the YAML. Set the artifact flags on each block: `hasMdl` and `hasRtl` default to true, `hasTb` and `hasVl` to false.
2.  `make db` validates the YAML and builds the database.
3.  `make newmodule` creates any implementation file that does not exist yet.
4.  `make gen` fills the generated regions of files that exist. It never creates a file.
5.  Write code in the user regions under `model/` or `rtl/`.
6.  From `rundir/`, `make` builds the model and `make run` runs it.

## Where to run each target
*   **Project root.** The root `Makefile` has the common targets `db`, `gen`, `newmodule`, `migrate`, `migrate-hierarchical`, `clean` and `help`, plus the agent-setup targets `agents-setup`, `agents-clean`, `agent-dev-setup` and `agent-dev-clean`. `agents-setup` deploys the rules and skills for Claude Code, Gemini CLI, OpenCode, Cursor and the cross-tool `.agents/` directory, and `agents-clean` removes them. `.agents-setup.md5` records a checksum for each deployed file. A rerun of `agents-setup` or `agent-dev-setup` replaces each deployed file unless its recorded checksum shows you edited it. It keeps and names each edited file. A file with no checksum line is replaced, except an `AGENTS.md` that agents-setup did not create. That file stays in place, and `make agents-clean FORCE=1` removes it. `agents-clean` and `agent-dev-clean` remove the same files and leave edited ones in place. `cursor-setup` and `cursor-clean` are aliases of the two. The root `Makefile` has no build or simulation targets.
*   **`rundir/`.** Build and simulation: `make` (the default `all` target), `make VL_DUT=1`, `make run`, `make compdb`, `make clangd`, and the project's own targets such as `regr` or `run-vl`. The common targets work here too.
*   **`rtl/`.** `make lint` and `make synthf`.

`make help` in each directory lists its targets.

## Targets
*   `make db` builds the project database from the YAML. It validates the YAML without generating code.
*   `make gen` regenerates every `GENERATED_CODE_BEGIN`/`GENERATED_CODE_END` region and keeps everything outside them.
*   `make newmodule` creates the missing files that the `fileGeneration.fileMap` entries name, such as the block files in `model/` and `rtl/` and the testbench files in `tb/`. It never rewrites an existing file and never creates YAML.
*   `make clean` removes the database, `.gen/`, `rundir/build/`, `rundir/build_xrun/` and `rundir/build_questa/`, the VCS, Xcelium and Questa analysis, library, snapshot and log files, and any `waves.shm` or `tr_db.log` in the rundir, the transaction recording a UVM run writes. It leaves source files alone, generated regions included.
*   Run `make clean` and `make gen` as two commands. In one `make -j clean gen` the two goals are not ordered, so `clean` can delete the database while `gen` reads it.
*   `make` in `rundir/` regenerates and builds the model binary, `rundir/build/run`.
*   `make VL_DUT=1` in `rundir/` regenerates, verilates the RTL into `rundir/build/vl`, and builds the binary with it linked in.
*   `make run` builds the binary when its sources changed and runs it. It does not regenerate, so after a YAML edit run `make` first. `make run VL_DUT=1` substitutes the RTL for `HDL_TOP_MODULE` only. Where a project has `run-vl`, use it to cover every RTL instance. See `verify-cosimulation`.
*   `make lint` in `rtl/` checks that the RTL compiles.
*   `make compdb` writes `compile_commands.json` for clangd at the project root, `REPO_ROOT`. `make newmodule` also refreshes it and discards any error. That refresh leaves out a new `.cppm` scaffold, which has no `export module` line until `make gen` fills it. After adding a block, run `make compdb` once `make gen` has run.
*   `make clangd` writes `.clangd` at the project root. Reload the IDE afterwards.

Run arch2code only through these targets. Two tools run directly: `arch2code.py --newproject`, before a makefile exists (see `setup-project`), and `regrLauncher.py` (see `run-regression-tests`).

## Creating implementation files
*   Run `make newmodule` before you write any implementation file (`.sv`, `.cppm`, `.cpp`, `.h`) that arch2code scaffolds. This covers new blocks and existing blocks gaining an artifact, for example `hasRtl: false` changed to `hasRtl: true`.
*   The model file is one C++20 module, `model/<block>.cppm`, not a `.cpp`/`.h` pair.
*   Never write a scaffold by hand. After `make newmodule` and `make gen`, edit only the user regions.
*   `make newmodule` also deletes stale generated files left by a block, variant or instance rename. In `registrar/` it deletes every stale file that carries generated markers. In `vl_wrap/` it deletes a stale file only when its text outside the generated regions matches the scaffold, because `<block>_hdl_sc_wrapper.h` holds user code in `end_ctor_init()`. It keeps a stale `vl_wrap` file that differs and warns `kept stale vl_wrap file ...`. Move any code you need into the current wrapper, then delete the file by hand.

## Files with generated regions
*   The build takes its generated file set from the manifest the database build writes (`A2C_SC_GEN_FILES` and `A2C_SV_GEN_FILES` in `.gen/build.mk`).
*   When arch2code owns the whole file, declare it in `fileGeneration.fileMap`. `make newmodule` creates it, `make gen` fills it, and the manifest lists it. The project-wide address header is one case; see `manage-address-space`.
*   When the project owns the file and arch2code only fills its generated regions, list the file in the project's `include/make/shared.mk`, above the `include $(A2C_ROOT)/include/make/a2c-common.mk` line. C++ hosts (`.h`, `.cpp`, `.cppm`) go on `EXTRA_SC_GEN_FILES`, SystemVerilog hosts (`.sv`, `.svh`) on `EXTRA_SV_GEN_FILES`. Both are empty by default, and `make gen` skips an unlisted host.
*   These two lists drive regeneration. They do not add the host to the compile. The build compiles the host the way it compiles any project file: a C++ host through its source directory or an `#include`, an SV host through Verilator options you supply, such as `VERILATOR_USER_OPTS`. An edit to an `EXTRA_SV_GEN_FILES` host also re-verilates every verilated top.

    ```make
    EXTRA_SC_GEN_FILES = $(REPO_ROOT)/model/mixedEncoders.h
    EXTRA_SV_GEN_FILES = $(REPO_ROOT)/rtl/mixedEncoder_package.sv
    ```

## Regeneration triggers
*   The manifest records the YAML include closure as `A2C_YAML_FILES`. An edit to any of those files, interface definitions included, rebuilds the database.
*   `.gen/builder.stamp` tracks `templates/`, `pysrc/`, `config/*.yaml`, `config/*.py`, `arch2code.py`, and Pro's `templates/` and `config/`. An edit to any of these rebuilds the database and regenerates everything on the next `make`.
*   After an edit to `include/make/`, or to a template kept inside the project tree, run `make clean` first. Nothing tracks those.
*   The manifest records the project root it was written for. The next `make` rebuilds the database when the tree has moved to a new path or the manifest names YAML that no longer exists. A failed rebuild is retried on the following `make`.
*   Each database build deletes the manifest before it writes a new one. A warning that `build.mk` stays stale means no manifest appeared under `REPO_ROOT`, because `REPO_ROOT` and the project file's `dirs: root:` name different directories.

## Toolchain
*   Clang is the recommended compiler. Use GCC (`USE_GCC=1`) only where a simulator requires it.
*   `A2C_CLANG` names the Clang for the whole build. Give one compiler path or name, such as `/opt/llvm/bin/clang++` or `clang++-20`, never a launcher plus a compiler. Verilator's `OBJCACHE` already adds ccache. The build ignores an exported `CXX`.
*   The verilated objects use `A2C_CLANG` too. Under `USE_GCC` they use the compiler Verilator was configured with, because `verilated.mk` sets flags for that compiler.
*   Block modules compile at two levels. A container block, one with a child instance that is not a register handler, builds at `-O3`. A leaf block, including one whose only children are register handlers, builds at `MODEL_CXX_OPT` (default `-O0`), as do the project's own `.cpp` files. `A2C_DEBUG=1` builds the containers at `-O0` too. Every object depends on the build flavor stamp, which records both values, so changing either recompiles everything.
*   `VL_JOBS` (default 4) sets Verilator's threads and its C++ build jobs. Under `make -jN` the Verilator build shares the outer job pool instead. A bare `make -j` has no job pool, so `VL_JOBS` applies there too. `make -n` does not run the verilate step.
*   `VL_TIMING=1` verilates and lints with `--timing` instead of `--no-timing`, so RTL delays and event controls run. The Verilator library then carries the timing runtime, `verilated_timing.o`, built once in the shared runtime directory `rundir/build/vl/obj_dir/vl_dummy`. Set it in `include/make/shared.mk`, on the command line or in the environment. A setting in the rundir `Makefile` does not reach the Verilator build or `make lint`. Changing the value re-verilates every top and rebuilds the library. Repeating a build with the same value does nothing.
*   While an RTL delay is pending, a Verilated timing top can miss input clock edges and lose output updates (verilator/verilator#8394, fixed upstream by #8534).
*   The default Boost link line is `-lboost_program_options -L$(LD_BOOST)`. A site can export `BOOST_LIBS` as the whole Boost link line instead, for example `-lboost_program_options -L/site/lib` for a shared Boost. `LD_BOOST` is then not needed.
*   A site `EXTRA_LD_FLAGS` goes on the link line after the Boost and SystemC libraries and before the project's `EXTRA_LD_FLAGS +=` additions. A `-L` there cannot override the Boost search path, so set `BOOST_LIBS` to change Boost.
*   Site values are make syntax and then pass through the shell, so write a literal `$` as `$$` inside shell quotes: `export EXTRA_LD_FLAGS="-Wl,-rpath,'\$\$ORIGIN/lib'"`.
*   The build links every model object directly, which is what runs the generated block registrations. A project that packages block or registrar objects into a static archive must link it with `-Wl,--whole-archive` (`-force_load` on Apple ld64, `/WHOLEARCHIVE:` on MSVC). Otherwise the linker drops those objects and the run stops with `Attempted to create an instance <name> of an unregistered block type <block>_model`.

## Synthesis file list
`make synthf` in `rtl/` writes `.gen/synth.f`, one absolute path per line with no tool switches. It lists every package in the compile closure, child projects' packages included, in `rtl.f` order, then the RTL modules from the manifest. It leaves out the Verilator wrapper, `RTL_SRC_FILES` additions, the directories passed through `VERILATOR_USER_OPTS`, and the HDL hooks (`EXTRA_HDL_*`).

The synthesis project adds the rest itself:
*   `$(A2C_ROOT)/common/systemVerilog/flops.sv` and `asserts.svh`, ahead of the `synth.f` entries.
*   The interface `.sv` files the design uses, from `$(A2C_ROOT)/interfaces/<protocol>/`.
*   The memory models the design uses, from `$(A2C_ROOT)/common/systemVerilog/`: `memory_sp.sv`, `memory_sp_ext.sv`, `memory_dp.sv`, `memory_dp_2clk.sv` or `memory_dp_ext.sv`.
*   In an A2C Pro tree, `pro/common/systemVerilog` as an include directory (for `fsmDefs.svh`), the library modules the design uses from it (`memArb.sv`, `vldAckArb.sv`, the FIFOs and the rest), and `pro/interfaces/lmmi/lmmi_if.sv`. `a2cPro.f` adds these for Verilator only.

## User hooks
*   The project appends to the `EXTRA_*` hooks with `+=` in `include/make/shared.mk`. Base and the a2cPro layer read them and never assign them, so a hook set on the make command line replaces only the project's value.
*   A builder layer such as a2cPro adds its arguments through `A2C_LAYER_CXX_FLAGS`, `A2C_LAYER_CPP_INCLUDES`, `A2C_LAYER_LD_FLAGS`, `A2C_LAYER_SRC_DIRS`, `A2C_LAYER_RULES_DIRS`, `A2C_LAYER_HDL_F_FILES`, `A2C_LAYER_VCS_LIB_SV_FILES` and `A2C_LAYER_UVM_F_FILES`. Most of these go after the builder's own arguments and before the project's hooks. Three go in earlier:
    *   `A2C_LAYER_CXX_FLAGS` follows the builder's base compile flags but precedes its C++ module, include-path, simulator and `VL_DUT=1` flags.
    *   `A2C_LAYER_LD_FLAGS` precedes the Verilator library flags.
    *   `A2C_LAYER_CPP_INCLUDES` follows the Boost and SystemC include paths but precedes the builder's Verilator, simulator and source-directory paths, so a layer header directory is searched ahead of those.
*   `A2C_LAYER_UVM_F_FILES` goes in later than the project's hooks. It names `-F` lists of UVM agent packages. Under `USE_UVM=1` they compile after the builder's `a2c_uvm.f`, which follows the project's `EXTRA_HDL_*` hooks, and before the generated UVM packages. Each list holds file paths relative to its own directory, and make tracks the lists and the files they name.
*   `EXTRA_CXX_FLAGS` and `EXTRA_LD_FLAGS` come after every builder flag, so a project flag can override a builder flag, for example `EXTRA_CXX_FLAGS += -Wsign-compare` under `VL_DUT=1`. `EXTRA_CPP_INCLUDES` follows `A2C_LAYER_CPP_INCLUDES` directly, ahead of the same builder paths.
*   The HDL hooks (`A2C_LAYER_HDL_F_FILES`, then the `EXTRA_HDL_*` hooks) go after the builder's `a2c.f` and before the project's `rtl.f`. `EXTRA_XRUN_LIB_OPTS` follows them inside the xrun DUT library, and `EXTRA_QUESTA_VLOG_OPTS` inside the vlog DUT library.
*   These commands take no hook: the `migrateYaml.py` calls of `make migrate` and `make migrate-hierarchical`, the C++ module scanner (`gen_cpp_module_map.py`), `gen_compile_commands.py` (it reads the compile commands, hooks included, from a `make -n` run), and `ar -s` on the Verilator library.
*   `make help-hooks` lists each hook, the command it feeds, and its current value.
*   Set `EXTRA_SC_GEN_FILES`, `EXTRA_SV_GEN_FILES` and `EXTRA_A2C_RULES_DIRS` above the `include ... a2c-common.mk` line, because a2c-common.mk reads them as it parses. The other hooks can go anywhere in `shared.mk`.
*   The Verilator library build (`make VL_DUT=1`) runs a sub-make in `rundir/build/vl` that reads `shared.mk` and never the rundir `Makefile`. The verilate and archive hooks only take effect from `shared.mk` or the command line.
*   The rundir `Makefile` that `make newmodule` scaffolds seeds `EXTRA_CPP_SRC`, `EXTRA_CPP_INCLUDES` and `EXTRA_LD_FLAGS` with `+=`, so values from `shared.mk` survive. A rundir `Makefile` that assigns one of them, or `EXTRA_O3_CPP_SRC`, with `=` overwrites what `shared.mk` appended. Change such a line to `+=` before moving a value into `shared.mk`.

| Hook | Tool command it feeds |
| :--- | :--- |
| `EXTRA_GEN_OPTS` | `arch2code.py`, every call in the make flow: the db build, `gen` (every per-file `--systemc`, `--systemc --python` and `--systemVerilog` call, and the VCS/Xcelium/Questa `--vlBoundary` call) and `newmodule` |
| `EXTRA_SC_GEN_FILES` | Extra files for `arch2code.py --systemc --file` (`gen`) |
| `EXTRA_SV_GEN_FILES` | Extra files for `arch2code.py --systemVerilog --file` (`gen`). An edit to one re-verilates every verilated top |
| `EXTRA_VERILATOR_OPTS` | `verilator`, every call: `make lint` and the model wrapping of `make VL_DUT=1` |
| `VERILATOR_USER_OPTS` | Same effect as `EXTRA_VERILATOR_OPTS`. It goes after the builder's options and just before `EXTRA_VERILATOR_OPTS` |
| `EXTRA_LINT_OPTS` | `verilator --lint-only` (`make lint`) |
| `EXTRA_VL_OPTS` | `verilator` model wrapping only: the runtime build (`vl_dummy`) and each verilated top |
| `EXTRA_VL_CFLAGS` | C++ flags for Verilator-generated code, appended inside the single quoted `-CFLAGS '...'` argument of each model-wrapping verilate. Do not put single quotes in it |
| `EXTRA_VL_LIB_OBJS` | `ar` script `ADDMOD` lines for `lib<project>vl_s_wrap.a`. Names objects a verilate already builds. The builder does not compile them. The timing runtime needs no entry, because `VL_TIMING=1` adds it |
| `EXTRA_CXX_FLAGS` | C++ compile flags, after every builder flag |
| `EXTRA_CPP_INCLUDES` | C++ include paths |
| `EXTRA_CPP_SRC` | Extra C++ sources to compile |
| `EXTRA_O3_CPP_SRC` | Extra C++ sources compiled at `-O3` |
| `EXTRA_CPP_MODULE_SRC` | C++20 module interface units outside the project source dirs |
| `EXTRA_PRJ_SRC_DIRS` | Extra project source directories (every `.cpp` and `.cppm` in each is compiled) |
| `EXTRA_A2C_SRC_DIRS` | Extra builder-side source directories, such as the firmware BSP `$(A2C_ROOT)/common/fw/bsp` |
| `EXTRA_LD_FLAGS` | Link flags for the simulation binary, after the builder's libraries, the Verilator library included. Under `USE_XCELIUM` each word goes to the xrun link as `-Wld,<word>`; under `USE_QUESTA` to `sccom -link` as given |
| `EXTRA_HDL_FILES` | SystemVerilog/Verilog sources for `verilator` (lint and each per-top verilate), the `vlogan` RTL analysis, the `xrun` DUT library and the `vlog` DUT library |
| `EXTRA_HDL_F_FILES` | `-F` file lists, to the same four commands. Name every file in the list: `vlogan` ignores `-y` library dirs, which only Verilator, Xcelium and Questa resolve |
| `EXTRA_HDL_INCDIRS` | `+incdir+` directories, to the same four commands |
| `EXTRA_HDL_DEFINES` | `+define+` macros, `NAME` or `NAME=VAL`, to the same four commands |
| `EXTRA_VLOGAN_OPTS` | `vlogan`, both the RTL analysis and each `-sc_model` shell (`USE_VCS`) |
| `EXTRA_VCS_LIB_SV_FILES` | Design units `vlogan` analyses explicitly because it does not search `-y` dirs (`USE_VCS`) |
| `EXTRA_VCS_OPTS` | `vcs` elaboration and link (`USE_VCS`) |
| `EXTRA_XRUN_OPTS` | `xrun` snapshot build, outside the DUT library (`USE_XCELIUM`) |
| `EXTRA_XRUN_LIB_OPTS` | `xrun` snapshot build, inside the DUT library after `a2c.f`, so its `-y` dirs use `a2c.f`'s `+libext+.sv` (`USE_XCELIUM`) |
| `EXTRA_XRUN_R_OPTS` | `xrun -R`, each simulation, written into the `build_xrun/run_<topology>` script (`USE_XCELIUM`). Do not put single quotes in it |
| `EXTRA_QUESTA_VLOG_OPTS` | `vlog` of the DUT library, after the HDL hooks and before `rtl.f` (`USE_QUESTA`) |
| `EXTRA_QUESTA_VOPT_OPTS` | each `vopt`, before the libraries and `sc_main` (`USE_QUESTA`) |
| `EXTRA_QUESTA_VSIM_OPTS` | `vsim`, each simulation, written into the `build_questa/run_<topology>` script (`USE_QUESTA`). Do not put single quotes in it |

*   Give `EXTRA_HDL_*` paths as absolute paths, for example `$(REPO_ROOT)/vip/my_if.sv`. Lint, the Verilator sub-make, `vlogan`, `xrun` and `vlog` each run in a different directory.
*   The files named in `EXTRA_HDL_FILES` and `EXTRA_HDL_F_FILES` are prerequisites of the verilate, `vlogan`, `xrun` and `vlog` steps, so editing one rebuilds. So are the `.sv`, `.svh`, `.v` and `.vh` files that `a2c.f`, an `EXTRA_HDL_F_FILES` list or the project's `rtl.f` names, and every `.sv` and `.svh` in an `EXTRA_HDL_INCDIRS` directory or a list's `+incdir+` directory, whether or not the design includes it. The build reads each list for these, taking a relative entry from the list's own directory. It does not follow a nested `-f` or `-F` list, expand a `$VAR`, or read a directory whose name holds a `+`. Verilator also tracks what it reads through its `-MMD` record, so for Verilator these gaps do not matter. Under VCS, Xcelium and Questa, run `make clean` after editing a file one of them hides.
*   HDL from outside arch2code, such as VIP, goes on the `EXTRA_HDL_*` hooks, and lint, Verilator, VCS, Xcelium and Questa all pick it up. Its C/C++ models go on `EXTRA_CPP_SRC`, `EXTRA_PRJ_SRC_DIRS`, `EXTRA_CPP_INCLUDES` and `EXTRA_LD_FLAGS`. Options only one tool understands, and precompiled libraries (`-reflib`, `synopsys_sim.setup` and the like), go on that tool's hooks. Simulation plusargs go on `EXTRA_XRUN_R_OPTS` or `EXTRA_QUESTA_VSIM_OPTS`. The VCS flow has no run hook, because `simv` takes the test's own arguments.
*   Every unit in a project's HDL file lists (`EXTRA_HDL_FILES`, a `.f` on `EXTRA_HDL_F_FILES`, `EXTRA_XRUN_LIB_OPTS`, `EXTRA_XRUN_OPTS`) must be instantiated by the design or be a declared top. When the build compiles HDL (`VL_DUT=1`), each simulator compiles every file on the lists and elaborates HDL only where SystemC instantiates it, through the foreign-module shells: the wrappers the topology instantiates and a UVM testbench module. VCS and Questa name only `sc_main` as their top. Xcelium makes `sc_main` a top with `-sc_main` and names only the builder's empty module with `-top a2c_dut.a2c_xrun_root`. A unit nothing instantiates is therefore compiled and never elaborated. A model-only build (`VL_DUT=`) stops under every simulator switch: model tests run on the native build. On `EXTRA_XRUN_OPTS`, `-top` may name only the project's own units (`-top a2c_dut.<unit>`). In a `VL_DUT=1` build, a `-top` there that names `a2c_xrun_root` or `sc_main` stops the build with a make error.
*   A `bind` at compilation-unit scope binds into the instances of its target module that a snapshot elaborates as HDL. Every Xcelium snapshot of a build compiles the same HDL lists and elaborates HDL only below the wrappers its topology instantiates. In a snapshot that instantiates the target block's SystemC model and not its RTL, the bind names the SystemC module, and `xmelab` stops with `*F,SVBUNSP (<file>,<line>|<col>): 'SystemC target (<block>)' is not yet supported with this implementation`. No flow builds `run_model`, so a bind into a block needs selection only when some Xcelium snapshot of the build holds that block as a SystemC model: a `verif` topology of another instance, under which the block stays a model (a sibling, or the parent of the replaced instance), and the block's UVM `UVM_DUT=model` snapshot. Where every snapshot of the build holds the target's RTL, the bind file needs no selection. A snapshot that holds both the model and the RTL of the target (`verif:tandem`, `UVM_DUT=both`) has not been run with such a bind under Xcelium. Give the bind file only to the snapshots whose RTL holds the target. Select them by `DUT_TOPOLOGY`, the snapshot's name (`<inst>_verif`, `<inst>_verif_tandem`, `uvm_<project>_<UVM_DUT>`), in `include/make/shared.mk`, with `+=` on a variable no earlier line sets with `:=`, so that the condition is expanded once `DUT_TOPOLOGY` is set:
    ```make
    EXTRA_XRUN_LIB_OPTS += $(if $(filter simple_ip_verif,$(DUT_TOPOLOGY)),$(REPO_ROOT)/verif/my_bind.sv)
    ```
*   `EXTRA_VL_LIB_OBJS` paths are relative to `rundir/build/vl`, or absolute under `$(A2C_VL_BUILD_DIR)`. Each verilated top builds in its own `obj_dir/<top>`. The archive waits for every verilate before reading the objects, so `-j` builds are safe. Adding a path to an existing tree does not relink the archive by itself. Delete `rundir/build/vl/lib<project>vl_s_wrap.a` once, or run `make clean`.

## Simulator flows (VCS, Xcelium, Questa)
*   Set the flow's environment before `make`. The builder checks these:
    *   Every flow: `BOOST_INCLUDE`, and `LD_BOOST` when `BOOST_LIBS` is empty.
    *   The Verilator and `USE_VCS` builds: `SYSTEMC_INCLUDE` and `SYSTEMC_LIBDIR`.
    *   `USE_VCS`: `VCS_HOME`. `SYSTEMC_LIBDIR` must name the SystemC that VCS ships or was built against, because the `vcs` link takes `-lsystemc` from it alongside `-sysc=234`.
    *   `USE_XCELIUM`: `XCELIUM_TOOLS` and `XRUN_GCC_VERS`. The SystemC headers come from `XCELIUM_TOOLS`, so the build does not read `SYSTEMC_*`. The run script exports `LM_LICENSE_FILE` when it is set at build time.
    *   `USE_QUESTA`: `QUESTA_HOME`, a release that bundles GCC 13 (2026.1 or later). The SystemC headers come from `QUESTA_HOME`, so the build does not read `SYSTEMC_*`. The run script exports `SALT_LICENSE_SERVER` when it is set at build time. `QUESTA_PTRARRAY_COPY=1` builds against a copy of Questa's SystemC headers with a fixed `ptrarray.h`, for designs whose port types come from C++20 modules (`SIMULATOR_INTEGRATION.md` section 2.3).
*   A builder layer can require more. `make help USE_VCS=1`, `make help USE_XCELIUM=1` and `make help USE_QUESTA=1` list the flow variables. The simulator hooks are in the hook table above.
*   The simulators fix the topology when they elaborate the snapshot (Questa only its HDL side), so each DUT topology is its own binary, named `run_<inst>_verif[_tandem]`. No flow builds `run_model` or a model/model tandem snapshot: a model-only build (`VL_DUT=`, an empty `VL_INST`, or `VL_TYPE=model`) stops with a make error, because model tests and model/model tandem run on the native build (`make regr`, `build/run`). `make USE_VCS=1 -j8 all` links `build/run_<topology>` for the topology that `VL_INST`, `VL_TYPE` and `VL_TANDEM` give (defaults `HDL_TOP_MODULE`, `verif`, `0`). `make USE_XCELIUM=1 -j8 all` builds the equivalent `build_xrun/run_<topology>` script, and `make USE_QUESTA=1 -j8 all` the `build_questa/run_<topology>` one.*   Run a snapshot with the same `--vlInst`, `--vlType` and `--vlTandem` it was built with. The dispatcher `dutRun.py <base binary> <args>` picks the matching snapshot from the arguments, so a regression keeps one run command.
*   `make USE_VCS=1 vcs_snapshots`, `make USE_XCELIUM=1 xrun_snapshots` and `make USE_QUESTA=1 questa_snapshots` build one snapshot per topology in `DUT_TOPOLOGIES`, and no `run_model`, (`<inst>:<cfg>[,<cfg>]...`, where cfg is `verif` or `verif:tandem`; `:tandem` needs A2C Pro; a `model` or `model:tandem` entry stops the build). Regression files pass that list on the build command line, one `DUT_TOPOLOGIES+=` entry per block. Do not define it in the project `rundir/Makefile`. See `run-regression-tests` for the regression files and `run-tandem` for tandem runs on a snapshot.
*   `builder/base/specs/SIMULATOR_INTEGRATION.md` is the full reference for the three flows: the tested toolchain, environment variables, sample site scripts, snapshots and `dutRun.py`, the generated boundary files, and failure modes.

## Project verification targets
Check the project's `rundir/Makefile` for its own targets, such as `regr` or `run-vl`.

## Constraints
*   Never edit between `GENERATED_CODE_BEGIN` and `GENERATED_CODE_END`. `make gen` rewrites those regions.
