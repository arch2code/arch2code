
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/pushAck.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"

export module bfmBench_pushAck;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace bfmBench_pushAck_ns {
//constants
inline constexpr uint32_t PA_LANE_A = 0;  // Lane A, 1-bit payload
inline constexpr uint32_t PA_LANE_B = 1;  // Lane B, 37-bit payload; carries the oracle and misuse faults
inline constexpr uint32_t PA_LANE_C = 2;  // Lane C, 130-bit payload; its push is the far end of the +bad_comb interlock
inline constexpr uint32_t PA_LANES = 3;  // Lanes in each push_ack chain

} // namespace bfmBench_pushAck_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace bfmBench_pushAck_ns {
// types

} // namespace bfmBench_pushAck_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace bfmBench_pushAck_ns {
// enums

} // namespace bfmBench_pushAck_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP

// GENERATED_CODE_END
