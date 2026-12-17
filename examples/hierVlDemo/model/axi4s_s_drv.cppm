//

// GENERATED_CODE_PARAM --block=axi4s_s_drv --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "axi4_stream_channel.h"
// GENERATED_CODE_END
#include "hierVlDemo_utils.h"
// user #includes here
#include "q_assert.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module hierVlDemo_axi4s_s_drv.block;
import hierVlDemo_axi4s_s_drv.base;
import hierVlDemo_tb;
// GENERATED_CODE_END
// user imports here
import a2c.endOfTest;
// GENERATED_CODE_BEGIN --template=classDecl
using namespace hierVlDemo_tb_ns;
export SC_MODULE(axi4s_s_drv), public blockBase, public axi4s_s_drvBase
{
private:

public:

    axi4s_s_drv(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~axi4s_s_drv() override = default;

    // GENERATED_CODE_END
    // block implementation members

    typedef axi4StreamInfoSt<data_t2_t, tid_t2_t, tdest_t2_t, tuser_t2_t> t2_info_t;

    void axis4_t2_driver_thread();

    private:
    endOfTest m_eot;
};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(axi4s_s_drv);

// === Block factory registration (axi4s_s_drv) ===
void register_axi4s_s_drv_variants() {
    instanceFactory::registerBlock("axi4s_s_drv_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axi4s_s_drv>(blockName, variant, bbMode)); }, "", "hierVlDemo");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _axi4s_s_drv_registered = (register_axi4s_s_drv_variants(), 0);
} // namespace
// === End block factory registration ===

axi4s_s_drv::axi4s_s_drv(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("axi4s_s_drv", name(), bbMode)
        ,axi4s_s_drvBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(axis4_t2_driver_thread);
};

void axi4s_s_drv::axis4_t2_driver_thread()
{
    // Each frame is one burst of AXIS_T2_FRAME_BEATS beats with TLAST on the
    // last. When RTL sends the frames, TLAST ends each burst.
    constexpr uint32_t frame_beats = AXIS_T2_FRAME_BEATS;
    constexpr unsigned frames = 4;
    m_eot.registerVoter();
    for (unsigned num_frames = 1; num_frames <= frames; num_frames++) {
        t2_info_t first;
        axis4_t2->receiveInfo(first);
        const uint32_t beats = axis4_t2->getReceiveBeatCount();
        Q_ASSERT(beats == frame_beats, std::format("Frame length mismatch expected ({})", beats));
        const t2_info_t *frame = reinterpret_cast<const t2_info_t *>(axis4_t2->getReadPtr());
        for (uint32_t k = 0; k < beats; k++) {
            Q_ASSERT(check_parity_t2(frame[k].tdata.data, frame[k].tuser.parity), "Parity mismatch");
            Q_ASSERT(frame[k].tlast == (k == beats - 1), std::format("TLAST {} on beat {}", frame[k].tlast, k));
        }
        log_.logPrint(std::format("Frame {} received", num_frames), LOG_ALWAYS);
    }
    m_eot.setEndOfTest(true);
}
