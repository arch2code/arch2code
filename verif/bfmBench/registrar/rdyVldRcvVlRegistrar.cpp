//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldRcv --parent=rdyVldBench/../yaml/rdyVld.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "rdyVldRcv_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VrdyVldRcv_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "rdyVldRcv_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "rdyVldRcv_hdl_sv_wrapper_questa.h"
#else
#include "rdyVldRcv_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using rdyVldRcv_hdl_sv_wrapper_dut_t = VrdyVldRcv_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using rdyVldRcv_hdl_sv_wrapper_dut_t = rdyVldRcv_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using rdyVldRcv_hdl_sv_wrapper_dut_t = rdyVldRcv_hdl_sv_wrapper;
#else
using rdyVldRcv_hdl_sv_wrapper_dut_t = rdyVldRcv_hdl_sv_wrapper;
#endif
struct _rdyVldRcv_vl_registrar {
    _rdyVldRcv_vl_registrar() {
        instanceFactory::registerBlock(
            "rdyVldRcv_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rdyVldRcv_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _rdyVldRcv_vl_registrar _rdyVldRcv_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
