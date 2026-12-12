//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=bfmBench --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=testBenchModuleHeader
module;
#include "systemc.h"
#include "instanceFactory.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport --fileMapKey=testBench
export module bfmBench.testbench;
import bfmBench.base;
import bfmBench.external;
import bfmBenchCommon_bfmBenchTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=testbench --section=header

using namespace bfmBenchCommon_bfmBenchTypes_ns;

export class bfmBenchTestbench: public sc_module, public blockBase, public bfmBenchChannels {

public:

    std::shared_ptr<bfmBenchBase> bfmBench;
    bfmBenchExternal external;

    bfmBenchTestbench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~bfmBenchTestbench() override = default;

    void setTimed(int nsec, timedDelayMode mode) override
    {
    };

    void setLogging(verbosity_e verbosity) override
    {
    };

};
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=testbench --section=init
// === Block factory registration (bfmBenchTestbench) ===
// The testbench top self-registers through an A2C_REGISTRATION_RETAIN static
// (see instanceFactory.h); main() reaches it through direct-.o linking with no
// force-link reference.
void register_bfmBenchTestbench_variants() {
    instanceFactory::registerBlock("bfmBenchTestbench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<bfmBenchTestbench>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _bfmBenchTestbench_registered = (register_bfmBenchTestbench_variants(), 0);
} // namespace
// === End block factory registration ===

bfmBenchTestbench::bfmBenchTestbench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : blockBase("bfmBenchTestbench", name(), bbMode)
        ,bfmBenchChannels("Chnl", "tb")
        ,bfmBench(std::dynamic_pointer_cast<bfmBenchBase>( instanceFactory::createInstance(name(), "bfmBench", "bfmBench", "", "bfmBench")))
        ,external("external")
{
    bind(bfmBench.get(), &external);
}
// GENERATED_CODE_END
