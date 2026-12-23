//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=gateStim --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
#include "q_assert.h"
// GENERATED_CODE_BEGIN --template=moduleExport
export module clkGate_gateStim.block;
import clkGate_gateStim.base;
import clkGate;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
import a2c.endOfTest;
// GENERATED_CODE_BEGIN --template=classDecl
using namespace clkGate_ns;
export SC_MODULE(gateStim), public blockBase, public gateStimBase
{
private:

public:

    gateStim(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~gateStim() override = default;

    // GENERATED_CODE_END
    // block implementation members

private:
    // uGate closes gclk over edges [10, 20), uMid.uGate2 closes gout from
    // edge 5 on. Over edges [0, 29] uCountA and uCountB (gclk) count 20,
    // uCountC (gout2) 5 and uCountD (clkRef) 30.
    void stimThread(void);
    endOfTest eot_{true};

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(gateStim);

// === Block factory registration (gateStim) ===
void register_gateStim_variants() {
    instanceFactory::registerBlock("gateStim_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<gateStim>(blockName, variant, bbMode)); }, "", "clkGate");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _gateStim_registered = (register_gateStim_variants(), 0);
} // namespace
// === End block factory registration ===

gateStim::gateStim(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("gateStim", name(), bbMode)
        ,gateStimBase(name(), variant)
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
    SC_THREAD(stimThread);
};

void gateStim::stimThread(void)
{
    auto set = [](auto &port, uint32_t edge, bool on) {
        clkGateEnSt m;
        m.edge = edge;
        m.on = on ? 1 : 0;
        port->push(m);
    };
    set(en, 10, false);
    set(en, 20, true);
    set(en2, 5, false);
    struct Check { const char *name; uint32_t want; };
    const Check checks[] = { { "uCountA", 20 }, { "uCountB", 20 }, { "uCountC", 5 }, { "uCountD", 30 } };
    req_ack_out<clkGateRangeSt, clkGateCountSt> *ports[] = { &qA, &qB, &qC, &qD };
    for (int i = 0; i < 4; i++) {
        clkGateRangeSt r;
        r.first = 0;
        r.last = 29;
        clkGateCountSt c;
        (*ports[i])->req(r, c);
        log_.logPrint(std::format("{}: {} edges of 0..29 run, want {}", checks[i].name, (uint64_t)c.count, checks[i].want), LOG_IMPORTANT);
        Q_ASSERT(c.count == checks[i].want, std::format("{} counted {} running edges of 0..29, want {}", checks[i].name, (uint64_t)c.count, checks[i].want));
    }
    eot_.setEndOfTest(true);
}
