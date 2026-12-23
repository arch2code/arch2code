//copyright the arch2code project contributors, see https://github.com/arch2code/arch2code/blob/main/LICENSE

// GENERATED_CODE_PARAM --block=midBox --mode=module
// GENERATED_CODE_BEGIN --template=moduleScaffold --section=blockModuleHeader
module;
#include "systemc.h"
#include "logging.h"
#include "instanceFactory.h"
#include "push_ack_channel.h"
#include "req_ack_channel.h"
#include "a2cClockGate.h"
// GENERATED_CODE_END
// user #includes here (global module fragment - attaches to the global module)
// Plain non-modular headers, including any whose definitions live in a .cpp.
// GENERATED_CODE_BEGIN --template=moduleExport
export module clkGate_midBox.block;
import clkGate_midBox.base;
import clkGate_edgeCounter.base;
import clkGate_gateGen.base;
import clkGate;
// GENERATED_CODE_END
// user imports here (module preamble - imports FIRST, then purview #includes)
// A #include here closes the preamble and attaches to THIS module; use it only for
// headers that name module or Config types.
// GENERATED_CODE_BEGIN --template=classDecl
using namespace clkGate_ns;
export SC_MODULE(midBox), public blockBase, public midBoxBase
{
private:

public:
    //instances contained in block
    std::shared_ptr<edgeCounterBase> uCountB;
    std::shared_ptr<gateGenBase> uGate2;

    midBox(sc_module_name blockName, const char * variant, blockBaseMode bbMode);
    ~midBox() override = default;

    // GENERATED_CODE_END
    // block implementation members

};

// GENERATED_CODE_BEGIN --template=constructor --section=init
SC_HAS_PROCESS(midBox);

// === Block factory registration (midBox) ===
void register_midBox_variants() {
    instanceFactory::registerBlock("midBox_model", [](const char * blockName, const char * variant, blockBaseMode bbMode) -> std::shared_ptr<blockBase> { return static_cast<std::shared_ptr<blockBase>>(std::make_shared<midBox>(blockName, variant, bbMode)); }, "", "clkGate");
}

namespace {
[[maybe_unused]] A2C_REGISTRATION_RETAIN int _midBox_registered = (register_midBox_variants(), 0);
} // namespace
// === End block factory registration ===

midBox::midBox(sc_module_name blockName, const char * variant, blockBaseMode bbMode)
       : sc_module(blockName)
        ,blockBase("midBox", name(), bbMode)
        ,midBoxBase(name(), variant)
        ,uCountB(std::dynamic_pointer_cast<edgeCounterBase>(instanceFactory::createInstance(name(), "uCountB", "edgeCounter", "", "clkGate")))
        ,uGate2(std::dynamic_pointer_cast<gateGenBase>(instanceFactory::createInstance(name(), "uGate2", "gateGen", "", "clkGate")))
// GENERATED_CODE_END
// GENERATED_CODE_BEGIN --template=constructor --section=body
{
// hierarchical connections: instance port->parent port (dst->dst, src-src without channels)
    uCountB->q(qB);
    uGate2->en(en2);
    // gated clocks: the gate record each clock reaches through the clock maps
    uCountB->clk_clock.bind(this->clk_clock);
    uGate2->clk_clock.bind(this->clk_clock);
    this->gout_clock.bind(uGate2->gclk_clock);
    log_.logPrint(std::format("Instance {} initialized.", this->name()), LOG_IMPORTANT );
    // GENERATED_CODE_END
};
