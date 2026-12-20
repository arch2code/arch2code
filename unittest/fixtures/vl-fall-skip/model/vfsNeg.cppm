//

// GENERATED_CODE_PARAM --block=vfsNeg --mode=module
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
export module vlFallSkip_vfsNeg.block;
import vlFallSkip_vfsNeg.base;
import vlFallSkip_vfs;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace vlFallSkip_vfs_ns;
export SC_MODULE(vfsNeg), public blockBase, public vfsNegBase
{
private:

public:

    vfsNeg(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~vfsNeg() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    void forward(void);
};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(vfsNeg);

// === Block factory registration (vfsNeg) ===
void register_vfsNeg_variants() {
    instanceFactory::registerBlock("vfsNeg_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vfsNeg>(blockName, variant, bbMode)); }, "", "vlFallSkip");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _vfsNeg_registered = (register_vfsNeg_variants(), 0);
} // namespace
// === End block factory registration ===

vfsNeg::vfsNeg(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("vfsNeg", name(), bbMode)
        ,vfsNegBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(forward);
};

// The model only keeps the testbench running when the leaf is not the RTL
// instance: test_vl_fall_skip_rtl.py compares RTL runs with one another.
void vfsNeg::forward(void)
{
    vfsByteT cnt = 0;
    while (true) {
        vfsInSt sample{};
        in->read(sample);
        vfsOutSt beat{};
        beat.cnt = cnt++;
        beat.a = sample.val;
        beat.b = sample.val;
        out->write(beat);
        vfsLvlSt level{};
        level.lvl = sample.val & 1;
        lvl->write(level);
    }
}

