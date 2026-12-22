//

// GENERATED_CODE_PARAM --block=vcgLvl --mode=module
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
export module vlCosimGaps_vcgLvl.block;
import vlCosimGaps_vcgLvl.base;
import vlCosimGaps_vcg;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace vlCosimGaps_vcg_ns;
export SC_MODULE(vcgLvl), public blockBase, public vcgLvlBase
{
private:

public:

    vcgLvl(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~vcgLvl() override = default;

    // GENERATED_CODE_END
    // block implementation members

private:
    void send(void);
};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(vcgLvl);

// === Block factory registration (vcgLvl) ===
void register_vcgLvl_variants() {
    instanceFactory::registerBlock("vcgLvl_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vcgLvl>(blockName, variant, bbMode)); }, "", "vlCosimGaps");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _vcgLvl_registered = (register_vcgLvl_variants(), 0);
} // namespace
// === End block factory registration ===

vcgLvl::vcgLvl(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("vcgLvl", name(), bbMode)
        ,vcgLvlBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(send);
};

// Shows beat k's value on lvl, then sends beat k, for k = 1 to VCG_BEATS. The
// RTL also shows VCG_TAKEN between beats; vcgSnk reads lvl only while a beat
// is on offer.
void vcgLvl::send(void)
{
    for (uint32_t k = 1; k <= VCG_BEATS; k++) {
        vcgLvlSt level{};
        level.lvl = (vcgByteT)k;
        lvl->write(level);
        vcgBeatSt b{};
        b.val = (vcgByteT)k;
        beat->write(b);
    }
}
