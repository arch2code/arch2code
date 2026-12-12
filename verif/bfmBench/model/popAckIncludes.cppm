
// GENERATED_CODE_PARAM --project=bfmBench --context=../yaml/popAck.yaml --mode=module
// copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_BEGIN --template=moduleScaffold --section=moduleHeader
module;
#include "systemc.h"

export module bfmBench_popAck;
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=headers
import bfmBenchCommon_bfmBenchTypes;
using namespace bfmBenchCommon_bfmBenchTypes_ns;

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=constants
export namespace bfmBench_popAck_ns {
//constants
inline constexpr uint32_t PO_LANE_A = 0;  // Lane A, 1-bit response
inline constexpr uint32_t PO_LANE_B = 1;  // Lane B, 37-bit response; carries the oracle and misuse faults
inline constexpr uint32_t PO_LANE_C = 2;  // Lane C, 130-bit response; its pop is the far end of the +bad_comb interlock
inline constexpr uint32_t PO_LANES = 3;  // Lanes in each pop_ack chain

} // namespace bfmBench_popAck_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=types
export namespace bfmBench_popAck_ns {
// types

} // namespace bfmBench_popAck_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=includes --section=enums
export namespace bfmBench_popAck_ns {
// enums

} // namespace bfmBench_popAck_ns
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsHeader

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=structures --section=testStructsCPP

// GENERATED_CODE_END
