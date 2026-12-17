# test_vl_tops_reach.py builds a copy of this tree, overriding both roots on
# the make command line.
A2C_ROOT = $(shell git rev-parse --show-toplevel)
REPO_ROOT = $(A2C_ROOT)/unittest/fixtures/vl-tops-reach

PROJECTNAME = vtRoot
TB_TOP_MODULE = vtTb
HDL_TOP_MODULE = vtPlaced

A2C_PRJ_YAML = $(REPO_ROOT)/prj/yaml/vtRootProject.yaml

-include $(A2C_ROOT)/pro/include/make/a2cPro.mk
include $(A2C_ROOT)/include/make/a2c-common.mk
