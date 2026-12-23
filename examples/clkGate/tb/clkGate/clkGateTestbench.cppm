//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=clkGate --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=testBenchModuleHeader
module;
#include "systemc.h"
#include "instanceFactory.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport --fileMapKey=testBench
export module clkGate.testbench;
import clkGate.base;
import clkGate.external;
import clkGate;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=testbench --section=header

using namespace clkGate_ns;

export class clkGateTestbench: public sc_module, public blockBase, public clkGateChannels {

public:

    std::shared_ptr<clkGateBase> clkGate;
    clkGateExternal external;

    clkGateTestbench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~clkGateTestbench() override = default;

    void setTimed(int nsec, timedDelayMode mode) override
    {
    };

    void setLogging(verbosity_e verbosity) override
    {
    };

};
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=testbench --section=init
// === Block factory registration (clkGateTestbench) ===
// The testbench top self-registers through an A2C_REGISTRATION_RETAIN static
// (see instanceFactory.h); main() reaches it through direct-.o linking with no
// force-link reference.
void register_clkGateTestbench_variants() {
    instanceFactory::registerBlock("clkGateTestbench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<clkGateTestbench>(blockName, variant, bbMode)); }, "", "clkGate");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _clkGateTestbench_registered = (register_clkGateTestbench_variants(), 0);
} // namespace
// === End block factory registration ===

clkGateTestbench::clkGateTestbench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : blockBase("clkGateTestbench", name(), bbMode)
        ,clkGateChannels("Chnl", "tb")
        ,clkGate(std::dynamic_pointer_cast<clkGateBase>( instanceFactory::createInstance(name(), "clkGate", "clkGate", "", "clkGate")))
        ,external("external")
{
    bind(clkGate.get(), &external);
}
// GENERATED_CODE_END
