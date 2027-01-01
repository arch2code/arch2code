# Project agnostic Makefile for A2C (Arch2Code) based projects
# This file is included by project specific Makefiles to provide common functionality.

#------------------------------------------------------------------------
# Check mandatory variables are set when including this makefile
#------------------------------------------------------------------------

ifndef REPO_ROOT
$(error REPO_ROOT is not set - please set to the root of your repository)
endif
ifndef PROJECTNAME
$(error PROJECTNAME is not set - please set to the name of your project)
endif
ifndef TB_TOP_MODULE
$(error TB_TOP_MODULE is not set - please set to the name of your testbench top module)
endif
ifndef HDL_TOP_MODULE
$(error HDL_TOP_MODULE is not set - please set to the name of your HDL top module)
endif

#------------------------------------------------------------------------
# Helper macro functions to find source files in list of root directories
#------------------------------------------------------------------------

define find_cpp_sources
	$(shell for dir in $(1); do \
		if [ -d "$$dir" ]; then \
			find -L $$dir -type f \( -name '*.cpp' -or -name '*.h' -or -name '*.cppm' \) ; \
		fi \
	done)
endef

define find_sv_sources
	$(shell for dir in $(1); do \
		if [ -d "$$dir" ]; then \
			find -L $$dir -type f \( -name '*.sv' -or -name '*.svh' \) ; \
		fi \
	done)
endef

define find_gen_cpp_sources
	$(shell for dir in $(1); do \
		if [ -d "$$dir" ]; then \
			find -L $$dir -type f \( -name '*.cpp' -or -name '*.h' -or -name '*.cppm' \) -exec grep -l 'GENERATED_CODE_' {} \; ; \
		fi \
	done)
endef

define find_gen_sv_sources
	$(shell for dir in $(1); do \
		if [ -d "$$dir" ]; then \
			find -L $$dir -type f \( -name '*.sv' -or -name '*.svh' \) -exec grep -l 'GENERATED_CODE_' {} \; ; \
		fi \
	done)
endef

#------------------------------------------------------------------------
# Project global variables
#------------------------------------------------------------------------

# Project file is a build *input* (it builds the database that emits the
# manifest), so it cannot come from the manifest. Default to the functional
# location; a hierarchical project's shared.mk re-points it ($prj/yaml/...).
A2C_PRJ_YAML ?= $(REPO_ROOT)/arch/yaml/project.yaml
A2C_SQLDB_FILE = $(REPO_ROOT)/$(PROJECTNAME).db
A2C_SQLDB_DOTFILE = $(REPO_ROOT)/.$(PROJECTNAME).db

# A site EXTRA_LD_FLAGS arrives through the environment, and make exports it to
# every sub-make with the project's `+=` already appended. Each sub-make
# re-reads that `+=`, so it restarts from the site value the outermost make
# captured here, before the project Makefile appends. Only a sub-make
# (MAKELEVEL above 0) restores, so a marker left in the user's shell is ignored.
ifneq ($(and $(filter-out 0,$(MAKELEVEL)),$(filter environment,$(origin A2C_SITE_EXTRA_LD_FLAGS))),)
EXTRA_LD_FLAGS = $(A2C_SITE_EXTRA_LD_FLAGS)
else
export A2C_SITE_EXTRA_LD_FLAGS := $(value EXTRA_LD_FLAGS)
endif

PROJECT_RUNDIR = $(REPO_ROOT)/rundir
# VCS (vlogan, vcs), Xcelium (xrun) and Questa (vlog, sccom, vopt, vsim) run in
# these directories and leave their analysis, snapshot and log files there;
# `clean` removes them from either the project root or the rundir, whichever
# simulator switch is set.
VCS_RUNDIR ?= $(PROJECT_RUNDIR)
XRUN_RUNDIR ?= $(PROJECT_RUNDIR)
QUESTA_RUNDIR ?= $(PROJECT_RUNDIR)

# Binary/object/dependency tree of the rundir build. Defined here rather than in
# a2c-systemc.mk so `clean` from the project root removes it too: dependency
# files left behind name sources that a later release may have deleted, and the
# next build then fails with "No rule to make target".
# The Xcelium and Questa builds have their own trees so their snapshots coexist
# with a VCS or Verilator build of the same rundir; `clean` removes every tree
# whichever flow is selected.
DEFAULT_BIN_DIR = $(PROJECT_RUNDIR)/build
XRUN_BIN_DIR = $(PROJECT_RUNDIR)/build_xrun
QUESTA_BIN_DIR = $(PROJECT_RUNDIR)/build_questa
BIN_DIR = $(if $(USE_XCELIUM),$(XRUN_BIN_DIR),$(if $(USE_QUESTA),$(QUESTA_BIN_DIR),$(DEFAULT_BIN_DIR)))
# Whole-design verilation build-output dir: holds the per-top obj_dir/<top> Mdirs
# and the single lib<proj>vl_s_wrap.a. A fixed tooling location under the build
# tree (not a manifest fact). Defined here so shared.mk can name objects under it
# (EXTRA_VL_LIB_OBJS) in the verilation sub-make, which reads no rundir Makefile.
A2C_VL_BUILD_DIR = $(BIN_DIR)/vl

GEN_BUILD_DIR = $(REPO_ROOT)/.gen

# Build directory/file set is derived by projectCreate (buildManifest) and
# emitted as a side effect of the database build (.gen/build.mk: source/include
# dirs, the verilated entry, the YAML dependency closure). Including it replaces
# the fixed-functional-root globs below, so discovery follows the project's
# layout instead of assuming $root/base, $root/model, ... The database build
# regenerates it, so it is declared as a target depending on the db: on a clean
# tree `make` builds the db (emitting the manifest) and re-execs with the dir
# lists populated; the established `make db` then `make gen` flow has it present
# by gen time. The leading dash keeps the very first parse (no manifest yet) quiet.
# make migrate builds the db in its own recipe, with the migrateLevel gate
# relaxed; remaking the manifest first would hit the gate, so it is not remade
# for that goal.
ifeq ($(filter migrate,$(MAKECMDGOALS)),)
$(GEN_BUILD_DIR)/build.mk: $(A2C_SQLDB_FILE) ;
endif
-include $(GEN_BUILD_DIR)/build.mk

# YAML dependency list (db rebuild trigger) is the parsed include-tree closure
# the manifest records. A manifest written for another project root (a copied
# or moved tree), or naming YAML that no longer exists (a moved builder, a
# deleted include), is stale: its YAML paths are dropped and the db rebuilds.
# The manifest is rewritten only by a db build that reaches the manifest step,
# so a failed rebuild leaves it stale and the next make forces again. Only the
# first parse forces, so a restart after the rebuild cannot loop.
A2C_MANIFEST_OTHER_ROOT := $(filter-out $(realpath $(A2C_MANIFEST_REPO_ROOT)),$(realpath $(REPO_ROOT)))
A2C_MANIFEST_MISSING_YAML := $(filter-out $(wildcard $(A2C_YAML_FILES)),$(A2C_YAML_FILES))
ifeq ($(A2C_MANIFEST_OTHER_ROOT)$(A2C_MANIFEST_MISSING_YAML),)
YAML_FILES = $(A2C_YAML_FILES)
else
YAML_FILES =
ifeq ($(MAKE_RESTARTS),)
$(A2C_SQLDB_FILE): a2c-manifest-stale
.PHONY: a2c-manifest-stale
a2c-manifest-stale: ;
endif
endif

# Generated source set is the manifest's authoritative DB-derived enumeration:
# the files arch2code scaffolds whole through the fileMap. Filtered through
# wildcard so a not-yet-scaffolded intended file (the manifest lists intent; make
# newmodule scaffolds on disk) is not a missing prerequisite - the build stamps
# only files present. EXTRA_S{C,V}_GEN_FILES is the home for user-hosted
# generated-region files: files whose host (name, segment, any namespace wrapper)
# is user-authored while arch2code injects generated sections into it (e.g.
# address headers via the includes template, encoder units via the encoder
# templates). They layer onto the manifest baseline and stamp for regeneration
# alongside it.
SC_GEN_FILES =  $(wildcard $(A2C_SC_GEN_FILES)) $(wildcard $(EXTRA_SC_GEN_FILES))
SC_GEN_DOT_FILES = $(SC_GEN_FILES:%=$(GEN_BUILD_DIR)/%.scgen)

# Python catalogs share the SystemC gen path (%.scgen) but are not C++ hosts.
# The PY recipe passes --python so the generator chooses the # delimiter.
PY_GEN_FILES = $(wildcard $(A2C_PY_GEN_FILES))
PY_GEN_DOT_FILES = $(PY_GEN_FILES:%=$(GEN_BUILD_DIR)/%.scgen)

SV_GEN_FILES =  $(wildcard $(A2C_SV_GEN_FILES)) $(wildcard $(A2C_RTL_DOT_F)) $(wildcard $(EXTRA_SV_GEN_FILES))
SV_GEN_DOT_FILES = $(SV_GEN_FILES:%=$(GEN_BUILD_DIR)/%.svgen)

# HDL from outside arch2code (VIP and the like) for the Verilator lint, each
# per-top verilate, the vlogan RTL analysis, the xrun DUT library and the vlog
# DUT library, placed
# after a2c.f and before the project's rtl.f. A builder layer's, then the
# project's.
A2C_HDL_ARGS = $(addprefix -F ,$(A2C_LAYER_HDL_F_FILES)) $(EXTRA_HDL_FILES) $(addprefix -F ,$(EXTRA_HDL_F_FILES)) \
	$(addprefix +incdir+,$(EXTRA_HDL_INCDIRS)) $(addprefix +define+,$(EXTRA_HDL_DEFINES))
# vlogan and xrun record neither the files a .f list names nor the files they
# `include`, so the lists' files are prerequisites, and so is every .sv and .svh
# in an include directory, read or not. The lists are a2c.f, the HDL lists and
# the project's rtl.f; the directories are their +incdir+ entries and
# EXTRA_HDL_INCDIRS. A relative entry is relative to its list, as -F reads it.
hdl_f_path = $(if $(filter /%,$(2)),$(2),$(abspath $(dir $(1))$(2)))
hdl_f_incdirs = $(foreach d,$(subst +, ,$(patsubst +incdir+%,%,$(filter +incdir+%,$(file < $(1))))),$(call hdl_f_path,$(1),$(d)))
hdl_f_files = $(foreach p,$(filter %.sv %.svh %.v %.vh,$(file < $(1))),$(call hdl_f_path,$(1),$(p)))
A2C_HDL_F_LISTS = $(A2C_ROOT)/common/systemVerilog/a2c.f $(A2C_LAYER_HDL_F_FILES) $(EXTRA_HDL_F_FILES) $(A2C_RTL_DOT_F)
A2C_HDL_INCDIRS = $(foreach f,$(A2C_HDL_F_LISTS),$(call hdl_f_incdirs,$(f))) $(EXTRA_HDL_INCDIRS)
# Wildcard-filtered, so a commented-out entry is not a missing prerequisite.
A2C_HDL_DEPS = $(A2C_LAYER_HDL_F_FILES) $(EXTRA_HDL_FILES) $(EXTRA_HDL_F_FILES) \
	$(wildcard $(foreach f,$(A2C_HDL_F_LISTS),$(call hdl_f_files,$(f)))) \
	$(foreach d,$(A2C_HDL_INCDIRS),$(wildcard $(d)/*.sv $(d)/*.svh))

# VL_TIMING=1 verilates and lints with --timing, so RTL delays and event
# controls run.
VL_TIMING_OPT = $(if $(filter 1,$(VL_TIMING)),--timing,--no-timing)

# Per-top HDL boundary files (VCS port map, Xcelium and Questa shells) under
# .gen/vl, derived from the database for every top the manifest lists.
VL_BOUNDARY_STAMP = $(GEN_BUILD_DIR)/vl/.boundary
ifndef SKIP_GEN
GEN_DEPS = $(SC_GEN_DOT_FILES) $(SV_GEN_DOT_FILES) $(PY_GEN_DOT_FILES)
# The per-top boundary files serve only the VCS, Xcelium and Questa flows.
ifneq ($(USE_VCS)$(USE_XCELIUM)$(USE_QUESTA),)
ifneq ($(strip $(A2C_VL_TOPS)),)
GEN_DEPS += $(VL_BOUNDARY_STAMP)
endif
endif
else
$(warning "Forced skipping generation step (SKIP_GEN=1)")
endif

# C++ compilation global variables. A site names its Clang through A2C_CLANG, a
# single compiler path with no launcher word; an exported CXX is ignored, so a
# toolchain environment that exports CXX=g++ cannot switch compilers unseen.
ifndef USE_GCC
  CXX = $(or $(A2C_CLANG),clang++)
  C_STD_VER=c++23
else
  CXX=g++
  C_STD_VER=c++23
endif

#------------------------------------------------------------------------
# Project global file based targets
#------------------------------------------------------------------------

# A failed recipe leaves no target file behind. arch2code writes the database as
# it runs, so a partial one would otherwise look newer than its YAML and let
# later builds skip the db stage and generate against it. Generation targets its
# .gen stamp, so a user source file is never a target here.
.DELETE_ON_ERROR:

# Builder stamp: every generator input of the builder (templates, generator
# modules, config, arch2code.py, and pro's templates and config when present)
# with its mtime. The parse rewrites the stamp only when that listing changes,
# so an added, removed or edited builder file regenerates the project and an
# unchanged builder leaves it alone.
A2C_BUILDER_STAMP = $(GEN_BUILD_DIR)/builder.stamp
A2C_BUILDER_INPUTS = find -L $(A2C_ROOT)/templates $(A2C_ROOT)/pysrc $(wildcard $(A2C_ROOT)/config/*.yaml $(A2C_ROOT)/config/*.py $(A2C_ROOT)/arch2code.py $(A2C_ROOT)/pro/templates $(A2C_ROOT)/pro/config) -name __pycache__ -prune -o -type f -printf '%p %T@\n' | LC_ALL=C sort
$(shell mkdir -p $(GEN_BUILD_DIR); l="$$($(A2C_BUILDER_INPUTS))"; [ "$$(cat $(A2C_BUILDER_STAMP) 2>/dev/null)" = "$$l" ] || { printf '%s\n' "$$l" > $(A2C_BUILDER_STAMP).$$$$ && mv -f $(A2C_BUILDER_STAMP).$$$$ $(A2C_BUILDER_STAMP); })

$(A2C_SQLDB_FILE): $(A2C_BUILDER_STAMP)
$(A2C_SQLDB_FILE): $(YAML_FILES)
	@# arch2code writes the manifest under dirs: root. Removing the old one first
	@# means a missing manifest afterwards shows that dirs: root and REPO_ROOT
	@# name different directories.
	rm -f $(GEN_BUILD_DIR)/build.mk
	$(A2C_ROOT)/arch2code.py -y $(A2C_PRJ_YAML) --db $(A2C_SQLDB_FILE) $(if $(and $(filter-out 0,$(MAKELEVEL)),$(filter command line,$(origin A2C_MIGRATING)),$(filter 1,$(A2C_MIGRATING))),--migrating) $(EXTRA_GEN_OPTS)
	@[ -f $(GEN_BUILD_DIR)/build.mk ] || echo "warning: $(GEN_BUILD_DIR)/build.mk stays stale: the db build wrote no manifest under REPO_ROOT $(REPO_ROOT). REPO_ROOT and the project's dirs: root in $(A2C_PRJ_YAML) name different directories, so every make rebuilds the db." >&2
	touch $(A2C_SQLDB_DOTFILE)

$(SC_GEN_DOT_FILES): $(GEN_BUILD_DIR)/%.scgen: % $(A2C_SQLDB_FILE)
	$(A2C_ROOT)/arch2code.py --db $(A2C_SQLDB_FILE) -r --systemc --file $< $(EXTRA_GEN_OPTS)
	@mkdir -p $(@D) && touch $@

$(PY_GEN_DOT_FILES): $(GEN_BUILD_DIR)/%.scgen: % $(A2C_SQLDB_FILE)
	$(A2C_ROOT)/arch2code.py --db $(A2C_SQLDB_FILE) -r --systemc --file $< --python $(EXTRA_GEN_OPTS)
	@mkdir -p $(@D) && touch $@

$(GEN_BUILD_DIR)/%.svgen: % $(A2C_SQLDB_FILE)
	$(A2C_ROOT)/arch2code.py --db $(A2C_SQLDB_FILE) -r --systemVerilog --file $< $(EXTRA_GEN_OPTS)
	@mkdir -p $(@D) && touch $@

$(VL_BOUNDARY_STAMP): $(A2C_SQLDB_FILE)
	$(A2C_ROOT)/arch2code.py --db $(A2C_SQLDB_FILE) -r --vlBoundary $(EXTRA_GEN_OPTS)
	@mkdir -p $(@D) && touch $@

#------------------------------------------------------------------------
# Project global phony targets
#------------------------------------------------------------------------

.PHONY: db gen newmodule migrate migrate-hierarchical clean regspec regspec-site

db : $(A2C_SQLDB_FILE)


# Migrate a project to the current authoring format. The stamp step fails
# while yaml-stage TODOs remain, so nothing below runs on an unstamped project.
# Ordering: the sweep runs before newmodule so stale markers cannot feed the
# scaffold; newmodule runs before gen because gen only fills generated regions
# of files that already exist; --port-tb runs before gen so its region edits
# are in place when gen renders; --port runs after gen because it transplants
# user code into gen-filled .cppm files.
# Exit 1 from --sweep, --port-tb or --port is pending hand work and does not
# halt, so the tree still regenerates. The first sweep's exit 1 is not the
# verdict, because the porters below resolve the legacy pairs it reports.
# Exit 2 halts at once. --sweep returns it when the filename-prefix move is
# blocked, or when opening the database, the move or its blocked report raises,
# since newmodule would delete a file left unmoved. --port-tb returns it when
# the Config.cpp restructure is refused or raises, since gen would abort on
# that file. Exit 3 from --sweep means a phase raised. The final read-only
# sweep cannot see a write that failed, so the recipe exits 1 for it. The
# recipe also exits 1 when a porter or the final sweep reports a TODO.
# After --port the level passes run again with --write, so a call the porter
# moved from a .h/.cpp pair into a .cppm is migrated in the same run.
# The last step stamps migrateLevel: in the project file when every level pass
# (migrateYaml.MIGRATE_LEVEL_PASSES) is clean: --stamp-level --db runs them
# read-only and writes the stamp only then. Items of the other steps, such as
# TODO_CURRENT_ARTIFACT, still print and still make the recipe exit 1, but do
# not block the stamp. Until it is written the project's migrateLevel: is below
# the builder's, so the sub-makes pass
# A2C_MIGRATING=1 on their command line and the db build warns instead of
# stopping. A2C_MIGRATING is internal to this recipe: the db rule honours it
# only from the command line of a sub-make (MAKELEVEL above 0), never from the
# environment or a top-level command line, and only the value 1. A run that
# ends without the stamp,
# whether a step failed, an item remains or it was interrupted (INT, TERM,
# HUP; /bin/sh may be dash, which runs no EXIT trap on a signal), deletes the
# project database, whichever build made it, so the next make db rebuilds it
# and the gate stops the build again.
# make migrate runs on its own: another goal on the same command line would
# use the build manifest make read before the migration rebuilt it.
ifneq ($(filter migrate,$(MAKECMDGOALS)),)
ifneq ($(filter-out migrate,$(MAKECMDGOALS)),)
$(error make migrate must run on its own, not with "$(filter-out migrate,$(MAKECMDGOALS))": run make migrate, then the other goals)
endif
endif
migrate:
	$(A2C_ROOT)/migrateYaml.py --write $(A2C_PRJ_YAML)
	trap 'rm -f $(A2C_SQLDB_FILE)' EXIT; \
	trap 'rm -f $(A2C_SQLDB_FILE); exit 130' INT; \
	trap 'rm -f $(A2C_SQLDB_FILE); exit 143' TERM; \
	trap 'rm -f $(A2C_SQLDB_FILE); exit 129' HUP; \
	$(MAKE) db A2C_MIGRATING=1 || exit $$?; \
	$(A2C_ROOT)/migrateYaml.py --sweep --write --db $(A2C_SQLDB_FILE); src=$$?; \
	case $$src in 0|1) rc=0 ;; 3) rc=1 ;; *) exit $$src ;; esac; \
	if [ $$src -ne 0 ]; then echo "Later phases of this run may resolve TODO items reported above." \
	  "A TODO_PHASE_FAILED item above needs a fix and a re-run."; fi; \
	$(MAKE) newmodule A2C_MIGRATING=1 && \
	{ $(A2C_ROOT)/migrateYaml.py --port-tb --write --db $(A2C_SQLDB_FILE); trc=$$?; \
	  if [ $$trc -eq 1 ]; then rc=1; elif [ $$trc -ne 0 ]; then exit $$trc; fi; } && \
	$(MAKE) gen A2C_MIGRATING=1 && \
	{ $(A2C_ROOT)/migrateYaml.py --port --write --db $(A2C_SQLDB_FILE); prc=$$?; \
	  if [ $$prc -eq 1 ]; then rc=1; elif [ $$prc -ne 0 ]; then exit $$prc; fi; } && \
	{ $(A2C_ROOT)/migrateYaml.py --level-passes --write --db $(A2C_SQLDB_FILE) || rc=1; } && \
	echo "=== pending after all phases (read-only sweep) ===" && \
	{ $(A2C_ROOT)/migrateYaml.py --sweep --db $(A2C_SQLDB_FILE) || rc=1; } && \
	{ $(A2C_ROOT)/migrateYaml.py --stamp-level --db $(A2C_SQLDB_FILE) $(A2C_PRJ_YAML); lrc=$$?; \
	  if [ $$lrc -eq 0 ]; then trap - EXIT INT TERM HUP; elif [ $$lrc -eq 1 ]; then rc=1; else exit $$lrc; fi; } && \
	exit $$rc


# Opt-in functional -> hierarchical layout migration. Separate from `migrate`:
# it relocates files (the unconditional phases edit content in place) and
# presupposes the project is already yamlFormat: 2, so it runs only after
# `migrate`.
migrate-hierarchical:
	$(A2C_ROOT)/migrateYaml.py --to-hierarchical --write $(A2C_PRJ_YAML)


gen: $(GEN_DEPS)

# Creates missing fileMap files, never rewrites an existing one, and deletes
# registrar files the current contract no longer names.
newmodule: $(A2C_SQLDB_FILE)
	$(A2C_ROOT)/arch2code.py --db $(A2C_SQLDB_FILE) -r --newmodule $(EXTRA_GEN_OPTS)
	touch $(A2C_SQLDB_FILE)
	@# The compdb parse scans .cppm scaffolds gen has not filled yet and fails;
	@# keep it non-fatal so newmodule and migrate proceed.
	@$(MAKE) -C $(PROJECT_RUNDIR) compdb >/dev/null 2>&1 || true

# The register specification site source, generated from the database. Antora
# reads a local content source only from a directory that holds a .git
# directory, so regspec-site gives the output a repository of its own with one
# empty commit; Antora then reads the pages from that worktree.
REGSPEC_DIR ?= $(GEN_BUILD_DIR)/regspec

regspec: $(A2C_SQLDB_FILE)
	$(A2C_ROOT)/arch2code.py --db $(A2C_SQLDB_FILE) -r --regspec --regspecOut $(REGSPEC_DIR) $(EXTRA_GEN_OPTS)

regspec-site: regspec
	cd $(REGSPEC_DIR) && if [ -d .git ]; then :; elif [ -e .git ]; then echo "Error: $(REGSPEC_DIR)/.git is not a directory; regspec-site makes no repository there." >&2; exit 1; else git init -q && git -c user.name=arch2code -c user.email=arch2code@localhost commit -q --allow-empty -m "register specification"; fi
	cd $(REGSPEC_DIR) && antora --log-failure-level=warn antora-playbook.yml
	@echo "Register specification: $(REGSPEC_DIR)/site/index.html"

clean::
	rm -rf $(GEN_BUILD_DIR) $(DEFAULT_BIN_DIR) $(XRUN_BIN_DIR) $(QUESTA_BIN_DIR)
	rm -f $(A2C_SQLDB_FILE) $(A2C_SQLDB_DOTFILE)
	rm -rf $(VCS_RUNDIR)/AN.DB $(VCS_RUNDIR)/csrc $(VCS_RUNDIR)/vc_hdrs.h $(VCS_RUNDIR)/vcs.log $(VCS_RUNDIR)/vlogan_*.log
	rm -rf $(XRUN_RUNDIR)/xcelium*.d $(XRUN_RUNDIR)/xrun*.log $(XRUN_RUNDIR)/xrun*.history
	@# UVM transaction recording: tr_db.log is the UVM text database, waves.shm Xcelium's,
	@# which a WAVES=1 Xcelium run also writes; a WAVES=1 VCS run writes waves.fsdb.
	rm -rf $(VCS_RUNDIR)/tr_db.log $(VCS_RUNDIR)/waves.fsdb $(XRUN_RUNDIR)/waves.shm $(XRUN_RUNDIR)/tr_db.log
	@# A UVM_COV=1 run's coverage database, what uvm_cov_merge writes by default, and the
	@# FSM extraction a VCS -cm fsm link leaves where it runs.
	rm -rf $(VCS_RUNDIR)/cov $(XRUN_RUNDIR)/cov $(PROJECT_RUNDIR)/cov_report $(VCS_RUNDIR)/.fsm.sch.verilog.xml
	rm -rf $(QUESTA_RUNDIR)/a2c_dut $(QUESTA_RUNDIR)/a2c_sc $(QUESTA_RUNDIR)/a2c_opt_* $(QUESTA_RUNDIR)/a2c_questa.ini $(QUESTA_RUNDIR)/vopt_*.log $(QUESTA_RUNDIR)/*.vstf


help::
	@echo "Usage: make [target] [vars]"
	@echo "Available targets:"
	@echo "  db       	- Generate or update the project database"
	@echo "  gen      	- Generate SystemC and SystemVerilog files from the project database"
	@echo "  newmodule	- Scaffold missing module files, drop stale registrar and verification-wrapper files"
	@echo "  migrate  	- Migrate to the current authoring format (yaml convert + stamp, db, orphan sweep, gen, migrateLevel stamp)"
	@echo "  regspec  	- Write the register specification site source to REGSPEC_DIR (default .gen/regspec;"
	@echo "            	  make clean removes a REGSPEC_DIR only when it is inside .gen)"
	@echo "  regspec-site	- Build the register specification site with Antora into REGSPEC_DIR/site"
	@echo "  clean    	- Clean generated files and project database"
	@echo "  help     	- Show this help message"
	@echo "  help-hooks	- List the EXTRA_* user hooks, the command each feeds, and its value"

# Each hook is read where its command is built; the user appends with += in
# include/make/shared.mk. $(info) prints values verbatim, quotes included.
.PHONY: help-hooks
help-hooks:
	$(info User hooks: append with += in include/make/shared.mk)
	$(info EXTRA_GEN_OPTS         arch2code.py db build, gen, newmodule, regspec: $(EXTRA_GEN_OPTS))
	$(info EXTRA_SC_GEN_FILES     arch2code.py --systemc --file (gen): $(EXTRA_SC_GEN_FILES))
	$(info EXTRA_SV_GEN_FILES     arch2code.py --systemVerilog --file (gen): $(EXTRA_SV_GEN_FILES))
	$(info EXTRA_VERILATOR_OPTS   verilator lint and model wrapping: $(EXTRA_VERILATOR_OPTS))
	$(info EXTRA_HDL_FILES        verilator, vlogan RTL analysis, xrun and vlog DUT libraries: $(EXTRA_HDL_FILES))
	$(info EXTRA_HDL_F_FILES      -F lists for verilator, vlogan RTL analysis, xrun and vlog DUT libraries: $(EXTRA_HDL_F_FILES))
	$(info EXTRA_HDL_INCDIRS      +incdir+ for verilator, vlogan RTL analysis, xrun and vlog DUT libraries: $(EXTRA_HDL_INCDIRS))
	$(info EXTRA_HDL_DEFINES      +define+ for verilator, vlogan RTL analysis, xrun and vlog DUT libraries: $(EXTRA_HDL_DEFINES))
	$(info VERILATOR_USER_OPTS    same effect as EXTRA_VERILATOR_OPTS: $(VERILATOR_USER_OPTS))
	$(info EXTRA_LINT_OPTS        verilator lint: $(EXTRA_LINT_OPTS))
	$(info EXTRA_VL_OPTS          verilator model wrapping: $(EXTRA_VL_OPTS))
	$(info EXTRA_VL_CFLAGS        verilator model wrapping -CFLAGS: $(EXTRA_VL_CFLAGS))
	$(info EXTRA_VL_LIB_OBJS      ar ADDMOD into lib$(PROJECTNAME)vl_s_wrap.a: $(EXTRA_VL_LIB_OBJS))
	$(info EXTRA_CXX_FLAGS        C++ compile: $(EXTRA_CXX_FLAGS))
	$(info EXTRA_CPP_INCLUDES     C++ compile include paths: $(EXTRA_CPP_INCLUDES))
	$(info EXTRA_CPP_SRC          C++ compile sources: $(EXTRA_CPP_SRC))
	$(info EXTRA_O3_CPP_SRC       C++ compile sources at -O3: $(EXTRA_O3_CPP_SRC))
	$(info EXTRA_CPP_MODULE_SRC   C++ module interface units: $(EXTRA_CPP_MODULE_SRC))
	$(info EXTRA_PRJ_SRC_DIRS     C++ project source dirs: $(EXTRA_PRJ_SRC_DIRS))
	$(info EXTRA_A2C_SRC_DIRS     C++ builder source dirs: $(EXTRA_A2C_SRC_DIRS))
	$(info EXTRA_A2C_RULES_DIRS   rules and skills source dirs for agents-setup, agent-dev-setup and their clean targets: $(EXTRA_A2C_RULES_DIRS))
	$(info EXTRA_LD_FLAGS         C++ link, xrun snapshot link, sccom -link: $(EXTRA_LD_FLAGS))
	$(info EXTRA_VLOGAN_OPTS      vlogan RTL analysis and -sc_model (USE_VCS): $(EXTRA_VLOGAN_OPTS))
	$(info EXTRA_VCS_LIB_SV_FILES vlogan RTL analysis, library units (USE_VCS): $(EXTRA_VCS_LIB_SV_FILES))
	$(info EXTRA_VCS_OPTS         vcs elaboration and link (USE_VCS): $(EXTRA_VCS_OPTS))
	$(info EXTRA_XRUN_OPTS        xrun snapshot build (USE_XCELIUM): $(EXTRA_XRUN_OPTS))
	$(info EXTRA_XRUN_LIB_OPTS    xrun snapshot build, DUT library (USE_XCELIUM): $(EXTRA_XRUN_LIB_OPTS))
	$(info EXTRA_XRUN_R_OPTS      xrun -R, each simulation (USE_XCELIUM): $(EXTRA_XRUN_R_OPTS))
	$(info EXTRA_QUESTA_VLOG_OPTS vlog DUT library, after the HDL hooks (USE_QUESTA): $(EXTRA_QUESTA_VLOG_OPTS))
	$(info EXTRA_QUESTA_VOPT_OPTS vopt, each optimized design (USE_QUESTA): $(EXTRA_QUESTA_VOPT_OPTS))
	$(info EXTRA_QUESTA_VSIM_OPTS vsim, each simulation (USE_QUESTA): $(EXTRA_QUESTA_VSIM_OPTS))
	@:

#------------------------------------------------------------------------
# Include AI agent setup targets
#------------------------------------------------------------------------
include $(A2C_ROOT)/include/make/a2c-agents.mk
