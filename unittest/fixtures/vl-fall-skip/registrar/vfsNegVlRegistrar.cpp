//

// GENERATED_CODE_PARAM --block=vfsNeg --parent=vfsTop/../../yaml/vfs.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "vfsNeg_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VvfsNeg_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "vfsNeg_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "vfsNeg_hdl_sv_wrapper_questa.h"
#else
#include "vfsNeg_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using vfsNeg_hdl_sv_wrapper_dut_t = VvfsNeg_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using vfsNeg_hdl_sv_wrapper_dut_t = vfsNeg_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using vfsNeg_hdl_sv_wrapper_dut_t = vfsNeg_hdl_sv_wrapper;
#else
using vfsNeg_hdl_sv_wrapper_dut_t = vfsNeg_hdl_sv_wrapper;
#endif
struct _vfsNeg_vl_registrar {
    _vfsNeg_vl_registrar() {
        instanceFactory::registerBlock(
            "vfsNeg_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vfsNeg_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "vlFallSkip");
    }
};
static _vfsNeg_vl_registrar _vfsNeg_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
