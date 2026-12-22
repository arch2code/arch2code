REPO_ROOT = $(shell git rev-parse --show-toplevel)/unittest/fixtures/vl-cosim-gaps
include $(REPO_ROOT)/include/make/shared.mk

include $(A2C_ROOT)/include/make/a2c-systemc.mk

.PHONY : run

run: $(BIN_DIR)/$(BIN)
	$(BIN_DIR)/$(BIN) $(TB_TOP_MODULE)
