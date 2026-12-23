//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=edgeCounter --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "req_ack_channel.h"
#include "a2cClockGate.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module clkGate_edgeCounter.block;
import clkGate_edgeCounter.base;
import clkGate;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace clkGate_ns;
export SC_MODULE(edgeCounter), public blockBase, public edgeCounterBase
{
private:

public:

    edgeCounter(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~edgeCounter() override = default;

    // GENERATED_CODE_END
    // block implementation members

private:
    // Answers each range with the number of edges of clk that run in it: from
    // the gate record clk reaches, or every edge for a clock that reaches none.
    void qThread(void);

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(edgeCounter);

// === Block factory registration (edgeCounter) ===
void register_edgeCounter_variants() {
    instanceFactory::registerBlock("edgeCounter_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<edgeCounter>(blockName, variant, bbMode)); }, "", "clkGate");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _edgeCounter_registered = (register_edgeCounter_variants(), 0);
} // namespace
// === End block factory registration ===

edgeCounter::edgeCounter(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("edgeCounter", name(), bbMode)
        ,edgeCounterBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(qThread);
};

void edgeCounter::qThread(void)
{
    while (true) {
        clkGateRangeSt r;
        q->reqReceive(r);
        const a2cClockGate *gate = clk_clock.gate();
        clkGateCountSt c;
        c.count = gate ? gate->runsIn(r.first, r.last) : (r.last >= r.first ? r.last - r.first + 1 : 0);
        log_.logPrint(std::format("{} edges {}..{}: {} run ({})", name(), (uint64_t)r.first, (uint64_t)r.last,
                                  (uint64_t)c.count, gate ? "gated clock" : "free-running clock"), LOG_IMPORTANT);
        q->ack(c);
    }
}
