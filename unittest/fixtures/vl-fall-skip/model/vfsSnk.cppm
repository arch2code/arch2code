//

// GENERATED_CODE_PARAM --block=vfsSnk --mode=module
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
#include "testController.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module vlFallSkip_vfsSnk.block;
import vlFallSkip_vfsSnk.base;
import vlFallSkip_vfs;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace vlFallSkip_vfs_ns;
export SC_MODULE(vfsSnk), public blockBase, public vfsSnkBase
{
private:

public:

    vfsSnk(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~vfsSnk() override = default;

    // GENERATED_CODE_END
    // block implementation members
private:
    void take(void);
    void watch(void);
};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(vfsSnk);

// === Block factory registration (vfsSnk) ===
void register_vfsSnk_variants() {
    instanceFactory::registerBlock("vfsSnk_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vfsSnk>(blockName, variant, bbMode)); }, "", "vlFallSkip");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _vfsSnk_registered = (register_vfsSnk_variants(), 0);
} // namespace
// === End block factory registration ===

vfsSnk::vfsSnk(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("vfsSnk", name(), bbMode)
        ,vfsSnkBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    // Every sink runs test_stream; the test completes when all three have
    // taken their beats.
    testController::GetInstance().add_test("test_stream", [this] { take(); });
    SC_THREAD(watch);
};

// Logs each beat with its time; test_vl_fall_skip_rtl.py compares these lines
// between runs.
void vfsSnk::take(void)
{
    for (uint32_t k = 0; k < VFS_BEATS; k++) {
        vfsOutSt beat{};
        in->read(beat);
        log_.logPrint(std::format("VFS {} beat {} at {} cnt {} a {} b {}", name(), k, sc_time_stamp().to_string(),
                                  (unsigned)beat.cnt, (unsigned)beat.a, (unsigned)beat.b), LOG_IMPORTANT);
    }
}

// Logs the level at time 0 and every value the channel takes after it.
void vfsSnk::watch(void)
{
    vfsLvlSt level{};
    lvl->readNonBlocking(level);
    log_.logPrint(std::format("VFS {} lvl {} at {}", name(), (unsigned)level.lvl, sc_time_stamp().to_string()), LOG_IMPORTANT);
    while (true) {
        lvl->read(level);
        log_.logPrint(std::format("VFS {} lvl {} at {}", name(), (unsigned)level.lvl, sc_time_stamp().to_string()), LOG_IMPORTANT);
    }
}

