// The SystemVerilog name of each interface type a2c ships. A project picks
// the names with svInterfaceNames in its project file: 'a2c' gives
// a2c_<type>_if, in a2c's own name space, where it cannot clash with a module
// or interface of a third party's RTL (caliptra-ss i3c-core's module ahb_if,
// for one); 'legacy' keeps <type>_if. The generated rtl.f defines
// A2C_LEGACY_IF_NAMES or A2C_NS_IF_NAMES, and a2c's own SV names each
// interface type through `A2C_IF(<type>), so one library serves both. Without
// either define, as in a compile that does not read rtl.f, the names are the
// default of svInterfaceNames.
`ifndef A2C_IF_NAMES_SVH
`define A2C_IF_NAMES_SVH
`ifdef A2C_LEGACY_IF_NAMES
`define A2C_IF(t) t``_if
`elsif A2C_NS_IF_NAMES
`define A2C_IF(t) a2c_``t``_if
`else
`define A2C_IF(t) t``_if
`endif
`endif
