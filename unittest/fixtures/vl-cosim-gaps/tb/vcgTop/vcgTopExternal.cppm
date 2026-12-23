//

// GENERATED_CODE_PARAM --block=vcgTop --mode=module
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
export module vlCosimGaps_vcgTop.external;
import a2c.endOfTest;
import vlCosimGaps_vcgTop.base;
import vlCosimGaps_vcg;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=tbExternal --section=header

using namespace vlCosimGaps_vcg_ns;

export class vcgTopExternal: public sc_module, public vcgTopInverted {

    logBlock log_;

public:

    SC_HAS_PROCESS (vcgTopExternal);

    vcgTopExternal(sc_module_name modulename);

    // Thread monitoring the end of test event to stop simulation
    void eotThread(void) {
        wait((endOfTestState::GetInstance().eotEvent));
        sc_stop();
    }

    // GENERATED_CODE_END
    // external implementation members

    // vcgSnk runs test_lvl (model/); this thread ends the test once it has
    // completed.
    void endOfTestVoter(void)
    {
        endOfTest eot(true);
        testController::GetInstance().wait_all_tests_complete();
        eot.setEndOfTest(true);
    }

};

// GENERATED_CODE_BEGIN --template=tbExternal --section=init

vcgTopExternal::vcgTopExternal(sc_module_name modulename) :
    vcgTopInverted("Chnl"),
    log_(name())

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=tbExternal --section=body
{

    SC_THREAD(eotThread);
    // GENERATED_CODE_END

    SC_THREAD(endOfTestVoter);
};
