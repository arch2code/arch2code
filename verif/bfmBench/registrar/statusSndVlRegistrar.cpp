//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=statusSnd --parent=statusBench/../yaml/status.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "statusSnd_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VstatusSnd_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "statusSnd_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "statusSnd_hdl_sv_wrapper_questa.h"
#else
#include "statusSnd_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using statusSnd_hdl_sv_wrapper_dut_t = VstatusSnd_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using statusSnd_hdl_sv_wrapper_dut_t = statusSnd_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using statusSnd_hdl_sv_wrapper_dut_t = statusSnd_hdl_sv_wrapper;
#else
using statusSnd_hdl_sv_wrapper_dut_t = statusSnd_hdl_sv_wrapper;
#endif
struct _statusSnd_vl_registrar {
    _statusSnd_vl_registrar() {
        instanceFactory::registerBlock(
            "statusSnd_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<statusSnd_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _statusSnd_vl_registrar _statusSnd_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
