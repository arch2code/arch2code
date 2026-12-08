A2C_ROOT = $(shell git rev-parse --show-toplevel)
REPO_ROOT = $(A2C_ROOT)/verif/bfmBench

PROJECTNAME = bfmBench
TB_TOP_MODULE = bfmBench
HDL_TOP_MODULE = bfmBench

A2C_PRJ_YAML = $(REPO_ROOT)/prj/project.yaml

# The bench helpers shared with other BFM benches.
EXTRA_CPP_INCLUDES += -I$(A2C_ROOT)/verif/bfmBenchCommon/model

# The bench RTL checks the interface rules with SVA, which the co-simulation
# build compiles in only with --assert.
EXTRA_VERILATOR_OPTS += --assert

# popAckRelay's UVM test package includes bfmBenchShared.svh. Under VCS,
# VCS_UVM_OTHER_VLOGAN (include/make/a2c-vcs.mk) analyses the test package of
# each top other than UVM_TOP without rtl.f's +incdir+ entries, so the file is
# not found. This line puts the directory on the HDL hook as well. Remove it
# once VCS_UVM_OTHER_VLOGAN passes those entries.
EXTRA_HDL_INCDIRS += $(A2C_ROOT)/verif/bfmBenchCommon/rtl

-include $(A2C_ROOT)/pro/include/make/a2cPro.mk
include $(A2C_ROOT)/include/make/a2c-common.mk

# Xcelium elaborates every uninstantiated unit as a top, and the bench top's
# RTL alone leaves its interface ports' types unbound, so $bits() of their
# members in the lanes fails each RTL snapshot with *E,URCEN. No run
# instantiates it; a run replaces one child instance with its wrapper.
ifdef USE_XCELIUM
A2C_SV_FILES := $(filter-out $(REPO_ROOT)/rtl/bfmBench.sv,$(A2C_SV_FILES))
endif
