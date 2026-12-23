//

// GENERATED_CODE_PARAM --block=vcgLvl --parent=vcgTop/../../yaml/vcg.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "vcgLvl_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VvcgLvl_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "vcgLvl_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "vcgLvl_hdl_sv_wrapper_questa.h"
#else
#include "vcgLvl_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using vcgLvl_hdl_sv_wrapper_dut_t = VvcgLvl_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using vcgLvl_hdl_sv_wrapper_dut_t = vcgLvl_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using vcgLvl_hdl_sv_wrapper_dut_t = vcgLvl_hdl_sv_wrapper;
#else
using vcgLvl_hdl_sv_wrapper_dut_t = vcgLvl_hdl_sv_wrapper;
#endif
struct _vcgLvl_vl_registrar {
    _vcgLvl_vl_registrar() {
        instanceFactory::registerBlock(
            "vcgLvl_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vcgLvl_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "vlCosimGaps");
    }
};
static _vcgLvl_vl_registrar _vcgLvl_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
