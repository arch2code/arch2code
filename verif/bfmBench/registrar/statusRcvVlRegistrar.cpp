//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=statusRcv --parent=statusBench/../yaml/status.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "statusRcv_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VstatusRcv_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "statusRcv_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "statusRcv_hdl_sv_wrapper_questa.h"
#else
#include "statusRcv_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using statusRcv_hdl_sv_wrapper_dut_t = VstatusRcv_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using statusRcv_hdl_sv_wrapper_dut_t = statusRcv_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using statusRcv_hdl_sv_wrapper_dut_t = statusRcv_hdl_sv_wrapper;
#else
using statusRcv_hdl_sv_wrapper_dut_t = statusRcv_hdl_sv_wrapper;
#endif
struct _statusRcv_vl_registrar {
    _statusRcv_vl_registrar() {
        instanceFactory::registerBlock(
            "statusRcv_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<statusRcv_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _statusRcv_vl_registrar _statusRcv_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
