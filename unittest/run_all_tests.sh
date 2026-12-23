#!/bin/bash
# Run all unit tests

FAILED=0

echo "========================================================================"
echo "Running All Unit Tests"
echo "========================================================================"

# Test 1: Nested loading
echo ""
echo "Test Suite 1: Nested Table Loading"
echo "------------------------------------------------------------------------"
python3 test_nested_loading.py || FAILED=1

# Test 2: APB validation  
echo ""
echo "Test Suite 2: APB Interface Validation"
echo "------------------------------------------------------------------------"
python3 test_apb_validation.py || FAILED=1

# Test 3: Interface loading
echo ""
echo "Test Suite 3: Interface Loading"
echo "------------------------------------------------------------------------"
python3 test_interface_loading.py || FAILED=1

# Test 4: Data by parent logic
echo ""
echo "Test Suite 4: Data by Parent Logic"
echo "------------------------------------------------------------------------"
python3 test_data_by_parent_logic.py || FAILED=1

# Test 5: Mixed project
echo ""
echo "Test Suite 5: Mixed Project Build"
echo "------------------------------------------------------------------------"
python3 test_mixed_project.py || FAILED=1

# Test 6: Error handling - missing fields
echo ""
echo "Test Suite 6: Error Handling (Missing Fields)"
echo "------------------------------------------------------------------------"
if ! python3 test_error_missing_fields.py; then
    FAILED=1
    echo "⚠️  Note: Some error tests failed"
    echo "    This indicates bugs in error handling that need fixing."
fi

# Test 7: Error handling - auto functions
echo ""
echo "Test Suite 7: Error Handling (Auto Functions)"
echo "------------------------------------------------------------------------"
if ! python3 test_error_auto_functions.py; then
    FAILED=1
    echo "⚠️  Note: Some error tests failed"
    echo "    This indicates bugs in auto function error handling."
fi

# Test 8: Duplicate interface handling
echo ""
echo "Test Suite 8: Duplicate Interface Handling"
echo "------------------------------------------------------------------------"
python3 test_duplicate_interface.py || FAILED=1

# Test 9: ContextKey schema validation
echo ""
echo "Test Suite 9: ContextKey Validation"
echo "------------------------------------------------------------------------"
python3 test_contextkey_validation.py || FAILED=1

# Test 10: Error handling - parameterizable constants (F2/F3)
echo ""
echo "Test Suite 10: Error Handling (Parameterizable Constants)"
echo "------------------------------------------------------------------------"
if ! python3 test_error_parameterizable.py; then
    FAILED=1
    echo "Note: Some parameterizable-constant error tests failed"
fi

# Test 10b: Own-surface parameterizable structure without own params
echo ""
echo "Test Suite 10b: Block Own-Surface Parameterizable Without Params"
echo "------------------------------------------------------------------------"
if ! python3 test_block_own_surface_param_no_params.py; then
    FAILED=1
    echo "Note: Own-surface parameterizable validator test failed"
fi

# Test 11: Config template generation
echo ""
echo "Test Suite 11: Config Template Generation"
echo "------------------------------------------------------------------------"
python3 test_config_template.py || FAILED=1

# Test 12: Error handling - declared ports
echo ""
echo "Test Suite 12: Error Handling (Declared Ports)"
echo "------------------------------------------------------------------------"
if ! python3 test_error_declared_ports.py; then
    FAILED=1
    echo "Note: Some declared-port error tests failed"
fi

# Test 13: Thunker view derivation
echo ""
echo "Test Suite 13: Thunker View Derivation"
echo "------------------------------------------------------------------------"
python3 test_thunker_view.py || FAILED=1

# Test 13a: C++ definition compatibility at a thunked junction
echo ""
echo "Test Suite 13a: Payload Direct Copy Selection"
echo "------------------------------------------------------------------------"
python3 test_payload_direct_copy.py || FAILED=1

# Test 13b: datapath members make emitted storage undecidable
echo ""
echo "Test Suite 13b: Payload Datapath Storage Undecidability"
echo "------------------------------------------------------------------------"
python3 test_payload_datapath_storage.py || FAILED=1

# Test 13b1: the fields verdict for field-congruent structure pairs
echo ""
echo "Test Suite 13b1: Payload Fields Verdict"
echo "------------------------------------------------------------------------"
python3 test_payload_fields_verdict.py || FAILED=1

# Test 13c: the six new protocol thunkers forward a payload under the kernel
echo ""
echo "Test Suite 13c: Thunker Runtime Bridge"
echo "------------------------------------------------------------------------"
python3 test_thunker_runtime.py || FAILED=1

# Test 13c1: the five handshake and request thunkers in every construction shape
echo ""
echo "Test Suite 13c1: Thunker Construction Shapes"
echo "------------------------------------------------------------------------"
python3 test_thunker_shapes_runtime.py || FAILED=1

# Test 13c1b: HDL BFMs bound behind a thunker switch it to relay mode
echo ""
echo "Test Suite 13c1b: Thunker Relay Behind HDL BFMs"
echo "------------------------------------------------------------------------"
python3 test_thunker_bfm_runtime.py || FAILED=1

# Test 13c2: the AHB-Lite BFMs and channel put the right cycles on the pins
echo ""
echo "Test Suite 13c2: AHB BFM Pin-Level Protocol"
echo "------------------------------------------------------------------------"
python3 test_ahb_bfm.py || FAILED=1

# Test 13d: the power-of-two helpers obey their contracts across the 64-bit domain
echo ""
echo "Test Suite 13d: Bit Twiddling Runtime Contract"
echo "------------------------------------------------------------------------"
python3 test_bit_twiddling_runtime.py || FAILED=1

# Test 13e: the AXI envelopes pack narrow payloads without overrunning them
echo ""
echo "Test Suite 13e: AXI Envelope Pack"
echo "------------------------------------------------------------------------"
python3 test_axi_envelope_pack.py || FAILED=1

# Test 13f: the axi4_stream compare checks whole payloads, not getStructValue()
echo ""
echo "Test Suite 13f: AXI4 Stream Compare"
echo "------------------------------------------------------------------------"
python3 test_axi4_stream_compare.py || FAILED=1

# Test 14: Declared port resolved interface context
echo ""
echo "Test Suite 14: Declared Port Resolved Interface Context"
echo "------------------------------------------------------------------------"
python3 test_declared_port_resolved_interface_key.py || FAILED=1

# Test 15: ValueResolver qualified override scope
echo ""
echo "Test Suite 15: ValueResolver Qualified Override Scope"
echo "------------------------------------------------------------------------"
python3 test_value_resolver_qualified_override.py || FAILED=1

# Test 16: Error handling - RTL hierarchy implementation
echo ""
echo "Test Suite 16: Error Handling (RTL Hierarchy)"
echo "------------------------------------------------------------------------"
if ! python3 test_error_rtl_hierarchy.py; then
    FAILED=1
    echo "Note: Some RTL hierarchy error tests failed"
fi

# Test 17: Foreign-key lookup primitives
echo ""
echo "Test Suite 17: Foreign-Key Lookup Primitives"
echo "------------------------------------------------------------------------"
python3 test_foreign_key_lookup.py || FAILED=1

# Test 18: Block-param / ipParameters-constant linkage and declaration set
echo ""
echo "Test Suite 18: Parameter/Constant Linkage and Declaration Set"
echo "------------------------------------------------------------------------"
if ! python3 test_param_const_linkage.py; then
    FAILED=1
    echo "Note: Some parameter/constant linkage tests failed"
fi

# Test 19: Block config parameterization
echo ""
echo "Test Suite 19: Block Config Parameterization"
echo "------------------------------------------------------------------------"
python3 test_block_config_parameterization.py || FAILED=1

# Test 19b: HDL wrapper boundary width spelling
echo ""
echo "Test Suite 19b: HDL Wrapper Boundary Width Spelling"
echo "------------------------------------------------------------------------"
python3 test_boundary_signals.py || FAILED=1

echo ""
echo "Test Suite 19b2: HDL Wrapper Member Names"
echo "------------------------------------------------------------------------"
python3 test_hdl_wrapper_member_names.py || FAILED=1

echo ""
echo "Test Suite 19b3: HDL Wrapper X/Z Checkers"
echo "------------------------------------------------------------------------"
python3 test_hdl_wrapper_xcheck.py || FAILED=1

echo ""
echo "Test Suite 19c: Eval Expression Parser"
echo "------------------------------------------------------------------------"
python3 test_eval_expr_parser.py || FAILED=1

echo ""
echo "Test Suite 19d: Eval Expression Evaluator"
echo "------------------------------------------------------------------------"
python3 test_eval_expr_evaluator.py || FAILED=1

echo ""
echo "Test Suite 19e: Eval Canonical View Exposure"
echo "------------------------------------------------------------------------"
python3 test_eval_canonical_view.py || FAILED=1

echo ""
echo "Test Suite 19f: Eval SV localparam Emission"
echo "------------------------------------------------------------------------"
python3 test_eval_sv_emit.py || FAILED=1

echo ""
echo "Test Suite 19g: Eval C++/SystemC Config Emission"
echo "------------------------------------------------------------------------"
python3 test_eval_cpp_emit.py || FAILED=1

echo ""
echo "Test Suite 19h: Python->SV Eval Converter"
echo "------------------------------------------------------------------------"
python3 test_eval_py_to_sv.py || FAILED=1

echo ""
echo "Test Suite 19m: Parent->child parameter symbol forwarding"
echo "------------------------------------------------------------------------"
python3 test_param_symbol_forwarding.py || FAILED=1

echo ""
echo "Test Suite 19m2: Variant omitting a declared block parameter is rejected"
echo "------------------------------------------------------------------------"
python3 test_error_variant_incomplete_params.py || FAILED=1

echo ""
echo "Test Suite 19m2b: Variant on a block that declares no params is rejected"
echo "------------------------------------------------------------------------"
python3 test_error_variant_on_params_less_block.py || FAILED=1

echo ""
echo "Test Suite 19m2c: Instance of a params-declaring block must select a Config"
echo "------------------------------------------------------------------------"
python3 test_error_instance_no_config_selector.py || FAILED=1

echo ""
echo "Test Suite 19m2d: Parameterized top instance is rejected"
echo "------------------------------------------------------------------------"
python3 test_error_parameterized_top.py || FAILED=1

echo ""
echo "Test Suite 19m2e: Testbench on a container-sourced block is rejected"
echo "------------------------------------------------------------------------"
python3 test_error_inherit_container_tb.py || FAILED=1

echo ""
echo "Test Suite 19m2f: One variant label declared by two containers is rejected"
echo "------------------------------------------------------------------------"
python3 test_error_variant_label_collision.py || FAILED=1

echo ""
echo "Test Suite 19m2g: Block param backed by an eval-derived constant is rejected"
echo "------------------------------------------------------------------------"
python3 test_block_param_eval_backing.py || FAILED=1

echo ""
echo "Test Suite 19m2h: A params: name resolves to exactly one visible declaration"
echo "------------------------------------------------------------------------"
python3 test_param_scope_uniqueness.py || FAILED=1

echo ""
echo "Test Suite 19m3: Contained-block config inheritance (inheritContainerParam)"
echo "------------------------------------------------------------------------"
python3 test_inherit_container_param.py || FAILED=1

echo ""
echo "Test Suite 19n: Implied register connection stays in-container scope"
echo "------------------------------------------------------------------------"
python3 test_implied_register_in_container_scope.py || FAILED=1

echo ""
echo "Test Suite 19i: yamlFormat sentinel gate (projectCreate)"
echo "------------------------------------------------------------------------"
python3 test_gate_yaml_format.py || FAILED=1

echo ""
echo "Test Suite 19j: addressControl -> addressBlock Converter"
echo "------------------------------------------------------------------------"
python3 test_migrate_address_control.py || FAILED=1

echo ""
echo "Test Suite 19k: Unified YAML Migration Orchestrator (migrateYaml.py)"
echo "------------------------------------------------------------------------"
python3 test_migrate_yaml.py || FAILED=1

echo ""
echo "Test Suite 19l: Includes header -> cppm module migration (migrateIncludes.py)"
echo "------------------------------------------------------------------------"
python3 test_migrate_includes.py || FAILED=1

echo ""
echo "Test Suite 19o: Post-database legacy orphan sweep (migrateOrphans.py)"
echo "------------------------------------------------------------------------"
python3 test_migrate_orphans.py || FAILED=1

echo ""
echo "Test Suite 19q: Testbench-family port (migrateBlockModulePort/migrateTbConfig)"
echo "------------------------------------------------------------------------"
python3 test_migrate_tb_port.py || FAILED=1

echo ""
echo "Test Suite 19r: make migrate robustness (encoding, phase failures, port reports)"
echo "------------------------------------------------------------------------"
python3 test_migrate_robustness.py || FAILED=1

echo ""
echo "Test Suite 19s: make migrate exit status after every phase has run"
echo "------------------------------------------------------------------------"
python3 test_migrate_exit_status.py || FAILED=1

echo ""
echo "Test Suite 19p: Project-mode --project param + re-stamp (migrateProjectParam.py)"
echo "------------------------------------------------------------------------"
python3 test_project_param.py || FAILED=1

# Address-control decode: register/memory decode topology, port-name
# resolution, parameterized routers/leaves, the diagnostic error cases,
# and the migrated ip_test view assertions. The synthetic-topology tests
# build fixtures in-process; the ip_test view test opens the migrated
# example database.
ADDRCTL_TESTS=(
    "single-router one-register view"           "test_addrctl_single_router_one_reg.py"
    "single-router multi-register leaf"         "test_addrctl_single_router_multi_reg.py"
    "single-router two-leaves"                  "test_addrctl_single_router_two_leaves.py"
    "single-router mixed leaves"                "test_addrctl_mixed_leaves.py"
    "primary plus nested router"                "test_addrctl_two_router_simple.py"
    "primary with no direct leaves"             "test_addrctl_primary_no_direct_leaves.py"
    "parameterized nested router"               "test_addrctl_parameterized_router.py"
    "three-level chain"                         "test_addrctl_three_level_chain.py"
    "three-level fanout"                        "test_addrctl_three_level_fanout.py"
    "register-bearing block reuse"              "test_addrctl_block_reuse_across_levels.py"
    "sibling leaf and nested router"            "test_addrctl_sibling_leaf_and_router.py"
    "single-router no-IP simple"                "test_addrctl_no_ip_simple.py"
    "two-level no-IP hierarchy"                 "test_addrctl_no_ip_two_level.py"
    "mixed IP / no-IP under one router"         "test_addrctl_no_ip_mixed.py"
    "router with no leaves"                     "test_addrctl_router_no_leaves.py"
    "leaf with registerPorts only"              "test_addrctl_leaf_register_port_only.py"
    "default upstream / decoder ports"          "test_addrctl_default_port_names.py"
    "explicit non-default ports"                "test_addrctl_explicit_port_names.py"
    "top-down leaf infers register bus"         "test_addrctl_top_down_leaf_infers.py"
    "parameterized register interface"          "test_addrctl_parameterized_reg_iface.py"
    "parameterized router upstream"             "test_addrctl_parameterized_router_upstream.py"
    "parent router variant interface"           "test_addrctl_parent_router_variant_interface.py"
    "addressBlock and registerPorts both"       "test_error_addr_and_register_ports.py"
    "router owning a regAccess memory"          "test_error_router_regaccess_memory.py"
    "router owning a register"                  "test_error_router_registers.py"
    "multi registerPorts rows"                  "test_error_multi_register_ports.py"
    "registerPort interface not addressBus"     "test_error_register_port_not_addressbus.py"
    "duplicate addressGroup"                    "test_error_duplicate_address_group.py"
    "registerPort out-of-scope interface"       "test_error_register_port_out_of_scope.py"
    "router has no instance"                    "test_error_router_no_instance.py"
    "block authors isRegHandler"                "test_error_authored_reg_handler.py"
    "multi-instance router"                     "test_error_multi_instance_router.py"
    "cyclic router placement"                   "test_error_no_primary_router.py"
    "multiple primary router candidates"        "test_error_multi_primary_router.py"
    "nested router in router-less container"    "test_error_nested_router_in_passthrough.py"
    "router-less container holds two consumers" "test_error_leaf_unserved.py"
    "router-less passthrough single consumer"   "test_addrctl_passthrough_single_consumer.py"
    "passthrough addressGroup diagnostics"      "test_error_passthrough_diagnostics.py"
    "routed leaf missing router addressGroup"   "test_error_router_leaf_address_group.py"
    "routed leaf addressGroup of another project" "test_error_router_leaf_project_group.py"
    "nested router host instanced twice"        "test_error_router_nested_host_instances.py"
    "router group with no register consumer"    "test_error_router_group_without_consumer.py"
    "register interfaceType mismatch"           "test_error_register_interface_type_mismatch.py"
    "register packed-form mismatch"             "test_error_register_packed_form.py"
    "nested decoder exceeds parent window"      "test_error_nested_decoder_overflow.py"
    "addressBlock not a power of two"           "test_error_addrblock_not_power_of_two.py"
    "composed sibling address groups"           "test_addrgroup_composed_sibling_groups.py"
    "composed decoder channel scoping"          "test_addrgroup_composed_decoder_channels.py"
    "within-project duplicate address group"    "test_error_addrgroup_duplicate_in_project.py"
    "address enum identity collision"           "test_error_addrgroup_vartype_collision.py"
    "unresolved address group reference"        "test_error_addrgroup_unresolved_reference.py"
    "registerPorts independent of ports"        "test_register_ports_independent_of_ports.py"
    "migrated ip_test view"                     "test_addrctl_ip_test_view.py"
    "register specification site"               "test_regspec.py"
    "zero-instance exported leaf ports"         "test_zero_instance_ported_block.py"
    "socket catalog view"                       "test_socket_catalog_view.py"
)

idx=20
for ((i = 0; i < ${#ADDRCTL_TESTS[@]}; i+=2)); do
    label=${ADDRCTL_TESTS[i]}
    script=${ADDRCTL_TESTS[i+1]}
    echo ""
    echo "Test Suite ${idx}: addressControl refactor — ${label}"
    echo "------------------------------------------------------------------------"
    if ! python3 "${script}"; then
        FAILED=1
        echo "Note: ${label} failed"
    fi
    idx=$((idx+1))
done

echo ""
echo "Test Suite ${idx}: project layout mode — selector validation"
echo "------------------------------------------------------------------------"
python3 test_layout_selector.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: project layout mode — hierarchical structural golden"
echo "------------------------------------------------------------------------"
python3 test_layout_hierarchical.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: project layout mode — nested sign-off structural golden"
echo "------------------------------------------------------------------------"
python3 test_layout_nested.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: project layout mode — build manifest reproduces glob set"
echo "------------------------------------------------------------------------"
python3 test_build_manifest.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: project layout mode — hierarchical migration trigger"
echo "------------------------------------------------------------------------"
python3 test_migrate_layout.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: nested project ownership — non-uniform context owners"
echo "------------------------------------------------------------------------"
python3 test_nested_ownership.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: provider override — selection and duplicate diagnostic"
echo "------------------------------------------------------------------------"
python3 test_provider_override.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: projectOverride multi-copy scan-all reconcile"
echo "------------------------------------------------------------------------"
python3 test_project_scan.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: C++ module provider/import map"
echo "------------------------------------------------------------------------"
python3 test_cpp_module_map.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: module/package identity uniqueness guard"
echo "------------------------------------------------------------------------"
python3 test_module_identity_uniqueness.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: parameter variant block-scoped param identity"
echo "------------------------------------------------------------------------"
python3 test_parameter_variant_block_param_identity.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: parameterizable C++ type alias signedness"
echo "------------------------------------------------------------------------"
python3 test_param_type_signedness.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: enum width from width, widthLog2 or widthLog2minus1"
echo "------------------------------------------------------------------------"
python3 test_enum_width.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: align pads structure fields from bit 0, Reserved fields emit as logic"
echo "------------------------------------------------------------------------"
python3 test_struct_align.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Reserved width and align diagnostics"
echo "------------------------------------------------------------------------"
python3 test_error_reserved_width.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: parameterized interface across project boundaries"
echo "------------------------------------------------------------------------"
python3 test_param_cross_project_linkage.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: scope resolution of a variant label"
echo "------------------------------------------------------------------------"
python3 test_variant_scope_resolution.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: owner-declared 'default' variant takes over the default Config"
echo "------------------------------------------------------------------------"
python3 test_default_variant_identity.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: channel parameterized by the container's own parameter"
echo "------------------------------------------------------------------------"
python3 test_container_param_channel_binding.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: child variant sourcing a parameter from its container"
echo "------------------------------------------------------------------------"
python3 test_container_param_inheritance.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: cross-project containerParam Verilated child runtime"
echo "------------------------------------------------------------------------"
python3 test_container_param_cross_project_vl.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a block containing itself, at depth one and depth three"
echo "------------------------------------------------------------------------"
python3 test_error_containment_cycle.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a root topInstance declared only in a child project's files"
echo "------------------------------------------------------------------------"
python3 test_error_topinstance_not_root_owned.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a decode router as the topInstance's block"
echo "------------------------------------------------------------------------"
python3 test_error_topinstance_router.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: transit vs own-surface classification at a connection"
echo "------------------------------------------------------------------------"
python3 test_transit_surface_classification.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: both connection ends colliding on one portId"
echo "------------------------------------------------------------------------"
python3 test_error_connection_end_collision.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: child instance or connection channel named like another name of its block"
echo "------------------------------------------------------------------------"
python3 test_error_block_scope_name_collision.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: instance count other than 1 is rejected"
echo "------------------------------------------------------------------------"
python3 test_error_instance_count.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a block's timeouts: rows are checked and reach the model view"
echo "------------------------------------------------------------------------"
python3 test_error_block_timeouts.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a register handler follows the Config of the block that owns its registers"
echo "------------------------------------------------------------------------"
python3 test_regs_handler_container_config.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a failed db build leaves no database for the next build"
echo "------------------------------------------------------------------------"
python3 test_db_failure_no_stale_artifact.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a verilated leaf reached only through inheritContainerParam"
echo "------------------------------------------------------------------------"
python3 test_inherit_vl_child.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: two integrators declaring variants of one reusable IP"
echo "------------------------------------------------------------------------"
python3 test_variant_two_integrators.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: optional interface parameters"
echo "------------------------------------------------------------------------"
python3 test_optional_intf_params.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: variant binding resolution"
echo "------------------------------------------------------------------------"
python3 test_variant_binding_resolution.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Error Handling (unresolvable interface hdlparam)"
echo "------------------------------------------------------------------------"
python3 test_error_intf_hdlparam_unresolved.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: project-scoped declarations (scope: project)"
echo "------------------------------------------------------------------------"
python3 test_project_scope.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: per-block clock and reset derivation"
echo "------------------------------------------------------------------------"
python3 test_clock_domains.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated register-decode clock domain"
echo "------------------------------------------------------------------------"
python3 test_register_decode_clock.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: connectionMap boundary port validation"
echo "------------------------------------------------------------------------"
python3 test_validate_ports.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: clock and reset port emission"
echo "------------------------------------------------------------------------"
python3 test_clock_reset_emission.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: memory_dp port access simulation"
echo "------------------------------------------------------------------------"
python3 test_memory_dp_ports_sim.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: memory models with a parameter-sized address struct"
echo "------------------------------------------------------------------------"
python3 test_memory_param_addr.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: memory_dp lint"
echo "------------------------------------------------------------------------"
python3 test_memory_dp_lint.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: axi4_stream_if tkeep/tstrb width simulation"
echo "------------------------------------------------------------------------"
python3 test_axi4_stream_if_width_sim.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: memory port assignment"
echo "------------------------------------------------------------------------"
python3 test_memory_access_ports.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: memory firmware access modes"
echo "------------------------------------------------------------------------"
python3 test_memory_firmware_access.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: hwMemory rows on reused heap memory"
echo "------------------------------------------------------------------------"
python3 test_hw_memory_unused_bits.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: lsc write-only LUT memories on the register clock"
echo "------------------------------------------------------------------------"
python3 test_memory_lsc_luts.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: clock/reset local nets, exports, and ~ bindings"
echo "------------------------------------------------------------------------"
python3 test_clock_local_nets.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: clockless blocks (clocks: {})"
echo "------------------------------------------------------------------------"
python3 test_clockless_block.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: interface definition data contracts"
echo "------------------------------------------------------------------------"
python3 test_interface_def_contracts.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: interface timing intent (backpressure overrides and setTimed marks)"
echo "------------------------------------------------------------------------"
python3 test_interface_timing_intent.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: channel setTimed fixed at construction (fixed timing, no backpressure)"
echo "------------------------------------------------------------------------"
python3 test_set_timed_ignore_runtime.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: BFM checks against the channel backpressure rule (stalls, lost beats)"
echo "------------------------------------------------------------------------"
python3 test_bfm_backpressure_checks.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: rdy_vld BFMs recover from a reset with a transfer outstanding (G9)"
echo "------------------------------------------------------------------------"
python3 test_rdy_vld_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: axi4_stream BFMs recover from a reset with a transfer outstanding (G9)"
echo "------------------------------------------------------------------------"
python3 test_axi4_stream_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: push_ack BFMs recover from a reset with a transfer outstanding (G9)"
echo "------------------------------------------------------------------------"
python3 test_push_ack_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: notify_ack BFMs recover from a reset with a transfer outstanding (G9)"
echo "------------------------------------------------------------------------"
python3 test_notify_ack_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: req_ack BFMs recover from a reset with a transfer outstanding (G9)"
echo "------------------------------------------------------------------------"
python3 test_req_ack_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: pop_ack BFMs recover from a reset with a transfer outstanding (G9)"
echo "------------------------------------------------------------------------"
python3 test_pop_ack_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: apb src BFM answers no transfer a reset abandoned (G9)"
echo "------------------------------------------------------------------------"
python3 test_apb_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: ahb BFMs abandon a transfer a reset cuts and take the next afresh"
echo "------------------------------------------------------------------------"
python3 test_ahb_reset_probe.py || FAILED=1
python3 test_ahb_short_reset.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: BFM reset sweeps, every pin invariant at each reset assertion time (G9)"
echo "------------------------------------------------------------------------"
python3 test_ahb_reset_sweep.py || FAILED=1
python3 test_bfm_reset_sweep.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: apb src BFM drives PREADY in the clock the model answers"
echo "------------------------------------------------------------------------"
python3 test_apb_src_bfm_answer_point.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: axi_read BFMs recover from a reset with R in flight"
echo "------------------------------------------------------------------------"
python3 test_axi_read_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: axi_write BFMs recover from a reset with B in flight"
echo "------------------------------------------------------------------------"
python3 test_axi_write_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: memory BFMs keep every access across a reset (G9)"
echo "------------------------------------------------------------------------"
python3 test_memory_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: external_reg src BFM takes no strobe in reset (G9)"
echo "------------------------------------------------------------------------"
python3 test_external_reg_reset_probe.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: registeredFifo frees a read slot on the clock after the read, as rdyVldFifo does"
echo "------------------------------------------------------------------------"
python3 test_registered_fifo.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: rdy_vld peek() shows the next beat without taking it, model to model and through the src BFM"
echo "------------------------------------------------------------------------"
python3 test_rdy_vld_peek.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: rdy_vld read() returns the beat transferred, whichever side runs first"
echo "------------------------------------------------------------------------"
python3 test_rdy_vld_read_latch.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: ack-style, APB and AXI BFMs hold no transfer of their own, and their contract checks fire"
echo "------------------------------------------------------------------------"
python3 test_bfm_handshake_contract.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: --delay keeps every model/RTL order legal and logs each delay it ignores"
echo "------------------------------------------------------------------------"
python3 test_bfm_delay_legal.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: --seed sets the --delay random streams; randInit holds one draw, randFull draws per call"
echo "------------------------------------------------------------------------"
python3 test_timed_delay_seed.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: memory BFMs return the right read word and count the accesses they skip"
echo "------------------------------------------------------------------------"
python3 test_memory_bfms.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated sc_pack(), sc_unpack(), pack() and unpack() put every field at the RTL's bit"
echo "------------------------------------------------------------------------"
python3 test_sc_pack_word_path.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated struct constructors leave the fields uninitialised"
echo "------------------------------------------------------------------------"
python3 test_struct_ctor_no_zero.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: dst BFM pins change only in the high phase; a ready lowered after the sample point fails the run"
echo "------------------------------------------------------------------------"
python3 test_bfm_pin_timing.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a src BFM whose request a reset abandoned is not named in a precondition break"
echo "------------------------------------------------------------------------"
python3 test_bfm_abandoned_drive.py || FAILED=1
python3 test_bfm_short_reset.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: axi_write src BFM delivers W beats an HDL master sends before AW"
echo "------------------------------------------------------------------------"
python3 test_axi_write_src_bfm_w_first.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: axi_read and axi_write dst BFMs drive no valid in reset"
echo "------------------------------------------------------------------------"
python3 test_axi_dst_bfm_reset_hold.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: raw_src_bfm fails the run when SystemC misses a clock's word"
echo "------------------------------------------------------------------------"
python3 test_raw_src_bfm_missed_edges.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: req_ack and AXI BFMs drop req / hold ready low while a delayed model call blocks"
echo "------------------------------------------------------------------------"
python3 test_bfm_delayed_call.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: BFMs hand each beat over at the RTL handshake edge (expected failures mark today's hidden beat)"
echo "------------------------------------------------------------------------"
python3 test_bfm_handover.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: BFMs hand each beat over at the RTL handshake edge on a Verilated FIFO (expected failures mark the hidden beats, the late ready and the late reset release)"
echo "------------------------------------------------------------------------"
python3 test_bfm_vl_handover.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: testbench pass criteria (completion gate + scaffold)"
echo "------------------------------------------------------------------------"
python3 test_tb_completion_gate.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: watchdog termination of a run with no terminator"
echo "------------------------------------------------------------------------"
python3 test_watchdog_no_terminator.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: UVM flow turns off the watchdog stall check"
echo "------------------------------------------------------------------------"
python3 test_watchdog_uvm_stall_check.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Q_ASSERT exit path per context"
echo "------------------------------------------------------------------------"
python3 test_assert_exit_path.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: model APB decode of an empty address space reads 32'hBADD_C0DE and drops writes"
echo "------------------------------------------------------------------------"
python3 test_apb_bus_decode_unmapped.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated RTL APB decoder reads 32'hBADD_C0DE and drops writes at an unmapped address"
echo "------------------------------------------------------------------------"
python3 test_apb_decode_rtl_empty_slot.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: router files naming apbDecodeModule regenerate as regBusDecodeModule"
echo "------------------------------------------------------------------------"
python3 test_reg_bus_decode_template_alias.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: model register handler reads 0xBADDC0DE and drops writes at an address gap"
echo "------------------------------------------------------------------------"
python3 test_register_handler_gap.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated RTL register block reads 32'hBADD_C0DE and drops writes at an address gap"
echo "------------------------------------------------------------------------"
python3 test_regs_rtl_gap_read.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: regBusErrorResponses raises PSLVERR for unmapped accesses and refused ext writes, RTL and model"
echo "------------------------------------------------------------------------"
python3 test_reg_bus_error_responses.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: regBusErrorResponses captures each ext array element's own pslverr on a write"
echo "------------------------------------------------------------------------"
python3 test_reg_bus_error_ext_array.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: regBusErrorResponses rejects an ext register whose owner is behind a hasVl wrapper"
echo "------------------------------------------------------------------------"
python3 test_reg_bus_error_ext_wrapper.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated RTL register block reads 32'hBADD_C0DE and drops writes past a memory's variant depth"
echo "------------------------------------------------------------------------"
python3 test_regs_rtl_mem_depth.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated RTL register block drives a memory's row index from the memory's base"
echo "------------------------------------------------------------------------"
python3 test_regs_rtl_mem_index.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated RTL register block picks a memory word by its offset from the memory's base"
echo "------------------------------------------------------------------------"
python3 test_regs_rtl_mem_word_select.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: RTL and model decode a parameterizable-width register and memory at the worst-case footprint"
echo "------------------------------------------------------------------------"
python3 test_regs_param_width_footprint.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a context with only ipParameters: emits no package or Includes; gen, lint and run pass"
echo "------------------------------------------------------------------------"
python3 test_ipparam_only_context.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: model APB decoder slots match the RTL windows around a non-dispatched instance"
echo "------------------------------------------------------------------------"
python3 test_apb_decode_model_slot_gap.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: read-only hwRegister ignores CPU writes"
echo "------------------------------------------------------------------------"
python3 test_hw_register_ro.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: each word write to a wide hwRegister takes effect on its own"
echo "------------------------------------------------------------------------"
python3 test_hw_register_wide_word_write.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: registerHandler maps a register only at the word offsets the generated RTL decodes"
echo "------------------------------------------------------------------------"
python3 test_register_handler_word_decode.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: each word write to a wide hwRegisterIf rw register reaches the child"
echo "------------------------------------------------------------------------"
python3 test_hw_register_if_wide_word_write.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: an ext register wider than the register bus is rejected at make db"
echo "------------------------------------------------------------------------"
python3 test_error_ext_register_width.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a register array or its registerConnections that cannot be built is rejected at make db"
echo "------------------------------------------------------------------------"
python3 test_error_register_arrays.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a register array is one address unit, and the views and regAddresses.h describe it"
echo "------------------------------------------------------------------------"
python3 test_register_array_layout.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a testbench External re-creates a register array's channel as a vector, with each element's source"
echo "------------------------------------------------------------------------"
python3 test_register_array_tb_external.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: split ext and ro arrays generate, a register handler registers in address order, and a child port does not depend on row order"
echo "------------------------------------------------------------------------"
python3 test_register_array_generation.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: every regType name generates as its implemented type and shows its own name on the register specification"
echo "------------------------------------------------------------------------"
python3 test_register_access_types.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated model declares a read-only register read-only"
echo "------------------------------------------------------------------------"
python3 test_hw_register_ro_render.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: status_dst_bfm drives the latest status value"
echo "------------------------------------------------------------------------"
python3 test_status_dst_bfm.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: axi_write src BFM holds awready/wready low while a delayed send blocks"
echo "------------------------------------------------------------------------"
python3 test_axi_write_src_bfm_delayed_read.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: external_reg_dst_bfm drives every back-to-back write to the RTL in order"
echo "------------------------------------------------------------------------"
python3 test_external_reg_dst_bfm.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: apb_channel keeps posted writes posted and carries PSLVERR on request"
echo "------------------------------------------------------------------------"
python3 test_apb_channel_response.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: ahb_channel register-bus calls wait for every response and carry HRESP ERROR"
echo "------------------------------------------------------------------------"
python3 test_ahb_channel_response.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: make db rejects structures named after the ahb_channel payload templates"
echo "------------------------------------------------------------------------"
python3 test_ahb_channel_structure_names.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a routed leaf's register bus is its handler's port, not an address-bus data path"
echo "------------------------------------------------------------------------"
python3 test_leaf_register_bus_handler_map.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: UVM counts and monitors address-bus data paths, not the register bus"
echo "------------------------------------------------------------------------"
python3 test_uvm_register_bus_ports.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated AHB router and register handler RTL answer AHB-Lite transfers"
echo "------------------------------------------------------------------------"
python3 test_ahb_reg_bus.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: pop_ack dst BFM takes every one-cycle ack and drops pop before a delayed ack()"
echo "------------------------------------------------------------------------"
python3 test_pop_ack_dst_bfm_delayed_ack.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: every importer of a2c.endOfTest sees one endOfTestState"
echo "------------------------------------------------------------------------"
python3 test_end_of_test_single_instance.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: rtl.f names no include directory for an interface-only context"
echo "------------------------------------------------------------------------"
python3 test_rtldotf_interface_only_context.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: raw writer is released when the reader consumes, with or without an external event"
echo "------------------------------------------------------------------------"
python3 test_raw_external_event.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: --param overrides a registered default; unknown --param and --verbosity are fatal"
echo "------------------------------------------------------------------------"
python3 test_testbench_cli_options.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: --test runs the named tests in testbench order; --listTests prints them"
echo "------------------------------------------------------------------------"
python3 test_testbench_test_selection.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: ADD_TEST runs a function as a test in list order; mixing it with register_test_name is rejected"
echo "------------------------------------------------------------------------"
python3 test_testbench_add_test.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: regression rules files resolve relative to the regression JSON"
echo "------------------------------------------------------------------------"
python3 test_regr_rules_path.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: each regression run finds its own run directory in RL_RUN_DIR"
echo "------------------------------------------------------------------------"
python3 test_regr_run_dir.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a VL_COV run writes its coverage file in its own run directory"
echo "------------------------------------------------------------------------"
python3 test_vl_cov_run_dir.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: regrLauncher stops a run's whole process group"
echo "------------------------------------------------------------------------"
python3 test_regr_timeout_group.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: uvm.json fails a run on UVM error reports and a missing or non-zero summary"
echo "------------------------------------------------------------------------"
python3 test_regr_rules_uvm.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: expect_exit and expect_lines decide a negative control's verdict"
echo "------------------------------------------------------------------------"
python3 test_regr_launcher_expect.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a step that times out leaves none of its processes behind"
echo "------------------------------------------------------------------------"
python3 test_regr_launcher_timeout.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: regrLauncher fails an interrupted run session"
echo "------------------------------------------------------------------------"
python3 test_regr_interrupt_status.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: combo-source diagnostics (missing/empty combo sources)"
echo "------------------------------------------------------------------------"
python3 test_error_combo_sources.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: typeStruct schema field type"
echo "------------------------------------------------------------------------"
python3 test_type_struct_field.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: schemaExtensions schema fragments"
echo "------------------------------------------------------------------------"
python3 test_schema_extensions.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: socket shell on a parameterizable block is registered by the registrar"
echo "------------------------------------------------------------------------"
python3 test_socket_parameterized_registrar.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: socket shell on a parameterizable block without a model is rejected"
echo "------------------------------------------------------------------------"
python3 test_error_socket_parameterized_no_model.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: hasUvm blocks the UVM testbench cannot drive are rejected"
echo "------------------------------------------------------------------------"
python3 test_error_uvm_blocks.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: interface types flagged uvmAgent ship their agent package"
echo "------------------------------------------------------------------------"
python3 test_uvm_agent_companions.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: interface types flagged uvmMaxTransferBytes or uvmIdParam carry the config member"
echo "------------------------------------------------------------------------"
python3 test_uvm_max_transfer_bytes_flag.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a DUT's memory src ports carry the paired-mode model credit pins"
echo "------------------------------------------------------------------------"
python3 test_uvm_model_credit.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a connection's maxTransferSize sizes the ports of a testbench's DUT"
echo "------------------------------------------------------------------------"
python3 test_port_transfer_size.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: arbitration trio compile-contract coverage"
echo "------------------------------------------------------------------------"
python3 test_arbitration_trio_coverage.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: multicycle channel constructor arguments"
echo "------------------------------------------------------------------------"
python3 test_multicycle_ctor_args.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: multiCycleMode must be one the interfaceType lists"
echo "------------------------------------------------------------------------"
python3 test_multicycle_mode_validation.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: multicycle channels move whole bursts of the size the design gives"
echo "------------------------------------------------------------------------"
python3 test_multicycle_bursts.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: setCycleTransaction() after elaboration stops the run with an assert naming the channel"
echo "------------------------------------------------------------------------"
python3 test_cycle_transaction_late_decl.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: every interface with multicycle types has a channel that refuses a late setCycleTransaction()"
echo "------------------------------------------------------------------------"
python3 test_multicycle_interface_types.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a Config-templated socket shell declares its per-beat ports in end_of_elaboration()"
echo "------------------------------------------------------------------------"
python3 test_socket_shell_cycle_decl_params.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: an axi4_stream model written for one beat per call stops on a multicycle channel"
echo "------------------------------------------------------------------------"
python3 test_axi4_stream_packet_calls.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a header_tracker channel moves each burst its first beat's tag names"
echo "------------------------------------------------------------------------"
python3 test_multicycle_header_tracker.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: an api_list_tracker burst with no tag and no push_context stops the run"
echo "------------------------------------------------------------------------"
python3 test_multicycle_tracker_no_tag.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: A register-bus interface may not carry a parameterizable structure"
echo "------------------------------------------------------------------------"
python3 test_addressbus_not_parameterizable.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: container-sourced variant Verilator wrapper migration"
echo "------------------------------------------------------------------------"
python3 test_container_param_vl_wrapper_migration.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: variant descriptor selector uniqueness"
echo "------------------------------------------------------------------------"
python3 test_descriptor_selector_uniqueness.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Project filename prefixes: svFilePrefix, scFilePrefix and fwFilePrefix"
echo "------------------------------------------------------------------------"
python3 test_file_prefix.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: A child project can rename many of its fileMap entries at once"
echo "------------------------------------------------------------------------"
python3 test_filemap_name_overrides.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: firmware header context namespaces in a composed root"
echo "------------------------------------------------------------------------"
python3 test_fw_context_namespace.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: The Xcelium link reads BOOST_LIBS and keeps the LD_BOOST check"
echo "------------------------------------------------------------------------"
python3 test_xcelium_boost_libs.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: the xrun snapshot names its HDL tops, so a unit nothing instantiates is not elaborated"
echo "------------------------------------------------------------------------"
python3 test_xrun_top_list.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: no simulator flow builds run_model; model tests run on the native build"
echo "------------------------------------------------------------------------"
python3 test_sim_no_run_model.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: USE_QUESTA builds the Questa flow: vlog, sccom, vopt per topology, vsim script"
echo "------------------------------------------------------------------------"
python3 test_questa_flow.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: another Questa or Xcelium release reruns every build step that uses it"
echo "------------------------------------------------------------------------"
python3 test_sim_release_records.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Unit tests for the langDomain migration phase (pysrc/migrateLangDomain.py)"
echo "------------------------------------------------------------------------"
python3 test_migrate_langdomain.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: nested router inheriting its container's parameters"
echo "------------------------------------------------------------------------"
python3 test_nested_router_inherit.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: nested router registerPorts key must match upstreamPort"
echo "------------------------------------------------------------------------"
python3 test_nested_router_registerports_mismatch.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: A child project's own fileMap names its artifacts inside a composing root"
echo "------------------------------------------------------------------------"
python3 test_per_project_filemap.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Register- and memory-connection-implied ports are independent of ports:"
echo "------------------------------------------------------------------------"
python3 test_ports_register_memory_connections_independent.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: register accessor emission"
echo "------------------------------------------------------------------------"
python3 test_register_accessor_emission.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: fw struct fields carry their packed bit range"
echo "------------------------------------------------------------------------"
python3 test_fw_struct_bit_positions.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: The builder compiles the generated context files at -O3 with no rundir help"
echo "------------------------------------------------------------------------"
python3 test_rundir_o3_context_src.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: sample Config members are root parameters only"
echo "------------------------------------------------------------------------"
python3 test_sample_config_members.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: stale registrar file cleanup"
echo "------------------------------------------------------------------------"
python3 test_stale_registrar_cleanup.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a named maxTransferSize imports the constant's context"
echo "------------------------------------------------------------------------"
python3 test_mts_foreign_const.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: stale vl_wrap file cleanup"
echo "------------------------------------------------------------------------"
python3 test_stale_vl_wrap_cleanup.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Generate and execute SV parameters with declared defaults and wide overrides"
echo "------------------------------------------------------------------------"
python3 test_sv_module_parameter_defaults.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Every committed example's SV modules and packages are named by their files"
echo "------------------------------------------------------------------------"
python3 test_sv_names_match_file_stem.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: parameterized register handler and router SV defaults"
echo "------------------------------------------------------------------------"
python3 test_sv_regs_router_parameter_defaults.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: testbench param line carries no --variant on a plain block"
echo "------------------------------------------------------------------------"
python3 test_tb_variant_plain_block.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: transit container Verilator wrapper"
echo "------------------------------------------------------------------------"
python3 test_transit_container_vl_wrapper.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: variant shared params owner selection"
echo "------------------------------------------------------------------------"
python3 test_variant_shared_params_owner.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Renaming the vlScWrap fileMap entry renames the header, not the class"
echo "------------------------------------------------------------------------"
python3 test_vl_sc_wrap_name.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a composing build Verilates only the child-project blocks it places"
echo "------------------------------------------------------------------------"
python3 test_vl_tops_reach.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: generated clock_gen falls back to free-running after lockstep link loss"
echo "------------------------------------------------------------------------"
python3 test_clockgen_link_loss.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Verilated registrar registers each factory domain once"
echo "------------------------------------------------------------------------"
python3 test_vl_registrar_factory_domain.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a site environment picks the compiler and Boost link line"
echo "------------------------------------------------------------------------"
python3 test_make_site_env.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: the verilator sub-build takes VL_JOBS and the outer jobserver"
echo "------------------------------------------------------------------------"
python3 test_make_vl_jobs.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: vl_ico_gate.py patches a Verilated top only where it is exact"
echo "------------------------------------------------------------------------"
python3 test_vl_ico_gate.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a patched Verilated top stays exact: every edge counted, no glitch captured, one writer, no shared process name, malformed input refused"
echo "------------------------------------------------------------------------"
python3 test_vl_ico_gate_findings.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: fast eval refuses latches, unparsed writes and unknown calls, tracks assertion control and keeps \$printtimescale"
echo "------------------------------------------------------------------------"
python3 test_vl_ico_gate_safety.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: BFM idle wakes return where the polling loop returns, and a direct rdy_vld rendezvous reads the same in either process order"
echo "------------------------------------------------------------------------"
python3 test_bfm_idle_rendezvous.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: fall skip is exact on RTL whose clock feeds a gated clock, a latch, a mux, an output level or a falling-edge flop"
echo "------------------------------------------------------------------------"
python3 test_vl_fall_skip_rtl.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: co-simulation: a status set with a beat reaches the peek"
echo "------------------------------------------------------------------------"
python3 test_vl_cosim_gaps.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: the event-driven BFM idle gives the polling result: APB redrive and PREADY deltas, rdy_vld before the clock is measured, a clock that starts high"
echo "------------------------------------------------------------------------"
python3 test_bfm_edge_findings.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: the HDL wrapper clock and reset members stay distinct; projectCreate refuses names that clash"
echo "------------------------------------------------------------------------"
python3 test_wrapper_clock_member_names.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: an A2C_* on/off switch is on only for 1, true or yes"
echo "------------------------------------------------------------------------"
python3 test_env_switch_values.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a builder template, generator or schema edit regenerates a project"
echo "------------------------------------------------------------------------"
python3 test_make_builder_stamp.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a copied project tree rebuilds its database"
echo "------------------------------------------------------------------------"
python3 test_make_relocated_tree.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: compile_commands.json and .clangd follow the configured compiler"
echo "------------------------------------------------------------------------"
python3 test_compdb_configured_compiler.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: a deleted YAML include fails with one error naming it and its includer"
echo "------------------------------------------------------------------------"
python3 test_missing_include_diagnostic.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: make synthf writes an ordered synthesis list; lint names a missing wrapper"
echo "------------------------------------------------------------------------"
python3 test_make_synthf.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: each EXTRA_* user hook reaches its own tool command only"
echo "------------------------------------------------------------------------"
python3 test_make_user_hooks.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: simulator commands above 128 KiB run from a script"
echo "------------------------------------------------------------------------"
python3 test_long_command_scripts.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: Verilated-top boundary view pins, widths and vector classification"
echo "------------------------------------------------------------------------"
python3 test_vl_boundary_pin_widths.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: boundary files and Verilated pins agree for every fixture top"
echo "------------------------------------------------------------------------"
python3 test_vl_boundary_widths_build.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: UVM testbench top boundary files mirror their HDL tops"
echo "------------------------------------------------------------------------"
python3 test_uvm_boundary_pins.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: UVM view carries port domains and the register model per variant"
echo "------------------------------------------------------------------------"
python3 test_uvm_register_view.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: UVM variant packages hold the register model and the env"
echo "------------------------------------------------------------------------"
python3 test_uvm_pkg_regmodel.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: UVM register tree of a top that reaches its registers through routers"
echo "------------------------------------------------------------------------"
python3 test_uvm_register_tree.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: UVM register model of a routed top, one block per instance"
echo "------------------------------------------------------------------------"
python3 test_uvm_pkg_regmodel_routed.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: UVM reuse of child variant packages in a composed root"
echo "------------------------------------------------------------------------"
python3 test_uvm_reuse.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: UVM test package scaffold has its layout and working defaults"
echo "------------------------------------------------------------------------"
python3 test_uvm_test_pkg.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: dutRun.py runs each test on the snapshot its arguments name"
echo "------------------------------------------------------------------------"
python3 test_dut_run.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: seedRepro.py passes and fails on the digests of its two runs"
echo "------------------------------------------------------------------------"
python3 test_seed_repro.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: No SystemVerilog ?: picks between two string literals"
echo "------------------------------------------------------------------------"
python3 test_sv_string_select.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: The UVM library and generated UVM packages parse under Verilator"
echo "------------------------------------------------------------------------"
python3 test_uvm_sv_parse.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: VL_TIMING=1 links and runs a Verilated top with an RTL delay"
echo "------------------------------------------------------------------------"
python3 test_vl_timing.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: make db resolves the tandem: status-compare policy and rejects its misuse"
echo "------------------------------------------------------------------------"
python3 test_tandem_status_policy.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: every channel on a register's path starts at the register's defaultValue"
echo "------------------------------------------------------------------------"
python3 test_register_channel_initial_value.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: external_reg_channel legs, wakeup deltas and Tandem hooks"
echo "------------------------------------------------------------------------"
python3 test_external_reg_channel.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: an external_reg write completes only after the owner handles it"
echo "------------------------------------------------------------------------"
python3 test_external_reg_owner_ack.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: external_reg_src_bfm forwards each RTL strobe and asserts on a slow owner"
echo "------------------------------------------------------------------------"
python3 test_external_reg_src_bfm.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: external_reg reg_write() and firmware writes share one command slot"
echo "------------------------------------------------------------------------"
python3 test_external_reg_command_slot.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: scaffolded makefiles find a project nested below the git top level"
echo "------------------------------------------------------------------------"
python3 test_scaffold_git_subdir.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: vl_ico_gate V1-V4 fast-eval, quiescence, atomicity, and a2c_vl_pins bounds"
echo "------------------------------------------------------------------------"
python3 test_vl_ico_gate_fast.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: SystemC runtime performance invariants (shared clock timing, pack, delay, rdy_vld)"
echo "------------------------------------------------------------------------"
python3 test_perf_invariants.py || FAILED=1
idx=$((idx+1))

echo ""
echo "Test Suite ${idx}: selftest steps run as top-level makes and read the header path from -H"
echo "------------------------------------------------------------------------"
python3 test_self_test.py || FAILED=1
idx=$((idx+1))

echo ""
echo "========================================================================"
if [ $FAILED -eq 0 ]; then
    echo "✅ ALL TEST SUITES PASSED!"
    echo "========================================================================"
    exit 0
else
    echo "❌ SOME TEST SUITES FAILED!"
    echo "========================================================================"
    exit 1
fi
