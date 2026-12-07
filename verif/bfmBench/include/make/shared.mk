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

-include $(A2C_ROOT)/pro/include/make/a2cPro.mk
include $(A2C_ROOT)/include/make/a2c-common.mk
