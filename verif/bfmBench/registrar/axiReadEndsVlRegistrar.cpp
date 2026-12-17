//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=axiReadEnds --parent=axiReadBench/../yaml/axiRead.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "axiReadEnds_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VaxiReadEnds_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "axiReadEnds_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "axiReadEnds_hdl_sv_wrapper_questa.h"
#else
#include "axiReadEnds_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using axiReadEnds_hdl_sv_wrapper_dut_t = VaxiReadEnds_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using axiReadEnds_hdl_sv_wrapper_dut_t = axiReadEnds_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using axiReadEnds_hdl_sv_wrapper_dut_t = axiReadEnds_hdl_sv_wrapper;
#else
using axiReadEnds_hdl_sv_wrapper_dut_t = axiReadEnds_hdl_sv_wrapper;
#endif
struct _axiReadEnds_vl_registrar {
    _axiReadEnds_vl_registrar() {
        instanceFactory::registerBlock(
            "axiReadEnds_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<axiReadEnds_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "bfmBench");
    }
};
static _axiReadEnds_vl_registrar _axiReadEnds_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
