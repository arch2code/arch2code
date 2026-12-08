//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteRcv --parent=axiWriteBench/../yaml/axiWrite.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "axiWriteRcv_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VaxiWriteRcv_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "axiWriteRcv_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "axiWriteRcv_hdl_sv_wrapper_questa.h"
#else
#include "axiWriteRcv_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using axiWriteRcv_hdl_sv_wrapper_dut_t = VaxiWriteRcv_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using axiWriteRcv_hdl_sv_wrapper_dut_t = axiWriteRcv_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using axiWriteRcv_hdl_sv_wrapper_dut_t = axiWriteRcv_hdl_sv_wrapper;
#else
using axiWriteRcv_hdl_sv_wrapper_dut_t = axiWriteRcv_hdl_sv_wrapper;
#endif
struct _axiWriteRcv_vl_registrar {
    _axiWriteRcv_vl_registrar() {
        instanceFactory::registerBlock(
            "axiWriteRcv_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axiWriteRcv_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _axiWriteRcv_vl_registrar _axiWriteRcv_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
