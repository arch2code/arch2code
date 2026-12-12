//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=benchVoter --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "bfmBenchSys.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_benchVoter.block;
import bfmBench_benchVoter.base;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
import a2c.endOfTest;
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
#include "bfmBenchShared.h"
#include "benchVote.h"
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
export SC_MODULE(benchVoter), public blockBase, public benchVoterBase
{
private:

public:

    benchVoter(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~benchVoter() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    bfmBench::benchVote m_vote{log_};
    void vote(void) { m_vote.run(); }
    void end_of_elaboration(void) override { m_vote.findPorts(*this); }

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(benchVoter);

// === Block factory registration (benchVoter) ===
void register_benchVoter_variants() {
    instanceFactory::registerBlock("benchVoter_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<benchVoter>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _benchVoter_registered = (register_benchVoter_variants(), 0);
} // namespace
// === End block factory registration ===

benchVoter::benchVoter(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("benchVoter", name(), bbMode)
        ,benchVoterBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(vote);
}
