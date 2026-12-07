REPO_ROOT = $(shell git rev-parse --show-toplevel)/verif/bfmBench
include $(REPO_ROOT)/include/make/shared.mk

EXTRA_CPP_SRC      +=
EXTRA_CPP_INCLUDES +=
EXTRA_LD_FLAGS     +=

include $(A2C_ROOT)/include/make/a2c-systemc.mk

REGR_JOBS ?= 8

.PHONY : run regr regr-json regr_uvm_xcelium regr_uvm_vcs

run: $(BIN_DIR)/$(BIN)
ifndef VL_DUT
	$(BIN_DIR)/$(BIN) $(TB_TOP_MODULE)
else
	$(BIN_DIR)/$(BIN) $(TB_TOP_MODULE) --vlInst $(HDL_TOP_MODULE)
endif

regr:
	$(A2C_ROOT)/regrLauncher.py --build -j$(REGR_JOBS) regr_bfmBench.json $(REGR_USER_OPTS)

# regr_bfmBench.json is written by mkregr.py; edit the rows there.
regr-json:
	python3 mkregr.py regr_bfmBench.json

# Farm-only: the UVM rows need Xcelium or VCS (SIMULATOR_INTEGRATION.md
# section 9.7), and neither regr nor the base bfm-bench target runs them.
# Each build command sets USE_UVM and the vendor; session.jobs, not -j, sets
# the runs in parallel.
regr_uvm_xcelium:
	$(A2C_ROOT)/regrLauncher.py --build regr_bfmBench_uvm_xcelium.json $(REGR_USER_OPTS)

regr_uvm_vcs:
	$(A2C_ROOT)/regrLauncher.py --build regr_bfmBench_uvm_vcs.json $(REGR_USER_OPTS)
