#------------------------------------------------------------------------
# Check mandatory variables are set when including this makefile
#------------------------------------------------------------------------

ifndef REPO_ROOT
$(error REPO_ROOT is not set - please set to the root of your repository)
endif
ifndef PROJECTNAME
$(error PROJECTNAME is not set - please set to the name of your project)
endif

#------------------------------------------------------------------------
# Systemc build global variables
#------------------------------------------------------------------------

# Verilate threads, and the --build job count when no outer jobserver exists.
VL_JOBS ?= 4
# An RTL elaboration $fatal or $error stops the build; every other Verilator warning stays non-fatal.
VERILATOR_OPTS = -sc -sv --trace --trace-structs --trace-params --pins-bv 2 $(VL_TIMING_OPT) --build -Wno-fatal -Werror-USERFATAL -Werror-USERERROR -DVL_DUT -MMD
# verilated.mk names the compiler Verilator was built with, and its flags suit
# that compiler. A Clang build swaps in the project's Clang; USE_GCC keeps
# Verilator's own.
ifndef USE_GCC
VERILATOR_OPTS += -MAKEFLAGS CXX=$(CXX) -MAKEFLAGS LINK=$(CXX)
endif
VERILATOR_CFLAG_OPTS = -std=$(C_STD_VER) -DSC_CPLUSPLUS=201703L -DSC_INCLUDE_DYNAMIC_PROCESSES

ifdef VL_COV
VERILATOR_OPTS += --coverage
endif

# Builder options, then the project's hooks. -CFLAGS is one quoted argument.
# The recipes add -j $(VL_JOBS) after the hooks. Verilator takes the first -j,
# so a project -j wins. The options stamps leave out the job count, so a
# VL_JOBS change does not re-verilate.
VL_VERILATE = verilator $(VERILATOR_OPTS) $(VERILATOR_USER_OPTS) $(EXTRA_VERILATOR_OPTS) $(EXTRA_VL_OPTS) -CFLAGS '$(strip $(VERILATOR_CFLAG_OPTS) $(EXTRA_VL_CFLAGS))'

# Compiler and flags for Verilator's own make, which builds the verilated model
# and runtime with the compiler Verilator was configured with unless overridden.
# A build whose SystemC side uses another compiler sets these in the parent
# make; a2c-systemc.mk passes them down.
ifdef VL_CXX
VERILATOR_OPTS += -MAKEFLAGS CXX=$(VL_CXX) -MAKEFLAGS LINK=$(VL_CXX)
endif
ifdef VL_CXX_FLAGS
VERILATOR_OPTS += -CFLAGS '$(VL_CXX_FLAGS)'
endif
ifdef VL_LD_FLAGS
VERILATOR_OPTS += -LDFLAGS '$(VL_LD_FLAGS)'
endif

# Every argument of a per-top verilate except its own wrapper and -top. The
# hooks and source lists are part of the verilation, so they are recorded and a
# change re-verilates each top even when no named file's mtime moves.
# Wrapper speed-ups, on while VL_A2C_FAST is 1, true or yes (the default is 1;
# 0 or any other value turns them off, as the A2C_* run-time switches read by
# a2cEnvOn()). Automatically disabled when --threads is passed to Verilator.
# a2c_vl_pins.h replaces the SystemC pin macros in the model's precompiled
# header (skips a write of an unchanged output via a per-port cache slot and
# thread_local sc_bv temporary, reads standard sc_signal inputs through a cached
# pointer). vl_ico_gate.py patches each generated top between verilate and
# compile, so the input-combinational region runs only after a non-clock input
# changed. Verilator --build runs its C++ make as $MAKE once the sources are
# written, so each top's verilate gets MAKE set to VL_TOP_MAKE in its
# environment (below the rule); the script patches the top, then runs make with
# the same arguments. The recipe itself is unchanged, so its jobserver and
# dry-run handling stay as they are. With VL_A2C_FAST=0 none of this applies.
VL_A2C_FAST ?= 1
VL_THREADS_OPT = $(filter --threads --threads=%,$(VERILATOR_OPTS) $(VERILATOR_USER_OPTS) $(EXTRA_VERILATOR_OPTS) $(EXTRA_VL_OPTS))
VL_A2C_FAST_ON = $(if $(VL_THREADS_OPT),,$(filter 1 true yes,$(strip $(VL_A2C_FAST))))
ifneq ($(VL_A2C_FAST_ON),)
# A patched top includes a2cEnv.h by name, so common/systemc goes on the
# include path of its C++ compile. Performance defaults precede project hooks
# (VERILATOR_USER_OPTS / EXTRA_VERILATOR_OPTS / EXTRA_VL_OPTS) so project
# overrides for --x-assign, --x-initial, --output-split, etc. win.
VL_OPT_ARCH ?= -march=native
VL_TOP_PERF_DEFAULTS = -O3 --x-assign fast --x-initial fast --output-split 0 --output-split-cfuncs 0
VL_TOP_EXTRA = -CFLAGS -O3 $(if $(strip $(VL_OPT_ARCH)),-CFLAGS '$(strip $(VL_OPT_ARCH))') --compiler-include $(A2C_ROOT)/common/verilator/a2c_vl_pins.h -CFLAGS -I$(A2C_ROOT)/common/systemc
VL_TOP_FAST_DEPS = $(A2C_ROOT)/common/verilator/vl_ico_gate.py $(A2C_ROOT)/common/verilator/a2c_vl_pins.h $(A2C_ROOT)/common/systemc/a2cEnv.h $(A2C_ROOT)/common/systemc/bfmClockEdge.h
VL_TOP_MAKE = python3 $(A2C_ROOT)/common/verilator/vl_ico_gate.py --make
endif
VL_TOP_VERILATE = verilator $(VERILATOR_OPTS) $(VL_TOP_PERF_DEFAULTS) $(VERILATOR_USER_OPTS) $(EXTRA_VERILATOR_OPTS) $(EXTRA_VL_OPTS) -CFLAGS '$(strip $(VERILATOR_CFLAG_OPTS) $(EXTRA_VL_CFLAGS))'$(if $(VL_TOP_EXTRA), $(VL_TOP_EXTRA)) -F $(A2C_ROOT)/common/systemVerilog/a2c.f $(A2C_HDL_ARGS) \
	-F $(A2C_RTL_DOT_F) $(A2C_SV_FILES) $(addprefix +incdir+,$(A2C_VL_WRAP_DIRS))
VL_OPTS_STAMP = $(A2C_VL_BUILD_DIR)/verilate_opts
$(shell mkdir -p $(A2C_VL_BUILD_DIR); [ "$$(cat $(VL_OPTS_STAMP) 2>/dev/null)" = "$(VL_TOP_VERILATE)" ] || printf '%s\n' "$(VL_TOP_VERILATE)" > $(VL_OPTS_STAMP))

# The runtime objects depend on the compiler and option hooks only, so they get
# their own record of the bare verilate command.
VL_RUNTIME_OPTS_STAMP = $(A2C_VL_BUILD_DIR)/verilate_runtime_opts
$(shell [ "$$(cat $(VL_RUNTIME_OPTS_STAMP) 2>/dev/null)" = "$(VL_VERILATE)" ] || printf '%s\n' "$(VL_VERILATE)" > $(VL_RUNTIME_OPTS_STAMP))

# Design SV inputs of a verilate run: the manifest's DB-derived set plus the
# user-hosted generated-region SV the manifest never lists, the same seam
# a2c-common.mk layers for generation. Wildcard-filtered because the manifest
# records intent while `make newmodule` scaffolds on disk, so a not-yet-created
# file must not become a missing prerequisite. This is the floor under the
# per-top records below, which are the only place the framework and transitive
# `include`s appear.
VL_SV_DEPS = $(wildcard $(A2C_SV_DEP_FILES) $(EXTRA_SV_GEN_FILES))

VL_DUMMY_SRC = $(A2C_ROOT)/common/verilator/vl_dummy.sv $(A2C_ROOT)/common/verilator/vl_dummy.cpp

# Verilator's -MMD record of what a verilate actually read. Its targets are the
# generated V<top>.* sources, not the object, so the prerequisite list is lifted
# out and re-hung below: obj_dir/ words are those targets (relative because
# --Mdir below is), `:` separates, `\` wraps. An absent record yields nothing,
# correct on a cold tree where the object is missing anyway.
vl_dep_prereqs = $(filter-out : \ obj_dir/%,$(file <obj_dir/$(1)/V$(1)__ver.d))

# Empty recipe per recorded prerequisite: a file the record names but a later
# release deleted forces one re-verilate instead of failing the build.
VL_DEP_PREREQS := $(sort $(foreach t,vl_dummy $(A2C_VL_TOPS),$(call vl_dep_prereqs,$(t))))
ifneq ($(VL_DEP_PREREQS),)
$(VL_DEP_PREREQS): ;
endif

# Verilated tops come from the build manifest's per-top records (A2C_VL_TOPS +
# A2C_VL_SV_<top>), not from a filename scan. Each record names its design unit
# and physical wrapper explicitly, so nothing is derived with $(notdir) and the
# library is not globbed. The per-top product is verilator's V<top>__ALL.a,
# emitted in both of its build modes (a single V<top>__ALL.o exists only while
# VM_PARALLEL_BUILDS is off, which verilator turns on for output-split models).
# The .svh body is never a record (a default-less parameterized module
# cannot be a Verilated top). Each top gets its OWN --Mdir (obj_dir/<top>) so
# concurrent verilate runs never write a shared obj_dir; the per-assembler
# VlRegistrar picks up each V<top>.h from its own Mdir on the SystemC include
# path (a2c-systemc.mk drives that from A2C_VL_TOPS).
VL_OBJ_FILES = $(foreach t,$(A2C_VL_TOPS),obj_dir/$(t)/V$(t)__ALL.a)

VL_LIB_OBJ_FILES = obj_dir/vl_dummy/verilated.o obj_dir/vl_dummy/verilated_dpi.o obj_dir/vl_dummy/verilated_vcd_c.o obj_dir/vl_dummy/verilated_threads.o

ifdef VL_COV
VL_LIB_OBJ_FILES += obj_dir/vl_dummy/verilated_cov.o
endif

# Under --timing vl_dummy carries a delay, so its verilate builds the timing
# runtime that every timing top links against.
ifneq ($(filter 1,$(VL_TIMING)),)
VL_LIB_OBJ_FILES += obj_dir/vl_dummy/verilated_timing.o
endif

#------------------------------------------------------------------------
# Systemc build file based targets
#------------------------------------------------------------------------

# Under a parallel outer make, verilator --build drops its own -j and runs its
# C++ sub-make on the jobserver named in MAKEFLAGS. The `+` keeps that jobserver
# open to the recipe (without it the sub-make falls back to one job).
# A `+` line also runs under `make -n`, so a dry run drops it.
VL_PLUS = $(if $(findstring n,$(firstword -$(MAKEFLAGS))),,+)

# Compile the verilator common runtime objects (verilated.o, verilated_dpi.o,
# verilated_vcd_c.o, verilated_threads.o) into their own Mdir. Framework sources
# and the option record only: a generated-source prerequisite would rerun this
# on every design edit. The touch marks the target current when verilator finds
# nothing to rebuild.
obj_dir/vl_dummy/Vvl_dummy: $(VL_DUMMY_SRC) $(VL_RUNTIME_OPTS_STAMP) $(call vl_dep_prereqs,vl_dummy)
	mkdir -p obj_dir/vl_dummy
	$(VL_PLUS)$(VL_VERILATE) -j $(VL_JOBS) --Mdir obj_dir/vl_dummy $(VL_DUMMY_SRC) --top vl_dummy -exe
	touch $@

# One verilate per recorded top into its own --Mdir: the explicit design unit
# (--top), the recorded physical .sv, and the recorded include search path (so a
# trampoline finds the `include`d canonical `_hdl_sv_wrapper.svh` body wherever
# it lives, including a reused child's own vl_wrap dir). The touch marks the
# archive current when verilator finds nothing to rebuild.
define vl_top_rule
obj_dir/$(1)/V$(1)__ALL.a: $(VL_SV_DEPS) $(A2C_HDL_DEPS) $(VL_OPTS_STAMP) $(call vl_dep_prereqs,$(1)) $(VL_TOP_FAST_DEPS)
	mkdir -p obj_dir/$(1)
	$$(VL_PLUS)$(VL_TOP_VERILATE) -j $(VL_JOBS) --Mdir obj_dir/$(1) $(A2C_VL_SV_$(1)) -top $(1)
	touch $$@
endef
$(foreach t,$(A2C_VL_TOPS),$(eval $(call vl_top_rule,$(t))))
# Private keeps it out of the prerequisites' variables. Given any other make
# (not -f V<top>.mk beside a V<top>.cpp), the script runs make unchanged.
ifneq ($(VL_A2C_FAST_ON),)
$(foreach t,$(A2C_VL_TOPS),$(eval obj_dir/$(t)/V$(t)__ALL.a: private export MAKE = $(VL_TOP_MAKE)))
endif

# EXTRA_VL_LIB_OBJS names objects a verilate run already builds, relative to
# this directory or under $(A2C_VL_BUILD_DIR). The builder does not compile
# them; the empty recipe only orders them after every verilate so a parallel
# build finds them in place.
ifneq ($(EXTRA_VL_LIB_OBJS),)
$(EXTRA_VL_LIB_OBJS): obj_dir/vl_dummy/Vvl_dummy $(VL_OBJ_FILES) ;
endif

# One archive for the link: the runtime objects plus every member of every
# per-top archive. ar cannot nest archives, so an MRI script adds the members
# (ADDLIB); member names carry the top's prefix, so tops never collide.
lib$(PROJECTNAME)vl_s_wrap.a: obj_dir/vl_dummy/Vvl_dummy $(VL_OBJ_FILES) $(EXTRA_VL_LIB_OBJS)
	{ echo "CREATE $@"; \
	  $(foreach o,$(VL_LIB_OBJ_FILES) $(EXTRA_VL_LIB_OBJS),echo "ADDMOD $(o)";) \
	  $(foreach a,$(VL_OBJ_FILES),echo "ADDLIB $(a)";) \
	  echo "SAVE"; echo "END"; } | ar -M
	ar -s $@

#------------------------------------------------------------------------
# Systemc build phony targets
#------------------------------------------------------------------------

.PHONY : all clean
.DEFAULT_GOAL := all

vlwrap: lib$(PROJECTNAME)vl_s_wrap.a

all : gen
	$(MAKE) vlwrap

clean::
	rm -rf lib*vl_s_wrap.a obj_dir/


help::
	@echo "  all     	- Build the verilator wrapper library"
