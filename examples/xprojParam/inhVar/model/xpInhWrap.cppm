//

// GENERATED_CODE_PARAM --block=xpInhWrap --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module xpInhVar_xpInhWrap.block;
import xpInhVar_xpInhWrap.base;
import xpInhVar.xpInhChk.config;
import xpInhVar.xpInhCont.config;
import xpInhVar.xpInhDrv.config;
import xpInhVar_xpInhCont;
import xpInhVar_xpInhDrv.base;
import xpInhVar_xpInhCont.base;
import xpInhVar_xpInhChk.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace xpInhVar_xpInhCont_ns;
export SC_MODULE(xpInhWrap), public blockBase, public xpInhWrapBase
{
private:

public:
    // channels
    // Parameterized pixel push/ack stream
    push_ack_channel< inhSt<xpInhVar_xpInhContDefaultConfig> > out;
    // Parameterized pixel push/ack stream
    push_ack_channel< inhSt<xpInhVar_xpInhChkChkDefConfig> > contOut_0;
    // Parameterized pixel push/ack stream
    push_ack_channel< inhSt<xpInhVar_xpInhContAltConfig> > out2;
    // Parameterized pixel push/ack stream
    push_ack_channel< inhSt<xpInhVar_xpInhChkChkAltConfig> > contOut_1;

    //instances contained in block
    std::shared_ptr<xpInhDrvBase<xpInhVar_xpInhDrvDrvConfig>> uDrv;
    std::shared_ptr<xpInhContBase<xpInhVar_xpInhContDefaultConfig>> uContDef;
    std::shared_ptr<xpInhContBase<xpInhVar_xpInhContAltConfig>> uContAlt;
    std::shared_ptr<xpInhChkBase<xpInhVar_xpInhChkChkDefConfig>> uChkDef;
    std::shared_ptr<xpInhChkBase<xpInhVar_xpInhChkChkAltConfig>> uChkAlt;

    xpInhWrap(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~xpInhWrap() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(xpInhWrap);

// === Block factory registration (xpInhWrap) ===
void register_xpInhWrap_variants() {
    instanceFactory::registerBlock("xpInhWrap_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<xpInhWrap>(blockName, variant, bbMode)); }, "", "xpInhVar");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _xpInhWrap_registered = (register_xpInhWrap_variants(), 0);
} // namespace
// === End block factory registration ===

xpInhWrap::xpInhWrap(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("xpInhWrap", name(), bbMode)
        ,xpInhWrapBase(name(), variant)
        ,out("xpInhCont_out", "xpInhDrv")
        ,contOut_0("xpInhChk_contOut_0", "xpInhCont")
        ,out2("xpInhCont_out2", "xpInhDrv")
        ,contOut_1("xpInhChk_contOut_1", "xpInhCont")
        ,uDrv(std::dynamic_pointer_cast<xpInhDrvBase<xpInhVar_xpInhDrvDrvConfig>>(instanceFactory::createInstance(name(), "uDrv", "xpInhDrv", "drv", "xpInhVar.xpInhVar_xpInhWrap.xpInhVar_xpInhDrv")))
        ,uContDef(std::dynamic_pointer_cast<xpInhContBase<xpInhVar_xpInhContDefaultConfig>>(instanceFactory::createInstance(name(), "uContDef", "xpInhCont", "default", "xpInhVar.xpInhVar_xpInhWrap.xpInhVar_xpInhCont")))
        ,uContAlt(std::dynamic_pointer_cast<xpInhContBase<xpInhVar_xpInhContAltConfig>>(instanceFactory::createInstance(name(), "uContAlt", "xpInhCont", "alt", "xpInhVar.xpInhVar_xpInhWrap.xpInhVar_xpInhCont")))
        ,uChkDef(std::dynamic_pointer_cast<xpInhChkBase<xpInhVar_xpInhChkChkDefConfig>>(instanceFactory::createInstance(name(), "uChkDef", "xpInhChk", "chkDef", "xpInhVar.xpInhVar_xpInhWrap.xpInhVar_xpInhChk")))
        ,uChkAlt(std::dynamic_pointer_cast<xpInhChkBase<xpInhVar_xpInhChkChkAltConfig>>(instanceFactory::createInstance(name(), "uChkAlt", "xpInhChk", "chkAlt", "xpInhVar.xpInhVar_xpInhWrap.xpInhVar_xpInhChk")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    // resets: each is bound to the reset that drives its net
    uDrv->rst_n.bind(this->rst_n);
    uContDef->rst_n.bind(this->rst_n);
    uContAlt->rst_n.bind(this->rst_n);
    uChkDef->rst_n.bind(this->rst_n);
    uChkAlt->rst_n.bind(this->rst_n);
    // instance to instance connections via channel
    uDrv->out(out);
    uContDef->contIn(out);
    uContDef->contOut(contOut_0);
    uChkDef->in(contOut_0);
    uDrv->out2(out2);
    uContAlt->contIn(out2);
    uContAlt->contOut(contOut_1);
    uChkAlt->in(contOut_1);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
