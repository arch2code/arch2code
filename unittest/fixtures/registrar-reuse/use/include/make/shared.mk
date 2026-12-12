# test_registrar_reuse.py builds a copy of this tree and overrides A2C_ROOT and
# FIXTURE_ROOT on the make command line; these defaults serve an in-place run.
A2C_ROOT = $(shell git rev-parse --show-toplevel)
FIXTURE_ROOT = $(A2C_ROOT)/unittest/fixtures/registrar-reuse
REPO_ROOT = $(FIXTURE_ROOT)/use

PROJECTNAME = use
TB_TOP_MODULE = useTop
HDL_TOP_MODULE = useTop

A2C_PRJ_YAML = $(REPO_ROOT)/prj/yaml/useProject.yaml

-include $(A2C_ROOT)/pro/include/make/a2cPro.mk
include $(A2C_ROOT)/include/make/a2c-common.mk
