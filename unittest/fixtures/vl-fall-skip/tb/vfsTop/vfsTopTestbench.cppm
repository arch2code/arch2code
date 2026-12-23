//

// GENERATED_CODE_PARAM --block=vfsTop --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=testBenchModuleHeader
module;
#include "systemc.h"
#include "instanceFactory.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport --fileMapKey=testBench
export module vlFallSkip_vfsTop.testbench;
import vlFallSkip_vfsTop.base;
import vlFallSkip_vfsTop.external;
import vlFallSkip_vfs;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=testbench --section=header

using namespace vlFallSkip_vfs_ns;

export class vfsTopTestbench: public sc_module, public blockBase, public vfsTopChannels {

public:

    std::shared_ptr<vfsTopBase> vfsTop;
    vfsTopExternal external;

    vfsTopTestbench(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~vfsTopTestbench() override = default;

    void setTimed(int nsec, timedDelayMode mode) override
    {
    };

    void setLogging(verbosity_e verbosity) override
    {
    };

};
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=testbench --section=init
// === Block factory registration (vfsTopTestbench) ===
// The testbench top self-registers through an A2C_REGISTRATION_RETAIN static
// (see instanceFactory.h); main() reaches it through direct-.o linking with no
// force-link reference.
void register_vfsTopTestbench_variants() {
    instanceFactory::registerBlock("vfsTopTestbench_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vfsTopTestbench>(blockName, variant, bbMode)); }, "", "vlFallSkip");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _vfsTopTestbench_registered = (register_vfsTopTestbench_variants(), 0);
} // namespace
// === End block factory registration ===

vfsTopTestbench::vfsTopTestbench(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : blockBase("vfsTopTestbench", name(), bbMode)
        ,vfsTopChannels("Chnl", "tb")
        ,vfsTop(std::dynamic_pointer_cast<vfsTopBase>( instanceFactory::createInstance(name(), "vfsTop", "vfsTop", "", "vlFallSkip")))
        ,external("external")
{
    bind(vfsTop.get(), &external);
}
// GENERATED_CODE_END
