//

// GENERATED_CODE_PARAM --block=vcgTop --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=testBenchModuleHeader
module;
#include "systemc.h"
#include "instanceFactory.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport --fileMapKey=testBench
export module vlCosimGaps_vcgTop.testbench;
import vlCosimGaps_vcgTop.base;
import vlCosimGaps_vcgTop.external;
import vlCosimGaps_vcg;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=testbench --section=header

using namespace vlCosimGaps_vcg_ns;

export class vcgTopTestbench: public sc_module, public blockBase, public vcgTopChannels {

public:

    std::shared_ptr<vcgTopBase> vcgTop;
    vcgTopExternal external;

    vcgTopTestbench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~vcgTopTestbench() override = default;

    void setTimed(int nsec, timedDelayMode mode) override
    {
    };

    void setLogging(verbosity_e verbosity) override
    {
    };

};
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=testbench --section=init
// === Block factory registration (vcgTopTestbench) ===
// The testbench top self-registers through an A2C_REGISTRATION_RETAIN static
// (see instanceFactory.h); main() reaches it through direct-.o linking with no
// force-link reference.
void register_vcgTopTestbench_variants() {
    instanceFactory::registerBlock("vcgTopTestbench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vcgTopTestbench>(blockName, variant, bbMode)); }, "", "vlCosimGaps");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _vcgTopTestbench_registered = (register_vcgTopTestbench_variants(), 0);
} // namespace
// === End block factory registration ===

vcgTopTestbench::vcgTopTestbench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : blockBase("vcgTopTestbench", name(), bbMode)
        ,vcgTopChannels("Chnl", "tb")
        ,vcgTop(std::dynamic_pointer_cast<vcgTopBase>( instanceFactory::createInstance(name(), "vcgTop", "vcgTop", "", "vlCosimGaps")))
        ,external("external")
{
    bind(vcgTop.get(), &external);
}
// GENERATED_CODE_END
