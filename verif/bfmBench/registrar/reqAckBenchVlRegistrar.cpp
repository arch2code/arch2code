//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=reqAckBench --parent=bfmBench/../yaml/bfmBench.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "reqAckBench_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VreqAckBench_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "reqAckBench_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "reqAckBench_hdl_sv_wrapper_questa.h"
#else
#include "reqAckBench_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using reqAckBench_hdl_sv_wrapper_dut_t = VreqAckBench_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using reqAckBench_hdl_sv_wrapper_dut_t = reqAckBench_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using reqAckBench_hdl_sv_wrapper_dut_t = reqAckBench_hdl_sv_wrapper;
#else
using reqAckBench_hdl_sv_wrapper_dut_t = reqAckBench_hdl_sv_wrapper;
#endif
struct _reqAckBench_vl_registrar {
    _reqAckBench_vl_registrar() {
        instanceFactory::registerBlock(
            "reqAckBench_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<reqAckBench_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _reqAckBench_vl_registrar _reqAckBench_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
