//

// GENERATED_CODE_PARAM --block=vcgTop --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "rdy_vld_channel.h"
#include "status_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module vlCosimGaps_vcgTop.block;
import vlCosimGaps_vcgTop.base;
import vlCosimGaps_vcg;
import vlCosimGaps_vcgLvl.base;
import vlCosimGaps_vcgSnk.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace vlCosimGaps_vcg_ns;
export SC_MODULE(vcgTop), public blockBase, public vcgTopBase
{
private:

public:
    // channels
    // Status that changes with each beat
    status_channel< vcgLvlSt > lvl;
    // Beats out of vcgLvl
    rdy_vld_channel< vcgBeatSt > beat;

    //instances contained in block
    std::shared_ptr<vcgLvlBase> uLvl;
    std::shared_ptr<vcgSnkBase> uSnk;

    vcgTop(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~vcgTop() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(vcgTop);

// === Block factory registration (vcgTop) ===
void register_vcgTop_variants() {
    instanceFactory::registerBlock("vcgTop_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vcgTop>(blockName, variant, bbMode)); }, "", "vlCosimGaps");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _vcgTop_registered = (register_vcgTop_variants(), 0);
} // namespace
// === End block factory registration ===

vcgTop::vcgTop(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("vcgTop", name(), bbMode)
        ,vcgTopBase(name(), variant)
        ,lvl("vcgSnk_lvl", "vcgLvl")
        ,beat("vcgSnk_beat", "vcgLvl", BACKPRESSURE_ALLOWED)
        ,uLvl(std::dynamic_pointer_cast<vcgLvlBase>(instanceFactory::createInstance(name(), "uLvl", "vcgLvl", "", "vlCosimGaps")))
        ,uSnk(std::dynamic_pointer_cast<vcgSnkBase>(instanceFactory::createInstance(name(), "uSnk", "vcgSnk", "", "vlCosimGaps")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    // instance to instance connections via channel
    uLvl->lvl(lvl);
    uSnk->lvl(lvl);
    uLvl->beat(beat);
    uSnk->beat(beat);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
