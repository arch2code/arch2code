//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=mcEnds --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi4_stream_channel.h"
#include "axi_read_channel.h"
#include "axi_write_channel.h"
#include "push_ack_channel.h"
#include "rdy_vld_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module bfmBench_mcEnds.block;
import bfmBench_mcEnds.base;
import bfmBench_mcSnd.base;
import bfmBench_mcRcv.base;
import bfmBenchCommon_bfmBenchTypes;
import bfmBench_multicycle;
import bfmBench_axiTypes;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace bfmBenchCommon_bfmBenchTypes_ns;
using namespace bfmBench_multicycle_ns;
using namespace bfmBench_axiTypes_ns;
export SC_MODULE(mcEnds), public blockBase, public mcEndsBase
{
private:

public:
    //instances contained in block
    std::shared_ptr<mcSndBase> uEndSnd;
    std::shared_ptr<mcRcvBase> uEndRcv;

    mcEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~mcEnds() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(mcEnds);

// === Block factory registration (mcEnds) ===
void register_mcEnds_variants() {
    instanceFactory::registerBlock("mcEnds_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<mcEnds>(blockName, variant, bbMode)); }, "", "bfmBench");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _mcEnds_registered = (register_mcEnds_variants(), 0);
} // namespace
// === End block factory registration ===

mcEnds::mcEnds(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("mcEnds", name(), bbMode)
        ,mcEndsBase(name(), variant)
        ,uEndSnd(std::dynamic_pointer_cast<mcSndBase>(instanceFactory::createInstance(name(), "uEndSnd", "mcSnd", "", "bfmBench")))
        ,uEndRcv(std::dynamic_pointer_cast<mcRcvBase>(instanceFactory::createInstance(name(), "uEndRcv", "mcRcv", "", "bfmBench")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uEndSnd->outRL(outRL);
    uEndSnd->outRK(outRK);
    uEndSnd->outSF(outSF);
    uEndSnd->outSL(outSL);
    uEndSnd->outSK(outSK);
    uEndRcv->inRL(inRL);
    uEndRcv->inRK(inRK);
    uEndRcv->inSF(inSF);
    uEndRcv->inSL(inSL);
    uEndRcv->inSK(inSK);
    uEndSnd->outAF(outAF);
    uEndSnd->outAL(outAL);
    uEndSnd->outWF(outWF);
    uEndSnd->outWL(outWL);
    uEndRcv->inAF(inAF);
    uEndRcv->inAL(inAL);
    uEndRcv->inWF(inWF);
    uEndRcv->inWL(inWL);
    uEndSnd->done(sndDone);
    uEndRcv->done(rcvDone);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
