//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=rawSnd --parent=rawBench/../yaml/raw.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "rawSnd_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VrawSnd_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "rawSnd_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "rawSnd_hdl_sv_wrapper_questa.h"
#else
#include "rawSnd_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using rawSnd_hdl_sv_wrapper_dut_t = VrawSnd_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using rawSnd_hdl_sv_wrapper_dut_t = rawSnd_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using rawSnd_hdl_sv_wrapper_dut_t = rawSnd_hdl_sv_wrapper;
#else
using rawSnd_hdl_sv_wrapper_dut_t = rawSnd_hdl_sv_wrapper;
#endif
struct _rawSnd_vl_registrar {
    _rawSnd_vl_registrar() {
        instanceFactory::registerBlock(
            "rawSnd_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<rawSnd_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _rawSnd_vl_registrar _rawSnd_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
