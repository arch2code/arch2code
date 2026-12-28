# Verilated HDL verification wrappers

## Summary

A block with `hasVl: true` gets an HDL verification wrapper: a SystemVerilog
top that flattens the block's interface ports into plain pins, and a SystemC
class that drives those pins from the block's channels. A simulator compiles
the SV top (Verilator, VCS `vlogan -sc_model`, or Xcelium or Questa as a
foreign module),
and a per-assembler registrar registers the SystemC class with the instance
factory as `<block>_verif`, so `--vlInst` can swap it in for the model at run
time. A parameterized block has one shared parameterized wrapper body and one
small concrete top per parameter set. Each top has fixed integer pin widths.
The build manifest names every top explicitly, and every simulator flow
compiles from those records. On VCS and Xcelium the SV wrapper also fails the
run on an X or Z at a port of a type with a UVM agent (section 9).

Scope: this spec covers the generated wrapper files, their names and owners,
pin widths, the manifest records and the make rules that consume them. It does
not cover the VCS, Xcelium and Questa snapshot flows (`specs/SIMULATOR_INTEGRATION.md`),
variant declaration and Config ownership (`specs/spec-parameter-inheritance.md`),
or tandem. The user-facing side is taught by the `verify-cosimulation` skill,
with build targets in `manage-build`.

## 1. Inputs

| Input | Source | Effect |
| :--- | :--- | :--- |
| `hasVl` | block row | Selects every wrapper fileMap entry (`cond: {hasVl: true}` or `condAnd: {hasVl: true}`). |
| `hasOwnParams` | the block declares `params:` (`artifactPaths.blockCondRow`) | Selects the body/top split, the foreign and pair tops, and a Config-templated SC wrapper. |
| `hasRtl` | block row | Not a condition of any wrapper entry. The wrapper instantiates the block's RTL module (`blockSvModuleName`), so a `hasVl` block needs RTL to verilate. |
| Standalone variants | `variantSelection.standaloneVariantDescriptors` | Labels declared by the block, or by a container it inherits from through `inheritContainerParam` (`VARIANTSOURCEBLOCKS`), excluding foreign and container-sourced labels. One bare top each. |
| Foreign variants | `FOREIGNCONFIGHEADERS` (`projectCreate.calcForeignConfigHeaders`) | Labels a project other than the owner declares for the block, excluding container-sourced labels (`vlVariants`). One owner-qualified top each. |
| Pair registrations | `REGISTRARPAIRS[(parent, child)]['verifRegistrations']` | One concrete Config per parent-child pair and label. Pair-specific rows (container-sourced or `inheritContainerParam`) each get a pair-qualified top. |

`projectCreate.deriveSvWrapperNames` persists every body and top name as
`SVWRAPPERNAMES`. `projectCreate.calcVlTops` persists, per top, the evaluated
width of every parameterizable structure and type its pins carry (`VLTOPS`).
Templates and the manifest read these names. They never derive a top name from
a file name.

## 2. File set and naming

All entries live in `config/project.yaml` `fileGeneration.fileMap`. `<pfx>` is
the owning project's `svFilePrefix` (empty by default), and `<scpfx>` its
`scFilePrefix`. Wrapper files go in the
`vl_wrap` segment: `$root/verif/vl_wrap` in the functional layout, `<node>/verif`
in the hierarchical layout. Registrars go in the `registrar` segment.

| Entry | Mode | Condition | File | Design unit or class |
| :--- | :--- | :--- | :--- | :--- |
| `vlSvWrap` | block, per standalone label | `hasVl` | `<block>_<label>_hdl_sv_wrapper.sv`, or `<block>_hdl_sv_wrapper.sv` for a block without params | `<pfx><block>_<label>_hdl_sv_wrapper` / `<pfx><block>_hdl_sv_wrapper` |
| `vlSvWrapBody` | block | `hasOwnParams` and `hasVl` | `<block>_hdl_sv_wrapper.svh` | `<pfx><block>_hdl_sv_wrapper` (body, never a top) |
| `vlSvWrapForeign` | registrar, per foreign label | `hasOwnParams` and `hasVl` | `<stub>_<label>_hdl_sv_wrapper.sv` in the declaring project | `<pfx><stub>_<label>_hdl_sv_wrapper` |
| `vlSvWrapPair` | registrar, per pair-specific registration | `hasOwnParams` and `hasVl` | `<child>_<label>_hdl_sv_wrapper.sv` in the pair owner's tree | `p<n>_<parentSv>_c<m>_<childSv>_<label>_hdl_sv_wrapper` |
| `vlScWrap` | block | `hasVl` | `<scpfx><block>_hdl_sc_wrapper.h` | `<block>_hdl_sc_wrapper` (the class takes no prefix) |
| `blockVlRegistrar` | registrar, per assembler and child | `hasVl` | `<child>VlRegistrar.cpp` | anonymous-namespace registration static |

- `<stub>` is `processYaml.qualifyModuleIdentity(<block>, <declaringProject>)`:
  `<project>_<block>`, or the bare block name when it already leads with the
  project name. Example: `examples/ip_test/bridge/verif/ipBridge_ip_variant1_hdl_sv_wrapper.sv`,
  top `ipBridge_ip_variant1_hdl_sv_wrapper`, which project `ipBridge` declares
  for block `ip` owned by project `ip`.
- In a pair top, `<parentSv>` and `<childSv>` are the parent and child RTL
  module names, `<n>` and `<m>` their lengths, and `<label>` the parent's
  active variant (`default` when unlabelled). The length prefixes keep two
  pairs from spelling the same name. Example:
  `p8_xpRtWrap_c8_xpRtLeaf_use_hdl_sv_wrapper` in
  `examples/xprojParam/rtInh/verif/xpRtLeaf_use_hdl_sv_wrapper.sv`.
- A pair top's file is named after the child and label. When that path is also
  the child's own `vlSvWrap` file for the same label, the one generated region
  holds the ordinary top followed by the pair tops
  (`templates/systemVerilog/module_hdl_wrapper.py::render_sv`).
- A parameterized block whose labels are all container-sourced has no bare
  top. Its pair tops are its only tops.
- The foreign and pair `.sv` scaffolds carry their own include guards, and the
  pair scaffold stamps `--mode=pair` (`fileGen.vlSvWrapForeign_sv`,
  `fileGen.vlSvWrapPair_sv`).
- `make newmodule` deletes a stale `vl_wrap` file that no row names only when
  its text outside the generated regions is what the scaffold writes; an edited
  one is kept with a warning (`newModule.cleanup_stale_vl_wrap_files`).
- `<child>VlRegistrar.cpp` exists once per (assembling project, child). A
  composing parent therefore carries its own copy for each `hasVl` child it
  instantiates, beside the child's own copy: `examples/simple_ip/registrar/ipVlRegistrar.cpp`
  and `examples/simple_ip/ip/registrar/ipVlRegistrar.cpp`.

`projectCreate.validateSvDesignUnitNames` rejects two modules or packages that
share a name, across RTL modules, bodies, bare, foreign and pair tops, and
packages. `projectCreate.calcRegistrarPairs` rejects one top name bound to two value sets.

### SystemC wrapper

`templates/systemc/module_hdl_wrapper.py` renders `<block>_hdl_sc_wrapper`. It
is a `template <typename DUT_T, typename Config>` class when the block has own
params and at least one standalone label or Verilated pair registration
(`svWrapper.scWrapperConfigTemplated`). Otherwise it is a plain class whose DUT
is the block's single top. The wrapper holds the hdl_if bridges, the BFMs, the
clock and reset drivers, and the user region `end_ctor_init()`. It names no
concrete Config and registers nothing.

Clocks and resets:

- Each input clock is a gated `sc_signal<bool>`, not an `sc_clock`, toggled by
  its own `clock_gen_<clock>` thread at half its declared period. Under socket
  lockstep every clock must stop while the Python partner holds the quantum,
  and an `sc_clock` cannot pause.
- Each reset signal starts at `A2C_HDL_RESET_BORN` and each input clock at
  `A2C_HDL_CLOCK_START`, both defined above the class. Under Verilator both
  are `true`: the reset starts released, and its `reset_driver_<reset>`
  thread writes it low at time 0, a real falling edge, which Verilator's
  asynchronous reset processes need to see. Under `VCS_DUT`, `XCELIUM_DUT`
  and `QUESTA_DUT` both are `false`: the reset starts asserted and the clock
  low, so no 4-state flop is clocked at time 0 while its reset is X. The
  thread releases the reset after `releaseCycles` rising edges of its own
  clock. Under socket lockstep the thread follows the partner's reset
  instead.
- The wrapper observes an output clock or reset and never drives it. It
  counts the edges and warns at the end of the run if a clock never toggled
  or a reset never released.
- The clock and reset sections, `sec_clock_*` and `sec_reset_*`, are
  module-level functions, because `templates/systemc/module_uvm_sc_wrapper.py`
  imports them for the UVM SystemC wrapper. That wrapper reuses the
  declarations, half periods, threads and thunks. It writes its own reset
  initialiser, born low, and its own `clock_gen` and `reset_driver` bodies
  without the lockstep paths.
- Because the HDL wrapper's reset starts released, the DUT's outputs are X
  until the driver's first falling edge. The X/Z checkers of section 9 arm
  only once reset has been asserted and released.

### Registrar

`templates/systemc/vlRegistrar.py` fills `<child>VlRegistrar.cpp` from
`projectOpen.getRegistrarConfigView(child, parent)`:

- The whole file is guarded by `#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)`.
  In a model-only build it compiles to an empty TU.
- For each distinct top it includes the simulator's DUT header (`V<top>.h`,
  `<top>.h` from `vlogan`, `<top>_questa.h` or `<top>_xcelium.h`) and declares `<top>_dut_t`
  as the simulator's class for that top.
- It imports the Config modules the container imports, so the container's
  `dynamic_pointer_cast` sees the same type.
- Each registration constructs `<child>_hdl_sc_wrapper<<top>_dut_t, <Config>>`
  when `scWrapperConfigTemplated` holds, otherwise the plain
  `<child>_hdl_sc_wrapper`, under the factory key (`<child>_verif`, label,
  factory domain). The factory domain is the pair domain
  `<owner>.<parentModule>.<childModule>` when the child has own params, else the
  child-owner domain (the child's owning project). A registration that is not
  pair-specific is also registered in the child-owner domain, so a standalone
  testbench finds it.

## 3. Canonical body

`render_body` writes the `.svh` body of a parameterized block.

- The body declares every block parameter with no default
  (`parameter <P>`), followed by `localparam`s for the eval-derived constants
  the port widths use. All of them sit in the `#()` list, ahead of the ports,
  so the port width expressions are in scope.
- The ports are the flattened pins with symbolic widths (section 5), then the
  block's clocks and resets in declaration order.
- After the ports come the module-local parameterized typedefs, interface
  reconstruction, the DUT instance with every parameter passed by name, and
  the X/Z checker instances (section 9).
- The scaffold wraps the region in an include guard. Each top `` `include ``s
  the body inside its own generated region, so the body is read once per
  compilation however many tops name it.
- The body is never a top. A module without parameter defaults cannot
  elaborate standalone, and the manifest records only `.sv` files as tops.
- Every flow adds each `vl_wrap` directory as `+incdir` (`A2C_VL_WRAP_DIRS`):
  `make lint`, each verilate, `vlogan`, `xrun` and `vlog`. A top reaches a reused
  child's body through that path.

A block without params gets no `.svh`. Its single `.sv` holds the whole
wrapper, checker instances included, and is its only top
(`render_non_parameterizable`).

## 4. Trampolines

`render_trampoline` writes each concrete top of a parameterized block: bare,
foreign and pair tops alike.

- It binds each block parameter as a `localparam` in its `#()` list to the
  resolved literal for that top: `standaloneVariants[label]`,
  `foreignVariants[label]`, or the pair registration's `values`. A top has no
  parent scope, so a binding written as a parent symbol would not resolve.
- It repeats the body's eval-derived `localparam`s after the bound
  parameters.
- Its port list is the body's port list with the same symbolic widths, which
  resolve against the bound literals.
- It imports the block's packages, so a constant named in a width or binding
  resolves.
- It instantiates the body with every parameter and pin wired by name.
- It carries no X/Z checker. The body it instantiates holds them.

## 5. Boundary widths

`projectOpen.getIntfSignals` classifies each interface signal for one modport.
SV spelling is `intf_gen_utils.sv_signal_type`. SystemC bridge spelling is
`intf_gen_utils.sc_hdl_bridge_type`. Integer pin widths per top come from
`projectOpen.getVlTopBoundaryPins`.

| Signal | `kind` | `vector` | SV pin | SystemC bridge |
| :--- | :--- | :--- | :--- | :--- |
| `bool` signal | fixed | no | `bit` | `bool` |
| signal typed by a named type | fixed | when width > 1 | `bit [W-1:0]` | `sc_bv<W>` |
| fixed-width payload | payload | when width > 1 | `bit [W-1:0]` | `sc_bv<W>` |
| parameterizable struct payload | payload | yes | `bit [(<expr>)-1:0]` | `sc_bv<S<Config>::_bitWidth>` |
| parameterizable type payload | payload | yes | `bit [(<expr>)-1:0]` | `sc_bv<<width expr over Config>>` |
| unbound optional payload | fixed | when `defaultWidth` > 1 | `bit [W-1:0]` | `sc_bv<W>` |
| eval hdlparam over fixed payloads | fixed | yes | `bit [W-1:0]` | `sc_bv<W>` |
| eval hdlparam over a parameterizable payload | bytes | yes | `bit [(((<expr>)+7)/8)-1:0]` | `sc_bv<S<Config>::_byteWidth>` |

- A named signal type resolves as a database type, in the interface
  definition's scope and then `_a2csystem` (`projectOpen.signalTypeWidth`).
- An `isEval` hdlparam is evaluated when the wrapper and boundary files are
  generated, from the widths `make db` stored in `VLTOPS`. Over fixed payloads it gives
  an integer. Over a parameterizable payload it names that payload, and the
  pin is sized by the payload's byte count at each top
  (`processYaml.intfEvalPayload`). Evaluating an unbound optional parameter is
  a fatal error (`intfEvalUnbound`).
- Every top has fixed integer widths. The registrar pairs each top with the
  Config built from the same values the trampoline binds, so the SV width and
  the SystemC `_bitWidth` agree at compile time. `unittest/test_vl_boundary_widths_build.py`
  checks that each top's `V<top>.h`, VCS port map, Xcelium shell and Questa shell list the
  same pins.
- A port that takes a whole array register is an interface array inside the
  wrapper and has one flat pin set per element, `<port>_<k>_<signal>`, in
  element order (`pinPrefixes`, stamped by `projectOpen._stampPortArray`). The
  wrapper assigns each element's pins by constant index, unrolled once per
  element, because SV cannot build a pin name from a genvar. An element port,
  taken with `index:`, is a scalar port with ordinary pins.

**Width-1 rule.** A vector pin stays a vector at width 1: SV `bit [0:0]`,
SystemC `sc_bv<1>`, VCS port map `1 bitvector sc_bv`, Xcelium and Questa
`sc_bv<1>`. The
hand-written BFMs read `sc_bv` for these pins. Verilator runs with
`--pins-bv 2`, which binds wider pins as `sc_bv` but a 1-bit pin as `bool`.
On a Verilated top, every vector pin of width 1 at that top therefore carries
`/*verilator sc_bv*/` (`module_hdl_wrapper.py::sc_bv_pins`). No other pin
carries it, and the body carries none.

## 6. Ownership

| Artifact | Owner |
| :--- | :--- |
| `.svh` body, `<block>_hdl_sc_wrapper.h`, bare `<block>_<label>` tops | the block's owning project |
| Owner-qualified foreign top and its Config module | the project that declares the label |
| Pair top | the project that owns the parent block (`pair['ownerProject']`) |
| `<child>VlRegistrar.cpp` | the project that owns the assembling parent |

- A foreign top is placed under the declaring project's lowest-sorted
  reachable container of the child (`entry['parentKey']`), in that project's
  layout. When the declaring project reaches no container of the child,
  `parentKey` falls back to the child, and the foreign top lands in the child
  owner's tree.
  Any build that reaches the declaration in scope uses that top: in
  `examples/ip_test`, root `ip_top.uIp1` and `ipBridge.uBridgeIp1` both run on
  `ipBridge_ip_variant1_hdl_sv_wrapper`.
- Bare tops and `standaloneVariants` hold only non-foreign, non-container-sourced
  labels of the block or of a container it inherits from. A label declared elsewhere never adds a bare
  top or a file to the owner's tree, so the reused project stays unchanged
  when a composing build generates.
- A build regenerates only the wrapper files it owns. Child-owned tops are
  still verilated and compiled.
- A pair top is built only in the build whose harness owner owns the pair. A
  composing build swaps a reused IP whole through that IP's own top and never
  verilates the IP's internal pairs. A foreign-owned `VlRegistrar.cpp` that
  names pair tops is listed in `A2C_CPP_EXCLUDE_FILES` and not compiled.

## 7. Manifest records

`config/createBuildManifest.py` writes these into `.gen/build.mk`:

| Variable | Content |
| :--- | :--- |
| `A2C_VL_TOPS` | Every Verilated top name: one per `.sv` wrapper row of a `vl` build-group segment, block and registrar mode, any owner. |
| `A2C_VL_SV_<top>` | The physical `.sv` holding that top. Two tops can name one file. |
| `A2C_VL_PORTMAP_<top>` | `.gen/vl/<top>.portmap`. |
| `A2C_VL_TOP_<block>` | The DUT top for that block name: the bare top at its instance's label. Considered for the top block when `hasVl` and for each direct child with `hasVl`, and written only when a block-mode row matches the instance's label. A direct child at a foreign label (a registrar-mode top) gets no entry, so `make lint` on it fails. The map is keyed by block, so two instances of one block resolve to the last one's label. |
| `A2C_VL_WRAP_DIRS` | Every `vl_wrap` directory, used as `+incdir` and `-I`. |
| `A2C_VL_REGISTRAR_SRC` | The compiled `VlRegistrar.cpp` files. |
| `A2C_CPP_EXCLUDE_FILES` | Registrar TUs recorded but not compiled (section 6). |
| `A2C_VL_GEN_INC` | `.gen/vl`. |

The top name always comes from the record. No make rule derives it from a
file name with `$(notdir)` or a pattern.

- `include/make/a2c-vl-wrap.mk::vl_top_rule` runs one verilate per top with
  `--Mdir obj_dir/<top>` and `-top <top>`, so parallel verilates never share
  an output directory. The archive `lib<project>vl_s_wrap.a` takes the members
  of each `obj_dir/<top>/V<top>__ALL.a` plus the runtime objects. All of it
  sits under `A2C_VL_BUILD_DIR` (`$(BIN_DIR)/vl`).
- The runtime objects come from verilating `common/verilator/vl_dummy.sv` into
  `obj_dir/vl_dummy`. `VL_TIMING=1` swaps `--no-timing` for `--timing` on that
  verilate, on every top and on `make lint`. Under `--timing`, `vl_dummy.sv`
  has a delay (guarded by Verilator's `VERILATOR_TIMING` define), so the same
  verilate also builds `verilated_timing.o`, and the archive adds it. Every
  timing top links against that one copy.
- `VL_RUNTIME_OPTS_STAMP` records the bare verilate command and
  `VL_OPTS_STAMP` the per-top one. Both carry the timing option, so changing
  `VL_TIMING` re-verilates the runtime and every top, and the archive follows.
- The SystemC compile needs no flag for timing. Verilator's `verilated.mk`
  adds its configured coroutine flag (`CFG_CXXFLAGS_COROUTINES`) to its own
  compiles, after the `-CFLAGS -std=c++23`. Under `--timing` the Verilator
  objects (runtime and model) therefore compile at that flag's standard,
  `-std=gnu++20` on a Clang-configured Verilator, while project translation
  units stay at `-std=c++23`. The two sets share no module or pcm, and both
  define `SC_CPLUSPLUS=201703L`. C++23 turns on coroutines in Clang and in GCC
  11 or later, so project code that includes a timing model's headers compiles
  as it is.
- Without the upstream fix (#8534), an `--sc` model with a delay pending
  wakes on that delay's timer (`next_trigger(dt)` overrides its static
  sensitivity), so it can miss input clock edges and lose output updates until
  the delay ends (verilator/verilator#8394).
- Generated SV wrapper port assigns (`pysrc/intf_gen_utils.py`) carry
  `` `A2C_HDL_BOUNDARY_DLY ``, from `common/systemVerilog/hdlBoundary.svh`,
  which every wrapper with port assigns includes. It is `#0` under VCS,
  Xcelium and Questa, because VCS needs that delta delay inside the wrapper and a delay
  at the port map is not equivalent. It is empty under Verilator, because
  under `--timing` a `#0` keeps a combinational output's update from reaching
  SystemC (measured on 5.052 and on master `a55d6c698`). It is empty under
  `SYNTHESIS` too: synthesis ignores a delay, and synthesis and lint tools
  that read the wrapper with `SYNTHESIS` defined report it, once per wrapper.
  `unittest/fixtures/vl-timing` drives `out.data` combinationally from its
  stamp, so a wrapper `#0` makes the checker read 0 instead of 2000.
- `include/make/a2c-systemc.mk` adds `-I$(A2C_VL_BUILD_DIR)/obj_dir/<top>` for
  each top under `VL_DUT`, so the registrar finds `V<top>.h`.
- `include/make/a2c-vcs.mk` runs `vlogan -sc_model <top> -sc_portmap $(A2C_VL_PORTMAP_<top>)`
  on `$(A2C_VL_SV_<top>)` for each top.
- `include/make/a2c-xrun.mk` and `include/make/a2c-questa.mk` compile the
  sorted, de-duplicated set of `A2C_VL_SV_<top>` files into the DUT library.

`arch2code.py --vlBoundary` (`pysrc/vlBoundaryGen.py::vlBoundaryGen`) writes
`.gen/vl/<top>.portmap`, `.gen/vl/<top>_xcelium.h` and `.gen/vl/<top>_questa.h`
for every manifest top, from `getVlTopBoundaryPins`. `make gen` runs it only
under `USE_VCS`, `USE_XCELIUM` or `USE_QUESTA` when `A2C_VL_TOPS` is non-empty.
Under `SKIP_GEN` the boundary files still rebuild, because the VCS port maps
(`include/make/a2c-vcs.mk`) and the registrar objects of the Xcelium and Questa
flows (`include/make/a2c-xrun.mk`, `include/make/a2c-questa.mk`) depend on
`VL_BOUNDARY_STAMP`. File formats and the simulator flows are in
`specs/SIMULATOR_INTEGRATION.md` §1.5.

A top re-verilates when any of its SV inputs changes: the files listed in
`A2C_SV_DEP_FILES`, the files Verilator's `-MMD` record names, and the verilate
command line recorded in `VL_OPTS_STAMP` (`include/make/a2c-vl-wrap.mk`).

## 8. Selecting a Verilated instance

- `--vlInst <path>` registers that instance path with `--vlType` (default
  `verif`) in `common/systemc/simController.cpp`. When the container creates
  that instance, the factory looks up `<block>_verif` under the container's
  factory key and builds the registered wrapper. The instance and its subtree
  run as RTL. A path that matches no instance fails with `Unknown instance`.
- `sc_main` hands its whole command line to `Verilated::commandArgs`, so
  `$test$plusargs` and `$value$plusargs` in Verilated RTL read plusargs such as
  `+trace` or `+seed=5` given after the testbench name. The `sc_main` option
  parser ignores them.
- `make run VL_DUT=1` passes `--vlInst $(HDL_TOP_MODULE)`; the rule comes from
  the create-once rundir `Makefile` (`templates/fileGen/scaffold.py`). Projects add
  targets for other instances, such as `run-vl-ip1` and `run-vl-uBridgeIp1` in
  `examples/ip_test/rundir/Makefile`.
- `make lint` (`include/make/a2c-rtl.mk`) lints the top named by
  `A2C_VL_TOP_$(HDL_TOP_MODULE)`, with its source from `A2C_VL_SV_<top>`. When
  neither the top block nor a direct child has `hasVl`, it fails and lists the
  available `A2C_VL_TOP_<block>` keys. A command-line
  `TOP_HDL_SV_WRAPPER_NAME` overrides the lookup.
- `examples/pySocket` is a multi-top case: top block `pySocket` and its child
  `dut` both have `hasVl`, so the manifest carries `A2C_VL_TOP_pySocket` and
  `A2C_VL_TOP_dut`, and `HDL_TOP_MODULE` picks one.

## 9. X and Z checkers

The wrapper's pins are two-state `bit`, so an X the RTL drives on an output
reaches SystemC, or a UVM testbench, as 0. The SV wrapper therefore checks the
four-state interfaces it rebuilds from the pins. The template function is
`templates/systemVerilog/module_hdl_wrapper.py::xcheck_instances`.

- Every port whose interface type declares `uvmAgent: true` gets one
  `<type>_xcheck` instance named `<port>_xcheck`. The template reads the flag
  from `interface_defs`, so the types with a UVM agent and the checked types
  are one set: every base interface type and Pro's `lmmi`. Register ports
  and the ports a `memoryConnections` or `registerConnections` row creates
  count, so an `apb` register bus, a `memory` port and an `external_reg`
  port each get a checker. A project-declared type without the flag gets
  none.
- Each instance takes the port's own clock and reset, `domainClock` and
  `domainReset`, and the rebuilt interface instance, as in
  `rdy_vld_xcheck cStuffIf_xcheck (.clk(clk), .rst_n(rst_n), .intf(cStuffIf));`.
- For each signal typed by an optional interface parameter, the instance
  passes `CHECK_<SIGNAL>`, the signal name in upper case. It is `1'b1` when
  the port binds that parameter and `1'b0` when it leaves it unbound, so an
  undriven placeholder never fails the run. The template takes the optional
  set from `getIntfParamBindings`. The shipped cases are `axi4_stream`'s
  `tuser`, `axi_read`'s `arid`, `rid`, `aruser` and `ruser`, and
  `axi_write`'s `awid`, `wid`, `bid`, `awuser`, `wuser` and `buser`.
  `examples/axi4sDemo` and `examples/hierVlDemo` bind `tuser` and pass
  `1'b1`, and `examples/pySocket` does not and passes `1'b0`.
- All instances of one wrapper sit in one `` `ifndef VERILATOR `` /
  `` `ifndef SYNTHESIS `` block after the DUT instance and its `VCS_DEBUG`
  block. That is the `.svh` body of a parameterized block, or the single `.sv`
  of a block without params. A wrapper with no checked port has no block.
- Verilator is two-state and never compiles the instances. Synthesis and the
  static tools (CDC, RDC), which define `SYNTHESIS`, leave them out too: the
  checkers are simulation-only (a DPI import, `string` variables, `initial`
  blocks in `common/systemVerilog/a2c_xcheck.svh`). VCS analyses the
  checkers through the `interfaces/*/*_xcheck.sv` wildcard in
  `VCS_LIB_SV_FILES` (`include/make/a2c-vcs.mk`), and Xcelium finds them
  through the `-y` directories in `common/systemVerilog/a2c.f`. A Pro checker
  comes in through `A2C_LAYER_VCS_LIB_SV_FILES` and the `-y` directory in
  `builder/pro/common/systemVerilog/a2cPro.f`. The `vlogan`
  RTL analysis stamp and the xrun snapshot both depend on the checkers and
  on their shared include, `common/systemVerilog/a2c_xcheck.svh`.
- A checker reports the first X or Z of its instance with an `A2C_XZ`
  `$display` and the DPI call `a2c_xz_fail` in `common/systemc/xzCheck.cpp`,
  which calls `errorCode::fail`. The qualifiers and the arming rule are in the
  `authoring-interface-definitions` dev skill,
  `rules/dev-skills/authoring-interface-definitions.md`.

`examples/pySocket`'s `dut` RTL drives none of its outputs, so its wrapper
would fail the check on a four-state simulator. That example runs on Verilator
only.

## Reference fixtures

| Fixture | Shows |
| :--- | :--- |
| `unittest/fixtures/vl-timing` | A Verilated leaf whose RTL delay ends before the first clock edge, built with `VL_TIMING=1` (`test_vl_timing.py`) |
| `examples/ip_test` | Body and bare tops (`ip`, `src`, `ipLeaf`), the foreign top `ipBridge_ip_variant1_hdl_sv_wrapper`, per-assembler registrars in `top/`, `bridge/` and `ip/`, hierarchical layout |
| `examples/simple_ip` | A composing parent's registrar copy for a reused child's bare top |
| `examples/hierVlDemo` | Hierarchical layout with a single non-parameterized top |
| `examples/pySocket` | Two `A2C_VL_TOP_<block>` entries, functional layout (`verif/vl_wrap/`) |
| `examples/xprojParam/rtInh`, `builder/pro/examples/inhTandem` | Pair tops sharing a file with the bare top |
| `unittest/fixtures/vl-boundary-widths` | Every top shape and signal form (`test_vl_boundary_widths_build.py`) |
| `unittest/test_hdl_wrapper_xcheck.py`, with its fixture inline | Checkers on two clock domains, a type without an agent, checkers in a parameterized body, and bound and unbound `tuser` |
| `examples/mixed/verif/vl_wrap/blockF_hdl_sv_wrapper.svh` | Checkers in a parameterized body |
