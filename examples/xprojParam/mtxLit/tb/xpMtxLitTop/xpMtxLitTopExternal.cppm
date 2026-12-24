//

// GENERATED_CODE_PARAM --block=xpMtxLitTop_tb --excludeInst=u_xpMtxLitTop --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=tbExternalModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport --fileMapKey=tbExternal
export module xpMtxLit_xpMtxLitTop.external;
import a2c.endOfTest;
import xpMtxLit_xpMtxLitTop.base;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=tbExternal --section=header


export class xpMtxLitTopExternal: public sc_module, public xpMtxLitTopInverted {

    logBlock log_;

public:

    SC_HAS_PROCESS (xpMtxLitTopExternal);

    xpMtxLitTopExternal(sc_module_name modulename);

    // resets the testbench drives
    a2cReset rst_n{ "rst_n", A2C_RESET_OUTPUT };

    // Called by the Testbench constructor: the reset binds that need the DUT.
    void bindResets(xpMtxLitTopBase *u_xpMtxLitTop)
    {
        u_xpMtxLitTop->rst_n.bind(this->rst_n);
    }

    // Thread monitoring the end of test event to stop simulation
    void eotThread(void) {
        wait((endOfTestState::GetInstance().eotEvent));
        sc_stop();
    }

    // GENERATED_CODE_END
    // external implementation members

};

// GENERATED_CODE_BEGIN --template=tbExternal --section=init

xpMtxLitTopExternal::xpMtxLitTopExternal(sc_module_name modulename) :
    xpMtxLitTopInverted("Chnl"),
    log_(name())

// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=tbExternal --section=body
{

    SC_THREAD(eotThread);
    // GENERATED_CODE_END
};
