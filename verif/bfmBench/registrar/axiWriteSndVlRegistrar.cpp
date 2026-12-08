//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiWriteSnd --parent=axiWriteBench/../yaml/axiWrite.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "axiWriteSnd_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VaxiWriteSnd_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "axiWriteSnd_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "axiWriteSnd_hdl_sv_wrapper_questa.h"
#else
#include "axiWriteSnd_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using axiWriteSnd_hdl_sv_wrapper_dut_t = VaxiWriteSnd_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using axiWriteSnd_hdl_sv_wrapper_dut_t = axiWriteSnd_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using axiWriteSnd_hdl_sv_wrapper_dut_t = axiWriteSnd_hdl_sv_wrapper;
#else
using axiWriteSnd_hdl_sv_wrapper_dut_t = axiWriteSnd_hdl_sv_wrapper;
#endif
struct _axiWriteSnd_vl_registrar {
    _axiWriteSnd_vl_registrar() {
        instanceFactory::registerBlock(
            "axiWriteSnd_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axiWriteSnd_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _axiWriteSnd_vl_registrar _axiWriteSnd_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
