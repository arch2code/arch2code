//

// GENERATED_CODE_PARAM --block=vfsComb --parent=vfsTop/../../yaml/vfs.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "vfsComb_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VvfsComb_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "vfsComb_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "vfsComb_hdl_sv_wrapper_questa.h"
#else
#include "vfsComb_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using vfsComb_hdl_sv_wrapper_dut_t = VvfsComb_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using vfsComb_hdl_sv_wrapper_dut_t = vfsComb_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using vfsComb_hdl_sv_wrapper_dut_t = vfsComb_hdl_sv_wrapper;
#else
using vfsComb_hdl_sv_wrapper_dut_t = vfsComb_hdl_sv_wrapper;
#endif
struct _vfsComb_vl_registrar {
    _vfsComb_vl_registrar() {
        instanceFactory::registerBlock(
            "vfsComb_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vfsComb_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "vlFallSkip");
    }
};
static _vfsComb_vl_registrar _vfsComb_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
