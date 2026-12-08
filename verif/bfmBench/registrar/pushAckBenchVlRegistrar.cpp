//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=pushAckBench --parent=bfmBench/../yaml/bfmBench.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "pushAckBench_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VpushAckBench_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "pushAckBench_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "pushAckBench_hdl_sv_wrapper_questa.h"
#else
#include "pushAckBench_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using pushAckBench_hdl_sv_wrapper_dut_t = VpushAckBench_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using pushAckBench_hdl_sv_wrapper_dut_t = pushAckBench_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using pushAckBench_hdl_sv_wrapper_dut_t = pushAckBench_hdl_sv_wrapper;
#else
using pushAckBench_hdl_sv_wrapper_dut_t = pushAckBench_hdl_sv_wrapper;
#endif
struct _pushAckBench_vl_registrar {
    _pushAckBench_vl_registrar() {
        instanceFactory::registerBlock(
            "pushAckBench_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<pushAckBench_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _pushAckBench_vl_registrar _pushAckBench_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
