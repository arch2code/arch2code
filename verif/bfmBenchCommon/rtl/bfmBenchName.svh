// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// A block hands its bench name to its lanes and its done report as their
// BENCH parameter. BENCH is a string that only the simulation-only plusarg
// code reads, so under SYNTHESIS neither the parameter nor these overrides
// exist.
//   `BENCH_NAME(b)       .BENCH(b), ahead of a module's other overrides
//   `BENCH_NAME_ONLY(b)  #(.BENCH(b)), for a module with no other parameter
`ifndef BFM_BENCH_NAME_SVH
`define BFM_BENCH_NAME_SVH
`ifndef SYNTHESIS
`define BENCH_NAME(b) .BENCH(b),
`define BENCH_NAME_ONLY(b) #(.BENCH(b))
`else
`define BENCH_NAME(b)
`define BENCH_NAME_ONLY(b)
`endif
`endif
