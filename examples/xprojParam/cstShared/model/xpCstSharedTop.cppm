//

// GENERATED_CODE_PARAM --block=xpCstSharedTop --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module xpCstShared_xpCstSharedTop.block;
import xpCstShared_xpCstSharedTop.base;
import xpCstShared_xpCstSharedWrap.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
export SC_MODULE(xpCstSharedTop), public blockBase, public xpCstSharedTopBase
{
private:

public:
    //instances contained in block
    std::shared_ptr<xpCstSharedWrapBase> uWrap;

    xpCstSharedTop(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~xpCstSharedTop() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(xpCstSharedTop);

// === Block factory registration (xpCstSharedTop) ===
void register_xpCstSharedTop_variants() {
    instanceFactory::registerBlock("xpCstSharedTop_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<xpCstSharedTop>(blockName, variant, bbMode)); }, "", "xpCstShared");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _xpCstSharedTop_registered = (register_xpCstSharedTop_variants(), 0);
} // namespace
// === End block factory registration ===

xpCstSharedTop::xpCstSharedTop(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("xpCstSharedTop", name(), bbMode)
        ,xpCstSharedTopBase(name(), variant)
        ,uWrap(std::dynamic_pointer_cast<xpCstSharedWrapBase>(instanceFactory::createInstance(name(), "uWrap", "xpCstSharedWrap", "", "xpCstShared")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    // resets: each is bound to the reset that drives its net
    uWrap->rst_n.bind(this->rst_n);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
