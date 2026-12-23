#------------------------------------------------------------------------
# Check mandatory variables are set when including this makefile
#------------------------------------------------------------------------

ifndef REPO_ROOT
$(error REPO_ROOT is not set - please set to the root of your repository)
endif
ifndef A2C_ROOT
$(error A2C_ROOT is not set - please set to the root of your A2C builder)
endif
ifndef PROJECTNAME
$(error PROJECTNAME is not set - please set to the name of your project)
endif
ifndef PROJECT_RUNDIR
$(error PROJECT_RUNDIR is not set - please set to the root of your project run directory)
endif
# SYSTEMC_INCLUDE/SYSTEMC_LIBDIR are the plain and VCS flows' own SystemC
# inputs. Xcelium and Questa compile against their own SystemC (XCELIUM_TOOLS,
# QUESTA_HOME, below), so they never read them. Boost is common to all flows;
# Xcelium links it through XRUN_LD_LIBS, Questa through QUESTA_LD_LIBS.
ifeq ($(USE_XCELIUM)$(USE_QUESTA),)
ifndef SYSTEMC_INCLUDE
$(error SYSTEMC_INCLUDE is not set - please set to systemc-2.3.4 <install directory>/include)
endif
ifndef SYSTEMC_LIBDIR
$(error SYSTEMC_LIBDIR is not set - please set to systemc-2.3.4 <install directory>/lib)
endif
endif
ifndef BOOST_INCLUDE
$(error BOOST_INCLUDE is not set - please set to boost library <install directory>/include)
endif
# A non-empty BOOST_LIBS is the whole Boost link line, which lets a site or a
# farm layer link a shared Boost. An empty one, from the command line too,
# counts as unset, and the default links the site Boost in LD_BOOST.
# Boost.System is header-only, and the stacktrace in q_assert.cpp uses the
# header-only backend, which needs only -ldl, so the default links
# program_options alone.
ifeq ($(strip $(BOOST_LIBS)),)
ifndef LD_BOOST
$(error LD_BOOST is not set - please set to boost library (.so) path)
endif
override BOOST_LIBS = -lboost_program_options -L$(LD_BOOST)
endif

ifndef VERILATOR_ROOT
VERILATOR_ROOT=/usr/local/share/verilator
endif

#------------------------------------------------------------------------
# Systemc build global variables
#------------------------------------------------------------------------

# Language-standard flag passed to the compiler. Defaults to C_STD_VER, but is a
# separate knob so a toolchain whose -std spelling differs (e.g. Clang 16 uses
# `c++2b`, not `c++23`) can override the flag without flipping C_STD_VER, which
# also gates the std::format fmt shim below.
CPP_STD ?= $(C_STD_VER)

# The simulator flows exist to elaborate the RTL DUT; a model-only build
# stops (see DUT_TOPOLOGY below).
ifneq ($(USE_VCS)$(USE_XCELIUM)$(USE_QUESTA),)
ifneq ($(word 2,$(if $(USE_VCS),VCS) $(if $(USE_XCELIUM),XCELIUM) $(if $(USE_QUESTA),QUESTA)),)
$(error USE_VCS, USE_XCELIUM and USE_QUESTA are exclusive)
endif
VL_DUT ?= 1
endif

CXX_FLAGS = -m64 -std=$(CPP_STD) -g -Wfatal-errors -Wall -Wextra -Wpedantic -Wshadow -Wno-unused-variable -Wno-unused-parameter -pthread -DSC_CPLUSPLUS=201703L -DSC_INCLUDE_DYNAMIC_PROCESSES
LD_FLAGS = $(BOOST_LIBS) -L$(SYSTEMC_LIBDIR) -ldl -lrt -lsystemc
# The native C++ link recipe passes LD_FLAGS, never CXX_FLAGS, so -pthread is
# repeated here whether or not a Verilated library is linked: the runtime's
# std::thread use resolves through a real libpthread DSO on glibc < 2.34,
# where omitting it fails the link with "DSO missing from command line". The
# vcs link drops it (a2c-vcs.mk).
LD_FLAGS += -pthread
ifdef USE_XCELIUM
ifndef XCELIUM_TOOLS
$(error XCELIUM_TOOLS is not set - point it at the Xcelium install's tools directory to build with USE_XCELIUM)
endif
SYSTEMC_INCLUDE = $(XCELIUM_TOOLS)/systemc/include
endif
ifdef USE_QUESTA
ifndef QUESTA_HOME
$(error QUESTA_HOME is not set - point it at the Questa release directory (the one holding bin/vsim and include/systemc) to build with USE_QUESTA)
endif
SYSTEMC_INCLUDE = $(QUESTA_HOME)/include/systemc
# QUESTA_PTRARRAY_COPY=1 builds against a copy of Questa's SystemC include
# directory, written into the build tree from the install, whose ptrarray.h
# defines ptrarray<T*>::m_default_init_size in the class (Siemens case
# #02437403): Clang rejects Questa's out-of-class definition when a port type
# from a C++20 module meets it in two module units (SIMULATOR_INTEGRATION.md
# section 2.3). Off by default.
QUESTA_PTRARRAY_COPY ?= 0
ifeq ($(QUESTA_PTRARRAY_COPY),1)
QUESTA_SC_COPY := $(QUESTA_BIN_DIR)/questa_systemc
$(shell $(A2C_ROOT)/common/systemc/questa/a2c_questa_ptrarray_copy.sh $(QUESTA_HOME)/include/systemc $(QUESTA_SC_COPY) >&2)
ifneq ($(.SHELLSTATUS),0)
$(error QUESTA_PTRARRAY_COPY=1: the copy of $(QUESTA_HOME)/include/systemc could not be written)
endif
SYSTEMC_INCLUDE = $(QUESTA_SC_COPY)
endif
endif
# /usr/include is already a system dir, and -isystem on it breaks libstdc++'s #include_next.
CPP_INCLUDES = $(addprefix -isystem,$(filter-out /usr/include,$(BOOST_INCLUDE) $(SYSTEMC_INCLUDE))) -I/usr/local/include

A2C_SRC_DIRS = $(A2C_ROOT)/common/systemc $(A2C_ROOT)/common/scmain $(wildcard $(A2C_ROOT)/interfaces/*) $(wildcard $(A2C_ROOT)/pro/interfaces/*)
# Project C++ source/include dirs come from the generated manifest (.gen/build.mk,
# included by a2c-common.mk) instead of globbing fixed functional roots; the
# per-dir file wildcards below pick up every .cpp within them.
PRJ_SRC_DIRS = $(A2C_SC_SRC_DIRS)

# The UVM flow names the snapshot and adds sources, so it comes before both
# are derived below.
ifdef USE_UVM
include $(A2C_ROOT)/include/make/a2c-uvm.mk
endif

ifndef USE_GCC
CXX_FLAGS += -fstandalone-debug
else
CXX_FLAGS += -Wno-class-memaccess -Wno-aggressive-loop-optimizations -Wno-strict-aliasing
ifdef VL_DUT
CXX_FLAGS += -Wno-pedantic
endif
endif

# If not using c++23, use std::format shim and fmt library
ifneq ($(C_STD_VER), c++23)
CPP_INCLUDES += -I$(A2C_ROOT)/common/systemc/include/fmt
LD_FLAGS += -lfmt
endif

# Standard optimization source files.
CPP_SRC =

# Special optimization for some systemc files and the generated firmware context
# sources (see the -O3 rule below).
O3_CPP_SRC = $(A2C_ROOT)/common/systemc/logging.cpp $(A2C_ROOT)/common/systemc/bitTwiddling.cpp $(A2C_ROOT)/common/systemc/instanceFactory.cpp $(A2C_CPP_CONTEXT_SRC_FILES)

# A builder layer (e.g. a2cPro) adds through A2C_LAYER_*, the project through
# the EXTRA_* hooks after it. EXTRA_CXX_FLAGS and EXTRA_LD_FLAGS are applied
# below, after every builder flag.
A2C_SRC_DIRS += $(A2C_LAYER_SRC_DIRS) $(EXTRA_A2C_SRC_DIRS)
PRJ_SRC_DIRS += $(EXTRA_PRJ_SRC_DIRS)
CXX_FLAGS    += $(A2C_LAYER_CXX_FLAGS)
CPP_SRC      += $(EXTRA_CPP_SRC)
O3_CPP_SRC   += $(EXTRA_O3_CPP_SRC)
CPP_INCLUDES += $(A2C_LAYER_CPP_INCLUDES) $(EXTRA_CPP_INCLUDES)
LD_FLAGS     += $(A2C_LAYER_LD_FLAGS)

# Find all .cpp files in the A2C_SRC_DIRS and PRJ_SRC_DIRS directories.
CPP_SRC += $(foreach dir, $(A2C_SRC_DIRS), $(wildcard $(dir)/*.cpp))
CPP_SRC += $(foreach dir, $(PRJ_SRC_DIRS), $(wildcard $(dir)/*.cpp))
# The manifest names the recorded .cpp this build must not compile: a reused
# IP's VlRegistrar TUs naming pair tops that only the IP's own build generates.
CPP_SRC := $(filter-out $(A2C_CPP_EXCLUDE_FILES),$(CPP_SRC))

# C++20 module interface units include both generated files and user-authored
# .cppm files in project source directories. EXTRA_CPP_MODULE_SRC covers modules
# outside those directories. Scan the complete source set once per make parse
# into a Make include; this replaces the prior repeated $(shell sed ...) lookups
# that rescanned every module for every emitted compiler command.
# Source the manifest's full module set (A2C_CPP_MODULE_FILES), not SC_GEN_FILES:
# the gen set is now owned-only, but every imported module -- including foreign
# sub-project .cppm this build compiles but never regenerates -- must still be
# scanned so importers resolve their `import`s.
CPP_MODULE_CANDIDATES := $(sort \
	$(wildcard $(A2C_CPP_MODULE_FILES)) \
	$(foreach dir,$(A2C_SRC_DIRS),$(wildcard $(dir)/*.cppm)) \
	$(foreach dir,$(PRJ_SRC_DIRS),$(wildcard $(dir)/*.cppm)) \
	$(EXTRA_CPP_MODULE_SRC))
CPP_MODULE_MAP := $(GEN_BUILD_DIR)/cpp-modules.mk
CPP_MODULE_SCANNER := $(A2C_ROOT)/pysrc/gen_cpp_module_map.py
_CPP_MODULE_SCAN_STATUS := $(shell python3 "$(CPP_MODULE_SCANNER)" --output "$(CPP_MODULE_MAP)" $(CPP_MODULE_CANDIDATES) || echo failed)
ifneq ($(strip $(_CPP_MODULE_SCAN_STATUS)),)
$(error C++ module scan failed)
endif
include $(CPP_MODULE_MAP)

CPP_MODULE_SRC := $(foreach module,$(CPP_MODULE_NAMES),$(CPP_MODULE_PROVIDER_$(module)))
cpp_module_pcm = $(BUILD_DIR)/$(1:%.cppm=%.pcm)
cpp_module_src_for = $(CPP_MODULE_PROVIDER_$(1))
cpp_module_import_pcms = $(foreach imported,$(CPP_MODULE_IMPORTS_$(1)),$(if $(call cpp_module_src_for,$(imported)),$(call cpp_module_pcm,$(call cpp_module_src_for,$(imported)))))
# GCC has no standalone PCM: compiling the interface unit emits both the object
# and the module interface (CMI, in the default module cache). Inter-module
# ordering therefore hangs off the .module.o targets instead of .pcm targets.
cpp_module_obj = $(BUILD_DIR)/$(1:%.cppm=%.module.o)
cpp_module_import_objs = $(foreach imported,$(CPP_MODULE_IMPORTS_$(1)),$(if $(call cpp_module_src_for,$(imported)),$(call cpp_module_obj,$(call cpp_module_src_for,$(imported)))))

# CPP_MODULE_DEPS is what a consuming translation unit must wait for so the
# module interfaces it imports are available: standalone PCMs under Clang, or the
# module objects (which carry the CMIs) under GCC.
ifneq ($(strip $(CPP_MODULE_SRC)),)
ifdef USE_GCC
# GCC compiles each interface unit with -fmodules-ts, emitting the CMI into the
# default module cache keyed by module name. No -fmodule-file mapping is needed;
# imports resolve by name.
# -fno-module-lazy disables GCC's lazy CMI streaming. GCC 13.2 otherwise hits
# "recursive lazy load" when a module pulls in heavy standard headers (e.g.
# systemc.h -> <cmath> special functions) whose template instantiations re-enter
# the loader. Must be applied uniformly across the whole import graph.
CXX_FLAGS += -fmodules-ts -fno-module-lazy
CPP_MODULE_DEPS = $(CPP_MODULE_OBJ)
else
CXX_FLAGS += $(CPP_MODULE_FLAGS)
CPP_MODULE_DEPS = $(CPP_MODULE_PCM)
endif
else
CPP_MODULE_DEPS =
endif

ifdef VL_DUT
# Wrapper include dirs come from the manifest. The `_verif` registrations live in
# the per-assembler VlRegistrar.cpp files discovered under A2C_SC_SRC_DIRS, so
# there is no vl_wrap aggregator entry to compile here.
CPP_INCLUDES += $(foreach dir, $(A2C_VL_WRAP_DIRS), -I$(dir))
ifdef USE_VCS
# The `-sc_model` shell headers the VlRegistrar #includes land under csrc in VCS_RUNDIR.
CPP_INCLUDES += -I$(VCS_RUNDIR)/csrc/sysc/include -I$(VCS_HOME)/include
else ifneq ($(USE_XCELIUM)$(USE_QUESTA),)
# The foreign-module shells the VlRegistrar #includes are generated under .gen/vl.
CPP_INCLUDES += -I$(A2C_VL_GEN_INC)
else
# Each Verilated top is built into its own --Mdir (A2C_VL_BUILD_DIR/obj_dir/<top>)
# by a2c-vl-wrap.mk; its V<top>.h is a build output the VlRegistrar #includes.
# Add each per-top Mdir to the include path, records-driven from A2C_VL_TOPS.
CPP_INCLUDES += $(foreach top, $(A2C_VL_TOPS), -I$(A2C_VL_BUILD_DIR)/obj_dir/$(top))
CPP_INCLUDES += -I$(VERILATOR_ROOT)/include -I$(VERILATOR_ROOT)/include/vltstd
endif
endif

ifdef USE_XCELIUM
CPP_INCLUDES += -I$(XCELIUM_TOOLS)/systemc/include/cci -I$(XCELIUM_TOOLS)/systemc/include/factory \
	-I$(XCELIUM_TOOLS)/systemc/include/tlm2 -I$(XCELIUM_TOOLS)/include -I$(XCELIUM_TOOLS)/inca/include
endif

# The builder's systemc.h shim (common/systemc/questa) comes first, ahead of
# Questa's own, which it includes; then the directories sccom itself adds.
ifdef USE_QUESTA
CPP_INCLUDES += -I$(A2C_ROOT)/common/systemc/questa -I$(QUESTA_HOME)/include -I$(QUESTA_HOME)/include/ac_types
endif

# All include directories.
CPP_INCLUDES += $(foreach dir, $(A2C_SRC_DIRS), -I$(dir))
CPP_INCLUDES += $(foreach dir, $(PRJ_SRC_DIRS), -I$(dir))

# Put all auto generated stuff to this build dir. BIN_DIR comes from a2c-common.mk
# so that `clean` owns it from either directory.
BIN = run
ifneq ($(USE_VCS)$(USE_XCELIUM)$(USE_QUESTA),)
# VCS, Xcelium and Questa elaborate the SystemC/HDL topology into the snapshot,
# so each DUT topology (see a2c-vcs.mk, a2c-xrun.mk, a2c-questa.mk) is its own
# snapshot and binary, run_<inst>_verif[_tandem], or a UVM snapshot
# (a2c-uvm.mk). Every snapshot holds RTL or a UVM testbench. Model tests and
# model/model tandem run on the native build (make regr, build/run), so a
# build of the models alone, with VL_DUT=, as run_model (VL_INST=) or with
# VL_TYPE=model, stops, and so does a model:tandem DUT_TOPOLOGIES entry.
ifdef VL_DUT
VL_INST ?= $(HDL_TOP_MODULE)
endif
VL_TYPE ?= verif
VL_TANDEM ?= 0
DUT_TOPOLOGY ?= $(if $(VL_INST),$(VL_INST)_$(VL_TYPE)$(if $(filter 1,$(VL_TANDEM)),_tandem),model)
BIN = run_$(DUT_TOPOLOGY)
A2C_SIM_SWITCH = USE_$(if $(USE_VCS),VCS,$(if $(USE_XCELIUM),XCELIUM,QUESTA))=1
ifeq ($(VL_DUT),)
$(error $(A2C_SIM_SWITCH) with VL_DUT= builds the models alone: model tests run on the native build (make regr, build/run), not under VCS, Xcelium or Questa)
endif
ifeq ($(DUT_TOPOLOGY),model)
$(error $(A2C_SIM_SWITCH) with no VL_INST builds run_model, the models alone: model tests run on the native build (make regr, build/run), not under VCS, Xcelium or Questa)
endif
ifeq ($(VL_TYPE),model)
$(error $(A2C_SIM_SWITCH) with VL_TYPE=model builds the models alone: model/model tandem runs on the native build (make regr, build/run), not under VCS, Xcelium or Questa)
endif
# The simulators run sc_main up to its first sc_start to elaborate the
# topology, so the snapshot build needs the testbench command line the
# snapshot is later run with.
DUT_TESTBENCH ?= $(HDL_TOP_MODULE)
DUT_ELAB_ARGS ?= $(DUT_TESTBENCH) $(if $(VL_INST),--vlInst $(VL_INST) --vlType $(VL_TYPE)) $(if $(filter 1,$(VL_TANDEM)),--vlTandem)
# Regression snapshots, one entry per block: <inst>:verif[:tandem][,verif[:tandem]],
# e.g. top:verif,verif:tandem. Regression files pass one
# DUT_TOPOLOGIES+=<entry> per block on the build command line. A test that
# instantiates no RTL runs on the native build only. See vcs_snapshots,
# xrun_snapshots and questa_snapshots.
DUT_TOPOLOGIES ?= $(HDL_TOP_MODULE):verif,verif:tandem
comma := ,
space := $(subst ,, )
dut_topology_inst = $(firstword $(subst :, ,$(1)))
dut_topology_expand = $(addprefix $(call dut_topology_inst,$(1)):,$(subst $(comma), ,$(patsubst $(call dut_topology_inst,$(1)):%,%,$(1))))
DUT_TOPOLOGY_LIST = $(foreach t,$(DUT_TOPOLOGIES),$(call dut_topology_expand,$(t)))
dut_topology_words = $(subst :, ,$(1))
ifneq ($(filter %:model %:model:tandem,$(DUT_TOPOLOGY_LIST)),)
$(error DUT_TOPOLOGIES names $(filter %:model %:model:tandem,$(DUT_TOPOLOGY_LIST)): model/model tandem runs on the native build (make regr, build/run), not under VCS, Xcelium or Questa; the simulator configurations are verif and verif:tandem)
endif
dut_topology_make = $(MAKE) VL_INST=$(word 1,$(call dut_topology_words,$(1))) VL_TYPE=$(word 2,$(call dut_topology_words,$(1))) VL_TANDEM=$(if $(word 3,$(call dut_topology_words,$(1))),1,0)
endif
BUILD_DIR = $(BIN_DIR)/$(PROJECTNAME).build

# Add to compiler dependencies
CXX_FLAGS += $(CPP_INCLUDES)

# VCS selects the simulator glue in main.cpp; VCS_DUT additionally selects the
# vlogan shell class as the `_verif` DUT in the VlRegistrar and SC wrapper.
ifdef USE_VCS
CXX_FLAGS += -DVCS
ifdef VL_DUT
CXX_FLAGS += -DVCS_DUT
endif
endif

# XCELIUM selects the simulator glue in main.cpp; XCELIUM_DUT selects the
# foreign-module shell as the `_verif` DUT in the VlRegistrar. The Cadence
# defines are what xmsc passes to its own compiler; -fPIC because xrun links
# the objects into a shared library.
ifdef USE_XCELIUM
CXX_FLAGS += -DXCELIUM -DNCSC -DCADENCE -DLNX86 -DXMSC -D_GLIBCXX_USE_CXX11_ABI=1 -fPIC \
	-Wno-undefined-var-template -Wno-deprecated-declarations -Wno-mismatched-tags
ifdef VL_DUT
CXX_FLAGS += -DXCELIUM_DUT
endif
endif

# QUESTA selects the simulator glue in main.cpp; QUESTA_DUT selects the
# foreign-module shell as the `_verif` DUT in the VlRegistrar. MTI_SYSTEMC is
# what sccom passes to its own compiler, and DONT_USE_MTI_EXIT keeps exit() a
# function rather than Questa's macro; -fPIC because sccom -link links the
# objects into a shared library.
ifdef USE_QUESTA
CXX_FLAGS += -DQUESTA -DMTI_SYSTEMC -DDONT_USE_MTI_EXIT -D_GLIBCXX_USE_CXX11_ABI=1 -fPIC
ifdef VL_DUT
CXX_FLAGS += -DQUESTA_DUT
endif
# Questa's include/systemc holds most headers twice, at the top and under
# sysc/<dir>/, with the same content. systemc.h reads the top copies and a2c's
# channels include some by their sysc/ path, so a translation unit and a module
# it imports can read different copies, whose inline functions then carry a
# different __FILE__ in sc_assert; Clang 17 rejects them as different
# definitions in different modules. Each sysc/<dir>/ holding such a copy maps
# to the top directory, so both copies expand __FILE__ alike.
# Clang 18 and later no longer check declarations in a global module fragment
# for that (Clang 18 release notes, llvm-project #79240), so the maps are
# passed only to an older or unrecognised compiler, and always with
# QUESTA_PTRARRAY_COPY=1 (not tested without them). Both inputs select the
# flavour or the compiler, so no setting of its own chooses it.
QUESTA_CLANG_MAJOR := $(shell $(CXX) --version 2>/dev/null | sed -n 's/.*clang version \([0-9][0-9]*\).*/\1/p' | head -1)
QUESTA_SC_INC = $(QUESTA_HOME)/include/systemc
ifeq ($(if $(filter 1,$(QUESTA_PTRARRAY_COPY)),1,$(shell [ "0$(QUESTA_CLANG_MAJOR)" -ge 18 ] && echo 0 || echo 1)),1)
QUESTA_SYSC_DIRS := $(sort $(foreach h,$(wildcard $(QUESTA_SC_INC)/sysc/*/*.h $(QUESTA_SC_INC)/sysc/*/*/*.h),\
	$(if $(wildcard $(QUESTA_SC_INC)/$(notdir $(h))),$(dir $(h)))))
CXX_FLAGS += $(foreach d,$(QUESTA_SYSC_DIRS),-fmacro-prefix-map=$(d)=$(QUESTA_SC_INC)/)
# The copy of QUESTA_PTRARRAY_COPY reaches the same headers by its own paths;
# they map to Questa's directory alike.
ifeq ($(QUESTA_PTRARRAY_COPY),1)
CXX_FLAGS += $(foreach d,$(QUESTA_SYSC_DIRS),-fmacro-prefix-map=$(subst $(QUESTA_SC_INC)/,$(QUESTA_SC_COPY)/,$(d))=$(QUESTA_SC_INC)/) \
	-fmacro-prefix-map=$(QUESTA_SC_COPY)/=$(QUESTA_SC_INC)/
endif
endif
endif

ifdef VL_DUT
ifeq ($(USE_VCS)$(USE_XCELIUM)$(USE_QUESTA),)
CXX_FLAGS += -DVERILATOR
ifdef VL_COV
CXX_FLAGS += -DVL_COV
endif
LD_FLAGS += -L$(A2C_VL_BUILD_DIR) -l$(PROJECTNAME)vl_s_wrap -latomic
# The linked-in verilated library is a build output of the vl sub-make, so name it
# as a prerequisite: a re-verilate that leaves every generated V<top>.h alone
# would otherwise not relink, and the binary would keep the previous RTL.
# Wildcard-filtered because the sub-make has not run on a cold tree, where the
# binary does not exist either and links fresh.
VL_WRAP_LIB = $(wildcard $(A2C_VL_BUILD_DIR)/lib$(PROJECTNAME)vl_s_wrap.a)
# https://github.com/verilator/verilator/issues/5672
CXX_FLAGS += -Wno-sign-compare
endif
endif

# The project's flags come last so they can override a builder flag.
CXX_FLAGS += $(EXTRA_CXX_FLAGS)
LD_FLAGS  += $(EXTRA_LD_FLAGS)

# These module lists and flags are invariant for one make parse. Materialize
# them after BUILD_DIR and all conditional CXX_FLAGS are known so every emitted
# compiler command reuses the values instead of rebuilding the full strings.
CPP_MODULE_PCM := $(CPP_MODULE_SRC:%.cppm=$(BUILD_DIR)/%.pcm)
CPP_MODULE_OBJ := $(CPP_MODULE_SRC:%.cppm=$(BUILD_DIR)/%.module.o)
CPP_MODULE_FLAGS := $(foreach module,$(CPP_MODULE_NAMES),-fmodule-file=$(module)=$(call cpp_module_pcm,$(call cpp_module_src_for,$(module))))
# A module object compiles from its PCM, which needs no include path and no
# macro path map (Clang reports the maps unused there).
CPP_MODULE_OBJ_FLAGS := $(filter-out -I% -isystem/% -fmacro-prefix-map=%,$(CXX_FLAGS))

# Build-flavor stamp. The model and VL (VL_DUT=1) builds share the same
# BIN/BUILD_DIR paths and the same object files; toggling VL_DUT only changes the
# compile/link flags (adds -DVERILATOR and the vl wrapper lib), and VL_COV adds
# -DVL_COV the same way. Timestamps cannot see that flag flip, so `make all`
# after `make all VL_DUT=1` (or the reverse) would otherwise reuse objects built
# for the other flavor and run a mismatched binary (e.g. a model binary against
# a verif DUT -> unregistered <block>_verif).
# This stamp records the current flavor; the parse-time shell rewrites it only on
# a mismatch, so its mtime bumps only on an actual flip. Listing it as a
# prerequisite of every flag-carrying compile rule forces just the affected
# objects to recompile (and the binary to relink) on a flip, without changing any
# output path that downstream consumers of build/run depend on.
# The Xcelium and Questa flavors also name the release (XCELIUM_TOOLS,
# QUESTA_HOME): the objects compile against its SystemC headers.
MODEL_CXX_OPT ?= -O0
CONTAINER_CXX_OPT := $(if $(filter 1,$(A2C_DEBUG)),-O0,-O3)
BUILD_FLAVOR := $(if $(USE_VCS),vcs-,)$(if $(USE_XCELIUM),xrun-$(XCELIUM_TOOLS)-,)$(if $(USE_QUESTA),questa-$(QUESTA_HOME)-$(if $(filter 1,$(QUESTA_PTRARRAY_COPY)),ptrarray-copy-),)$(if $(VL_DUT),vl$(if $(VL_COV),-cov,),model)-$(MODEL_CXX_OPT)-$(CONTAINER_CXX_OPT)
FLAVOR_STAMP := $(BUILD_DIR)/.build_flavor
$(shell mkdir -p $(BUILD_DIR); [ "$$(cat $(FLAVOR_STAMP) 2>/dev/null)" = "$(BUILD_FLAVOR)" ] || printf '%s\n' "$(BUILD_FLAVOR)" > $(FLAVOR_STAMP))

#------------------------------------------------------------------------
# Systemc build file based targets
#------------------------------------------------------------------------

# main receipe to build the binary

# Optimization per object. The user's model code, meaning the leaf block modules
# and every .cpp outside the manifest and the builder source dirs, builds at
# MODEL_CXX_OPT (default -O0). The container block modules
# (A2C_CPP_CONTAINER_BLOCK_MODULE_FILES) build at -O3, or -O0 under A2C_DEBUG=1.
# The generated context code builds at -O3 and everything else at -O2. The level
# precedes CXX_FLAGS, so an -O in EXTRA_CXX_FLAGS wins.
CXX_OPT = -O2
MODEL_CPP_SRC := $(filter-out $(A2C_SC_GEN_SRC_FILES) $(O3_CPP_SRC) \
	$(foreach dir,$(A2C_SRC_DIRS),$(dir)/%),$(CPP_SRC))
CPP_BLOCK_MODULE_OBJ := $(foreach src,$(filter $(A2C_CPP_BLOCK_MODULE_FILES),$(CPP_MODULE_SRC)),$(call cpp_module_obj,$(src)))
CPP_CONTAINER_BLOCK_MODULE_OBJ := $(foreach src,$(filter $(A2C_CPP_CONTAINER_BLOCK_MODULE_FILES),$(CPP_MODULE_SRC)),$(call cpp_module_obj,$(src)))
MODEL_OBJ := $(MODEL_CPP_SRC:%.cpp=$(BUILD_DIR)/%.o) $(filter-out $(CPP_CONTAINER_BLOCK_MODULE_OBJ),$(CPP_BLOCK_MODULE_OBJ))
$(MODEL_OBJ): private CXX_OPT := $(MODEL_CXX_OPT)
$(CPP_CONTAINER_BLOCK_MODULE_OBJ): private CXX_OPT := $(CONTAINER_CXX_OPT)

# All .o files go to build dir. Every TU emits its own weak copy of the inline
# and template code it uses (pack, unpack, the BFMs) and the linker keeps the
# first, so the model objects link last (protecting weak copies when MODEL_CXX_OPT=-O0).
OBJ = $(filter-out $(MODEL_OBJ),$(CPP_SRC:%.cpp=$(BUILD_DIR)/%.o) $(CPP_MODULE_OBJ)) $(MODEL_OBJ)
# Gcc/Clang will create these .d files containing dependencies.
DEP = $(OBJ:%.o=%.d)
# Clang emits a .d beside each PCM; GCC's module .d comes from the .module.o and
# is already covered by $(OBJ:%.o=%.d) above.
ifndef USE_GCC
DEP += $(CPP_MODULE_PCM:%.pcm=%.d)
endif

# Actual target of the binary - depends on all .o files and, under VL_DUT, on the
# verilated library LD_FLAGS links in. Only the objects are named on the command
# line, once each ($^ drops an object listed twice); the library reaches the link
# through -l.
$(BIN_DIR)/$(BIN) : $(OBJ) $(VL_WRAP_LIB)
ifeq ($(USE_VCS)$(USE_XCELIUM)$(USE_QUESTA),)
    # Create build directories - same structure as sources.
	mkdir -p $(@D)
    # Just link all the object files.
	$(CXX) -o $@ $(filter-out $(VL_WRAP_LIB),$^) $(LD_FLAGS)
endif

# -O3 compiles: the systemc runtime files above, the user's EXTRA_O3_CPP_SRC and
# the generated context files, which hold the types, pack/unpack code and address
# definitions every block calls. The context files come from the manifest: this
# rule takes the firmware context .cpp (A2C_CPP_CONTEXT_SRC_FILES), and the module
# object rules below take the context modules (A2C_CPP_CONTEXT_MODULE_FILES).
# $(sort) drops a file listed twice, as when an older rundir Makefile still names
# the context sources in EXTRA_O3_CPP_SRC.
$(sort $(O3_CPP_SRC:%.cpp=$(BUILD_DIR)/%.o)): $(BUILD_DIR)/%.o: %.cpp $(CPP_MODULE_DEPS) $(FLAVOR_STAMP)
	mkdir -p $(@D)
	$(CXX) -O3 $(CXX_FLAGS) -MMD -MP -c $< -o $@

# Rule to compile all other .cpp files
# -MMD writes a .d file beside the .o; -MP adds a phony target per header it
# names, so a header that a later build no longer produces (a simulator shell
# after `clean`, a deleted source) does not stop the build.
$(BUILD_DIR)/%.o : %.cpp $(CPP_MODULE_DEPS) $(FLAVOR_STAMP)
	mkdir -p $(@D)
	$(CXX) $(CXX_OPT) $(CXX_FLAGS) -MMD -MP -c $< -o $@

# Rules to build generated C++20 module interfaces to linkable objects. Clang
# precompiles each interface to a PCM and then compiles that PCM to an object;
# GCC does both in a single step and writes the CMI to the module cache. The
# import-ordering edges below apply to whichever artifact the active compiler
# produces (CPP_MODULE_DEPS): .pcm for Clang, .module.o for GCC.
CPP_CONTEXT_MODULE_OBJ = $(foreach src,$(filter $(A2C_CPP_CONTEXT_MODULE_FILES),$(CPP_MODULE_SRC)),$(call cpp_module_obj,$(src)))
ifndef USE_GCC

# Clang: precompile the interface unit to a PCM, then compile the PCM to an
# object. The module flags are supplied at both stages because an interface may
# import another generated interface.
$(BUILD_DIR)/%.pcm : %.cppm $(FLAVOR_STAMP)
	mkdir -p $(@D)
	$(CXX) $(CXX_FLAGS) -MMD -MP --precompile -x c++-module $< -o $@

$(foreach module,$(CPP_MODULE_NAMES),$(eval $(call cpp_module_pcm,$(call cpp_module_src_for,$(module))): $(call cpp_module_import_pcms,$(module))))

# A block-module unit (`<block>.cppm`) includes its `<block>Base.h` in the
# global module fragment, and that header `import`s the block's context types
# module. The module scanner sees only the .cppm's own `import` lines, so that
# transitive dependency is invisible to the edge above. Order every
# block-module pcm after all context (A2C_CPP_CONTEXT_MODULE_FILES) pcms; the context
# modules' own inter-dependencies are already captured by the import-name scan.
CPP_CONTEXT_MODULE_PCM = $(foreach src,$(filter $(A2C_CPP_CONTEXT_MODULE_FILES),$(CPP_MODULE_SRC)),$(call cpp_module_pcm,$(src)))
$(foreach src,$(filter-out $(A2C_CPP_CONTEXT_MODULE_FILES),$(CPP_MODULE_SRC)),$(eval $(call cpp_module_pcm,$(src)): $(CPP_CONTEXT_MODULE_PCM)))

.SECONDARY: $(CPP_MODULE_PCM)

$(BUILD_DIR)/%.module.o : $(BUILD_DIR)/%.pcm $(FLAVOR_STAMP)
	mkdir -p $(@D)
	$(CXX) $(CXX_OPT) $(CPP_MODULE_OBJ_FLAGS) -c $< -o $@

# The context modules' code generation runs at -O3. The optimization level
# applies only to the object, so every PCM carries the same flags.
$(CPP_CONTEXT_MODULE_OBJ): private CXX_OPT := -O3

else

# GCC: one step compiles the interface unit to its object and emits the CMI into
# the module cache (keyed by module name). Full CXX_FLAGS are used because the
# interface's global module fragment includes headers (e.g. `<block>Base.h`).
$(BUILD_DIR)/%.module.o : %.cppm $(FLAVOR_STAMP)
	mkdir -p $(@D)
	$(CXX) $(CXX_OPT) $(CXX_FLAGS) -MMD -MP -x c++ -c $< -o $@

# The context modules compile at -O3. Their CMIs come from this same compile.
$(CPP_CONTEXT_MODULE_OBJ): private CXX_OPT := -O3

# Same ordering as the Clang path, expressed over the .module.o targets since
# GCC produces the CMI as a side effect of the object compile.
$(foreach module,$(CPP_MODULE_NAMES),$(eval $(call cpp_module_obj,$(call cpp_module_src_for,$(module))): $(call cpp_module_import_objs,$(module))))
$(foreach src,$(filter-out $(A2C_CPP_CONTEXT_MODULE_FILES),$(CPP_MODULE_SRC)),$(eval $(call cpp_module_obj,$(src)): $(CPP_CONTEXT_MODULE_OBJ)))

endif

# Include all .d files
-include $(DEP)

ifdef USE_VCS
include $(A2C_ROOT)/include/make/a2c-vcs.mk
endif
ifdef USE_XCELIUM
include $(A2C_ROOT)/include/make/a2c-xrun.mk
endif
ifdef USE_QUESTA
include $(A2C_ROOT)/include/make/a2c-questa.mk
endif

#------------------------------------------------------------------------
# Systemc build phony targets
#------------------------------------------------------------------------

.PHONY : all clean
.DEFAULT_GOAL = all

all: gen
ifdef VL_DUT
ifeq ($(USE_VCS)$(USE_XCELIUM)$(USE_QUESTA),)
	mkdir -p $(A2C_VL_BUILD_DIR) && $(MAKE) -C $(A2C_VL_BUILD_DIR) -f $(A2C_ROOT)/include/make/a2c-vl-build-entry.mk vlwrap REPO_ROOT=$(REPO_ROOT) VL_CXX='$(VL_CXX)' VL_CXX_FLAGS='$(VL_CXX_FLAGS)' VL_LD_FLAGS='$(VL_LD_FLAGS)'
endif
endif
	$(MAKE) $(BIN_DIR)/$(BIN)

clean::
	$(RM) -rf simx.*
	# GCC C++20 module cache, written to the make working directory.
	$(RM) -rf gcm.cache

help::
	@echo "  all     	- Build the project binary"
	@echo "  compdb  	- Generate compile_commands.json for clangd"
	@echo "  clangd  	- Generate .clangd configuration for IDE"
	@echo "Makefile Runtime Variables:"
	@echo "  VL_DUT=1	- Build verilator wrapper for the DUT instances"
	@echo "  VL_TIMING=1	- Verilate and lint with --timing"
	@echo "  USE_VCS=1	- Compile for VCS and link with vcs (RTL DUT elaborated by VCS; VL_DUT= stops: model tests run natively)"
	@echo "  USE_XCELIUM=1	- Compile for Xcelium and build its snapshot with xrun (RTL DUT elaborated by Xcelium; VL_DUT= stops: model tests run natively)"
	@echo "  USE_QUESTA=1	- Compile for Questa and build its optimized design with vlog/sccom/vopt (RTL DUT elaborated by Questa; VL_DUT= stops: model tests run natively)"

#------------------------------------------------------------------------
# Generate compile_commands.json for clangd/OpenCode
#------------------------------------------------------------------------

# Capture only the object graph: generation and linking do not contribute C++
# compilation database entries. The normal pass already covers every C++ source.
# A second VL_DUT pass is useful only when a wrapper directory contains a
# compiled .cpp source whose command needs -DVERILATOR; generated wrapper headers
# and SystemVerilog files do not create compile_commands entries.
.PHONY: compdb-capture
compdb-capture: $(OBJ)

COMPDB_VL_CPP_SRC := $(foreach dir,$(A2C_VL_WRAP_DIRS),$(wildcard $(dir)/*.cpp))
ifeq ($(strip $(COMPDB_VL_CPP_SRC)),)
COMPDB_VL_CAPTURE =
COMPDB_MAKE_N_FILES = $(GEN_BUILD_DIR)/compdb.model.make-n.txt
else
COMPDB_VL_CAPTURE = $(MAKE) -n -B compdb-capture VL_DUT=1 > $(GEN_BUILD_DIR)/compdb.vl.make-n.txt \
	|| { echo "compdb: VL dry-run failed; building compile DB from the model pass only"; : > $(GEN_BUILD_DIR)/compdb.vl.make-n.txt; }
COMPDB_MAKE_N_FILES = $(GEN_BUILD_DIR)/compdb.model.make-n.txt $(GEN_BUILD_DIR)/compdb.vl.make-n.txt
endif

.PHONY: compdb
compdb:
	@mkdir -p $(GEN_BUILD_DIR)
	@$(MAKE) -n -B compdb-capture > $(GEN_BUILD_DIR)/compdb.model.make-n.txt
	@$(COMPDB_VL_CAPTURE)
	@python3 $(A2C_ROOT)/pysrc/gen_compile_commands.py \
		$(COMPDB_MAKE_N_FILES) \
		$(REPO_ROOT)/compile_commands.json \
		--directory $(PROJECT_RUNDIR) --compiler $(CXX) >/dev/null
	@echo "Generated $(REPO_ROOT)/compile_commands.json"

#------------------------------------------------------------------------
# Generate .clangd configuration for IDE
#------------------------------------------------------------------------
.PHONY: clangd
clangd: compdb
	@echo "Generating .clangd configuration..."
	@( \
		echo "# Auto-generated from Makefile - DO NOT EDIT MANUALLY"; \
		echo "# Regenerate with: make clangd"; \
		echo ""; \
		echo "CompileFlags:"; \
		echo "  Add:"; \
		for flag in $(filter-out -m% -Wfatal-errors -g -fmodule-file=% $(CPP_INCLUDES), $(CXX_FLAGS)); do \
			echo "    - $$flag"; \
		done; \
		for inc in $(CPP_INCLUDES); do \
			echo "    - $$inc"; \
		done; \
		echo "  Compiler: $(CXX)"; \
		echo "  Remove:"; \
		echo "    - -m*"; \
		echo "    - -W*fatal-errors"; \
		echo "    - -fmodule-file=*"; \
		echo ""; \
		echo "Diagnostics:"; \
		echo "  Suppress:"; \
		echo "    - module_unimported_use"; \
		echo "  UnusedIncludes: None"; \
		echo ""; \
		echo "InlayHints:"; \
		echo "  Enabled: Yes"; \
		echo "  ParameterNames: Yes"; \
		echo "  DeducedTypes: Yes"; \
		echo ""; \
		echo "Hover:"; \
		echo "  ShowAKA: Yes"; \
	) > $(REPO_ROOT)/.clangd
	@echo "Generated $(REPO_ROOT)/.clangd"
	@echo "Reload your IDE to apply changes"
