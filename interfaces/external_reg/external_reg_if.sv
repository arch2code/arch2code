// external_reg_if, the name of the external_reg interface type under svInterfaceNames: legacy
// (a2c_if_names.svh). Verilator, xrun and vlog look a design unit up by file
// name in a2c.f's -y directories, so this file names the legacy unit and
// takes its declaration from a2c_external_reg_if.sv.
`include "a2c_external_reg_if.sv"
