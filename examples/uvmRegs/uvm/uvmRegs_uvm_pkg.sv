// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=uvmRegs
// GENERATED_CODE_BEGIN --template=uvmPkg --section=header

package uvmRegs_uvm_pkg;
    import uvm_pkg::*;
    `include "uvm_macros.svh"
    import rdy_vld_uvm_pkg::*;
    import apb_uvm_pkg::*;
    // Generated Import package statement(s)
    import uvmRegs_package::*;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=uvmPkg --section=items

    typedef rdy_vld_agent #(.data_t(uvmRegsWordSt)) in_agent_t;
    typedef in_agent_t::item_t in_item_t;
    typedef in_agent_t::config_t in_config_t;
    typedef virtual rdy_vld_if #(.data_t(uvmRegsWordSt)) in_vif_t;
    typedef rdy_vld_agent #(.data_t(uvmRegsWordSt)) out_agent_t;
    typedef out_agent_t::item_t out_item_t;
    typedef out_agent_t::config_t out_config_t;
    typedef virtual rdy_vld_if #(.data_t(uvmRegsWordSt)) out_vif_t;
    typedef apb_agent #(.addr_t(uvmRegsAddrSt), .data_t(uvmRegsDataSt)) apbReg_agent_t;
    typedef apbReg_agent_t::item_t apbReg_item_t;
    typedef apbReg_agent_t::config_t apbReg_config_t;
    typedef virtual apb_if #(.addr_t(uvmRegsAddrSt), .data_t(uvmRegsDataSt)) apbReg_vif_t;
    typedef rdy_vld_agent #(.data_t(uvmRegsWordSt)) scaled0_agent_t;
    typedef scaled0_agent_t::item_t scaled0_item_t;
    typedef scaled0_agent_t::config_t scaled0_config_t;
    typedef virtual rdy_vld_if #(.data_t(uvmRegsWordSt)) scaled0_vif_t;
    typedef rdy_vld_agent #(.data_t(uvmRegsWordSt)) scaled1_agent_t;
    typedef scaled1_agent_t::item_t scaled1_item_t;
    typedef scaled1_agent_t::config_t scaled1_config_t;
    typedef virtual rdy_vld_if #(.data_t(uvmRegsWordSt)) scaled1_vif_t;

    class uvmRegs_uScale0_reg_offset extends uvm_reg;
        rand uvm_reg_field offset;

        // UVM_CVR_FIELD_VALS: each field's value on every access the predictor sees.
        covergroup cg_vals with function sample(uvm_reg_data_t data);
            option.per_instance = 1;
            offset: coverpoint data[3:0];
        endgroup

        `uvm_object_utils(uvmRegs_uScale0_reg_offset)

        function new(string name = "offset");
            super.new(name, 4, build_coverage(UVM_CVR_FIELD_VALS));
            if (has_coverage(UVM_CVR_FIELD_VALS)) cg_vals = new();
        endfunction

        protected virtual function void sample(uvm_reg_data_t data, uvm_reg_data_t byte_en, bit is_read,
                                               uvm_reg_map map);
            if (get_coverage(UVM_CVR_FIELD_VALS)) cg_vals.sample(data);
        endfunction

        virtual function void build();
            if (cg_vals != null) cg_vals.set_inst_name({get_full_name(), ".cg_vals"});
            offset = uvm_reg_field::type_id::create("offset");
            offset.configure(this, 4, 0, "RW", 0, 4'h1, 1, 1, 0);
        endfunction
    endclass : uvmRegs_uScale0_reg_offset

    class uvmRegs_uScale0_reg_block extends uvm_reg_block;
        rand uvmRegs_uScale0_reg_offset offset;

        // UVM_CVR_ADDR_MAP: each register of this map read and written.
        covergroup cg_map with function sample(uvm_reg_addr_t map_offset, bit is_read);
            option.per_instance = 1;
            reg_addr: coverpoint map_offset {
                bins offset = {'h0};
            }
            dir: coverpoint is_read {
                bins write = {0}; bins read = {1};
            }
            reg_x_dir: cross reg_addr, dir;
        endgroup

        `uvm_object_utils(uvmRegs_uScale0_reg_block)

        function new(string name = "uvmRegs_uScale0_reg_block");
            super.new(name, build_coverage(UVM_CVR_ADDR_MAP));
            if (has_coverage(UVM_CVR_ADDR_MAP)) cg_map = new();
        endfunction

        protected virtual function void sample(uvm_reg_addr_t offset, bit is_read, uvm_reg_map map);
            if (get_coverage(UVM_CVR_ADDR_MAP)) cg_map.sample(offset, is_read);
        endfunction

        virtual function void build();
            if (cg_map != null) cg_map.set_inst_name({get_full_name(), ".cg_map"});
            offset = uvmRegs_uScale0_reg_offset::type_id::create("offset");
            offset.configure(this);
            offset.build();
            default_map = create_map("default_map", 'h0, 4, UVM_LITTLE_ENDIAN, 1);
            default_map.add_reg(offset, 'h0, "RW");
        endfunction
    endclass : uvmRegs_uScale0_reg_block

    class uvmRegs_uScale1_reg_offset extends uvm_reg;
        rand uvm_reg_field offset;

        // UVM_CVR_FIELD_VALS: each field's value on every access the predictor sees.
        covergroup cg_vals with function sample(uvm_reg_data_t data);
            option.per_instance = 1;
            offset: coverpoint data[7:0];
        endgroup

        `uvm_object_utils(uvmRegs_uScale1_reg_offset)

        function new(string name = "offset");
            super.new(name, 8, build_coverage(UVM_CVR_FIELD_VALS));
            if (has_coverage(UVM_CVR_FIELD_VALS)) cg_vals = new();
        endfunction

        protected virtual function void sample(uvm_reg_data_t data, uvm_reg_data_t byte_en, bit is_read,
                                               uvm_reg_map map);
            if (get_coverage(UVM_CVR_FIELD_VALS)) cg_vals.sample(data);
        endfunction

        virtual function void build();
            if (cg_vals != null) cg_vals.set_inst_name({get_full_name(), ".cg_vals"});
            offset = uvm_reg_field::type_id::create("offset");
            offset.configure(this, 8, 0, "RW", 0, 8'h1, 1, 1, 0);
        endfunction
    endclass : uvmRegs_uScale1_reg_offset

    class uvmRegs_uScale1_reg_block extends uvm_reg_block;
        rand uvmRegs_uScale1_reg_offset offset;

        // UVM_CVR_ADDR_MAP: each register of this map read and written.
        covergroup cg_map with function sample(uvm_reg_addr_t map_offset, bit is_read);
            option.per_instance = 1;
            reg_addr: coverpoint map_offset {
                bins offset = {'h0};
            }
            dir: coverpoint is_read {
                bins write = {0}; bins read = {1};
            }
            reg_x_dir: cross reg_addr, dir;
        endgroup

        `uvm_object_utils(uvmRegs_uScale1_reg_block)

        function new(string name = "uvmRegs_uScale1_reg_block");
            super.new(name, build_coverage(UVM_CVR_ADDR_MAP));
            if (has_coverage(UVM_CVR_ADDR_MAP)) cg_map = new();
        endfunction

        protected virtual function void sample(uvm_reg_addr_t offset, bit is_read, uvm_reg_map map);
            if (get_coverage(UVM_CVR_ADDR_MAP)) cg_map.sample(offset, is_read);
        endfunction

        virtual function void build();
            if (cg_map != null) cg_map.set_inst_name({get_full_name(), ".cg_map"});
            offset = uvmRegs_uScale1_reg_offset::type_id::create("offset");
            offset.configure(this);
            offset.build();
            default_map = create_map("default_map", 'h0, 4, UVM_LITTLE_ENDIAN, 1);
            default_map.add_reg(offset, 'h0, "RW");
        endfunction
    endclass : uvmRegs_uScale1_reg_block

    class uvmRegs_uStat_reg_mode extends uvm_reg;
        rand uvm_reg_field invert;

        // UVM_CVR_FIELD_VALS: each field's value on every access the predictor sees.
        covergroup cg_vals with function sample(uvm_reg_data_t data);
            option.per_instance = 1;
            invert: coverpoint data[0:0];
        endgroup

        `uvm_object_utils(uvmRegs_uStat_reg_mode)

        function new(string name = "mode");
            super.new(name, 1, build_coverage(UVM_CVR_FIELD_VALS));
            if (has_coverage(UVM_CVR_FIELD_VALS)) cg_vals = new();
        endfunction

        protected virtual function void sample(uvm_reg_data_t data, uvm_reg_data_t byte_en, bit is_read,
                                               uvm_reg_map map);
            if (get_coverage(UVM_CVR_FIELD_VALS)) cg_vals.sample(data);
        endfunction

        virtual function void build();
            if (cg_vals != null) cg_vals.set_inst_name({get_full_name(), ".cg_vals"});
            invert = uvm_reg_field::type_id::create("invert");
            invert.configure(this, 1, 0, "RW", 0, 1'h0, 1, 1, 0);
        endfunction
    endclass : uvmRegs_uStat_reg_mode

    class uvmRegs_uStat_reg_count extends uvm_reg;
        rand uvm_reg_field count;

        // UVM_CVR_FIELD_VALS: each field's value on every access the predictor sees.
        covergroup cg_vals with function sample(uvm_reg_data_t data);
            option.per_instance = 1;
            count: coverpoint data[15:0];
        endgroup

        `uvm_object_utils(uvmRegs_uStat_reg_count)

        function new(string name = "count");
            super.new(name, 16, build_coverage(UVM_CVR_FIELD_VALS));
            if (has_coverage(UVM_CVR_FIELD_VALS)) cg_vals = new();
        endfunction

        protected virtual function void sample(uvm_reg_data_t data, uvm_reg_data_t byte_en, bit is_read,
                                               uvm_reg_map map);
            if (get_coverage(UVM_CVR_FIELD_VALS)) cg_vals.sample(data);
        endfunction

        virtual function void build();
            if (cg_vals != null) cg_vals.set_inst_name({get_full_name(), ".cg_vals"});
            count = uvm_reg_field::type_id::create("count");
            count.configure(this, 16, 0, "RO", 1, 16'h0, 1, 0, 0);
        endfunction
    endclass : uvmRegs_uStat_reg_count

    class uvmRegs_uStat_reg_scratch extends uvm_reg;
        rand uvm_reg_field value;

        // UVM_CVR_FIELD_VALS: each field's value on every access the predictor sees.
        covergroup cg_vals with function sample(uvm_reg_data_t data);
            option.per_instance = 1;
            value: coverpoint data[15:0];
        endgroup

        `uvm_object_utils(uvmRegs_uStat_reg_scratch)

        function new(string name = "scratch");
            super.new(name, 16, build_coverage(UVM_CVR_FIELD_VALS));
            if (has_coverage(UVM_CVR_FIELD_VALS)) cg_vals = new();
        endfunction

        protected virtual function void sample(uvm_reg_data_t data, uvm_reg_data_t byte_en, bit is_read,
                                               uvm_reg_map map);
            if (get_coverage(UVM_CVR_FIELD_VALS)) cg_vals.sample(data);
        endfunction

        virtual function void build();
            if (cg_vals != null) cg_vals.set_inst_name({get_full_name(), ".cg_vals"});
            value = uvm_reg_field::type_id::create("value");
            value.configure(this, 16, 0, "RW", 1, 16'h0, 1, 1, 0);
        endfunction
    endclass : uvmRegs_uStat_reg_scratch

    class uvmRegs_uStat_reg_block extends uvm_reg_block;
        rand uvmRegs_uStat_reg_mode mode;
        rand uvmRegs_uStat_reg_count count;
        rand uvmRegs_uStat_reg_scratch scratch;
        uvm_mem tab;
        uvm_mem hist;

        // UVM_CVR_ADDR_MAP: each register of this map read and written.
        covergroup cg_map with function sample(uvm_reg_addr_t map_offset, bit is_read);
            option.per_instance = 1;
            reg_addr: coverpoint map_offset {
                bins mode = {'h80};
                bins count = {'h88};
                bins scratch = {'h90};
            }
            dir: coverpoint is_read {
                bins write = {0}; bins read = {1};
            }
            reg_x_dir: cross reg_addr, dir {
                ignore_bins count_write = binsof(reg_addr.count) && binsof(dir.write);
            }
        endgroup

        `uvm_object_utils(uvmRegs_uStat_reg_block)

        function new(string name = "uvmRegs_uStat_reg_block");
            super.new(name, build_coverage(UVM_CVR_ADDR_MAP));
            if (has_coverage(UVM_CVR_ADDR_MAP)) cg_map = new();
        endfunction

        protected virtual function void sample(uvm_reg_addr_t offset, bit is_read, uvm_reg_map map);
            if (get_coverage(UVM_CVR_ADDR_MAP)) cg_map.sample(offset, is_read);
        endfunction

        virtual function void build();
            a2c_uvm_pkg::a2c_reg_map a2c_map;
            if (cg_map != null) cg_map.set_inst_name({get_full_name(), ".cg_map"});
            mode = uvmRegs_uStat_reg_mode::type_id::create("mode");
            mode.configure(this);
            mode.build();
            count = uvmRegs_uStat_reg_count::type_id::create("count");
            count.configure(this);
            count.build();
            scratch = uvmRegs_uStat_reg_scratch::type_id::create("scratch");
            scratch.configure(this);
            scratch.build();
            tab = new("tab", 8, 12, "RW", UVM_NO_COVERAGE);
            tab.configure(this);
            hist = new("hist", 8, 16, "RO", UVM_NO_COVERAGE);
            hist.configure(this);
            // UVM would step each memory by its n_bits rounded up to bus words;
            // a2c_reg_map steps it by the decoder's row stride.
            a2c_map = a2c_uvm_pkg::a2c_reg_map::type_id::create("default_map", , get_full_name());
            a2c_map.configure(this, 'h0, 4, UVM_LITTLE_ENDIAN, 1);
            add_map(a2c_map);
            default_map.add_reg(mode, 'h80, "RW");
            default_map.add_reg(count, 'h88, "RO");
            default_map.add_reg(scratch, 'h90, "RW");
            default_map.add_mem(tab, 'h40, "RW");
            a2c_map.set_mem_stride(tab, 8);
            default_map.add_mem(hist, 'h0, "RO");
            a2c_map.set_mem_stride(hist, 4);
        endfunction
    endclass : uvmRegs_uStat_reg_block

    class uvmRegs_uBridge_uDeep_reg_ident extends uvm_reg;
        rand uvm_reg_field ident;

        // UVM_CVR_FIELD_VALS: each field's value on every access the predictor sees.
        covergroup cg_vals with function sample(uvm_reg_data_t data);
            option.per_instance = 1;
            ident: coverpoint data[15:0];
        endgroup

        `uvm_object_utils(uvmRegs_uBridge_uDeep_reg_ident)

        function new(string name = "ident");
            super.new(name, 16, build_coverage(UVM_CVR_FIELD_VALS));
            if (has_coverage(UVM_CVR_FIELD_VALS)) cg_vals = new();
        endfunction

        protected virtual function void sample(uvm_reg_data_t data, uvm_reg_data_t byte_en, bit is_read,
                                               uvm_reg_map map);
            if (get_coverage(UVM_CVR_FIELD_VALS)) cg_vals.sample(data);
        endfunction

        virtual function void build();
            if (cg_vals != null) cg_vals.set_inst_name({get_full_name(), ".cg_vals"});
            ident = uvm_reg_field::type_id::create("ident");
            ident.configure(this, 16, 0, "RO", 1, 16'h0, 1, 0, 0);
        endfunction
    endclass : uvmRegs_uBridge_uDeep_reg_ident

    class uvmRegs_uBridge_uDeep_reg_cfg extends uvm_reg;
        rand uvm_reg_field value;

        // UVM_CVR_FIELD_VALS: each field's value on every access the predictor sees.
        covergroup cg_vals with function sample(uvm_reg_data_t data);
            option.per_instance = 1;
            value: coverpoint data[7:0];
        endgroup

        `uvm_object_utils(uvmRegs_uBridge_uDeep_reg_cfg)

        function new(string name = "cfg");
            super.new(name, 8, build_coverage(UVM_CVR_FIELD_VALS));
            if (has_coverage(UVM_CVR_FIELD_VALS)) cg_vals = new();
        endfunction

        protected virtual function void sample(uvm_reg_data_t data, uvm_reg_data_t byte_en, bit is_read,
                                               uvm_reg_map map);
            if (get_coverage(UVM_CVR_FIELD_VALS)) cg_vals.sample(data);
        endfunction

        virtual function void build();
            if (cg_vals != null) cg_vals.set_inst_name({get_full_name(), ".cg_vals"});
            value = uvm_reg_field::type_id::create("value");
            value.configure(this, 8, 0, "RW", 0, 8'h5a, 1, 1, 0);
        endfunction
    endclass : uvmRegs_uBridge_uDeep_reg_cfg

    class uvmRegs_uBridge_uDeep_reg_block extends uvm_reg_block;
        rand uvmRegs_uBridge_uDeep_reg_ident ident;
        rand uvmRegs_uBridge_uDeep_reg_cfg cfg;

        // UVM_CVR_ADDR_MAP: each register of this map read and written.
        covergroup cg_map with function sample(uvm_reg_addr_t map_offset, bit is_read);
            option.per_instance = 1;
            reg_addr: coverpoint map_offset {
                bins ident = {'h0};
                bins cfg = {'h8};
            }
            dir: coverpoint is_read {
                bins write = {0}; bins read = {1};
            }
            reg_x_dir: cross reg_addr, dir {
                ignore_bins ident_write = binsof(reg_addr.ident) && binsof(dir.write);
            }
        endgroup

        `uvm_object_utils(uvmRegs_uBridge_uDeep_reg_block)

        function new(string name = "uvmRegs_uBridge_uDeep_reg_block");
            super.new(name, build_coverage(UVM_CVR_ADDR_MAP));
            if (has_coverage(UVM_CVR_ADDR_MAP)) cg_map = new();
        endfunction

        protected virtual function void sample(uvm_reg_addr_t offset, bit is_read, uvm_reg_map map);
            if (get_coverage(UVM_CVR_ADDR_MAP)) cg_map.sample(offset, is_read);
        endfunction

        virtual function void build();
            if (cg_map != null) cg_map.set_inst_name({get_full_name(), ".cg_map"});
            ident = uvmRegs_uBridge_uDeep_reg_ident::type_id::create("ident");
            ident.configure(this);
            ident.build();
            cfg = uvmRegs_uBridge_uDeep_reg_cfg::type_id::create("cfg");
            cfg.configure(this);
            cfg.build();
            default_map = create_map("default_map", 'h0, 4, UVM_LITTLE_ENDIAN, 1);
            default_map.add_reg(ident, 'h0, "RO");
            default_map.add_reg(cfg, 'h8, "RW");
        endfunction
    endclass : uvmRegs_uBridge_uDeep_reg_block

    class uvmRegs_uBridge_reg_block extends uvm_reg_block;
        rand uvmRegs_uBridge_uDeep_reg_block uDeep;

        `uvm_object_utils(uvmRegs_uBridge_reg_block)

        function new(string name = "uvmRegs_uBridge_reg_block");
            super.new(name, UVM_NO_COVERAGE);
        endfunction

        virtual function void build();
            uDeep = uvmRegs_uBridge_uDeep_reg_block::type_id::create("uDeep", , get_full_name());
            uDeep.configure(this);
            uDeep.build();
            default_map = create_map("default_map", 'h0, 4, UVM_LITTLE_ENDIAN, 1);
            default_map.add_submap(uDeep.default_map, 'h0);
        endfunction
    endclass : uvmRegs_uBridge_reg_block

    class uvmRegs_uWrap_uInner_reg_tag extends uvm_reg;
        rand uvm_reg_field value;

        // UVM_CVR_FIELD_VALS: each field's value on every access the predictor sees.
        covergroup cg_vals with function sample(uvm_reg_data_t data);
            option.per_instance = 1;
            value: coverpoint data[7:0];
        endgroup

        `uvm_object_utils(uvmRegs_uWrap_uInner_reg_tag)

        function new(string name = "tag");
            super.new(name, 8, build_coverage(UVM_CVR_FIELD_VALS));
            if (has_coverage(UVM_CVR_FIELD_VALS)) cg_vals = new();
        endfunction

        protected virtual function void sample(uvm_reg_data_t data, uvm_reg_data_t byte_en, bit is_read,
                                               uvm_reg_map map);
            if (get_coverage(UVM_CVR_FIELD_VALS)) cg_vals.sample(data);
        endfunction

        virtual function void build();
            if (cg_vals != null) cg_vals.set_inst_name({get_full_name(), ".cg_vals"});
            value = uvm_reg_field::type_id::create("value");
            value.configure(this, 8, 0, "RW", 0, 8'h11, 1, 1, 0);
        endfunction
    endclass : uvmRegs_uWrap_uInner_reg_tag

    class uvmRegs_uWrap_uInner_reg_block extends uvm_reg_block;
        rand uvmRegs_uWrap_uInner_reg_tag tag;

        // UVM_CVR_ADDR_MAP: each register of this map read and written.
        covergroup cg_map with function sample(uvm_reg_addr_t map_offset, bit is_read);
            option.per_instance = 1;
            reg_addr: coverpoint map_offset {
                bins tag = {'h0};
            }
            dir: coverpoint is_read {
                bins write = {0}; bins read = {1};
            }
            reg_x_dir: cross reg_addr, dir;
        endgroup

        `uvm_object_utils(uvmRegs_uWrap_uInner_reg_block)

        function new(string name = "uvmRegs_uWrap_uInner_reg_block");
            super.new(name, build_coverage(UVM_CVR_ADDR_MAP));
            if (has_coverage(UVM_CVR_ADDR_MAP)) cg_map = new();
        endfunction

        protected virtual function void sample(uvm_reg_addr_t offset, bit is_read, uvm_reg_map map);
            if (get_coverage(UVM_CVR_ADDR_MAP)) cg_map.sample(offset, is_read);
        endfunction

        virtual function void build();
            if (cg_map != null) cg_map.set_inst_name({get_full_name(), ".cg_map"});
            tag = uvmRegs_uWrap_uInner_reg_tag::type_id::create("tag");
            tag.configure(this);
            tag.build();
            default_map = create_map("default_map", 'h0, 4, UVM_LITTLE_ENDIAN, 1);
            default_map.add_reg(tag, 'h0, "RW");
        endfunction
    endclass : uvmRegs_uWrap_uInner_reg_block

    class uvmRegs_uWrap_reg_block extends uvm_reg_block;
        rand uvmRegs_uWrap_uInner_reg_block uInner;

        `uvm_object_utils(uvmRegs_uWrap_reg_block)

        function new(string name = "uvmRegs_uWrap_reg_block");
            super.new(name, UVM_NO_COVERAGE);
        endfunction

        virtual function void build();
            uInner = uvmRegs_uWrap_uInner_reg_block::type_id::create("uInner", , get_full_name());
            uInner.configure(this);
            uInner.build();
            default_map = create_map("default_map", 'h0, 4, UVM_LITTLE_ENDIAN, 1);
            default_map.add_submap(uInner.default_map, 'h0);
        endfunction
    endclass : uvmRegs_uWrap_reg_block

    class uvmRegs_reg_block extends uvm_reg_block;
        rand uvmRegs_uScale0_reg_block uScale0;
        rand uvmRegs_uScale1_reg_block uScale1;
        rand uvmRegs_uStat_reg_block uStat;
        rand uvmRegs_uBridge_reg_block uBridge;
        rand uvmRegs_uWrap_reg_block uWrap;

        `uvm_object_utils(uvmRegs_reg_block)

        function new(string name = "uvmRegs_reg_block");
            super.new(name, UVM_NO_COVERAGE);
        endfunction

        virtual function void build();
            a2c_uvm_pkg::a2c_reg_map a2c_map;
            // In UVM 1.2, each child block's configure() raises a UVM/RSRC/NOREGEX
            // warning that names it; the catcher demotes those warnings to info.
            a2c_uvm_pkg::a2c_child_block_catcher::install(this);
            uScale0 = uvmRegs_uScale0_reg_block::type_id::create("uScale0", , get_full_name());
            uScale0.configure(this);
            uScale0.build();
            uScale1 = uvmRegs_uScale1_reg_block::type_id::create("uScale1", , get_full_name());
            uScale1.configure(this);
            uScale1.build();
            uStat = uvmRegs_uStat_reg_block::type_id::create("uStat", , get_full_name());
            uStat.configure(this);
            uStat.build();
            uBridge = uvmRegs_uBridge_reg_block::type_id::create("uBridge", , get_full_name());
            uBridge.configure(this);
            uBridge.build();
            uWrap = uvmRegs_uWrap_reg_block::type_id::create("uWrap", , get_full_name());
            uWrap.configure(this);
            uWrap.build();
            a2c_uvm_pkg::a2c_child_block_catcher::remove(this);
            // A child block's a2c_reg_map may only be a submap of an a2c_reg_map.
            a2c_map = a2c_uvm_pkg::a2c_reg_map::type_id::create("default_map", , get_full_name());
            a2c_map.configure(this, 'h0, 4, UVM_LITTLE_ENDIAN, 1);
            add_map(a2c_map);
            default_map.add_submap(uScale0.default_map, 'h0);
            default_map.add_submap(uScale1.default_map, 'h1000);
            default_map.add_submap(uStat.default_map, 'h3000);
            default_map.add_submap(uBridge.default_map, 'h4000);
            default_map.add_submap(uWrap.default_map, 'h5000);
            if (get_parent() == null) begin
                lock_model();
                a2c_map.check_overlaps_once();
            end
        endfunction
    endclass : uvmRegs_reg_block

    class uvmRegs_env extends uvm_env;
        in_agent_t in_agent;
        out_agent_t out_agent;
        apbReg_agent_t apbReg_agent;
        a2c_uvm_pkg::a2c_txn_counter #(out_item_t) out_counter;
        a2c_uvm_pkg::a2c_txn_digest #(in_item_t) in_digest;
        a2c_uvm_pkg::a2c_txn_digest #(out_item_t) out_digest;
        a2c_uvm_pkg::a2c_txn_digest #(apbReg_item_t) apbReg_digest;
        virtual a2c_clk_if clk_vif;
        // Passive agents on the RTL's connections between the block's children,
        // built only when the run holds the RTL.
        scaled0_agent_t scaled0_agent;
        scaled1_agent_t scaled1_agent;
        a2c_uvm_pkg::a2c_txn_digest #(scaled0_item_t) scaled0_digest;
        a2c_uvm_pkg::a2c_txn_digest #(scaled1_item_t) scaled1_digest;
        bit model_dut;
        uvmRegs_reg_block regmodel;
        apb_reg_adapter adapter;
        uvm_reg_predictor #(apbReg_item_t) predictor;
        // Paired mode, set from a2c_dual_dut: each agent also drives and
        // monitors the model DUT's <port>_model pins, and comparators lists the
        // agents' model_cmp comparators.
        bit dual_dut;
        a2c_uvm_pkg::a2c_comparator_base comparators[$];
        a2c_uvm_pkg::a2c_midstream_guard guard;
        a2c_uvm_pkg::a2c_reg_write_subscriber #(apbReg_item_t) reg_writes;

        `uvm_component_utils(uvmRegs_env)

        function new(string name, uvm_component parent);
            super.new(name, parent);
        endfunction

        virtual function void build_phase(uvm_phase phase);
            in_config_t in_cfg;
            out_config_t out_cfg;
            apbReg_config_t apbReg_cfg;
            super.build_phase(phase);
            if (!uvm_config_db#(bit)::get(this, "", "a2c_dual_dut", dual_dut)) begin
                `uvm_fatal("A2C_CFG", "no a2c_dual_dut setting")
            end
            if (!uvm_config_db#(virtual a2c_clk_if)::get(this, "", "clk", clk_vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual a2c_clk_if 'clk'")
            end

            in_cfg = in_config_t::type_id::create("in_cfg");
            if (!in_cfg.randomize()) `uvm_fatal("A2C_RAND", "in_cfg: randomize() failed")
            if (!uvm_config_db#(in_vif_t)::get(this, "", "in", in_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual rdy_vld_if 'in'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(in_vif_t)::get(this, "", "in_model", in_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual rdy_vld_if 'in_model'")
                end
            end
            in_cfg.clk_vif = clk_vif;
            in_cfg.role = a2c_uvm_pkg::A2C_SRC;
            in_cfg.port_name = "in";
            in_cfg.no_backpressure = 0;
            uvm_config_db#(in_config_t)::set(this, "in_agent", "cfg", in_cfg);
            in_agent = in_agent_t::type_id::create("in_agent", this);
            in_digest = a2c_uvm_pkg::a2c_txn_digest#(in_item_t)::type_id::create("in_digest", this);
            in_digest.port_name = "in";
            in_digest.dual = dual_dut;

            out_cfg = out_config_t::type_id::create("out_cfg");
            if (!out_cfg.randomize()) `uvm_fatal("A2C_RAND", "out_cfg: randomize() failed")
            if (!uvm_config_db#(out_vif_t)::get(this, "", "out", out_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual rdy_vld_if 'out'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(out_vif_t)::get(this, "", "out_model", out_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual rdy_vld_if 'out_model'")
                end
            end
            out_cfg.clk_vif = clk_vif;
            out_cfg.role = a2c_uvm_pkg::A2C_DST;
            out_cfg.port_name = "out";
            out_cfg.no_backpressure = 0;
            uvm_config_db#(out_config_t)::set(this, "out_agent", "cfg", out_cfg);
            out_agent = out_agent_t::type_id::create("out_agent", this);
            out_counter = a2c_uvm_pkg::a2c_txn_counter#(out_item_t)::type_id::create("out_counter", this);
            out_counter.port_name = "out";
            out_counter.dual = dual_dut;
            out_counter.clk_vif = clk_vif;
            out_digest = a2c_uvm_pkg::a2c_txn_digest#(out_item_t)::type_id::create("out_digest", this);
            out_digest.port_name = "out";
            out_digest.dual = dual_dut;

            apbReg_cfg = apbReg_config_t::type_id::create("apbReg_cfg");
            if (!apbReg_cfg.randomize()) `uvm_fatal("A2C_RAND", "apbReg_cfg: randomize() failed")
            if (!uvm_config_db#(apbReg_vif_t)::get(this, "", "apbReg", apbReg_cfg.vif)) begin
                `uvm_fatal("A2C_CFG", "no virtual apb_if 'apbReg'")
            end
            if (dual_dut) begin
                if (!uvm_config_db#(apbReg_vif_t)::get(this, "", "apbReg_model", apbReg_cfg.model_vif)) begin
                    `uvm_fatal("A2C_CFG", "no virtual apb_if 'apbReg_model'")
                end
            end
            apbReg_cfg.clk_vif = clk_vif;
            apbReg_cfg.role = a2c_uvm_pkg::A2C_SRC;
            apbReg_cfg.port_name = "apbReg";
            uvm_config_db#(apbReg_config_t)::set(this, "apbReg_agent", "cfg", apbReg_cfg);
            apbReg_agent = apbReg_agent_t::type_id::create("apbReg_agent", this);
            apbReg_digest = a2c_uvm_pkg::a2c_txn_digest#(apbReg_item_t)::type_id::create("apbReg_digest", this);
            apbReg_digest.port_name = "apbReg";
            apbReg_digest.dual = dual_dut;

            if (!uvm_config_db#(bit)::get(this, "", "a2c_model_dut", model_dut)) begin
                `uvm_fatal("A2C_CFG", "no a2c_model_dut setting")
            end
            if (!model_dut) begin
                begin
                    scaled0_config_t scaled0_cfg = scaled0_config_t::type_id::create("scaled0_cfg");
                    if (!uvm_config_db#(scaled0_vif_t)::get(this, "", "scaled0", scaled0_cfg.vif)) begin
                        `uvm_fatal("A2C_CFG", "no virtual rdy_vld_if 'scaled0'")
                    end
                    scaled0_cfg.clk_vif = clk_vif;
                    scaled0_cfg.role = a2c_uvm_pkg::A2C_DST;
                    scaled0_cfg.is_active = UVM_PASSIVE;
                    scaled0_cfg.port_name = "scaled0";
                    scaled0_cfg.joint_watch = 0;
                    scaled0_cfg.no_backpressure = 0;
                    uvm_config_db#(scaled0_config_t)::set(this, "scaled0_agent", "cfg", scaled0_cfg);
                    scaled0_agent = scaled0_agent_t::type_id::create("scaled0_agent", this);
                    scaled0_digest = a2c_uvm_pkg::a2c_txn_digest#(scaled0_item_t)::type_id::create("scaled0_digest", this);
                    scaled0_digest.port_name = "scaled0";
                end
                begin
                    scaled1_config_t scaled1_cfg = scaled1_config_t::type_id::create("scaled1_cfg");
                    if (!uvm_config_db#(scaled1_vif_t)::get(this, "", "scaled1", scaled1_cfg.vif)) begin
                        `uvm_fatal("A2C_CFG", "no virtual rdy_vld_if 'scaled1'")
                    end
                    scaled1_cfg.clk_vif = clk_vif;
                    scaled1_cfg.role = a2c_uvm_pkg::A2C_DST;
                    scaled1_cfg.is_active = UVM_PASSIVE;
                    scaled1_cfg.port_name = "scaled1";
                    scaled1_cfg.joint_watch = 0;
                    scaled1_cfg.no_backpressure = 0;
                    uvm_config_db#(scaled1_config_t)::set(this, "scaled1_agent", "cfg", scaled1_cfg);
                    scaled1_agent = scaled1_agent_t::type_id::create("scaled1_agent", this);
                    scaled1_digest = a2c_uvm_pkg::a2c_txn_digest#(scaled1_item_t)::type_id::create("scaled1_digest", this);
                    scaled1_digest.port_name = "scaled1";
                end
            end

            // A UVM_COV=1 build covers field values and address maps. A
            // test calling uvm_reg::include_coverage() in its build_phase
            // sets it first, and the first setting wins.
            uvm_reg::include_coverage("*", a2c_uvm_pkg::a2c_reg_cov);
            regmodel = uvmRegs_reg_block::type_id::create("regmodel");
            regmodel.build();
            void'(regmodel.set_coverage(UVM_CVR_ALL));
            regmodel.reset();
            adapter = apb_reg_adapter::type_id::create("adapter");
            predictor = uvm_reg_predictor#(apbReg_item_t)::type_id::create("predictor", this);
            if (dual_dut) begin
                guard = a2c_uvm_pkg::a2c_midstream_guard::type_id::create("guard", this);
                reg_writes = a2c_uvm_pkg::a2c_reg_write_subscriber#(apbReg_item_t)::type_id::create("reg_writes", this);
            end
        endfunction

        // The register model's mirror follows the DUT lane's bus through the
        // explicit predictor, not the register calls' own prediction. In paired
        // mode the guard sees every write on the DUT lane's bus, and the bus
        // agent's comparator asks it about each read.
        virtual function void connect_phase(uvm_phase phase);
            out_agent.mon.ap.connect(out_counter.analysis_export);
            in_digest.watch(in_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            out_digest.watch(out_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            apbReg_digest.watch(apbReg_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            if (!model_dut) begin
                scaled0_digest.watch(scaled0_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
                scaled1_digest.watch(scaled1_agent.mon, a2c_uvm_pkg::A2C_DUT_LANE);
            end
            regmodel.default_map.set_sequencer(apbReg_agent.sqr, adapter);
            regmodel.default_map.set_auto_predict(0);
            predictor.map     = regmodel.default_map;
            predictor.adapter = adapter;
            apbReg_agent.mon.ap.connect(predictor.bus_in);
            if (dual_dut) begin
                out_agent.model_mon.ap.connect(out_counter.model_export);
                in_digest.watch(in_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                out_digest.watch(out_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                apbReg_digest.watch(apbReg_agent.model_mon, a2c_uvm_pkg::A2C_MODEL_LANE);
                if (in_agent.model_cmp != null) begin
                    comparators.push_back(in_agent.model_cmp);
                    in_digest.cmp = in_agent.model_cmp;
                end
                if (out_agent.model_cmp != null) begin
                    comparators.push_back(out_agent.model_cmp);
                    out_digest.cmp = out_agent.model_cmp;
                end
                if (apbReg_agent.model_cmp != null) begin
                    comparators.push_back(apbReg_agent.model_cmp);
                    apbReg_digest.cmp = apbReg_agent.model_cmp;
                end
                out_agent.model_cmp.counted = 1;
                reg_writes.map     = regmodel.default_map;
                reg_writes.adapter = adapter;
                apbReg_agent.mon.ap.connect(reg_writes.analysis_export);
                reg_writes.ap.connect(guard.analysis_export);
                guard.map = regmodel.default_map;
                apbReg_agent.model_cmp.guard = guard;
                guard.counters.push_back(out_counter);
                guard.comparators = comparators;
            end
        endfunction

        // The base test calls this in paired mode each time wait_for_outputs()
        // returns. A comparator with auto_stable cleared takes its stable
        // points from the user region instead.
        function void model_stable_point();
            foreach (comparators[i]) begin
                if (comparators[i].auto_stable) begin
                    comparators[i].stable_point();
                end
            end
        endfunction

        // A front-door write of rg and a read-back, each an A2C_REG error on a
        // bad status, the read-back also on a value other than the one
        // written. The read-back returns once the write has reached the DUT.
        task write_reg(uvm_reg rg, uvm_reg_data_t value);
            uvm_status_e   status;
            uvm_reg_data_t readback;
            rg.write(status, value);
            if (status != UVM_IS_OK) begin
                `uvm_error("A2C_REG", $sformatf("%s write of 'h%0h returned %s", rg.get_full_name(), value, status.name()))
            end
            rg.read(status, readback);
            if (status != UVM_IS_OK || readback != value) begin
                `uvm_error("A2C_REG", $sformatf("%s read back 'h%0h (%s), wrote 'h%0h", rg.get_full_name(), readback, status.name(), value))
            end
        endtask
    endclass : uvmRegs_env

// GENERATED_CODE_END

// user package items here

// GENERATED_CODE_BEGIN --template=uvmPkg --section=footer

endpackage : uvmRegs_uvm_pkg

// GENERATED_CODE_END
