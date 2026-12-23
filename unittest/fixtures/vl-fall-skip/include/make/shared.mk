# test_vl_fall_skip_rtl.py builds copies of this tree, overriding both roots on
# the make command line; these defaults serve an in-place run.
A2C_ROOT = $(shell git rev-parse --show-toplevel)
REPO_ROOT = $(A2C_ROOT)/unittest/fixtures/vl-fall-skip

PROJECTNAME = vlFallSkip
TB_TOP_MODULE = vfsTop
HDL_TOP_MODULE = vfsTop

A2C_PRJ_YAML = $(REPO_ROOT)/prj/yaml/vlFallSkipProject.yaml

-include $(A2C_ROOT)/pro/include/make/a2cPro.mk
include $(A2C_ROOT)/include/make/a2c-common.mk
