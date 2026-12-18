//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=ahbEnds --parent=ahbBench/../yaml/ahb.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "ahbEnds_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VahbEnds_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "ahbEnds_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "ahbEnds_hdl_sv_wrapper_questa.h"
#else
#include "ahbEnds_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using ahbEnds_hdl_sv_wrapper_dut_t = VahbEnds_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using ahbEnds_hdl_sv_wrapper_dut_t = ahbEnds_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using ahbEnds_hdl_sv_wrapper_dut_t = ahbEnds_hdl_sv_wrapper;
#else
using ahbEnds_hdl_sv_wrapper_dut_t = ahbEnds_hdl_sv_wrapper;
#endif
struct _ahbEnds_vl_registrar {
    _ahbEnds_vl_registrar() {
        instanceFactory::registerBlock(
            "ahbEnds_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<ahbEnds_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _ahbEnds_vl_registrar _ahbEnds_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
