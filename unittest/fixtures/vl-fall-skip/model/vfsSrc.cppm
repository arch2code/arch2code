//

// GENERATED_CODE_PARAM --block=vfsSrc --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "rdy_vld_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module vlFallSkip_vfsSrc.block;
import vlFallSkip_vfsSrc.base;
import vlFallSkip_vfs;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace vlFallSkip_vfs_ns;
export SC_MODULE(vfsSrc), public blockBase, public vfsSrcBase
{
private:

public:

    vfsSrc(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~vfsSrc() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    void send(void);
};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(vfsSrc);

// === Block factory registration (vfsSrc) ===
void register_vfsSrc_variants() {
    instanceFactory::registerBlock("vfsSrc_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vfsSrc>(blockName, variant, bbMode)); }, "", "vlFallSkip");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _vfsSrc_registered = (register_vfsSrc_variants(), 0);
} // namespace
// === End block factory registration ===

vfsSrc::vfsSrc(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("vfsSrc", name(), bbMode)
        ,vfsSrcBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(send);
};

// Sends VFS_BEATS samples whose bits all change over the run.
void vfsSrc::send(void)
{
    for (uint32_t k = 0; k < VFS_BEATS; k++) {
        vfsInSt sample{};
        sample.val = (vfsByteT)((k * 37 + 5) & 0xff);
        out->write(sample);
    }
}

