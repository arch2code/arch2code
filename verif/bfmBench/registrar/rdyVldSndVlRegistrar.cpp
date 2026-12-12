//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rdyVldSnd --parent=rdyVldBench/../yaml/rdyVld.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "rdyVldSnd_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VrdyVldSnd_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "rdyVldSnd_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "rdyVldSnd_hdl_sv_wrapper_questa.h"
#else
#include "rdyVldSnd_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using rdyVldSnd_hdl_sv_wrapper_dut_t = VrdyVldSnd_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using rdyVldSnd_hdl_sv_wrapper_dut_t = rdyVldSnd_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using rdyVldSnd_hdl_sv_wrapper_dut_t = rdyVldSnd_hdl_sv_wrapper;
#else
using rdyVldSnd_hdl_sv_wrapper_dut_t = rdyVldSnd_hdl_sv_wrapper;
#endif
struct _rdyVldSnd_vl_registrar {
    _rdyVldSnd_vl_registrar() {
        instanceFactory::registerBlock(
            "rdyVldSnd_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rdyVldSnd_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _rdyVldSnd_vl_registrar _rdyVldSnd_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
