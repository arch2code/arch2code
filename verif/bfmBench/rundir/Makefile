REPO_ROOT = $(shell git rev-parse --show-toplevel)/verif/bfmBench
include $(REPO_ROOT)/include/make/shared.mk

EXTRA_CPP_SRC      +=
EXTRA_CPP_INCLUDES +=
EXTRA_LD_FLAGS     +=

include $(A2C_ROOT)/include/make/a2c-systemc.mk

REGR_JOBS ?= 8

.PHONY : run regr regr-json regr-json-uvm regr_xcelium regr_vcs regr_uvm_xcelium regr_uvm_vcs

run: $(BIN_DIR)/$(BIN)
ifndef VL_DUT
	$(BIN_DIR)/$(BIN) $(TB_TOP_MODULE)
else
	$(BIN_DIR)/$(BIN) $(TB_TOP_MODULE) --vlInst $(HDL_TOP_MODULE)
endif

regr:
	$(A2C_ROOT)/regrLauncher.py --build -j$(REGR_JOBS) regr_bfmBench.json $(REGR_USER_OPTS)

# Farm-only: the same rows on Xcelium and VCS (SIMULATOR_INTEGRATION.md
# section 5.5). Each file sets its own build command and session jobs.
regr_xcelium:
	$(A2C_ROOT)/regrLauncher.py --build regr_bfmBench_xcelium.json $(REGR_USER_OPTS)

regr_vcs:
	$(A2C_ROOT)/regrLauncher.py --build regr_bfmBench_vcs.json $(REGR_USER_OPTS)

# mkregr.py writes regr_bfmBench.json and the two simulator files; edit the
# rows there.
regr-json:
	python3 mkregr.py regr_bfmBench.json

# The UVM row and control files are written by mkregr_uvm.py; edit the
# BLOCKS table there.
regr-json-uvm:
	python3 mkregr_uvm.py

# Farm-only: the UVM rows need Xcelium or VCS (SIMULATOR_INTEGRATION.md
# section 9.7), and neither regr nor the base bfm-bench target runs them.
# Each build command sets USE_UVM and the vendor; session.jobs, not -j, sets
# the runs in parallel.
regr_uvm_xcelium:
	$(A2C_ROOT)/regrLauncher.py --build regr_bfmBench_uvm_xcelium.json $(REGR_USER_OPTS)

regr_uvm_vcs:
	$(A2C_ROOT)/regrLauncher.py --build regr_bfmBench_uvm_vcs.json $(REGR_USER_OPTS)
