REPO_ROOT = $(shell git rev-parse --show-toplevel)
# Base-only checkout: the builder root and the repo root are the same tree.
A2C_ROOT = $(REPO_ROOT)

SV_COM = $(REPO_ROOT)/common/systemVerilog
# Location of the mixed outptus for lint test
MIXED_DIR = examples/mixed
MIXED_DOT_DB_FILE = $(MIXED_DIR)/.mixed.db
MIXED_DB_FILE = $(MIXED_DIR)/mixed.db

PYSOCKET_DIR = examples/pySocket
PYSOCKET_DOT_DB_FILE = $(PYSOCKET_DIR)/.pySocket.db
PYSOCKET_DB_FILE = $(PYSOCKET_DIR)/pySocket.db

HIER_INCLUDE_DIR = examples/hierInclude
HIER_INCLUDE_DOT_DB_FILE = $(HIER_INCLUDE_DIR)/.hierInclude.db
HIER_INCLUDE_DB_FILE = $(HIER_INCLUDE_DIR)/hierInclude.db

APBDECODE_DIR = examples/apbDecode
APBDECODE_DOT_DB_FILE = $(APBDECODE_DIR)/.apbDecode.db
APBDECODE_DB_FILE = $(APBDECODE_DIR)/apbDecode.db

AHBDECODE_DIR = examples/ahbDecode

AXI4SDEMO_DIR = examples/axi4sDemo

HIER_VL_DEMO_DIR = examples/hierVlDemo

IP_TEST_DIR = examples/ip_test
SIMPLE_DIR = examples/simple
SIMPLE_IP_DIR = examples/simple_ip
XPROJ_PARAM_DIR = examples/xprojParam
XIF_DIR = examples/xif

TWO_CLK_DIR = examples/twoClk
CLK_GEN_DIR = examples/clkGen
CLK_GATE_DIR = examples/clkGate
UVM_MEM_DIR = examples/uvmMem
UVM_REGS_DIR = examples/uvmRegs
UVM_REUSE_DIR = examples/uvmReuse

IN_OUT_DIR = examples/inAndOut
IN_OUT_DOT_DB_FILE = $(IN_OUT_DIR)/.inAndOut.db
IN_OUT_DB_FILE = $(IN_OUT_DIR)/inAndOut.db

NESTED_DIR = examples/nested
NESTED_DB_FILE = $(NESTED_DIR)/nested.db

HELLO_DIR = examples/helloWorld
HELLO_DB_FILE = $(HELLO_DIR)/helloWorld.db

DOC_IMAGES_DIR = $(REPO_ROOT)/document/source/modules/ROOT/images
DOC_PAGES_DIR = $(REPO_ROOT)/document/source/modules/ROOT/pages
DOC_EXAMPLES_DIR = $(REPO_ROOT)/document/source/modules/ROOT/examples

DIAG_TEST_DIR = examples/tests

AXI_DIR = examples/axiDemo
AXI_DOT_DB_FILE = $(AXI_DIR)/.axiDemo.db
AXI_DB_FILE = $(AXI_DIR)/axiDemo.db

AXISOCKET_MASTER_DIR = examples/axiSocketMaster
AXISOCKET_SLAVE_DIR = examples/axiSocketSlave

JIRA_TABLE = $(DOC_PAGES_DIR)/jiraItems.adoc


.PHONY : systemc
systemc: nested hello-world axiDemo

# Artifacts that more than one pipeline target drives. Each is produced here
# once and named as a prerequisite by every target that consumes it, so two
# recursive makes never write the same file concurrently. Without this a reader
# finds a half-written database ("Invalid config item SCHEMA not found",
# KeyError: 'instances'), because the writer creates the .db before filling it
# and the second make then treats the existing file as up to date.
.PHONY : mixed-db nested-db axiDemo-gen
mixed-db:
	make -C $(MIXED_DIR) db

nested-db:
	make -C $(NESTED_DIR) db

# lint-axi and axiDemo drive axiDemo's whole generated output set, not just its
# database, so the shared producer here is gen rather than db.
axiDemo-gen:
	make -C $(AXI_DIR) -j gen

.PHONY : diagram-and-doc
diagram-and-doc : mixed-db nested-db
	mkdir -p examples/tests/out
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --docgen --depth 1 > $(DIAG_TEST_DIR)/out/mixedDocDepth1.txt
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --docgen --depth 2 > $(DIAG_TEST_DIR)/out/mixedDocDepth2.txt
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --docgen --depth 3 > $(DIAG_TEST_DIR)/out/mixedDocDepth3.txt
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --diagram --depth 1
	cp gv_out/mixed.gv $(DIAG_TEST_DIR)/out/mixedDiagramDepth1.gv
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --diagram --depth 2
	cp gv_out/mixed.gv $(DIAG_TEST_DIR)/out/mixedDiagramDepth2.gv
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --diagram --depth 3
	cp gv_out/mixed.gv $(DIAG_TEST_DIR)/out/mixedDiagramDepth3.gv
	git diff --no-index $(DIAG_TEST_DIR)/golden/mixedDocDepth1.txt $(DIAG_TEST_DIR)/out/mixedDocDepth1.txt
	git diff --no-index $(DIAG_TEST_DIR)/golden/mixedDocDepth2.txt $(DIAG_TEST_DIR)/out/mixedDocDepth2.txt
	git diff --no-index $(DIAG_TEST_DIR)/golden/mixedDocDepth3.txt $(DIAG_TEST_DIR)/out/mixedDocDepth3.txt
	git diff --no-index $(DIAG_TEST_DIR)/golden/mixedDiagramDepth1.gv $(DIAG_TEST_DIR)/out/mixedDiagramDepth1.gv
	git diff --no-index $(DIAG_TEST_DIR)/golden/mixedDiagramDepth2.gv $(DIAG_TEST_DIR)/out/mixedDiagramDepth2.gv
	git diff --no-index $(DIAG_TEST_DIR)/golden/mixedDiagramDepth3.gv $(DIAG_TEST_DIR)/out/mixedDiagramDepth3.gv
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --drawStructure nestedSt/mixed.yaml --diagramOutFilename nestedSt --diagramOutDirectory $(DIAG_TEST_DIR)/out --diagramDeleteGV
	git diff --no-index $(DIAG_TEST_DIR)/out/nestedSt.svg $(DIAG_TEST_DIR)/golden/nestedSt.svg
	$(REPO_ROOT)/arch2code.py --db $(NESTED_DIR)/nested.db -r --diagram --depth 7
	cp gv_out/nested.gv $(DIAG_TEST_DIR)/out/nestedDiagramDepth7.gv
	git diff --no-index $(DIAG_TEST_DIR)/golden/nestedDiagramDepth7.gv $(DIAG_TEST_DIR)/out/nestedDiagramDepth7.gv

.PHONY : nested
nested: nested-db
	make -C $(NESTED_DIR)/rundir -j all
	$(RUN_LIMIT) make -C $(NESTED_DIR)/rundir run

.PHONY : axiDemo
# axiDemo migrated to the newer rundir/ build (module-capable). VL_DUT cosim is
# omitted because its producer/consumer RTL are passthrough stubs with no datapath.
axiDemo: axiDemo-gen
	make -C $(AXI_DIR)/rundir -j all
	$(RUN_LIMIT) make -C $(AXI_DIR)/rundir run

.PHONY : axi4sDemo
axi4sDemo:
	make -C $(AXI4SDEMO_DIR)/rundir -j all VL_DUT=1
	$(RUN_LIMIT) make -C $(AXI4SDEMO_DIR)/rundir -j run VL_DUT=1

.PHONY : hierVlDemo
# Hierarchical-layout twin of axi4sDemo: guards the hierarchical verilator wrapper
# build (project-scoped prj/verif dir) and the block-less types-only-context RTL
# package path resolution. Single-node (top node == project root).
hierVlDemo:
	make -C $(HIER_VL_DEMO_DIR)/rundir -j all VL_DUT=1
	$(RUN_LIMIT) make -C $(HIER_VL_DEMO_DIR)/rundir -j run VL_DUT=1

.PHONY : ip-test
ip-test:
	make -C $(IP_TEST_DIR) gen
	$(RUN_LIMIT) make -C $(IP_TEST_DIR)/rundir -j run
	$(RUN_LIMIT) make -C $(IP_TEST_DIR)/rundir -j run-vl
	# Standalone IP projects (ip, ipBridge): model + verilated cosim.
	$(RUN_LIMIT) make -C $(IP_TEST_DIR)/ip/rundir -j run
	$(RUN_LIMIT) make -C $(IP_TEST_DIR)/ip/rundir -j run-vl
	$(RUN_LIMIT) make -C $(IP_TEST_DIR)/bridge/rundir -j run
	$(RUN_LIMIT) make -C $(IP_TEST_DIR)/bridge/rundir -j run-vl

.PHONY : simple
simple:
	make -C $(SIMPLE_DIR) gen
	$(RUN_LIMIT) make -C $(SIMPLE_DIR)/rundir -j run
	$(RUN_LIMIT) make -C $(SIMPLE_DIR)/rundir -j run-vl

.PHONY : simple-ip
simple-ip:
	make -C $(SIMPLE_IP_DIR) gen
	$(RUN_LIMIT) make -C $(SIMPLE_IP_DIR)/rundir -j run
	$(RUN_LIMIT) make -C $(SIMPLE_IP_DIR)/rundir -j run-vl

.PHONY : two-clk
# Two projects, so two gen invocations: the vendored twoClkIp child has its own.
two-clk:
	make -C $(TWO_CLK_DIR) gen
	make -C $(TWO_CLK_DIR)/ip gen
	$(RUN_LIMIT) make -C $(TWO_CLK_DIR)/rundir -j run
	$(RUN_LIMIT) make -C $(TWO_CLK_DIR)/rundir -j run-vl
	make -C $(TWO_CLK_DIR)/rtl lint VERILATOR_USER_OPTS=+define+A2C_RESET_NONE
	make -C $(TWO_CLK_DIR)/rtl lint VERILATOR_USER_OPTS=+define+A2C_RESET_ASYNC

.PHONY : clk-gen
# Single self-contained project (no child project): output clocks/resets,
# local nets, an export and a `~` binding.
clk-gen:
	make -C $(CLK_GEN_DIR) gen
	$(RUN_LIMIT) make -C $(CLK_GEN_DIR)/rundir -j run
	$(RUN_LIMIT) make -C $(CLK_GEN_DIR)/rundir -j run-vl
	make -C $(CLK_GEN_DIR)/rtl lint VERILATOR_USER_OPTS=+define+A2C_RESET_NONE
	make -C $(CLK_GEN_DIR)/rtl lint VERILATOR_USER_OPTS=+define+A2C_RESET_ASYNC

.PHONY : clk-gate
# Gated output clocks (spec-clock-reset-requirements.md R27), model only: the
# gate record reaches each consumer through a local net, a passed-down input
# and an exported output, and a free-running consumer reaches none.
clk-gate:
	make -C $(CLK_GATE_DIR) gen
	$(RUN_LIMIT) make -C $(CLK_GATE_DIR)/rundir -j run

.PHONY : uvm-mem
# The SystemC and Verilator runs of the UVM memory credit bench; its UVM runs
# need a four-state simulator (specs/SIMULATOR_INTEGRATION.md section 9.9).
uvm-mem:
	make -C $(UVM_MEM_DIR) gen
	$(RUN_LIMIT) make -C $(UVM_MEM_DIR)/rundir -j run
	$(RUN_LIMIT) make -C $(UVM_MEM_DIR)/rundir -j run-vl
	make -C $(UVM_MEM_DIR)/rtl lint

.PHONY : uvm-regs
# The SystemC and Verilator runs of the UVM hierarchical register model bench;
# its UVM runs need a four-state simulator (specs/SIMULATOR_INTEGRATION.md
# section 9.9).
uvm-regs:
	make -C $(UVM_REGS_DIR) gen
	$(RUN_LIMIT) make -C $(UVM_REGS_DIR)/rundir -j run
	$(RUN_LIMIT) make -C $(UVM_REGS_DIR)/rundir -j run-vl
	make -C $(UVM_REGS_DIR)/rtl lint

.PHONY : uvm-reuse
# The SystemC and Verilator runs of the UVM reuse bench, whose chain holds two
# instances of the child project's leaf; the child generates first, since the
# parent compiles its UVM packages. Its UVM runs need a four-state simulator
# (specs/SIMULATOR_INTEGRATION.md section 9.9).
uvm-reuse:
	make -C $(UVM_REUSE_DIR)/leaf gen
	make -C $(UVM_REUSE_DIR) gen
	$(RUN_LIMIT) make -C $(UVM_REUSE_DIR)/rundir -j run
	$(RUN_LIMIT) make -C $(UVM_REUSE_DIR)/rundir -j run-vl
	make -C $(UVM_REUSE_DIR)/rtl lint
	make -C $(UVM_REUSE_DIR)/leaf/rtl lint

# Nested register-bus router inheriting its container's parameter; firmware
# round-trips a parameter-sized leaf register through both routers, model and
# Verilated.
.PHONY : xproj-nested-router
xproj-nested-router:
	make -C $(XPROJ_PARAM_DIR)/rtInh -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/rtInh/rundir -j run
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/rtInh/rundir -j run-vl

.PHONY : xproj-socket
# Socket shell of a parameterized IP, built at a Config only the assembler
# declares. sktAsm's gen also generates sktIp.
xproj-socket:
	make -C $(XPROJ_PARAM_DIR)/sktAsm -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/sktAsm/rundir -j run

.PHONY : xproj-param
# Parameterized interface across separately named project boundaries. Leaf-first:
# each stage project generates its own artifacts before the assembler composes them.
# The cppAxis composition adds the parameterizable-against-parameterizable thunker
# pairs that the de-parameterized boundary cannot produce; the shared composition
# is the straight-through parameterized boundary over one shared parameter identity.
xproj-param:
	make -C $(XPROJ_PARAM_DIR)/gain -j gen
	make -C $(XPROJ_PARAM_DIR)/filter -j gen
	make -C $(XPROJ_PARAM_DIR)/sink -j gen
	make -C $(XPROJ_PARAM_DIR)/uniq -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/uniq/rundir -j run
	make -C $(XPROJ_PARAM_DIR)/cppLeaf -j gen
	make -C $(XPROJ_PARAM_DIR)/cppAxis -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/cppAxis/rundir -j run
	make -C $(XPROJ_PARAM_DIR)/filterShared -j gen
	make -C $(XPROJ_PARAM_DIR)/sinkShared -j gen
	make -C $(XPROJ_PARAM_DIR)/shared -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/shared/rundir -j run

.PHONY : xproj-matrix
# Three-party parameterization matrix: channel + both ports, each parameterized
# or not, over one endpoint IP. The three rows that build and run - literal
# channel, parameterized channel typed by the container's own class template
# parameter, and parameterized channel typed by an unadapted end's Config.
# Every cell drives four samples and checks every field of every sample.
xproj-matrix:
	make -C $(XPROJ_PARAM_DIR)/mtxIp -j gen
	make -C $(XPROJ_PARAM_DIR)/mtxLit -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/mtxLit/rundir -j run
	make -C $(XPROJ_PARAM_DIR)/mtxTpl -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/mtxTpl/rundir -j run
	make -C $(XPROJ_PARAM_DIR)/mtxElect -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/mtxElect/rundir -j run

.PHONY : xproj-reuse
# Cross-project reuse of a params-less TRANSIT container: mtxComp instantiates
# mtxElect's xpMtxElectWrap, which is flagged isParameterizable only because
# parameterizable structures cross its surface. Such a child is not a class
# template, gets no trampoline registrar, and self-registers under its OWNING
# project, so the assembler's createInstance must name that owner. Naming the
# assembler instead compiles clean and aborts at elaboration, which is why this
# is a run target.
# Ordered after xproj-matrix: both recurse into mtxElect/mtxIp, so running them
# concurrently under -j would have two sub-makes generating one tree.
xproj-reuse: xproj-matrix
	make -C $(XPROJ_PARAM_DIR)/mtxComp -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/mtxComp/rundir -j run

.PHONY : xproj-matrix-probes
# The matrix row that does not build, kept out of every aggregate target.
# mtxBare is rejected at make db: nothing can supply the Config its
# parameterized channel is typed with. See examples/xprojParam/README.md.
# The rejection is asserted, not merely tolerated: an mtxBare db build that
# SUCCEEDS means the guard has been lost and fails this target.
xproj-matrix-probes:
	make -C $(XPROJ_PARAM_DIR)/mtxIp -j gen
	# The aborted db build leaves a partial file behind, which would satisfy
	# the db target and make the assertion below vacuous; clean it away first.
	make -C $(XPROJ_PARAM_DIR)/mtxBare clean
	@if make -C $(XPROJ_PARAM_DIR)/mtxBare -j db; then \
	    echo "ERROR: mtxBare db build succeeded; the untypeable-channel rejection no longer fires"; \
	    exit 1; \
	else \
	    echo "OK: mtxBare rejected at db as expected"; \
	fi

.PHONY : xproj-const
# One value, one named constant, every block that has to agree on it. The IP
# owns the knob and its default; the assembler states its use-case value once,
# and every variant in the cell, supporting blocks and foreign DUT alike, binds
# that constant. Each cell drives four samples through generated thunkers and
# every block asserts the width it resolved.
# cstUse: a supporting block names the IP's constant in its own params: while
# the assembler binds a non-default value. Shares cstIp with cstBind, so it runs after it.
# cstShared: a definitions-only file with no blocks: declares one parameter and
# two unrelated including files each name it. Standalone, so it needs no ordering.
xproj-const:
	make -C $(XPROJ_PARAM_DIR)/cstIp -j gen
	make -C $(XPROJ_PARAM_DIR)/cstBind -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/cstBind/rundir -j run
	make -C $(XPROJ_PARAM_DIR)/cstUse -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/cstUse/rundir -j run
	make -C $(XPROJ_PARAM_DIR)/cstShared -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/cstShared/rundir -j run

.PHONY : xproj-depth
# containerParam inheritance through two project levels: the customer states one
# algorithm on the wrapper it owns; the mid-level IP declares that parameter,
# states no value for it, and sources it from its container; the leaf nested in
# the mid resolves it. Three customer chains resolve to three algorithms and each
# checker asserts, per sample, the algorithm the leaf's own Config declares.
# dpMid generates only: its standalone top's driver and sink are empty scaffolds,
# so its own run cannot reach an end of test. dpTop is the buildable top.
# xproj-twoctx also regenerates dpLeaf and is ordered after this target.
# dpTop's testbench container holds xpDpTbPeer instances at assembler-declared
# variants, so the External must import the owner-qualified Config module that
# declares their structs; without it this target fails on an undeclared struct name.
# dpMid's DP_WIDTH is reached through include: scope, so the emitted RTL must
# spell it as the module parameter rather than the constant's default literal.
xproj-depth:
	make -C $(XPROJ_PARAM_DIR)/dpLeaf -j gen
	make -C $(XPROJ_PARAM_DIR)/dpMid -j gen
	@if ! grep -q 'logic\[DP_WIDTH-1:0\] dpPixelT' $(XPROJ_PARAM_DIR)/dpMid/rtl/xpDpMid.sv; then \
	    echo "ERROR: xpDpMid.sv did not spell the include-reached parameter DP_WIDTH on dpPixelT"; \
	    exit 1; \
	fi
	make -C $(XPROJ_PARAM_DIR)/dpTop -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/dpTop/rundir -j run

.PHONY : xproj-twoctx
# The two-context block: params: names one constant from an included file and
# one from its own file, both bound to non-default values, and each block's
# Config carries only the parameters it names. A derived localparam over the
# include-reached parameter must spell the module parameter, not the default literal.
xproj-twoctx:
	make -C $(XPROJ_PARAM_DIR)/dpLeaf -j gen
	make -C $(XPROJ_PARAM_DIR)/twoCtx -j gen
	@if ! grep -q 'localparam DP_WIDTH_X2 = DP_WIDTH \* 2' $(XPROJ_PARAM_DIR)/twoCtx/rtl/xpTwoCtxDut.sv; then \
	    echo "ERROR: xpTwoCtxDut.sv did not spell the include-reached parameter DP_WIDTH on localparam DP_WIDTH_X2"; \
	    exit 1; \
	fi
	@if ! grep -q 'localparam DP_WIDTH_X2 = DP_WIDTH \* 2' $(XPROJ_PARAM_DIR)/twoCtx/rtl/xpTwoCtxBare.sv; then \
	    echo "ERROR: xpTwoCtxBare.sv did not spell the include-reached parameter DP_WIDTH on localparam DP_WIDTH_X2"; \
	    exit 1; \
	fi
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/twoCtx/rundir -j run

xproj-twoctx: | xproj-depth

.PHONY : xproj-inherit
# The other parameter-inheritance mechanism: inheritContainerParam types a
# contained instance with the CONTAINER's whole Config rather than sourcing named
# parameters. One container block is instantiated at TWO variants, so the child
# is a different C++ type under each, and each chain's checker asserts per sample
# that the leaves resolved the algorithm its own Config declares.
# Shares no sub-project with any other target, so it needs no ordering.
xproj-inherit:
	make -C $(XPROJ_PARAM_DIR)/inhVar -j gen
	$(RUN_LIMIT) make -C $(XPROJ_PARAM_DIR)/inhVar/rundir -j run

.PHONY : xproj-container-layout
# The layout gate on a container-sourced width, both arms. Both are needed: the
# accepting arm alone would also pass if the gate stopped checking entirely.
#
# cpLayout    - container 16, sibling literal 16, leaf sourced from the
#               container. Equal in truth, so db must ACCEPT.
# cpLayoutBad - container 24, sibling literal 16. Genuinely unequal, so db must
#               REJECT naming 24. That value is reachable only through the
#               container, so it proves the gate resolved per site rather than
#               falling back to the constant's declared default of 8. The gate
#               also asserts the diagnostic names the container site
#               xpCpBadWrap at variant use.
# cpLayout also runs gen: rendering the leaf's view reaches the connection
# through its port, a cross-interface bind whose ends sit in the container, not
# in the rendered block. Adjudicated at db and never built. Shares no
# sub-project, so needs no ordering.
xproj-container-layout:
	make -C $(XPROJ_PARAM_DIR)/cpLayout clean
	make -C $(XPROJ_PARAM_DIR)/cpLayout -j db
	make -C $(XPROJ_PARAM_DIR)/cpLayout -j gen
	# The aborted db build leaves a partial file behind, which would satisfy
	# the db target and make the assertion below vacuous; clean it away first.
	make -C $(XPROJ_PARAM_DIR)/cpLayoutBad clean
	@if make -C $(XPROJ_PARAM_DIR)/cpLayoutBad -j db > $(XPROJ_PARAM_DIR)/cpLayoutBad/db.log 2>&1; then \
	    echo "ERROR: cpLayoutBad db build succeeded; the layout gate no longer adjudicates a container-sourced width"; \
	    rm -f $(XPROJ_PARAM_DIR)/cpLayoutBad/db.log; \
	    exit 1; \
	elif ! grep -q '_bitWidth 24' $(XPROJ_PARAM_DIR)/cpLayoutBad/db.log; then \
	    echo "ERROR: cpLayoutBad was rejected, but not at the container-resolved width 24"; \
	    cat $(XPROJ_PARAM_DIR)/cpLayoutBad/db.log; \
	    rm -f $(XPROJ_PARAM_DIR)/cpLayoutBad/db.log; \
	    exit 1; \
	elif ! grep -qF "with CP_WIDTH from container block 'xpCpBadWrap' (project xpCpLayoutBad) at variant 'use'" $(XPROJ_PARAM_DIR)/cpLayoutBad/db.log; then \
	    echo "ERROR: cpLayoutBad was rejected, but the diagnostic does not name the governing container site"; \
	    cat $(XPROJ_PARAM_DIR)/cpLayoutBad/db.log; \
	    rm -f $(XPROJ_PARAM_DIR)/cpLayoutBad/db.log; \
	    exit 1; \
	else \
	    echo "OK: cpLayoutBad rejected at db at the container-resolved width, naming the container site"; \
	    rm -f $(XPROJ_PARAM_DIR)/cpLayoutBad/db.log; \
	fi

.PHONY : xproj-inherit-layout
# The layout gate on an inheritContainerParam child, both arms. Both are
# needed: the accepting arm alone would also pass if the gate stopped checking
# entirely.
#
# inhLayout    - container 16, inner sibling literal 16, top-level driver 16.
#                Equal in truth, so db must ACCEPT.
# inhLayoutBad - xpInhBadWrap is instantiated at two sites, alt (16) and use
#                (24); the inner sibling stays a literal 16 at both. The alt
#                site agrees and the use site disagrees, so db must REJECT
#                naming the use site, not the first site enumerated (alt).
# inhLayout also runs gen: rendering an inheriting leaf's view reaches its
# connection through its port, with both ends in the container, not in the
# rendered block. Adjudicated at db and never built. Shares no sub-project, so
# needs no ordering.
xproj-inherit-layout:
	make -C $(XPROJ_PARAM_DIR)/inhLayout clean
	make -C $(XPROJ_PARAM_DIR)/inhLayout -j db
	make -C $(XPROJ_PARAM_DIR)/inhLayout -j gen
	# The aborted db build leaves a partial file behind, which would satisfy
	# the db target and make the assertion below vacuous; clean it away first.
	make -C $(XPROJ_PARAM_DIR)/inhLayoutBad clean
	@if make -C $(XPROJ_PARAM_DIR)/inhLayoutBad -j db > $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log 2>&1; then \
	    echo "ERROR: inhLayoutBad db build succeeded; an inheriting end is no longer adjudicated at its container's configuration"; \
	    rm -f $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; \
	    exit 1; \
	elif ! grep -q '_bitWidth 24' $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; then \
	    echo "ERROR: inhLayoutBad was rejected, but not at the container-resolved width 24"; \
	    cat $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; \
	    rm -f $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; \
	    exit 1; \
	elif ! grep -qF "at its container's configuration: block 'xpInhBadWrap' (project xpInhLayoutBad) at variant 'use'" $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; then \
	    echo "ERROR: inhLayoutBad was rejected, but the diagnostic does not name the failing container site 'use'"; \
	    cat $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; \
	    rm -f $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; \
	    exit 1; \
	elif grep -qF "at variant 'alt'" $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; then \
	    echo "ERROR: inhLayoutBad was rejected, but the diagnostic names the accepting container site 'alt'"; \
	    cat $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; \
	    rm -f $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; \
	    exit 1; \
	else \
	    echo "OK: inhLayoutBad rejected at db at the container-resolved width, naming the container site"; \
	    rm -f $(XPROJ_PARAM_DIR)/inhLayoutBad/db.log; \
	fi

.PHONY : xproj-inferred-port
# infPort (a declared variant end plus an inheriting end, equal values) passes
# db and gen with no thunker; infPortBad (undeclared ends, unequal values) is
# rejected at db at both junctions. Adjudicated at db and never built. Shares
# no sub-project, so needs no ordering.
xproj-inferred-port:
	make -C $(XPROJ_PARAM_DIR)/infPort clean
	make -C $(XPROJ_PARAM_DIR)/infPort -j db
	make -C $(XPROJ_PARAM_DIR)/infPort -j gen
	make -C $(XPROJ_PARAM_DIR)/infPortBad clean
	@if make -C $(XPROJ_PARAM_DIR)/infPortBad -j db > $(XPROJ_PARAM_DIR)/infPortBad/db.log 2>&1; then \
	    echo "ERROR: infPortBad db build succeeded; the undeclared-end value disagreement is no longer rejected"; \
	    rm -f $(XPROJ_PARAM_DIR)/infPortBad/db.log; \
	    exit 1; \
	elif grep -q "undeclared and inferred from the connection" $(XPROJ_PARAM_DIR)/infPortBad/db.log \
	     && grep -q uLeaf $(XPROJ_PARAM_DIR)/infPortBad/db.log \
	     && grep -q xpIpbSnk $(XPROJ_PARAM_DIR)/infPortBad/db.log; then \
	    echo "OK: infPortBad rejected at db naming both ends of the disagreeing junction"; \
	    rm -f $(XPROJ_PARAM_DIR)/infPortBad/db.log; \
	else \
	    echo "ERROR: infPortBad was rejected, but not by the undeclared-end value check"; \
	    cat $(XPROJ_PARAM_DIR)/infPortBad/db.log; \
	    rm -f $(XPROJ_PARAM_DIR)/infPortBad/db.log; \
	    exit 1; \
	fi

.PHONY : xproj-variant-unique
# One block's variant declared in two files of ONE project: both declarations
# key on the same (block, variant, project), so one Config survives and the
# other's bindings are lost. db must reject and name both files, since finding
# the pair is the whole difficulty. Adjudicated at db and never built.
#
# The accepting side needs no fixture of its own: ip-test composes ip/variant1
# under two projects, and cpLayout reuses the variant name `use` across three
# blocks of one project. Both are in pipeline-test, so a gate that over-rejected
# either shape would fail there rather than here.
# Shares no sub-project with any other target, so it needs no ordering.
xproj-variant-unique:
	# The aborted db build leaves a partial file behind, which would satisfy
	# the db target and make the assertion below vacuous; clean it away first.
	make -C $(XPROJ_PARAM_DIR)/varUniqBad clean
	@if make -C $(XPROJ_PARAM_DIR)/varUniqBad -j db > $(XPROJ_PARAM_DIR)/varUniqBad/db.log 2>&1; then \
	    echo "ERROR: varUniqBad db build succeeded; the duplicate variant declaration is no longer rejected"; \
	    rm -f $(XPROJ_PARAM_DIR)/varUniqBad/db.log; \
	    exit 1; \
	elif grep -q xpVarUniqBadExtra.yaml $(XPROJ_PARAM_DIR)/varUniqBad/db.log && grep -q xpVarUniqBadTop.yaml $(XPROJ_PARAM_DIR)/varUniqBad/db.log; then \
	    echo "OK: varUniqBad rejected at db naming both declaring files"; \
	    rm -f $(XPROJ_PARAM_DIR)/varUniqBad/db.log; \
	else \
	    echo "ERROR: varUniqBad was rejected, but the diagnostic did not name both declaring files"; \
	    cat $(XPROJ_PARAM_DIR)/varUniqBad/db.log; \
	    rm -f $(XPROJ_PARAM_DIR)/varUniqBad/db.log; \
	    exit 1; \
	fi

.PHONY : xif
# Cross-interface boundary thunker at the testbench/DUT boundary: the edge blocks
# declare a boundary interface differing from the connection interface, so the
# surviving end of each pruned connection is adapted rather than bound. The only
# example where an endpoint's declared interface differs from the connection's,
# which makes it the guard on the adapted-endpoint arm of the bind predicate.
# Model-only; the sink asserts every payload it receives.
#
# xif also carries the container-Config gate for the testbench External. Its
# testbench container declares params:, and one of the two tbPeer instances binds
# a variant that sources every parameter FROM that container - a Config template
# and a maker template both applied to the container's own class template
# parameter, which the External, not being a class template, does not declare.
# The gate lives here rather than in an xprojParam cell because a testbench
# container's own Config struct is only emitted when its config context is owned
# by the same project. Each peer asserts the frame height its partner stamped
# against its own Config, so a broken container-sourced link fails the run.
xif:
	make -C $(XIF_DIR) -j db
	@if ! grep -q 'A2C_SC_GEN_FILES.*registrar/xif_tbVariantConfig.cppm' $(XIF_DIR)/.gen/build.mk; then \
	    echo "ERROR: xif_tbVariantConfig.cppm missing from A2C_SC_GEN_FILES; the fileMap no longer earns xif_tb (params, no model, no tb) a Config module"; \
	    exit 1; \
	fi
	make -C $(XIF_DIR)/rundir -j all
	$(RUN_LIMIT) make -C $(XIF_DIR)/rundir run

.PHONY : xproj-param-probes
# Expected to fail to compile, so kept outside pipeline-test: deparam has three
# sub-project namespaces exporting the same payload identifier; see
# examples/xprojParam/README.md.
xproj-param-probes:
	make -C $(XPROJ_PARAM_DIR)/gain -j gen
	make -C $(XPROJ_PARAM_DIR)/filter -j gen
	make -C $(XPROJ_PARAM_DIR)/sink -j gen
	make -C $(XPROJ_PARAM_DIR)/deparam -j gen
	-make -C $(XPROJ_PARAM_DIR)/deparam/rundir -j all

.PHONY : hello-world
hello-world:
	make -C $(HELLO_DIR)/rundir -j all
	$(RUN_LIMIT) make -C $(HELLO_DIR)/rundir run

.PHONY : apbDecode
# apbDecode migrated to the newer rundir/ build. Full run-vl cosim is omitted
# because blockA's RTL leaves blockATable1 memory uninitialized (a pre-existing
# RTL gap the old lint-only target never exercised).
apbDecode:
	make -C $(APBDECODE_DIR)/rtl lint -j
	make -C $(APBDECODE_DIR)/rundir -j all
	$(RUN_LIMIT) make -C $(APBDECODE_DIR)/rundir run

.PHONY : ahbDecode
# AHB-Lite register decode: a router, a nested router and their leaves, with
# HRESP ERROR on. run-vl substitutes the RTL of each instance in turn.
ahbDecode:
	make -C $(AHBDECODE_DIR)/rtl lint -j
	make -C $(AHBDECODE_DIR)/rundir -j all
	$(RUN_LIMIT) make -C $(AHBDECODE_DIR)/rundir run
	$(RUN_LIMIT) make -C $(AHBDECODE_DIR)/rundir -j run-vl

.PHONY : mixed
mixed: mixed-db
	make -C $(MIXED_DIR)/rundir -j all VL_DUT=1
	$(RUN_LIMIT) make -C $(MIXED_DIR)/rundir -j run
	$(RUN_LIMIT) make -C $(MIXED_DIR)/rundir -j run VL_DUT=1
	$(RUN_LIMIT) make -C $(MIXED_DIR)/rundir -j run-vl-blockD VL_DUT=1
	$(RUN_LIMIT) make -C $(MIXED_DIR)/rundir -j run-vl-blockF0 VL_DUT=1
	make -C $(MIXED_DIR)/rtl lint -j

.PHONY : pySocket
pySocket:
	make -C $(PYSOCKET_DIR)/rundir -j all VL_DUT=1
	$(RUN_LIMIT) make -C $(PYSOCKET_DIR)/rundir -j run
	make -C $(PYSOCKET_DIR)/rtl lint -j

.PHONY : axiSocketMaster
# Python AXI master / SystemC memory slave over TCP sockets (model-only). Two
# shells, each on its own consumer memory.
axiSocketMaster:
	make -C $(AXISOCKET_MASTER_DIR)/rundir -j all
	$(RUN_LIMIT) make -C $(AXISOCKET_MASTER_DIR)/rundir run

.PHONY : axiSocketSlave
# SystemC AXI master / Python memory slave over TCP sockets (model-only).
axiSocketSlave:
	make -C $(AXISOCKET_SLAVE_DIR)/rundir -j all
	$(RUN_LIMIT) make -C $(AXISOCKET_SLAVE_DIR)/rundir run

.PHONY : in-and-out
# inAndOut is a header-mode SV-generation / moduleSignalBlast demo with no
# SystemC sim. Verilator lint exercises the generated SV.
in-and-out:
	make -C $(IN_OUT_DIR)/systemVerilog lint -j

.PHONY : lint-hier
lint-hier:
	make -C $(HIER_INCLUDE_DIR)/systemVerilog lint -j

# later add systemc
.PHONY : lint-axi
lint-axi: axiDemo-gen
	make -C $(AXI_DIR)/rtl lint -j

.PHONY : doc-build
# last line; antora must be run at repo root so bypassing the aboslute path(s)
doc-build :
	make -C $(MIXED_DIR) db
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --diagram --depth 1 --instance mixed_tb --diagramOutFilename uTopDepth1 --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --diagram --depth 2 --instance mixed_tb --diagramOutFilename uTopDepth2 --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --diagram --depth 3 --instance mixed_tb --diagramOutFilename uTopDepth3 --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --drawStructure nestedSt/mixed.yaml --diagramOutFilename nestedSt --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --drawStructure aSt/mixed.yaml --diagramOutFilename aSt --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --drawStructure nestedSt/mixed.yaml --diagramOutFilename nestedStWhite --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV --colors white
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --docgen --file $(DOC_PAGES_DIR)/mixedMemories.adoc --diagramOutDirectory $(DOC_IMAGES_DIR)
	$(REPO_ROOT)/arch2code.py --db $(MIXED_DB_FILE) -r --docgen --file $(DOC_PAGES_DIR)/mixedBlockBadoc.adoc --diagramOutDirectory $(DOC_IMAGES_DIR)
	make -C $(NESTED_DIR) db
	$(REPO_ROOT)/arch2code.py --db $(NESTED_DB_FILE) -r --diagram --depth 7 --instance nested_tb --diagramOutFilename uNested --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	make -C $(HELLO_DIR) db
	$(REPO_ROOT)/arch2code.py --db $(HELLO_DB_FILE) -r --diagram --depth 2 --instance helloWorld_tb --diagramOutFilename uHelloWorld --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	make -C $(APBDECODE_DIR) db
	$(REPO_ROOT)/arch2code.py --db $(APBDECODE_DB_FILE) -r --diagram --depth 4 --instance top --diagramOutFilename uapbDecode --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	make -C $(APBDECODE_DIR) regspec-site
	make -C $(IN_OUT_DIR)/arch
	$(REPO_ROOT)/arch2code.py --db $(IN_OUT_DB_FILE) -r --diagram --depth 2 --instance uTop --diagramOutFilename uinAndOut --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	make -C $(AXI_DIR) db
	$(REPO_ROOT)/arch2code.py -r --db $(AXI_DB_FILE) --diagram --instance u_axiDemo --diagramOutFilename uaxiDemo --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	make -C $(HIER_INCLUDE_DIR)/arch
	$(REPO_ROOT)/arch2code.py -r --db $(HIER_INCLUDE_DB_FILE) --diagram --depth 3 --instance uTop --diagramOutFilename uTopHierInclude --diagramOutDirectory $(DOC_IMAGES_DIR) --diagramDeleteGV
	antora --log-failure-level=error antora-playbook.yml

.PHONY : doc-hash
doc-hash :
	$(REPO_ROOT)/getJiras.py > $(JIRA_TABLE)
	@echo ":builddate: blah" > $(DOC_PAGES_DIR)/DateAndHash.adoc && echo ":revhash: blah" >> $(DOC_PAGES_DIR)/DateAndHash.adoc && echo ":revnumber: blah" >> $(DOC_PAGES_DIR)/DateAndHash.adoc
	$(eval DATE := $(shell TZ=PST+8 date))
	$(eval HASH := $(shell git log HEAD -1 --pretty='format:%C(auto)%h %ad'))
	$(eval REV := $(shell $(REPO_ROOT)/arch2code.py --version --readonly))
	@sed 's/^\:builddate\:.*/\:builddate\: $(DATE)/' $(DOC_PAGES_DIR)/DateAndHash.adoc > tmp
	@sed 's/^\:revhash\:.*/\:revhash\: $(HASH)/' tmp > $(DOC_PAGES_DIR)/DateAndHash.adoc
	@sed 's/^\:revnumber\:.*/\:revnumber\: $(REV)/' $(DOC_PAGES_DIR)/DateAndHash.adoc > tmp && mv tmp $(DOC_PAGES_DIR)/DateAndHash.adoc

.PHONY : clean
# Every example project, discovered by the include/make/shared.mk each one owns
# rather than listed here, so a project added later is cleaned without editing
# this rule. Each project's own clean:: reaches the sub-projects it composes.
EXAMPLE_PROJECT_DIRS = $(patsubst %/include/make/shared.mk,%,\
	$(wildcard examples/*/include/make/shared.mk examples/*/*/include/make/shared.mk))
# The BFM test benches and the project they share. They stay out of
# PIPELINE_TARGETS; bfm-bench runs the benches, the projects with a regression.
# A bench rundir holds its farm-only UVM regression files beside regr_<project>.json,
# so sort drops the repeated directory.
VERIF_PROJECT_DIRS = $(patsubst %/include/make/shared.mk,%,$(wildcard verif/*/include/make/shared.mk))
VERIF_BENCH_DIRS = $(sort $(patsubst %/rundir/,%,$(dir $(wildcard verif/*/rundir/regr_*.json))))
# A parent never regenerates a child project, so the benches' shared project
# is generated before them.
BFM_BENCH_COMMON_DIR = verif/bfmBenchCommon

# This should remove all generated files. The db removals and the arch/
# systemVerilog recursions below cover the legacy-layout examples that own no
# project makefile.
clean :
	$(RM) $(MIXED_DOT_DB_FILE) $(MIXED_DB_FILE)
	$(RM) $(APBDECODE_DOT_DB_FILE) $(APBDECODE_DB_FILE)
	$(RM) $(AXI_DOT_DB_FILE) $(AXI_DB_FILE)
	$(RM) $(HIER_INCLUDE_DOT_DB_FILE) $(HIER_INCLUDE_DB_FILE)
	make -C $(IN_OUT_DIR)/arch clean
	make -C $(IN_OUT_DIR)/systemVerilog clean
	make -C common/systemc clean
	for d in $(EXAMPLE_PROJECT_DIRS) $(VERIF_PROJECT_DIRS); do \
		make -C $$d clean || exit $$?; \
	done

# Invocation contract: see unittest/README.md, "Invocation contract".

.PHONY : newmodule-all
# Scaffold + fill generated regions for every example that exposes a2c-common
# newmodule/gen (inAndOut / hierInclude are lint-only and are omitted). Nested
# IP project roots are included alongside their assemblers.
# Two make invocations per dir: gen's wildcard GEN_DEPS is fixed at parse time,
# so it must re-parse after newmodule lays down new files (same as migrate).
newmodule-all:
	make -C $(NESTED_DIR) -j newmodule && make -C $(NESTED_DIR) -j gen
	make -C $(HELLO_DIR) -j newmodule && make -C $(HELLO_DIR) -j gen
	make -C $(MIXED_DIR) -j newmodule && make -C $(MIXED_DIR) -j gen
	make -C $(PYSOCKET_DIR) -j newmodule && make -C $(PYSOCKET_DIR) -j gen
	make -C $(AXISOCKET_MASTER_DIR) -j newmodule && make -C $(AXISOCKET_MASTER_DIR) -j gen
	make -C $(AXISOCKET_SLAVE_DIR) -j newmodule && make -C $(AXISOCKET_SLAVE_DIR) -j gen
	make -C $(XIF_DIR) -j newmodule && make -C $(XIF_DIR) -j gen
	make -C $(APBDECODE_DIR) -j newmodule && make -C $(APBDECODE_DIR) -j gen
	make -C $(AHBDECODE_DIR) -j newmodule && make -C $(AHBDECODE_DIR) -j gen
	make -C $(AXI_DIR) -j newmodule && make -C $(AXI_DIR) -j gen
	make -C $(AXI4SDEMO_DIR) -j newmodule && make -C $(AXI4SDEMO_DIR) -j gen
	make -C $(HIER_VL_DEMO_DIR) -j newmodule && make -C $(HIER_VL_DEMO_DIR) -j gen
	make -C $(IP_TEST_DIR) -j newmodule && make -C $(IP_TEST_DIR) -j gen
	make -C $(IP_TEST_DIR)/ip -j newmodule && make -C $(IP_TEST_DIR)/ip -j gen
	make -C $(IP_TEST_DIR)/bridge -j newmodule && make -C $(IP_TEST_DIR)/bridge -j gen
	make -C $(SIMPLE_IP_DIR) -j newmodule && make -C $(SIMPLE_IP_DIR) -j gen
	make -C $(SIMPLE_IP_DIR)/ip -j newmodule && make -C $(SIMPLE_IP_DIR)/ip -j gen
	make -C $(UVM_MEM_DIR) -j newmodule && make -C $(UVM_MEM_DIR) -j gen
	make -C $(UVM_REGS_DIR) -j newmodule && make -C $(UVM_REGS_DIR) -j gen
	make -C $(UVM_REUSE_DIR)/leaf -j newmodule && make -C $(UVM_REUSE_DIR)/leaf -j gen
	make -C $(UVM_REUSE_DIR) -j newmodule && make -C $(UVM_REUSE_DIR) -j gen
	for d in $(BFM_BENCH_COMMON_DIR) $(filter-out $(BFM_BENCH_COMMON_DIR),$(VERIF_PROJECT_DIRS)); do \
		(make -C $$d -j newmodule && make -C $$d -j gen) || exit $$?; \
	done

.PHONY : bfm-bench
# Builds each BFM bench and runs its regression, regr_<project>.json in its
# rundir. Pass launcher options in REGR_USER_OPTS, for example
# REGR_USER_OPTS="--labels function" to run the function rows only.
bfm-bench:
	$(MAKE) -C $(BFM_BENCH_COMMON_DIR) gen
	for d in $(VERIF_BENCH_DIRS); do \
		$(MAKE) -C $$d/rundir regr || exit $$?; \
	done

.PHONY : unittest
unittest:
	cd unittest && ./run_all_tests_parallel.sh

.PHONY : push-test pipeline-test
# The example projects build in their own directories, so they run PIPELINE_JOBS
# at a time; targets that share a project declare the order themselves.
PIPELINE_JOBS ?= 8
# Wall-clock limit on each example simulation step, for example 30m, so a hung
# run fails with exit 124 under its target name. Empty by default because
# timeout moves the step out of the terminal's process group, and Ctrl-C would
# then leave the simulation running.
PIPELINE_RUN_TIMEOUT ?=
RUN_LIMIT = $(if $(PIPELINE_RUN_TIMEOUT),timeout -k 30s $(PIPELINE_RUN_TIMEOUT))
PIPELINE_TARGETS = diagram-and-doc nested hello-world mixed pySocket axiSocketMaster axiSocketSlave in-and-out lint-axi lint-hier apbDecode ahbDecode axiDemo axi4sDemo hierVlDemo ip-test simple simple-ip xproj-param xproj-matrix xproj-reuse xproj-const xproj-depth xproj-twoctx xproj-inherit xproj-container-layout xproj-inherit-layout xproj-inferred-port xproj-nested-router xproj-variant-unique xproj-socket xif two-clk clk-gen clk-gate uvm-mem uvm-regs uvm-reuse
pipeline-test:
	$(MAKE) -j$(PIPELINE_JOBS) $(PIPELINE_TARGETS)
push-test: clean unittest pipeline-test

.PHONY : selftest
selftest:
	python3 $(A2C_ROOT)/selfTest.py $(A2C_ROOT)

help::
	@echo "  selftest - Check tools, Python packages and environment, then create, build, lint and run a throwaway project"

# AI agent rule/skill install targets (agents-setup, agent-dev-setup, ...).
# Included last so the default goal stays the first target above.
include $(REPO_ROOT)/include/make/a2c-agents.mk
