//

// GENERATED_CODE_PARAM --block=hierVlDemo --mode=module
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
export module hierVlDemo.block;
import hierVlDemo.base;
import hierVlDemo_tb;
// GENERATED_CODE_END
// user imports here
// GENERATED_CODE_BEGIN --template=classDecl
using namespace hierVlDemo_tb_ns;
export SC_MODULE(hierVlDemo), public blockBase, public hierVlDemoBase
{
private:

public:

    hierVlDemo(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~hierVlDemo() override = default;

    // GENERATED_CODE_END
    // block implementation members

    void axis4_t1_listener_thread();

    typedef axi4StreamInfoSt<data_t1_t, tid_t1_t, tdest_t1_t, tuser_t1_t> axis4_t1_info_t;
    typedef axi4StreamInfoSt<data_t2_t, tid_t2_t, tdest_t2_t, tuser_t2_t> axis4_t2_info_t;

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(hierVlDemo);

// === Block factory registration (hierVlDemo) ===
void register_hierVlDemo_variants() {
    instanceFactory::registerBlock("hierVlDemo_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<hierVlDemo>(blockName, variant, bbMode)); }, "", "hierVlDemo");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _hierVlDemo_registered = (register_hierVlDemo_variants(), 0);
} // namespace
// === End block factory registration ===

hierVlDemo::hierVlDemo(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("hierVlDemo", name(), bbMode)
        ,hierVlDemoBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(axis4_t1_listener_thread);
};

void hierVlDemo::axis4_t1_listener_thread()
{
    while (true) {
        // Each t1 burst is one packet; it leaves as one t2 burst of split
        // times as many beats, with TLAST on the last.
        constexpr uint32_t split = data_t1_t::_bitWidth / data_t2_t::_bitWidth;
        static_assert(AXIS_T2_FRAME_BEATS == split * AXIS_T1_FRAME_BEATS, "a t2 frame holds a t1 frame's beats, split");
        axis4_t1_info_t first;
        axis4_t1->receiveInfo(first);
        const uint32_t beats = axis4_t1->getReceiveBeatCount();
        const axis4_t1_info_t *t1 = reinterpret_cast<const axis4_t1_info_t *>(axis4_t1->getReadPtr());
        axis4_t2_info_t *t2 = reinterpret_cast<axis4_t2_info_t *>(axis4_t2->getWritePtr());
        for (uint32_t k = 0; k < beats; k++) {
            const axis4_t1_info_t &t1_info = t1[k];
            Q_ASSERT(check_parity_t1(t1_info.tdata.data, t1_info.tuser.parity), "Parity mismatch");
            // Split the transaction based on downsize ratio between upstream and downstream
            for(uint32_t i=0; i<split; i++) {
                axis4_t2_info_t &t2_info = t2[split * k + i];
                for(int j=0; j<8; j++) {
                    t2_info.tstrb[j] = t1_info.tstrb[i*8 + j];
                    t2_info.tkeep[j] = t1_info.tkeep[i*8 + j];
                }
                t2_info.tdata.data = t1_info.tdata.data.word[i];
                t2_info.tuser.parity = calc_parity_t2(t2_info.tdata.data);
                t2_info.tid.tid = t1_info.tid.tid;
                t2_info.tdest.tid = t1_info.tdest.tid;
                t2_info.tlast = (i == split - 1) ? t1_info.tlast : false;
            }
        }
        axis4_t2->sendInfo(t2[0], int(split * beats));
    }
}
