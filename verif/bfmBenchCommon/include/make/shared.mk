A2C_ROOT = $(shell git rev-parse --show-toplevel)
REPO_ROOT = $(A2C_ROOT)/verif/bfmBenchCommon

PROJECTNAME = bfmBenchCommon
# a2c-common.mk requires these, though this project only builds db and gen.
TB_TOP_MODULE = bfmBenchCommon
HDL_TOP_MODULE = bfmBenchCommon

A2C_PRJ_YAML = $(REPO_ROOT)/prj/project.yaml

-include $(A2C_ROOT)/pro/include/make/a2cPro.mk
include $(A2C_ROOT)/include/make/a2c-common.mk
