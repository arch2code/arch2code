//

// GENERATED_CODE_PARAM --block=vfsTop --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=tbExternalModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "testController.h"
// GENERATED_CODE_BEGIN --template=moduleExport --fileMapKey=tbExternal
export module vlFallSkip_vfsTop.external;
import a2c.endOfTest;
import vlFallSkip_vfsTop.base;
import vlFallSkip_vfs;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=tbExternal --section=header

using namespace vlFallSkip_vfs_ns;

export class vfsTopExternal: public sc_module, public vfsTopInverted {

    logBlock log_;

public:

    SC_HAS_PROCESS (vfsTopExternal);

    vfsTopExternal(sc_module_name modulename);

    // Thread monitoring the end of test event to stop simulation
    void eotThread(void) {
        wait((endOfTestState::GetInstance().eotEvent));
        sc_stop();
    }

    // GENERATED_CODE_END
    // external implementation members

    // The sinks run test_stream (model/vfsSnk.cppm); this thread ends the
    // test once it has completed.
    void endOfTestVoter(void)
    {
        endOfTest eot(true);
        testController::GetInstance().wait_all_tests_complete();
        eot.setEndOfTest(true);
    }

};

// GENERATED_CODE_BEGIN --template=tbExternal --section=init

vfsTopExternal::vfsTopExternal(sc_module_name modulename) :
    vfsTopInverted("Chnl"),
    log_(name())

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=tbExternal --section=body
{

    SC_THREAD(eotThread);
    // GENERATED_CODE_END

    SC_THREAD(endOfTestVoter);
};
