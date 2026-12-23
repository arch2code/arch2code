// axi4_stream_if, the name of the axi4_stream interface type under svInterfaceNames: legacy
// (a2c_if_names.svh). Verilator, xrun and vlog look a design unit up by file
// name in a2c.f's -y directories, so this file names the legacy unit and
// takes its declaration from a2c_axi4_stream_if.sv.
`include "a2c_axi4_stream_if.sv"
