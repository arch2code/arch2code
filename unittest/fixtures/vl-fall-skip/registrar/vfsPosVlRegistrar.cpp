//

// GENERATED_CODE_PARAM --block=vfsPos --parent=vfsTop/../../yaml/vfs.yaml
// GENERATED_CODE_BEGIN --template=vlRegistrar
#if defined(VERILATOR) || defined(VCS_DUT) || defined(XCELIUM_DUT) || defined(QUESTA_DUT)
#include "instanceFactory.h"
#include "blockBase.h"
#include "vfsPos_hdl_sc_wrapper.h"
#if defined(VERILATOR)
#include "VvfsPos_hdl_sv_wrapper.h"
#elif defined(VCS_DUT)
#include "vfsPos_hdl_sv_wrapper.h"
#elif defined(QUESTA_DUT)
#include "vfsPos_hdl_sv_wrapper_questa.h"
#else
#include "vfsPos_hdl_sv_wrapper_xcelium.h"
#endif

namespace {
#if defined(VERILATOR)
using vfsPos_hdl_sv_wrapper_dut_t = VvfsPos_hdl_sv_wrapper;
#elif defined(VCS_DUT)
using vfsPos_hdl_sv_wrapper_dut_t = vfsPos_hdl_sv_wrapper;
#elif defined(QUESTA_DUT)
using vfsPos_hdl_sv_wrapper_dut_t = vfsPos_hdl_sv_wrapper;
#else
using vfsPos_hdl_sv_wrapper_dut_t = vfsPos_hdl_sv_wrapper;
#endif
struct _vfsPos_vl_registrar {
    _vfsPos_vl_registrar() {
        instanceFactory::registerBlock(
            "vfsPos_verif",
            [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> {
                return static_cast<std::shared_ptr<blockBase>>(std::make_shared<vfsPos_hdl_sc_wrapper>(blockName, variant, bbMode));
            },
            "", "vlFallSkip");
    }
};
static _vfsPos_vl_registrar _vfsPos_vl_registrar_instance;
} // namespace
#endif // VERILATOR || VCS_DUT || XCELIUM_DUT || QUESTA_DUT
// GENERATED_CODE_END
