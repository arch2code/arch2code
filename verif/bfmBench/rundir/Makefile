REPO_ROOT = $(shell git rev-parse --show-toplevel)/verif/bfmBench
include $(REPO_ROOT)/include/make/shared.mk

EXTRA_CPP_SRC      +=
EXTRA_CPP_INCLUDES +=
EXTRA_LD_FLAGS     +=

include $(A2C_ROOT)/include/make/a2c-systemc.mk

REGR_JOBS ?= 8

.PHONY : run regr regr-json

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
