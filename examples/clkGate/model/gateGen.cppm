//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=gateGen --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
#include "a2cClockGate.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module clkGate_gateGen.block;
import clkGate_gateGen.base;
import clkGate;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace clkGate_ns;
export SC_MODULE(gateGen), public blockBase, public gateGenBase
{
private:

public:

    gateGen(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~gateGen() override = default;

    // GENERATED_CODE_END
    // block implementation members

private:
    // Records each enable change it is sent as the gate's change from that
    // edge on, then acknowledges it, so the change is in the record before
    // the sender goes on.
    void enThread(void);

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(gateGen);

// === Block factory registration (gateGen) ===
void register_gateGen_variants() {
    instanceFactory::registerBlock("gateGen_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<gateGen>(blockName, variant, bbMode)); }, "", "clkGate");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _gateGen_registered = (register_gateGen_variants(), 0);
} // namespace
// === End block factory registration ===

gateGen::gateGen(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("gateGen", name(), bbMode)
        ,gateGenBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(enThread);
};

void gateGen::enThread(void)
{
    while (true) {
        clkGateEnSt m;
        en->pushReceive(m);
        gclk_clock.record().change(m.edge, m.on != 0);
        log_.logPrint(std::format("{} gclk {} from edge {}", name(), m.on ? "runs" : "stops", (uint64_t)m.edge), LOG_IMPORTANT);
        en->ack();
    }
}
