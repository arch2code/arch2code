//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=clkGate --mode=module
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
export module clkGate.external;
import a2c.endOfTest;
import clkGate.base;
import clkGate;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=tbExternal --section=header

using namespace clkGate_ns;

export class clkGateExternal: public sc_module, public clkGateInverted {

    logBlock log_;

public:

    SC_HAS_PROCESS (clkGateExternal);

    clkGateExternal(sc_module_name modulename);

    // Thread monitoring the end of test event to stop simulation
    void eotThread(void) {
        wait((endOfTestState::GetInstance().eotEvent));
        sc_stop();
    }

    // GENERATED_CODE_END
    // external implementation members

    // clkGate has no boundary ports: uStim, inside the design, sets the gates
    // and checks every counter, and votes end-of-test itself. This test only
    // names the run.
    void gatedClocks(void)
    {
        log_.logPrint("gatedClocks: uStim checks the counters (model/gateStim.cppm)", LOG_IMPORTANT);
    }

    // The generated eotThread above stops the simulation when end-of-test
    // latches, and only a vote latches it. This voter votes once every test
    // has completed. Keep the voter out of the test functions: a test that is
    // not run never votes, and one that runs early can end the run before
    // later tests start.
    void endOfTestVoter(void)
    {
        endOfTest eot(true);
        testController::GetInstance().wait_all_tests_complete();
        eot.setEndOfTest(true);
    }

};

// GENERATED_CODE_BEGIN --template=tbExternal --section=init

clkGateExternal::clkGateExternal(sc_module_name modulename) :
    clkGateInverted("Chnl"),
    log_(name())

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=tbExternal --section=body
{

    SC_THREAD(eotThread);
    // GENERATED_CODE_END

    // Register your tests and the voter here (see the member slot above).
    ADD_TEST(gatedClocks);
    SC_THREAD(endOfTestVoter);
};
