//

// GENERATED_CODE_PARAM --block=vcgSnk --mode=module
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
#include "q_assert.h"
#include "testController.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module vlCosimGaps_vcgSnk.block;
import vlCosimGaps_vcgSnk.base;
import vlCosimGaps_vcg;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace vlCosimGaps_vcg_ns;
export SC_MODULE(vcgSnk), public blockBase, public vcgSnkBase
{
private:

public:

    vcgSnk(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~vcgSnk() override = default;

    // GENERATED_CODE_END
    // block implementation members

private:
    void run(void);
};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(vcgSnk);

// === Block factory registration (vcgSnk) ===
void register_vcgSnk_variants() {
    instanceFactory::registerBlock("vcgSnk_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vcgSnk>(blockName, variant, bbMode)); }, "", "vlCosimGaps");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _vcgSnk_registered = (register_vcgSnk_variants(), 0);
} // namespace
// === End block factory registration ===

vcgSnk::vcgSnk(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("vcgSnk", name(), bbMode)
        ,vcgSnkBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    testController::GetInstance().add_test("test_lvl", [this] { run(); });
};

// Peeks at each beat, reads lvl, then takes the beat. vcgLvl shows the beat's
// value on lvl from the edge that offers it, so lvl must equal the beat. Logs
// one line per beat; test_vl_cosim_gaps.py compares these lines between runs.
void vcgSnk::run(void)
{
    unsigned errors = 0;
    for (uint32_t k = 0; k < VCG_BEATS; k++) {
        vcgBeatSt seen{};
        beat->peek(seen);
        vcgLvlSt level{};
        lvl->readNonBlocking(level);
        vcgBeatSt taken{};
        beat->read(taken);
        log_.logPrint(std::format("VCG beat {} val {} lvl {}", k, (unsigned)taken.val, (unsigned)level.lvl),
                      LOG_IMPORTANT);
        if (level.lvl != seen.val || taken.val != seen.val) {
            errors++;
            log_.logPrint(std::format("VCG_ERROR beat {}: peeked {}, lvl {}, took {}", k, (unsigned)seen.val,
                                      (unsigned)level.lvl, (unsigned)taken.val), LOG_IMPORTANT);
        }
    }
    Q_ASSERT(errors == 0, std::format("vcgSnk: {} beats did not see their own status", errors));
}
