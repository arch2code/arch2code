include include/make/shared.mk

.PHONY : clean subproject-newmodule subproject-gen

clean::
	rm -rf $(A2C_SQLDB_DOTFILE) $(A2C_SQLDB_FILE) $(GEN_BUILD_DIR)

# The reused project scaffolds, generates and cleans through its own targets.
newmodule: subproject-newmodule
subproject-newmodule:
	$(MAKE) -C $(FIXTURE_ROOT)/rtd newmodule

gen: subproject-gen
subproject-gen:
	$(MAKE) -C $(FIXTURE_ROOT)/rtd gen

clean::
	$(MAKE) -C $(FIXTURE_ROOT)/rtd clean
