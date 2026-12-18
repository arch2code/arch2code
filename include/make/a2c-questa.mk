# Questa flow: vlog compiles the RTL into one DUT library, sccom links the
# SystemC objects into the SystemC library beside a small sccom-compiled sc_main
# (common/systemc/questa/questa_sc_main.cpp), vopt elaborates one optimized
# design per DUT topology, and build/run_<topology> is a script that runs it
# with vsim, the test's + arguments passed to vsim as plusargs and the rest as
# -sc_arg, as the Xcelium script does; the command line matches the other flows. The libraries and the ini file live in
# QUESTA_RUNDIR; every topology of a build shares the two libraries, so only
# vopt runs per topology. a2c-systemc.mk checks QUESTA_HOME.

VLIB  ?= $(QUESTA_HOME)/bin/vlib
VLOG  ?= $(QUESTA_HOME)/bin/vlog
SCCOM ?= $(QUESTA_HOME)/bin/sccom
VOPT  ?= $(QUESTA_HOME)/bin/vopt
VSIM  ?= $(QUESTA_HOME)/bin/vsim

# -64 everywhere: without it sccom selects the 32-bit GCC of the install.
# -mfcu compiles the vlog command line as one compilation unit, as Verilator
# and xrun do, so a2c.f's flops.sv macros (`DFF_INST) reach the RTL.
QUESTA_VLOG_OPTS ?= -64 -mfcu -sv -timescale 1ns/1ps
# DONT_USE_MTI_EXIT keeps exit() a function; the Clang objects define it too.
QUESTA_SCCOM_OPTS ?= -64 -DDONT_USE_MTI_EXIT
# sc_main is the top; -noscmainscopename keeps it out of the instance names.
# 10003 is the note that sc_main calls exit (questa_sc_main.cpp passes the
# test's exit code on that way). -enablescstdout shows what a2c prints while
# vopt elaborates, an elaboration failure's message included.
QUESTA_VOPT_OPTS ?= -64 -noscmainscopename -suppress 10003 -enablescstdout
# -batch writes no transcript file and returns sc_main's exit code; -nolog
# keeps it so for a site whose ini names a TranscriptFile, as concurrent runs
# share QUESTA_RUNDIR. -t 1ps matches the RTL's -timescale. -scasyncupdate
# enables async_request_update(), which Questa disables by default and a2c's
# asyncEvent (firmware threads, sockets) calls.
QUESTA_VSIM_OPTS ?= -64 -batch -nolog -t 1ps -noscmainscopename -suppress 10003 -scasyncupdate
# The Tcl the simulation runs. A project replaces it to wrap the run, e.g.
# QUESTA_VSIM_DO = do $(REPO_ROOT)/include/make/my.tcl, with a script that ends
# in run -all. The run script passes it in double quotes, so its shell expands
# a $ and removes " and ': quote Tcl with braces, or use a do file. onerror/onbreak: under -batch, an error that stops the run (a
# Fatal SystemC error, an HDL $fatal) would otherwise end vsim with code 0.
QUESTA_VSIM_DO ?= onerror {quit -code 1}; onbreak {quit -code 1}; run -all

# The HDL library is a2c_dut and the SystemC library a2c_sc, each a directory in
# QUESTA_RUNDIR (clean and .gitignore name them).
# a2c's instance names join with '.', and Questa's SystemC names follow
# PathSeparator, so the flow reads its own ini; it takes everything else,
# library mappings included, from the install's. a2c's transactional models
# run millions of delta cycles at one time, and Questa's default IterationLimit
# stops a run at 10 million.
QUESTA_INI = $(QUESTA_RUNDIR)/a2c_questa.ini
$(shell mkdir -p $(QUESTA_RUNDIR); t=$$(printf '%s\n' '[Library]' 'others = $$MODEL_TECH/../questa.ini' '[vsim]' 'PathSeparator = .' 'IterationLimit = 1000000000'); \
	[ "$$(cat $(QUESTA_INI) 2>/dev/null)" = "$$t" ] || printf '%s\n' "$$t" > $(QUESTA_INI))

# Boost enters the shared-library link, so it must be a shared or PIC library
# (BOOST_LIBS, shared with the other flows in a2c-systemc.mk). sccom -link
# passes the -L/-l words to its linker as given.
QUESTA_LD_LIBS = $(BOOST_LIBS) -ldl -lrt -lpthread $(A2C_LAYER_LD_FLAGS) $(EXTRA_LD_FLAGS)

QUESTA_STAMP_DIR = $(BUILD_DIR)/questa
QUESTA_SC_MAIN = $(A2C_ROOT)/common/systemc/questa/questa_sc_main.cpp
# The ptrarray specializations the stub defines (and systemc.h declares extern).
QUESTA_PTRARRAY_DEF = $(A2C_ROOT)/common/systemc/questa/a2c_questa_ptrarray.def

# The HDL: the arguments of a2c-xrun.mk's DUT library. vlog compiles in
# command-line order, the HDL hooks and EXTRA_QUESTA_VLOG_OPTS after a2c.f.
QUESTA_INCDIRS = $(addprefix +incdir+,$(A2C_VL_WRAP_DIRS))
QUESTA_TOP_SV = $(sort $(foreach t,$(A2C_VL_TOPS),$(A2C_VL_SV_$(t))))
ifdef VL_DUT
QUESTA_VLOG_ARGS = $(strip $(QUESTA_VLOG_OPTS) -work a2c_dut -F $(A2C_ROOT)/common/systemVerilog/a2c.f \
	$(A2C_HDL_ARGS) $(EXTRA_QUESTA_VLOG_OPTS) \
	-F $(A2C_RTL_DOT_F) $(A2C_SV_FILES) $(QUESTA_INCDIRS) $(QUESTA_TOP_SV))
# vlog reaches the X/Z checkers and a builder layer's -y units through the same
# -y dirs as xrun, so they are prerequisites here too (a2c-xrun.mk).
QUESTA_HDL_DEPS = $(wildcard $(A2C_SV_DEP_FILES) $(EXTRA_SV_GEN_FILES)) $(A2C_RTL_DOT_F) $(QUESTA_TOP_SV) $(A2C_HDL_DEPS) \
	$(wildcard $(A2C_ROOT)/interfaces/*/*_xcheck.sv) $(A2C_ROOT)/common/systemVerilog/a2c_xcheck.svh \
	$(A2C_LAYER_VCS_LIB_SV_FILES)
QUESTA_VLOG_STAMP = $(QUESTA_STAMP_DIR)/vlog
QUESTA_VOPT_LIBS = -L a2c_dut -L a2c_sc
# The foreign-module shells the registrars include are generated under .gen/vl.
$(A2C_VL_REGISTRAR_SRC:%.cpp=$(BUILD_DIR)/%.o): $(VL_BOUNDARY_STAMP)
else
QUESTA_VLOG_STAMP =
QUESTA_VOPT_LIBS = -L a2c_sc
endif

# Each tool command's arguments are recorded at parse time, so a change reruns
# that step even when no named file's mtime moves. Each record starts with the
# tools the step runs, so another release reruns it too. The records are
# stripped: an empty hook appended to in a sub-make adds blanks, which would
# otherwise rewrite a record on every build and rerun its step.
QUESTA_VLOG_OPTS_STAMP = $(QUESTA_STAMP_DIR)/vlog_opts
QUESTA_VLOG_RECORD = $(strip $(VLIB) $(VLOG) $(QUESTA_VLOG_ARGS))
QUESTA_SCLINK_ARGS = $(strip $(VLIB) $(SCCOM) $(QUESTA_SCCOM_OPTS) $(QUESTA_LD_LIBS))
QUESTA_SCLINK_OPTS_STAMP = $(QUESTA_STAMP_DIR)/sclink_opts
$(shell mkdir -p $(QUESTA_STAMP_DIR); \
	[ "$$(cat $(QUESTA_VLOG_OPTS_STAMP) 2>/dev/null)" = "$(QUESTA_VLOG_RECORD)" ] || printf '%s\n' "$(QUESTA_VLOG_RECORD)" > $(QUESTA_VLOG_OPTS_STAMP); \
	[ "$$(cat $(QUESTA_SCLINK_OPTS_STAMP) 2>/dev/null)" = "$(QUESTA_SCLINK_ARGS)" ] || printf '%s\n' "$(QUESTA_SCLINK_ARGS)" > $(QUESTA_SCLINK_OPTS_STAMP))

ifdef VL_DUT
$(QUESTA_VLOG_STAMP): $(QUESTA_HDL_DEPS) $(QUESTA_VLOG_OPTS_STAMP)
	cd $(QUESTA_RUNDIR) && rm -rf a2c_dut && $(VLIB) a2c_dut && $(VLOG) $(QUESTA_VLOG_ARGS)
	touch $@
endif

# sccom -link needs at least one object sccom compiled itself, which the
# sc_main stub is; the Clang objects then join it in the library's systemc.so.
# $(OBJ) names an object twice when its source is both in a source directory
# and on EXTRA_CPP_SRC; the link takes the objects from $^, which lists each
# prerequisite once, as the native link does.
# The link names every object by its absolute path, so, as a2c-xrun.mk's
# snapshot command, it is written to a script the shell reads from disk: a
# recipe line is one /bin/sh -c argument, capped at 128 KiB (MAX_ARG_STRLEN).
QUESTA_SCLINK_STAMP = $(QUESTA_STAMP_DIR)/sclink
QUESTA_SCLINK_SH = $(QUESTA_STAMP_DIR)/sclink.sh
$(QUESTA_SCLINK_STAMP): $(OBJ) $(QUESTA_SC_MAIN) $(QUESTA_PTRARRAY_DEF) $(QUESTA_SCLINK_OPTS_STAMP)
	$(file >$(QUESTA_SCLINK_SH),cd $(QUESTA_RUNDIR) && rm -rf a2c_sc && $(VLIB) a2c_sc && \
	$(SCCOM) $(QUESTA_SCCOM_OPTS) -work a2c_sc $(QUESTA_SC_MAIN) && \
	$(SCCOM) $(QUESTA_SCCOM_OPTS) -work a2c_sc -link $(filter %.o,$^) $(QUESTA_LD_LIBS))
	@echo "sccom -link: $(QUESTA_SCLINK_SH) ($$(wc -c < $(QUESTA_SCLINK_SH)) bytes)"
	/bin/sh $(QUESTA_SCLINK_SH)
	touch $@

# One optimized design per DUT topology, in its own library so the vopt runs of
# a regression build write to separate directories. vopt runs sc_main to
# elaborate the topology (main.cpp returns at the first sc_start), so it needs
# the testbench command line the design is later run with. Dots in the
# topology name would read as library.unit, so the library and the design unit
# spell them __.
QUESTA_SNAPSHOT = opt_$(subst .,__,$(DUT_TOPOLOGY))
QUESTA_OPT_LIB = a2c_opt_$(subst .,__,$(DUT_TOPOLOGY))
QUESTA_SNAP_STAMP_DIR = $(QUESTA_STAMP_DIR)/$(QUESTA_OPT_LIB)
QUESTA_VOPT_ARGS = $(strip $(QUESTA_VOPT_OPTS) $(EXTRA_QUESTA_VOPT_OPTS) $(QUESTA_VOPT_LIBS) a2c_sc.sc_main \
	$(addprefix -sc_arg ,$(DUT_ELAB_ARGS)))
QUESTA_VOPT_OPTS_STAMP = $(QUESTA_SNAP_STAMP_DIR)/opts
QUESTA_VOPT_RECORD = $(strip $(VLIB) $(VOPT) $(QUESTA_VOPT_ARGS))
$(shell mkdir -p $(QUESTA_SNAP_STAMP_DIR); [ "$$(cat $(QUESTA_VOPT_OPTS_STAMP) 2>/dev/null)" = "$(QUESTA_VOPT_RECORD)" ] || printf '%s\n' "$(QUESTA_VOPT_RECORD)" > $(QUESTA_VOPT_OPTS_STAMP))

QUESTA_STAMP = $(QUESTA_SNAP_STAMP_DIR)/snapshot
$(QUESTA_STAMP): $(QUESTA_SCLINK_STAMP) $(QUESTA_VLOG_STAMP) $(QUESTA_VOPT_OPTS_STAMP)
	cd $(QUESTA_RUNDIR) && rm -rf $(QUESTA_OPT_LIB) && $(VLIB) $(QUESTA_OPT_LIB) && \
	$(VOPT) -ini $(QUESTA_INI) -work $(QUESTA_OPT_LIB) $(QUESTA_VOPT_ARGS) -o $(QUESTA_SNAPSHOT) -l vopt_$(DUT_TOPOLOGY).log
	touch $@

# vsim resolves the HDL units SystemC instantiates by name again, so it searches
# the libraries vopt did. The script carries the licence setting the build ran
# with, so a test launched outside this make environment finds the same
# servers. Its vsim, per-simulation options and licence setting are recorded so
# a change rewrites the script.
QUESTA_RUN_ARGS = $(QUESTA_VSIM_OPTS) $(EXTRA_QUESTA_VSIM_OPTS)
QUESTA_R_OPTS_STAMP = $(QUESTA_SNAP_STAMP_DIR)/r_opts
QUESTA_R_OPTS = $(strip $(VSIM) $(QUESTA_RUN_ARGS) $(QUESTA_VSIM_DO) $(SALT_LICENSE_SERVER))
$(shell [ "$$(cat $(QUESTA_R_OPTS_STAMP) 2>/dev/null)" = "$(QUESTA_R_OPTS)" ] || printf '%s\n' "$(QUESTA_R_OPTS)" > $(QUESTA_R_OPTS_STAMP))

# vsim exits 0 after an HDL $error or a failed assertion, even under the
# onerror handler, so the script passes vsim's output through and fails the run
# on a "# ** Error", "# ** Fatal" or "# ** Failure" line: vsim's own non-zero
# exit code wins, else 1. The exit code follows on a line of its own, since a
# crashed vsim can stop mid-line.
QUESTA_LOG_CHECK = awk "/^a2c_vsim_rc=/ { rc = substr(\$$0, 13); next } { print; fflush() } \
	/^\# \\*\\* (Error|Fatal|Failure)/ { e++ } \
	END { if (rc != 0) exit rc; if (e) { print \"a2c: vsim reported \" e \" error line(s)\" > \"/dev/stderr\"; exit 1 } }"

$(BIN_DIR)/$(BIN): $(QUESTA_STAMP) $(QUESTA_R_OPTS_STAMP)
	mkdir -p $(@D)
	printf '%s\n' '#!/bin/sh' \
		$(if $(SALT_LICENSE_SERVER),'export SALT_LICENSE_SERVER="$(SALT_LICENSE_SERVER)"') \
		'for a; do case "$$a" in +*) set -- "$$@" "$$a" ;; *) set -- "$$@" -sc_arg "$$a" ;; esac; shift; done' \
		'cd $(QUESTA_RUNDIR) || exit 1' \
		'{ $(VSIM) -ini $(QUESTA_INI) $(QUESTA_RUN_ARGS) -lib $(QUESTA_OPT_LIB) $(QUESTA_VOPT_LIBS) $(QUESTA_SNAPSHOT) "$$@" -do "$(QUESTA_VSIM_DO)" 2>&1; rc=$$?; echo; echo "a2c_vsim_rc=$$rc"; } | $(QUESTA_LOG_CHECK)' > $@
	chmod +x $@

help::
	@echo "  QUESTA_HOME                      - Questa release directory, holding bin/vsim (required with USE_QUESTA=1)"
	@echo "  QUESTA_PTRARRAY_COPY=1           - build against a copy of Questa's SystemC headers whose ptrarray.h defines"
	@echo "                                     m_default_init_size in the class (Siemens case #02437403); off by default"
	@echo "  questa_snapshots                 - build run_model and one optimized design per DUT_TOPOLOGIES entry"
	@echo "                                     (<inst>:<cfg>[,<cfg>]... with cfg = verif|model[:tandem]; normally set from the regression file build command)"

# Regression snapshots: run_model, whose build also compiles the HDL and links
# the shared SystemC library once, then one vopt per DUT_TOPOLOGY_LIST entry,
# each in its own library, so they run in parallel. dutRun.py maps a test's
# arguments to the snapshot with the same naming.
ifeq ($(VL_DUT),)
ifneq ($(filter questa_snapshots,$(MAKECMDGOALS)),)
$(error questa_snapshots builds the DUT snapshots; VL_DUT= selects the model-only snapshot)
endif
endif
QUESTA_SNAPSHOTS = $(addprefix questa_snapshot+,$(subst :,+,$(DUT_TOPOLOGY_LIST)))

.PHONY: questa_snapshots
questa_snapshots: gen
	+$(MAKE) VL_INST= $(BIN_DIR)/run_model
	+$(MAKE) $(QUESTA_SNAPSHOTS)

questa_snapshot+%:
	+$(call dut_topology_make,$(subst +,:,$*)) all
