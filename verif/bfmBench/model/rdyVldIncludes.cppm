
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/rdyVld.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"

export module bfmBench_rdyVld;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace bfmBench_rdyVld_ns {
//constants
inline constexpr uint32_t RV_LANE_A = 0;  // Lane A, 1-bit payload
inline constexpr uint32_t RV_LANE_B = 1;  // Lane B, 37-bit payload; carries the oracle and misuse faults
inline constexpr uint32_t RV_LANE_C = 2;  // Lane C, 130-bit payload; its vld is the far end of the +bad_comb interlock
inline constexpr uint32_t RV_LANE_N = 3;  // Lane N, 37-bit payload, backpressure false
inline constexpr uint32_t RV_LANE_M1 = 4;  // Lane M1, multicycle, 1-beat bursts
inline constexpr uint32_t RV_LANE_M2 = 5;  // Lane M2, multicycle, 2-beat bursts
inline constexpr uint32_t RV_LANE_M4 = 6;  // Lane M4, multicycle, 4-beat bursts
inline constexpr uint32_t RV_LANES = 7;  // Lanes in each rdy_vld chain
inline constexpr uint32_t RV_STALL_CLOCKS = 3;  // Clocks the +bad_stall receiver holds lane N's rdy low

} // namespace bfmBench_rdyVld_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace bfmBench_rdyVld_ns {
// types

} // namespace bfmBench_rdyVld_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace bfmBench_rdyVld_ns {
// enums

} // namespace bfmBench_rdyVld_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP

// GENERATED_CODE_END
