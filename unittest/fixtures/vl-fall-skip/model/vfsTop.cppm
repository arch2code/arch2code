//

// GENERATED_CODE_PARAM --block=vfsTop --mode=module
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
export module vlFallSkip_vfsTop.block;
import vlFallSkip_vfsTop.base;
import vlFallSkip_vfs;
import vlFallSkip_vfsSrc.base;
import vlFallSkip_vfsPos.base;
import vlFallSkip_vfsComb.base;
import vlFallSkip_vfsNeg.base;
import vlFallSkip_vfsSnk.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace vlFallSkip_vfs_ns;
export SC_MODULE(vfsTop), public blockBase, public vfsTopBase
{
private:

public:
    // channels
    // Samples into a leaf
    rdy_vld_channel< vfsInSt > inP;
    // Samples into a leaf
    rdy_vld_channel< vfsInSt > inC;
    // Samples into a leaf
    rdy_vld_channel< vfsInSt > inN;
    // One beat per clock out of a leaf
    rdy_vld_channel< vfsOutSt > outP;
    // One beat per clock out of a leaf
    rdy_vld_channel< vfsOutSt > outC;
    // One beat per clock out of a leaf
    rdy_vld_channel< vfsOutSt > outN;
    // A level the leaf drives; the sink logs each value it sees
    status_channel< vfsLvlSt > lvlP;
    // A level the leaf drives; the sink logs each value it sees
    status_channel< vfsLvlSt > lvlC;
    // A level the leaf drives; the sink logs each value it sees
    status_channel< vfsLvlSt > lvlN;

    //instances contained in block
    std::shared_ptr<vfsSrcBase> uSrcP;
    std::shared_ptr<vfsSrcBase> uSrcC;
    std::shared_ptr<vfsSrcBase> uSrcN;
    std::shared_ptr<vfsPosBase> uPos;
    std::shared_ptr<vfsCombBase> uComb;
    std::shared_ptr<vfsNegBase> uNeg;
    std::shared_ptr<vfsSnkBase> uSnkP;
    std::shared_ptr<vfsSnkBase> uSnkC;
    std::shared_ptr<vfsSnkBase> uSnkN;

    vfsTop(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~vfsTop() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(vfsTop);

// === Block factory registration (vfsTop) ===
void register_vfsTop_variants() {
    instanceFactory::registerBlock("vfsTop_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vfsTop>(blockName, variant, bbMode)); }, "", "vlFallSkip");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _vfsTop_registered = (register_vfsTop_variants(), 0);
} // namespace
// === End block factory registration ===

vfsTop::vfsTop(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("vfsTop", name(), bbMode)
        ,vfsTopBase(name(), variant)
        ,inP("vfsPos_inP", "vfsSrc", BACKPRESSURE_ALLOWED)
        ,inC("vfsComb_inC", "vfsSrc", BACKPRESSURE_ALLOWED)
        ,inN("vfsNeg_inN", "vfsSrc", BACKPRESSURE_ALLOWED)
        ,outP("vfsSnk_outP", "vfsPos", BACKPRESSURE_ALLOWED)
        ,outC("vfsSnk_outC", "vfsComb", BACKPRESSURE_ALLOWED)
        ,outN("vfsSnk_outN", "vfsNeg", BACKPRESSURE_ALLOWED)
        ,lvlP("vfsSnk_lvlP", "vfsPos")
        ,lvlC("vfsSnk_lvlC", "vfsComb")
        ,lvlN("vfsSnk_lvlN", "vfsNeg")
        ,uSrcP(std::dynamic_pointer_cast<vfsSrcBase>(instanceFactory::createInstance(name(), "uSrcP", "vfsSrc", "", "vlFallSkip")))
        ,uSrcC(std::dynamic_pointer_cast<vfsSrcBase>(instanceFactory::createInstance(name(), "uSrcC", "vfsSrc", "", "vlFallSkip")))
        ,uSrcN(std::dynamic_pointer_cast<vfsSrcBase>(instanceFactory::createInstance(name(), "uSrcN", "vfsSrc", "", "vlFallSkip")))
        ,uPos(std::dynamic_pointer_cast<vfsPosBase>(instanceFactory::createInstance(name(), "uPos", "vfsPos", "", "vlFallSkip")))
        ,uComb(std::dynamic_pointer_cast<vfsCombBase>(instanceFactory::createInstance(name(), "uComb", "vfsComb", "", "vlFallSkip")))
        ,uNeg(std::dynamic_pointer_cast<vfsNegBase>(instanceFactory::createInstance(name(), "uNeg", "vfsNeg", "", "vlFallSkip")))
        ,uSnkP(std::dynamic_pointer_cast<vfsSnkBase>(instanceFactory::createInstance(name(), "uSnkP", "vfsSnk", "", "vlFallSkip")))
        ,uSnkC(std::dynamic_pointer_cast<vfsSnkBase>(instanceFactory::createInstance(name(), "uSnkC", "vfsSnk", "", "vlFallSkip")))
        ,uSnkN(std::dynamic_pointer_cast<vfsSnkBase>(instanceFactory::createInstance(name(), "uSnkN", "vfsSnk", "", "vlFallSkip")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    // instance to instance connections via channel
    uSrcP->out(inP);
    uPos->in(inP);
    uSrcC->out(inC);
    uComb->in(inC);
    uSrcN->out(inN);
    uNeg->in(inN);
    uPos->out(outP);
    uSnkP->in(outP);
    uComb->out(outC);
    uSnkC->in(outC);
    uNeg->out(outN);
    uSnkN->in(outN);
    uPos->lvl(lvlP);
    uSnkP->lvl(lvlP);
    uComb->lvl(lvlC);
    uSnkC->lvl(lvlC);
    uNeg->lvl(lvlN);
    uSnkN->lvl(lvlN);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
